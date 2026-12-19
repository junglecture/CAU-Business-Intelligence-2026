"""Loading the public evidence bundle into the tables the models use.

Three inputs:
- countries: the country universe (Hofstede target list + config/extra_countries.csv,
  Korea excluded)
- features: one row per country, used by Cultural-Neighbor to find similar countries
  (Hofstede 6-D + World Values Survey wave 7 culture scores, and beauty/medical
  behaviour from public statistics: medical data enters here as adjacent-field input)
- evidence: hand-curated country x menu lift observations for non-medical menus
  (config/nonmedical_evidence.csv, every row traceable to a source id)
"""
from pathlib import Path

import numpy as np
import pandas as pd

AI_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = AI_DIR / "data" / "KBeauty_PublicEvidence_v3"
# The four bundle tables the models read, kept in the repository so that the code
# (and the scheduled collection job) runs without the full bundle. See data_public/README.md.
PUBLIC_DIR = AI_DIR / "data_public"
CONFIG_DIR = AI_DIR / "config"

# Service first-screen menus, labelling guide v2.2 (data/KBeauty_labeling_final).
# Sub-menus (hair_cut, spa_headspa, ...) are for analysis only, not model targets.
MENUS = ["hair", "makeup", "nail", "esth", "spa", "pc"]
MENU_NAMES_KO = {"hair": "헤어", "makeup": "메이크업", "nail": "네일",
                 "esth": "에스테틱", "spa": "스파", "pc": "퍼스널컬러"}
# Old standard codes -> v2 labels (1_criteria/menu_label_map.csv).
MENU_ALIASES = {"headspa": "spa", "skincare_spa": "esth", "personal_color": "pc",
                "nail_lash": "nail"}


def normalize_menu(col):
    """Lower-case menu codes and map old standard codes to the v2 labels."""
    c = col.astype(str).str.strip().str.lower()
    return c.replace(MENU_ALIASES)

# Standard error of log(lift) by evidence grade (README grades in the data bundle).
# B: platform transaction share, C: single number with a known caveat,
# D: rank, qualitative mention or group-level number copied to a member country.
GRADE_SE = {"A": 0.15, "B": 0.25, "C": 0.45, "D": 0.70}

CULTURE_COLS = ["pdi", "idv", "mas", "uai", "lto", "ivr", "wvs_emancipative", "wvs_secular"]
BEHAVIOUR_COLS = ["beauty_loglift", "derm_loglift", "plastic_loglift"]


# English names where the Hofstede list has none or an unusual spelling.
NAME_EN = {"USA": "United States", "GBR": "United Kingdom", "KAZ": "Kazakhstan", "MNG": "Mongolia",
           "ARE": "United Arab Emirates"}


def _csv(path):
    return pd.read_csv(path, encoding="utf-8-sig")


def _bundle(data_dir, *parts):
    """A bundle table: from the full bundle when it is there, else the copy in data_public/."""
    path = Path(data_dir).joinpath(*parts)
    return _csv(path if path.exists() else PUBLIC_DIR.joinpath(*parts))


def _hofstede_targets(data_dir=DATA_DIR, extra=CONFIG_DIR / "extra_countries.csv"):
    """Hofstede target list from the bundle plus countries added in config/
    (same columns). Extra countries have no beauty statistics of their own:
    Cultural-Neighbor places them by culture scores only and borrows from their neighbours."""
    h = _bundle(data_dir, "4_reference", "hofstede_6d_target_countries.csv")
    if extra is not None and Path(extra).exists():
        e = _csv(extra)
        h = pd.concat([h, e[~e["ISO3"].isin(h["ISO3"])]], ignore_index=True)
    # The Arab-region score stands in for the UAE.
    arab = h["hofstede_code"] == "ARA"
    h.loc[arab, "ISO3"] = "ARE"
    h.loc[arab, "국가"] = "아랍에미리트"
    h.loc[arab, "country"] = "United Arab Emirates"
    return h


def load_countries(data_dir=DATA_DIR):
    h = _hofstede_targets(data_dir)
    h = h[h["ISO3"].notna() & (h["ISO3"] != "KOR")]
    out = h[["ISO3", "국가", "country"]].rename(
        columns={"ISO3": "iso3", "국가": "name_ko", "country": "name_en"})
    out["name_en"] = out["iso3"].map(NAME_EN).fillna(out["name_en"])
    return out.reset_index(drop=True)


def load_features(countries, data_dir=DATA_DIR):
    """Raw (unscaled) country features; missing values stay NaN."""
    d = Path(data_dir)
    hof = _hofstede_targets(d)
    hof = hof.dropna(subset=["ISO3"]).set_index("ISO3")[["pdi", "idv", "mas", "uai", "lto", "ivr"]]

    wvs = _bundle(d, "6_culture_wvs", "wvs7_country_values.csv").dropna(subset=["ISO3"])
    wvs = wvs.drop_duplicates("ISO3").set_index("ISO3")
    wvs = wvs[["해방적가치_RESEMAVAL", "세속적가치_SACSECVAL"]].rename(
        columns={"해방적가치_RESEMAVAL": "wvs_emancipative", "세속적가치_SACSECVAL": "wvs_secular"})

    kvs = _bundle(d, "5_verification", "kvs_raw_beauty_medical_by_country_adjusted_2024_2025.csv")
    kvs = kvs.dropna(subset=["ISO3"]).set_index("ISO3")
    beauty = np.log(kvs["뷰티_보정리프트_2025"]).rename("beauty_loglift")

    lab = _bundle(d, "2_medical_plastic_skin", "datalab_medical_lift_by_nationality.csv")
    lab = lab[(lab["기간구분"] == "2025년") & (lab["지표"] == "기하평균")].set_index("ISO3")
    med = pd.DataFrame({
        "derm_loglift": np.log(lab["피부과_리프트"].astype(float)),
        "plastic_loglift": np.log(lab["성형외과_리프트"].astype(float)),
    })

    f = countries.set_index("iso3")[[]].join(hof).join(wvs).join(beauty).join(med)
    return f[CULTURE_COLS + BEHAVIOUR_COLS].astype(float)


def scale_features(raw):
    """z-score each column and weight the culture and behaviour blocks equally,
    so 6 culture columns do not drown out 3 behaviour ones. Missing values stay
    NaN: country_distances() compares only the columns both countries have."""
    z = (raw - raw.mean()) / raw.std(ddof=0)
    z[CULTURE_COLS] /= np.sqrt(len(CULTURE_COLS))
    z[BEHAVIOUR_COLS] /= np.sqrt(len(BEHAVIOUR_COLS))
    return z


def country_distances(z, min_shared=3):
    """Euclidean distance over the columns both countries have, scaled up to the
    full column count. Filling gaps with the mean instead would put a country with
    missing scores (e.g. Saudi Arabia) artificially close to everyone. Pairs sharing
    fewer than min_shared columns get an infinite distance (they never borrow)."""
    x = z.values
    have = ~np.isnan(x)
    diff2 = np.nan_to_num(x[:, None, :] - x[None, :, :]) ** 2
    shared = (have[:, None, :] & have[None, :, :]).sum(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        d2 = diff2.sum(-1) * x.shape[1] / shared
    d2[shared < min_shared] = np.inf
    np.fill_diagonal(d2, 0.0)
    return pd.DataFrame(np.sqrt(d2), index=z.index, columns=z.index)


def load_evidence(path=CONFIG_DIR / "nonmedical_evidence.csv", countries=None):
    ev = _csv(path)
    ev["menu"] = normalize_menu(ev["menu"])
    bad_menu = set(ev["menu"]) - set(MENUS)
    if bad_menu:
        raise ValueError(f"unknown menus in evidence: {bad_menu}")
    if countries is not None:
        bad_c = set(ev["iso3"]) - set(countries["iso3"])
        if bad_c:
            raise ValueError(f"evidence countries not in the country list: {bad_c}")
    ev["y"] = np.log(ev["lift"].astype(float))
    ev["se"] = ev["grade"].map(GRADE_SE)
    if ev["se"].isna().any():
        raise ValueError("unknown grade in evidence")
    return ev


def aggregate_cells(ev):
    """Precision-weighted mean of log-lift per (country, menu)."""
    ev = ev.assign(prec=1.0 / ev["se"] ** 2, wy=lambda x: x["y"] / x["se"] ** 2)
    g = ev.groupby(["iso3", "menu"])[["prec", "wy"]].sum()
    return pd.DataFrame({"y": g["wy"] / g["prec"], "se": np.sqrt(1.0 / g["prec"])})


def default_popularity_path():
    """The service prior when the file is there (it is not in the repository), else the public one."""
    service = CONFIG_DIR / "popularity_service_korea.csv"
    return service if service.exists() else CONFIG_DIR / "popularity_public_fallback.csv"


def load_popularity(path=None):
    p = _csv(path if path is not None else default_popularity_path())
    p["menu"] = normalize_menu(p["menu"])
    p = p.groupby("menu")["share"].sum().reindex(MENUS)
    if p.isna().any() or (p <= 0).any():
        raise ValueError(f"popularity file needs a positive share for every menu: {MENUS}")
    return p / p.sum()


def load_truth(path):
    """Service ground truth: columns iso3, menu and either count or share.
    Returns a wide table (country x menu) of within-country shares."""
    t = _csv(path)
    t["menu"] = normalize_menu(t["menu"])
    extra = set(t["menu"]) - set(MENUS)
    if extra:
        print(f"[warn] truth menus outside the 6 service menus, ignored: {sorted(extra)}")
        t = t[t["menu"].isin(MENUS)]
    val = "count" if "count" in t.columns else "share"
    w = t.pivot_table(index="iso3", columns="menu", values=val, aggfunc="sum")
    w = w.reindex(columns=MENUS).fillna(0.0)
    w = w[w.sum(axis=1) > 0]
    n = w.sum(axis=1) if val == "count" else None
    shares = w.div(w.sum(axis=1), axis=0)
    return shares, n
