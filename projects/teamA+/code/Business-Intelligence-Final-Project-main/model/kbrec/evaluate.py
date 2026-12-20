"""Offline metrics.

- evaluate(): ranking quality against service ground truth (within-country
  booking shares by menu). NDCG@k uses the true share as the gain.
  Hit@k = the country's true most-booked menu is in the predicted top k.
  With 6 menus a random order gets Hit@3 = 50% and Hit@1 = 17%; both are reported.
- bootstrap_ndcg(): resamples the clicks to put an interval on NDCG@k and on the
  difference from the baseline.
- loo_public(): sanity check on public evidence alone. Each country's evidence
  is hidden (plus every row sharing a source group with it, so a group-level
  number cannot leak back in), and the model predicts its log-lift.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_REPO = Path(__file__).resolve().parents[2]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from evaluation.metrics import dcg, hit_at_k, ndcg_at_k  # noqa: E402,F401  (shared definitions)

from .data import MENUS, aggregate_cells  # noqa: E402


def evaluate(models, truth_shares, n=None, ks=(1, 3)):
    """Quick per-country scores for fitted models (used by tests).

    n: optional per-country weights (e.g. the nationality mix in %), never booking
    counts in reports (team rule 7). The full evaluation is evaluation.offline.
    """
    rows = []
    for iso3, rel_row in truth_shares.iterrows():
        rel = rel_row.to_dict()
        for name, model in models.items():
            r = model.ranking(iso3)
            row = {"model": name, "iso3": iso3}
            for k in ks:
                row[f"ndcg@{k}"] = ndcg_at_k(r, rel, k)
                row[f"hit@{k}"] = hit_at_k(r, rel, k)
            rows.append(row)
    per = pd.DataFrame(rows)
    metric_cols = [c for c in per.columns if "@" in c]
    order = list(models)
    summary = per.groupby("model")[metric_cols].mean().reindex(order)
    if n is not None:
        wts = per["iso3"].map(n)
        weighted = per[metric_cols].mul(wts, axis=0).groupby(per["model"]).sum()
        summary = summary.join(weighted.div(wts.groupby(per["model"]).sum(), axis=0),
                               rsuffix="_weighted").reindex(order)
    return per, summary


def bootstrap_ndcg(models, shares, n, k=3, reps=4000, seed=0, baseline="Popularity"):
    """How much of a model difference is click noise?

    Redraws the clicks with replacement `reps` times (all countries together, so a
    country's size varies too) and recomputes the click-weighted NDCG@k of every
    model on each draw. The rankings are fixed: only the ground truth is resampled.

    shares: country x menu click shares, n: clicks per country (pandas Series).
    Returns one row per model: point estimate, 95% interval, and the same for the
    difference from `baseline` with the share of draws where the model is ahead.
    The interval covers click noise only, not which countries happen to be in the data.
    """
    rng = np.random.default_rng(seed)
    countries = list(shares.index)
    counts = shares.loc[countries, MENUS].to_numpy() * n.loc[countries].to_numpy()[:, None]
    total = int(round(counts.sum()))
    draws = rng.multinomial(total, (counts / counts.sum()).ravel(), size=reps)
    draws = draws.reshape(reps, len(countries), len(MENUS)).astype(float)
    size = draws.sum(axis=2)                                   # clicks per country per draw
    with np.errstate(divide="ignore", invalid="ignore"):
        p = draws / size[:, :, None]
    disc = 1.0 / np.log2(np.arange(k) + 2)
    ideal = (np.sort(p, axis=2)[:, :, ::-1][:, :, :k] * disc).sum(axis=2)

    def weighted_ndcg(pmat, ideal_, size_, order):
        got = (np.take_along_axis(pmat, order[None, :, :].repeat(len(pmat), 0), axis=2) * disc).sum(axis=2)
        with np.errstate(divide="ignore", invalid="ignore"):
            nd = got / ideal_
        w = np.where(np.isfinite(nd), size_, 0.0)
        return (np.nan_to_num(nd) * w).sum(axis=1) / w.sum(axis=1)

    orders = {name: np.array([[MENUS.index(m) for m in mod.ranking(c)[:k]] for c in countries])
              for name, mod in models.items()}
    p0 = counts / counts.sum(axis=1, keepdims=True)
    ideal0 = (np.sort(p0, axis=1)[:, ::-1][:, :k] * disc).sum(axis=1)
    point = {name: float(weighted_ndcg(p0[None], ideal0[None], counts.sum(axis=1)[None], o)[0])
             for name, o in orders.items()}
    boot = {name: weighted_ndcg(p, ideal, size, o) for name, o in orders.items()}
    rows = []
    for name in models:
        lo, hi = np.percentile(boot[name], [2.5, 97.5])
        d = boot[name] - boot[baseline]
        dlo, dhi = np.percentile(d, [2.5, 97.5])
        rows.append({"model": name, f"ndcg@{k}_weighted": point[name], "ci_low": lo, "ci_high": hi,
                     f"diff_vs_{baseline}": point[name] - point[baseline],
                     "diff_ci_low": dlo, "diff_ci_high": dhi,
                     "share_of_draws_ahead": float((d > 0).mean())})
    return pd.DataFrame(rows).set_index("model")


def loo_public(make_models, evidence, features):
    """make_models(evidence) -> dict of fitted models."""
    rows = []
    for iso3 in sorted(evidence["iso3"].unique()):
        groups = set(evidence.loc[evidence["iso3"] == iso3, "source_group"])
        train = evidence[(evidence["iso3"] != iso3) & ~evidence["source_group"].isin(groups)]
        held = aggregate_cells(evidence[evidence["iso3"] == iso3])
        models = make_models(train)
        for (c, m), (y, se) in held.iterrows():
            for name, model in models.items():
                lift, src = model.loglift(c)
                rows.append({"model": name, "iso3": c, "menu": m, "observed": y,
                             "predicted": lift[m], "evidence": src[m]})
    per = pd.DataFrame(rows)
    per["abs_err"] = (per["predicted"] - per["observed"]).abs()
    per["sign_ok"] = np.sign(per["predicted"]) == np.sign(per["observed"])
    summary = per.groupby("model", sort=False).agg(cells=("abs_err", "size"),
                                                   mae=("abs_err", "mean"),
                                                   sign_acc=("sign_ok", "mean"))
    return per, summary
