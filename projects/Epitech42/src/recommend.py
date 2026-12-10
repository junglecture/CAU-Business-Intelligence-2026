import numpy as np
import pandas as pd

from impact import POST, PRE, effects, window

LAMBDAS = [0, 0.25, 0.5, 0.75, 1]
VALIDATION = ("2019-01", "2022-01")
TEST = ("2022-01", "2100-01")
MIN_OWN = 5
SALE_MONTHS = {1, 6, 7, 12}
DRAWS = 2000
SEED = 42


def pct(volume):
    """Turns a gap in log10 of the review count into a percentage.

    @param volume: gap to the trend, log10 scale (float or array)
    @return: gap in percent (float or array)
    """
    return (10 ** np.asarray(volume) - 1) * 100


def all_months(monthly, news):
    """Compares every month of a game with its trend, not only the update months, so that months
    without any update can serve as a placebo.

    @param monthly: monthly table of the game
    @param news: labelled announcements of the game
    @return: DataFrame with month, kind ("major", "patch" or "none"), share_change_pp, volume,
        other_major_nearby and sale_month
    """
    kinds = news.groupby("month")["label"].agg(set)
    major = {m for m, labels in kinds.items() if "major" in labels}
    patch = {m for m, labels in kinds.items() if "patch" in labels} - major
    months = list(monthly.loc[monthly["complete"], "month"])
    rows = []
    for i, month in enumerate(months):
        w = window(monthly, month)
        if w is None:
            continue
        share, volume = effects(w)
        rows.append({
            "appid": monthly["appid"].iloc[0],
            "game": monthly["game"].iloc[0],
            "month": month,
            "kind": "major" if month in major else "patch" if month in patch else "none",
            "share_change_pp": share * 100,
            "volume": volume,
            "other_major_nearby": bool((set(months[i - PRE:i + POST]) - {month}) & major),
            "sale_month": month.month in SALE_MONTHS,
        })
    return pd.DataFrame(rows)


def estimate(history, game, kind, lam, column="volume"):
    """Expected gap to the trend after the next update of one kind:
    (1 - lam) x median of the game's own past updates + lam x median of the past updates of all games.
    With no past update of the game it uses all games, and with none at all it expects the trend (0).

    @param history: past rows of all_months, updates only (DataFrame)
    @param game: name of the game (str)
    @param kind: "major" or "patch" (str)
    @param lam: weight of all games, between 0 and 1 (float)
    @param column: "volume" or "share_change_pp" (str)
    @return: (expected gap, low, high, number of own past updates, number of past updates of all games),
        where low and high hold the middle half of past results, moved around the expected gap
    """
    h = history[history["kind"] == kind]
    if not len(h):
        return 0.0, 0.0, 0.0, 0, 0
    own = h.loc[h["game"] == game, column]
    pooled = h[column].median()
    mid = pooled if not len(own) else (1 - lam) * own.median() + lam * pooled
    sample = own if len(own) >= MIN_OWN else h[column]
    low, high = np.percentile(sample, [25, 75]) - sample.median() + mid
    return mid, low, high, len(own), len(h)


def recommend(history, game, lam):
    """Recommends the next update for a game from its past updates and those of the other games.

    @param history: past rows of all_months (DataFrame)
    @param game: name of the game (str)
    @param lam: weight of all games (float)
    @return: dict with the expected review gap (percent, with the middle-half range) and the expected
        change in positive share for a major update and for a patch, and the choice
    """
    out = {"game": game, "lambda": lam}
    updates = history[history["kind"] != "none"]
    for kind in ("major", "patch"):
        mid, low, high, own, total = estimate(updates, game, kind, lam)
        share = estimate(updates, game, kind, lam, "share_change_pp")
        out[kind] = {"reviews_pct": float(pct(mid)), "low_pct": float(pct(low)), "high_pct": float(pct(high)),
                     "share_pp": float(share[0]), "own_updates": own, "all_updates": total, "volume": mid}
    out["choice"] = "major" if out["major"]["volume"] > out["patch"]["volume"] else "patch"
    return out


def backtest(months, lam, start, end):
    """Replays the recommendation month by month: each update between start and end is predicted with
    the updates whose three months after were already over, so nothing from the future is used.

    @param months: all_months of all games (DataFrame)
    @param lam: weight of all games (float)
    @param start: first month tested, "YYYY-MM" (str)
    @param end: month after the last one tested (str)
    @return: DataFrame with one row per tested update: real and predicted gap, range, the choice
        the tool would have made, and whether the studio did that
    """
    updates = months[months["kind"] != "none"].sort_values("month")
    tested = updates[(updates["month"] >= pd.Period(start, "M")) & (updates["month"] < pd.Period(end, "M"))]
    rows = []
    for _, r in tested.iterrows():
        past = updates[updates["month"] + POST <= r["month"]]
        mid, low, high, own, _ = estimate(past, r["game"], r["kind"], lam)
        choice = "major" if estimate(past, r["game"], "major", lam)[0] > estimate(past, r["game"], "patch", lam)[0] else "patch"
        rows.append({"game": r["game"], "month": r["month"], "kind": r["kind"], "real": r["volume"], "predicted": mid,
                     "low": low, "high": high, "own_updates": own, "choice": choice, "followed": r["kind"] == choice})
    return pd.DataFrame(rows)


def errors(bt):
    """Scores a backtest.

    @param bt: result of backtest (DataFrame)
    @return: dict with the mean absolute error of the tool and of the trend alone, the share of right
        directions (above or below the trend) and the share of real results inside the range
    """
    return {"updates": len(bt), "mae": float((bt["real"] - bt["predicted"]).abs().mean()),
            "mae_trend_only": float(bt["real"].abs().mean()),
            "right_direction": float((np.sign(bt["real"]) == np.sign(bt["predicted"])).mean()),
            "inside_range": float(((bt["real"] >= bt["low"]) & (bt["real"] <= bt["high"])).mean())}


def summary(rows):
    """Counts, share above the trend and median gap of a group of months.

    @param rows: rows of all_months (DataFrame)
    @return: dict
    """
    return {"months": len(rows), "above_trend": float((rows["volume"] > 0).mean()) if len(rows) else None,
            "median_reviews_pct": float(pct(rows["volume"].median())) if len(rows) else None,
            "median_share_pp": float(rows["share_change_pp"].median()) if len(rows) else None,
            "share_up": float((rows["share_change_pp"] > 0).mean()) if len(rows) else None}


def permutation(months, a, b):
    """Tests whether months of kind a are further above the trend than months of kind b by chance:
    the kinds are shuffled inside each game, so a game with many updates cannot drive the result alone.

    @param months: all_months of all games (DataFrame)
    @param a: kind expected to be higher (str)
    @param b: kind to compare with (str)
    @return: dict with the real gap between the medians (percent) and the p value
    """
    rows = months[months["kind"].isin([a, b])]
    stat = lambda d: d.loc[d["kind"] == a, "volume"].median() - d.loc[d["kind"] == b, "volume"].median()
    real = stat(rows)
    rng = np.random.default_rng(SEED)
    groups = [g for _, g in rows.groupby("game")]
    hits = 0
    for _ in range(DRAWS):
        shuffled = pd.concat(g.assign(kind=rng.permutation(g["kind"].to_numpy())) for g in groups)
        hits += stat(shuffled) >= real
    return {"gap_pct_points": float(pct(rows.loc[rows["kind"] == a, "volume"].median()) - pct(rows.loc[rows["kind"] == b, "volume"].median())),
            "p_value": (hits + 1) / (DRAWS + 1), "draws": DRAWS}


def validate(months):
    """Runs every check of the recommendation.

    @param months: all_months of all games (DataFrame)
    @return: (dict of results, backtest of the test period with the chosen lambda)
    """
    major, patch, none = (months[months["kind"] == k] for k in ("major", "patch", "none"))
    tuning = {str(lam): errors(backtest(months, lam, *VALIDATION))["mae"] for lam in LAMBDAS}
    lam = min(LAMBDAS, key=lambda x: tuning[str(x)])
    test = backtest(months, lam, *TEST)
    ablation = {name: errors(backtest(months, x, *TEST)) for name, x in (("own_game_only", 0), ("all_games_only", 1))}
    by_kind = {k: errors(test[test["kind"] == k]) for k in ("major", "patch")}
    decision = {name: {"updates": int(len(g)), "above_trend": float((g["real"] > 0).mean()),
                       "median_reviews_pct": float(pct(g["real"].median()))}
                for name, g in (("followed", test[test["followed"]]), ("not_followed", test[~test["followed"]]))}
    cold = {}
    updates = months[months["kind"] != "none"]
    for game, own in updates.groupby("game"):
        others = updates[updates["game"] != game].groupby("kind")["volume"].median()
        p = own["kind"].map(others)
        cold[game] = {"updates": len(own), "mae": float((own["volume"] - p).abs().mean()),
                      "mae_trend_only": float(own["volume"].abs().mean()),
                      "right_direction": float((np.sign(p) == np.sign(own["volume"])).mean())}
    results = {
        "lambda": lam,
        "validation_period": VALIDATION, "test_period": TEST,
        "groups": {"major": summary(major), "patch": summary(patch), "none (placebo)": summary(none)},
        "permutation": {"major_vs_none": permutation(months, "major", "none"),
                        "major_vs_patch": permutation(months, "major", "patch")},
        "tuning_mae": tuning,
        "test": errors(test), "test_by_kind": by_kind, "ablation": ablation, "decision": decision,
        "cold_start": cold,
        "robustness": {"major_alone": summary(major[~major["other_major_nearby"]]),
                       "major_sale_month": summary(major[major["sale_month"]]),
                       "major_other_month": summary(major[~major["sale_month"]])},
    }
    return results, test
