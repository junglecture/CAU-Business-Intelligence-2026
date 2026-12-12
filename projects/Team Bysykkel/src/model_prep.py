# Loading the table, the time split and the features for the models.
# Averages made from the target only use training rows, so the models never see the future.
import pandas as pd

from config import PROCESSED_DIR

# No month feature. The test months are never in training, and trees can't extrapolate to a new month
FEATURES_A = ["hour", "weekday", "is_weekend", "is_holiday",
              "latitude", "longitude", "station_mean", "station_hour_mean"]
WEATHER = ["temperature_c", "precipitation_mm", "wind_speed_ms"]
FEATURES_B = FEATURES_A + WEATHER


def load_table():
    return pd.read_parquet(PROCESSED_DIR / "station_hour_weather.parquet")


# Final split: train Apr-Aug, test Sep-Oct
def split(df):
    return df[df["month"] <= 8].copy(), df[df["month"] >= 9].copy()


# Split for tuning: train Apr-Jul, validate on Aug
def split_tune(df):
    return df[df["month"] <= 7].copy(), df[df["month"] == 8].copy()


LAGS = ["lag_week", "recent_station_hour_mean"]


def add_lag_features(df):
    # lag_week: same station and hour 7 days before
    # recent_station_hour_mean: mean of day -29 to -2 (the day before is not fully known the evening before)
    # Both only look back, so they can be made before the split
    df = df.copy()
    df["day"] = pd.to_datetime(df["date"])

    # One row per day, one column per station and hour
    daily = df.pivot_table(index="day", columns=["station_id", "hour"], values="departures")
    daily = daily.reindex(pd.date_range(daily.index.min(), daily.index.max(), freq="D"))

    lag_week = daily.shift(7)
    recent = daily.shift(2).rolling(28, min_periods=1).mean()

    for name, wide in [("lag_week", lag_week), ("recent_station_hour_mean", recent)]:
        long = wide.unstack().rename(name)
        df = df.merge(long, left_on=["station_id", "hour", "day"], right_index=True, how="left")
    return df.drop(columns="day")


# Station mean and station-hour mean from the training rows only.
# Stations that are not in train get the overall mean
def add_station_features(train, other):
    overall = train["departures"].mean()
    station_mean = train.groupby("station_id")["departures"].mean().rename("station_mean")
    station_hour = train.groupby(["station_id", "hour"])["departures"].mean().rename("station_hour_mean")

    out = []
    for df in (train, other):
        df = (df.merge(station_mean, left_on="station_id", right_index=True, how="left")
              .merge(station_hour, left_on=["station_id", "hour"], right_index=True, how="left"))
        df[["station_mean", "station_hour_mean"]] = df[["station_mean", "station_hour_mean"]].fillna(overall)
        # Missing lag values get the station-hour mean
        for col in LAGS:
            if col in df:
                df[col] = df[col].fillna(df["station_hour_mean"])
        out.append(df)

    unseen = set(other["station_id"]) - set(train["station_id"])
    print(f"  Stations not in train (use overall mean): {len(unseen)}")
    return out[0], out[1]
