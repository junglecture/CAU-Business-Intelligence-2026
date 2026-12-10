import numpy as np
import pandas as pd

PRE = 6
POST = 3
THRESHOLD = 2


def trend(values):
    """Fits a straight line on the 6 months before and extends it over the 3 months after.

    @param values: 9 monthly values (array)
    @return: 9 expected values (array)
    """
    x = np.arange(-PRE, POST)
    slope, intercept = np.polyfit(x[:PRE], values[:PRE], 1)
    return slope * x + intercept


def window(monthly, month):
    """Takes the 6 complete months before a month and 3 from it, with the trend for each one.

    @param monthly: monthly table of the game
    @param month: the update month (Period)
    @return: DataFrame with expected_share, expected_total, offset, or None if there are
        not enough months or a month has no reviews
    """
    m = monthly[monthly["complete"]].reset_index(drop=True)
    i = m.index[m["month"] == month]
    if len(i) == 0 or i[0] < PRE or i[0] + POST > len(m):
        return None
    w = m.iloc[i[0] - PRE:i[0] + POST].copy()
    if w["share_positive"].isna().any() or (w["total"] == 0).any():
        return None
    w["expected_share"] = trend(w["share_positive"].to_numpy())
    w["expected_total"] = 10 ** trend(np.log10(w["total"].to_numpy()))
    w["offset"] = np.arange(-PRE, POST)
    return w


def effects(w):
    """Average gap to the trend over the 3 months after.

    @param w: window from window()
    @return: (gap in positive share, gap in review count on a log10 scale)
    """
    post = w[w["offset"] >= 0]
    share = (post["share_positive"] - post["expected_share"]).mean()
    volume = np.log10(post["total"] / post["expected_total"]).mean()
    return share, volume


def signal(z):
    """Turns a z score into words for the tables. 2 or more counts as unusual.

    @param z: z score (float)
    @return: "unusual rise", "unusual drop", "usual range" or "not enough data"
    """
    if np.isnan(z):
        return "not enough data"
    if z >= THRESHOLD:
        return "unusual rise"
    if z <= -THRESHOLD:
        return "unusual drop"
    return "usual range"


def game_impact(monthly, announcements):
    """Compares each update month of a game with its trend, and the gap with the usual
    spread of months without a major update (needs at least 10 of them).

    @param monthly: monthly table of the game
    @param announcements: announcements table of the game
    @return: (DataFrame with one row per update month, baseline dict)
    """
    months = list(monthly.loc[monthly["complete"], "month"])
    kinds = announcements.groupby("month")["label"].agg(set)
    major = {m for m, labels in kinds.items() if "major" in labels}
    patch = {m for m, labels in kinds.items() if "patch" in labels} - major
    noise, events = [], []
    for i, month in enumerate(months):
        w = window(monthly, month)
        if w is None:
            continue
        share, volume = effects(w)
        span = set(months[i - PRE:i + POST])
        if month in major or month in patch:
            events.append((month, w, share, volume, span))
        if month not in major:
            noise.append((share, volume))
    noise = np.array(noise).reshape(-1, 2)
    sd = noise.std(axis=0, ddof=1) if len(noise) >= 10 else np.array([np.nan, np.nan])
    rows = []
    for month, w, share, volume, span in events:
        titles = announcements.loc[announcements["month"] == month]
        kind = "major" if month in major else "patch"
        before = w[w["offset"] < 0]
        after = w[w["offset"] >= 0]
        rows.append({
            "appid": monthly["appid"].iloc[0],
            "game": monthly["game"].iloc[0],
            "month": month,
            "kind": kind,
            "updates": " | ".join(titles.loc[titles["label"] == kind, "title"]),
            "share_before": before["share_positive"].mean(),
            "share_after": after["share_positive"].mean(),
            "share_expected": after["expected_share"].mean(),
            "share_change_pp": share * 100,
            "share_z": share / sd[0],
            "reviews_before": before["total"].mean(),
            "reviews_after": after["total"].mean(),
            "reviews_expected": after["expected_total"].mean(),
            "reviews_change_pct": (10 ** volume - 1) * 100,
            "reviews_z": volume / sd[1],
            "other_major_nearby": bool((span - {month}) & major),
        })
    out = pd.DataFrame(rows)
    if len(out):
        out["share_signal"] = out["share_z"].map(signal)
        out["reviews_signal"] = out["reviews_z"].map(signal)
    baseline = {"appid": monthly["appid"].iloc[0], "game": monthly["game"].iloc[0], "reference_months": len(noise),
                "share_sd_pp": sd[0] * 100, "reviews_sd_log10": sd[1]}
    return out, baseline
