"""Do the conclusions depend on the values we had to assume?

Several inputs are judgement calls, not measurements:
- 15 of the 23 public evidence rows say "this country prefers this menu" without
  a number; they were entered as lift 1.5 (grade D).
- The standard error attached to each evidence grade (A .15, B .25, C .45, D .70).
- Three Cultural-Neighbor settings: how far "similar" reaches (bandwidth_scale),
  the pull toward no effect when neighbours are weak (lambda0), and the neighbour
  weight needed before borrowing (borrow_min).

run() changes one of them at a time, rebuilds every model and re-scores it on the
same ground truth. It is a robustness check to report next to the main result,
not a search: the defaults were fixed before the click data arrived and stay as they are.
"""
import numpy as np
import pandas as pd

from .evaluate import evaluate
from .models import build_models

ASSUMED_LIFT = 1.5

VARIANTS = [
    ("default", {}),
    ("assumed lift 1.2", {"assumed_lift": 1.2}),
    ("assumed lift 2.0", {"assumed_lift": 2.0}),
    ("assumed lift 3.0", {"assumed_lift": 3.0}),
    ("evidence SE x0.5", {"se_scale": 0.5}),
    ("evidence SE x2", {"se_scale": 2.0}),
    ("bandwidth_scale 0.25", {"bandwidth_scale": 0.25}),
    ("bandwidth_scale 1.0", {"bandwidth_scale": 1.0}),
    ("lambda0 1", {"lambda0": 1.0}),
    ("lambda0 4", {"lambda0": 4.0}),
    ("borrow_min 0.25", {"borrow_min": 0.25}),
    ("borrow_min 1.0", {"borrow_min": 1.0}),
]


def vary_evidence(evidence, assumed_lift=None, se_scale=None):
    ev = evidence.copy()
    if assumed_lift is not None:
        assumed = (ev["grade"] == "D") & np.isclose(ev["lift"].astype(float), ASSUMED_LIFT)
        ev.loc[assumed, "lift"] = assumed_lift
        ev.loc[assumed, "y"] = np.log(assumed_lift)
    if se_scale is not None:
        ev["se"] = ev["se"] * se_scale
    return ev


def run(popularity, evidence, features, social, shares, n=None, k=3, variants=VARIANTS):
    """One row per variant: NDCG@k of every model (click-weighted when n is given),
    Cultural-Neighbor minus Popularity, and how many countries get a top-k that
    differs from the Popularity order."""
    col = f"ndcg@{k}" + ("_weighted" if n is not None else "")
    rows = []
    for label, change in variants:
        ev_kw = {key: change[key] for key in ("assumed_lift", "se_scale") if key in change}
        nb_kw = {key: v for key, v in change.items() if key not in ev_kw}
        models = build_models(popularity, vary_evidence(evidence, **ev_kw), features, social, **nb_kw)
        _, summary = evaluate(models, shares, n, ks=(k,))
        base = models["Popularity"].ranking(shares.index[0])[:k]
        moved = sum(models["Cultural-Neighbor"].ranking(c)[:k] != base for c in features.index)
        row = {"variant": label, **{name: summary.loc[name, col] for name in models}}
        row["Cultural-Neighbor - Popularity"] = row["Cultural-Neighbor"] - row["Popularity"]
        row["countries_with_changed_top"] = moved
        rows.append(row)
    return pd.DataFrame(rows).set_index("variant")
