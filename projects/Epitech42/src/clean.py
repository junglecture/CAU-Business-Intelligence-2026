import pandas as pd

from labels import label


def monthly_table(game):
    """Builds one row per month. Months missing in Steam's data are added with 0 reviews.

    @param game: one game from a snapshot (dict)
    @return: DataFrame with positive, negative, total, share_positive, complete (month ended
        before the collection) and filled (month we added)
    """
    df = pd.DataFrame(game["reviews"])
    df["month"] = pd.to_datetime(df["date"], unit="s").dt.to_period("M")
    df = df.groupby("month")[["positive", "negative"]].sum()
    months = pd.period_range(df.index.min(), df.index.max(), freq="M")
    missing = months.difference(df.index)
    df = df.reindex(months, fill_value=0)
    df.index.name = "month"
    df["total"] = df["positive"] + df["negative"]
    df["share_positive"] = df["positive"] / df["total"].where(df["total"] > 0)
    df["complete"] = df.index < pd.Timestamp(game["collected_at"], unit="s").to_period("M")
    df["filled"] = df.index.isin(missing)
    df = df.reset_index()
    df.insert(0, "game", game["name"])
    df.insert(0, "appid", game["appid"])
    return df


def announcements_table(game, rules):
    """Removes posts with the same title on the same day, then labels each post.

    @param game: one game from a snapshot (dict)
    @param rules: rules from load_rules
    @return: DataFrame with date, title, url, month, label
    """
    df = pd.DataFrame(game["announcements"], columns=["gid", "date", "title", "url"])
    df["date"] = pd.to_datetime(df["date"], unit="s")
    df["key"] = df["title"].str.lower().str.strip()
    df["day"] = df["date"].dt.date
    df = df.drop_duplicates(["key", "day"]).drop(columns=["key", "day"])
    df["month"] = df["date"].dt.to_period("M")
    df["label"] = df["title"].map(lambda t: label(t, rules))
    df.insert(0, "game", game["name"])
    df.insert(0, "appid", game["appid"])
    return df.reset_index(drop=True)
