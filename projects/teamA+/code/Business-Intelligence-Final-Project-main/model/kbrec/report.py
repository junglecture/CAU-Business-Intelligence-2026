"""Plain-language output for the operator, and consistency checks on the outputs."""
import numpy as np
import pandas as pd

from .data import MENUS

MENU_EN = {"hair": "Hair", "makeup": "Makeup", "nail": "Nail", "esth": "Skin care",
           "spa": "Spa", "pc": "Personal color"}
BASIS = {"observed": "the country's own public figures",
         "social": "YouTube comments in its language",
         "borrowed": "similar countries",
         "popularity": "overall popularity only"}


def operator_line(model, iso3, name, k=3, baseline=None):
    """One sentence per country: what to show first and what it rests on."""
    rec = model.recommend(iso3, k)
    order = " > ".join(MENU_EN[m] for m in rec["menu"])
    parts = []
    for basis in ("observed", "social", "borrowed", "popularity"):
        menus = [MENU_EN[m] for m, e in zip(rec["menu"], rec["evidence"]) if e == basis]
        if menus:
            listed = menus[0] if len(menus) == 1 else ", ".join(menus[:-1]) + " and " + menus[-1]
            parts.append(f"{listed} from {BASIS[basis]}")
    line = f"{name}: show {order}. " + "; ".join(parts) + "."
    if baseline is not None:
        same = list(rec["menu"]) == baseline.ranking(iso3)[:k]
        line += " Same as the default order." if same else " Differs from the default order."
    return line


def operator_summary(model, countries, k=3, baseline=None):
    rows = [{"iso3": c["iso3"], "country": c["name_en"],
             "line": operator_line(model, c["iso3"], c["name_en"], k, baseline)}
            for _, c in countries.iterrows()]
    return pd.DataFrame(rows)


def run_checks(recs, models, countries, evidence, social=None):
    """Consistency checks on the recommendation table. Returns one row per check."""
    out = []

    def add(name, ok, detail=""):
        out.append({"check": name, "passed": bool(ok), "detail": detail})

    g = recs.groupby(["model", "iso3"])
    add("every model x country has each of the 6 menus once",
        (g["menu"].apply(lambda s: sorted(s) == sorted(MENUS))).all(), f"{g.ngroups} groups")
    add("ranks are 1..6 in every group",
        (g["rank"].apply(lambda s: sorted(s) == list(range(1, len(MENUS) + 1)))).all())
    add("expected shares sum to 1 in every group",
        np.allclose(g["exp_share"].sum(), 1.0, atol=1e-9))
    add("scores fall as rank rises",
        g.apply(lambda d: d.sort_values("rank")["score"].is_monotonic_decreasing,
                include_groups=False).all())
    add("no missing values in the model columns",
        not recs[["model", "iso3", "rank", "menu", "score", "exp_share", "evidence"]].isna().any().any())
    per_model = recs.groupby("model")["iso3"].agg(lambda s: tuple(sorted(set(s))))
    add("all models cover the same countries", per_model.nunique() == 1,
        f"{len(per_model.iloc[0])} countries")
    add("model countries = country list",
        set(per_model.iloc[0]) == set(countries["iso3"]))
    pop = recs[recs["model"] == "Popularity"].sort_values(["iso3", "rank"])
    orders = pop.groupby("iso3")["menu"].agg(tuple)
    add("Popularity gives every country the same order", orders.nunique() == 1,
        " > ".join(orders.iloc[0]))
    add("Popularity uses no country evidence",
        (recs.loc[recs["model"] == "Popularity", "evidence"] == "popularity").all())
    add("evidence countries are in the country list",
        set(evidence["iso3"]) <= set(countries["iso3"]))
    add("evidence menus are service menus", set(evidence["menu"]) <= set(MENUS))
    if social is not None:
        add("YouTube evidence leaves out esth", "esth" not in set(social["menu"]))
        add("YouTube evidence is never more certain than grade D",
            (social["se"] >= 0.70 - 1e-12).all(), f"min se {social['se'].min():.2f}")
        ss, cn = models["Social-Signal"], models["Cultural-Neighbor"]
        add("Social-Signal and Cultural-Neighbor share tau2", ss.tau2 == cn.tau2)
        add("'social' labels appear only where YouTube evidence exists",
            set(recs.loc[recs["evidence"] == "social", "iso3"]) <= set(social["iso3"]))
    return pd.DataFrame(out)
