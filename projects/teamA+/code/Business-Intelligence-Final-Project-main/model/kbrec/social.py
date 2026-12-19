"""Social signal: YouTube comments -> country x menu evidence and sub-menu labels.

Input: data/KBeauty_labeling_final/4_youtube_labeled/youtube_comments_labeled_v2_2.csv
(one row per comment: language group, video id, menu labels, sub-menu labels).

lift(L, m) = share of menu m among language group L's menu comments
             / the average of that share over the mapped language groups

The comments were collected with the same number of videos per (menu, language)
search term, so a language group talking more about one menu is a demand signal,
not a collection artefact. It is still a weak signal, and its standard error says so:

    se^2 = se_floor^2 + (1 - p) / n_eff

- se_floor (config/language_country_map.csv): 0.70 = the weakest public grade (D)
  when a language maps to one country, 1.00 when a language group is copied to
  several countries.
- n_eff: Kish effective sample size over videos, so a thousand comments under one
  viral video do not count as a thousand independent observations.

`esth` is left out: no search term was run for it and the keyword labels are 34%
precise for it (3_labeling/draft_vs_final.csv).

Raw comments cannot be committed, so everything here runs from two small count
tables in config/social/:
- youtube_video_menu_counts.csv: comments per period, language group, menu and video.
  The first collection is the period "baseline"; the daily collector
  (scripts/collect_youtube.py) appends one period per day, so counts accumulate.
- youtube_language_sub_menu.csv: comments per language group, menu and sub-menu
  (baseline only).
The tables hold counts and public video ids only: no comment text, no comment ids.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from .data import AI_DIR, CONFIG_DIR, MENUS

LABELED_CSV = (AI_DIR / "data" / "KBeauty_labeling_final" / "4_youtube_labeled"
               / "youtube_comments_labeled_v2_2.csv")
SUB_MAP_CSV = AI_DIR / "data" / "KBeauty_labeling_final" / "1_criteria" / "sub_menu_map.csv"
LANG_MAP_CSV = CONFIG_DIR / "language_country_map.csv"
TABLE_DIR = CONFIG_DIR / "social"
VIDEO_TABLE, SUB_TABLE = "youtube_video_menu_counts.csv", "youtube_language_sub_menu.csv"
BASELINE = "baseline"

SOCIAL_MENUS = [m for m in MENUS if m != "esth"]
MIN_GROUP_COMMENTS = 50   # menu comments a language group needs before it is used
MIN_SUB_COMMENTS = 5      # comments a sub-menu needs before it is shown for a language


def load_comments(path=LABELED_CSV, label_col="label_v2", sub_col="sub_v2"):
    cols = ["comment_id", "video_id", "언어묶음", label_col, sub_col]
    d = pd.read_csv(path, encoding="utf-8-sig", usecols=cols, low_memory=False)
    return d.rename(columns={"언어묶음": "language_group", label_col: "label", sub_col: "sub"})


def load_language_map(path=LANG_MAP_CSV):
    return pd.read_csv(path, encoding="utf-8-sig")


def load_sub_names(path=SUB_MAP_CSV):
    m = pd.read_csv(path, encoding="utf-8-sig")
    return m.set_index("세부_코드")["세부_이름"]


# ---- raw comments -> count tables ------------------------------------------

def _explode(d, col):
    """One row per (comment, label) for a '|'-separated label column."""
    x = d[["video_id", "language_group", col]].dropna(subset=[col]).copy()
    x[col] = x[col].astype(str).str.split("|")
    x = x.explode(col)
    x[col] = x[col].str.strip()
    return x


def video_menu_table(comments):
    """Per (language group, menu, video): n comments about that menu."""
    x = _explode(comments, "label")
    x = x[x["label"].isin(SOCIAL_MENUS)]
    t = x.groupby(["language_group", "label", "video_id"]).size().rename("n").reset_index()
    return t.rename(columns={"label": "menu"})


def language_menu_table(video_table):
    """Per (language group, menu): n comments and Kish effective n over videos.
    Rows for the same video in different periods are added up first."""
    per_video = video_table.groupby(["language_group", "menu", "video_id"])["n"].sum()
    g = per_video.groupby(level=[0, 1])
    t = pd.DataFrame({"n": g.sum(), "n_eff": g.sum() ** 2 / g.apply(lambda v: (v ** 2).sum())})
    return t.reset_index()


def sub_menu_table(comments, sub_names):
    """Per (language group, menu, sub-menu): n comments. Catch-all codes
    (*_기타: 'not sure which') and codes outside the six menus are dropped."""
    x = _explode(comments, "sub")
    x = x[x["sub"].isin(sub_names.index) & ~x["sub"].str.endswith("_기타")]
    x["menu"] = x["sub"].str.split("_").str[0]
    x = x[x["menu"].isin(MENUS)]
    c = x.groupby(["language_group", "menu", "sub"]).size().rename("n").reset_index()
    c["sub_ko"] = c["sub"].map(sub_names)
    return c.sort_values(["language_group", "menu", "n", "sub"],
                         ascending=[True, True, False, True]).reset_index(drop=True)


def build_tables(comments, sub_names):
    """(video-level menu counts, sub-menu counts) from raw labelled comments."""
    return video_menu_table(comments), sub_menu_table(comments, sub_names)


def save_tables(video_table, sub_table, table_dir=TABLE_DIR, period=BASELINE):
    """Write the baseline tables. Periods already appended by the daily collector are kept."""
    table_dir = Path(table_dir)
    table_dir.mkdir(parents=True, exist_ok=True)
    new = video_table.assign(period=period)[["period", "language_group", "menu", "video_id", "n"]]
    path = table_dir / VIDEO_TABLE
    if path.exists():
        old = pd.read_csv(path, encoding="utf-8-sig", dtype={"video_id": str})
        new = pd.concat([new, old[old["period"] != period]], ignore_index=True)
    new.to_csv(path, index=False, encoding="utf-8-sig")
    sub_table.to_csv(table_dir / SUB_TABLE, index=False, encoding="utf-8-sig")


def append_period(counts, period, table_dir=TABLE_DIR):
    """Add one period of new counts (language_group, menu, video_id, n).
    Appending the same period again replaces it, so a re-run cannot double count."""
    path = Path(table_dir) / VIDEO_TABLE
    old = pd.read_csv(path, encoding="utf-8-sig", dtype={"video_id": str})
    new = counts.assign(period=period)[["period", "language_group", "menu", "video_id", "n"]]
    out = pd.concat([old[old["period"] != period], new], ignore_index=True)
    out.to_csv(path, index=False, encoding="utf-8-sig")
    return out


def load_video_table(table_dir=TABLE_DIR):
    return pd.read_csv(Path(table_dir) / VIDEO_TABLE, encoding="utf-8-sig", dtype={"video_id": str})


def load_tables(table_dir=TABLE_DIR):
    """(language x menu table over all periods, sub-menu table)."""
    return (language_menu_table(load_video_table(table_dir)),
            pd.read_csv(Path(table_dir) / SUB_TABLE, encoding="utf-8-sig"))


# ---- count tables -> evidence and sub-menu labels ---------------------------

def build_social_evidence(menu_table, lang_map, countries=None):
    """Evidence rows in the same shape as config/nonmedical_evidence.csv (plus y, se)."""
    t = menu_table
    groups = [g for g in lang_map["language_group"].unique()
              if t.loc[t["language_group"] == g, "n"].sum() >= MIN_GROUP_COMMENTS]
    idx = pd.MultiIndex.from_product([groups, SOCIAL_MENUS], names=["language_group", "menu"])
    t = t.set_index(["language_group", "menu"]).reindex(idx)
    n = t["n"].fillna(0.0)
    n_eff = t["n_eff"].fillna(0.0)
    # +0.5 keeps a menu nobody mentioned finite (and very uncertain)
    share = (n + 0.5) / (n + 0.5).groupby(level=0).transform("sum")
    ref = share.groupby(level=1).transform("mean")
    y = np.log(share / ref)
    sampling_var = (1 - share) / (n_eff + 0.5)

    cell = pd.DataFrame({"n": n, "n_eff": n_eff, "share": share, "lift": share / ref,
                         "y": y, "sampling_var": sampling_var}).reset_index()
    ev = cell.merge(lang_map[["language_group", "iso3", "se_floor"]], on="language_group")
    if countries is not None:
        ev = ev[ev["iso3"].isin(countries["iso3"])]
    ev["se"] = np.sqrt(ev["se_floor"] ** 2 + ev["sampling_var"])
    ev["grade"] = "S"
    ev["source_group"] = "YT_" + ev["language_group"]
    ev["source_ids"] = "YouTube comments (labelling guide v2.2)"
    cols = ["iso3", "menu", "lift", "grade", "source_group", "source_ids",
            "language_group", "n", "n_eff", "share", "y", "se"]
    return ev[cols].sort_values(["iso3", "menu"]).reset_index(drop=True)


def top_sub_menus(sub_table):
    """Most mentioned specific sub-menu per (language group, menu) and overall.

    Returns (by_language: {(language_group, menu): code}, overall: {menu: code}).
    Ties go to the code that sorts first, so the result does not depend on row order."""
    tot = (sub_table.groupby(["menu", "sub"])["n"].sum().reset_index()
           .sort_values(["menu", "n", "sub"], ascending=[True, False, True]))
    overall = tot.drop_duplicates("menu").set_index("menu")["sub"].to_dict()
    c = sub_table[sub_table["n"] >= MIN_SUB_COMMENTS].sort_values(
        ["language_group", "menu", "n", "sub"], ascending=[True, True, False, True])
    by_lang = c.drop_duplicates(["language_group", "menu"]).set_index(
        ["language_group", "menu"])["sub"].to_dict()
    return by_lang, overall


def add_sub_menu_columns(recs, sub_table, lang_map):
    """Append sub_menu / sub_menu_ko / sub_basis to the recommendation table.

    Descriptive only: the sub-menu the country's language group mentions most
    inside the recommended menu. It is not a model target and is not evaluated."""
    by_lang, overall = top_sub_menus(sub_table)
    names = sub_table.drop_duplicates("sub").set_index("sub")["sub_ko"]
    lang_of = lang_map.drop_duplicates("iso3").set_index("iso3")["language_group"].to_dict()
    codes, basis = [], []
    for iso3, menu in zip(recs["iso3"], recs["menu"]):
        lang = lang_of.get(iso3)
        if (lang, menu) in by_lang:
            codes.append(by_lang[(lang, menu)])
            basis.append(lang)
        else:
            codes.append(overall.get(menu))
            basis.append("all languages" if menu in overall else None)
    out = recs.copy()
    out["sub_menu"] = codes
    out["sub_menu_ko"] = out["sub_menu"].map(names)
    out["sub_basis"] = basis
    return out
