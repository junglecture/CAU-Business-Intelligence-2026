# Baseline (the old plan): mean departures for the same station, weekday and hour in the training rows.
# If a combination is missing it falls back to the station mean, and then to the overall mean
import pandas as pd

KEYS = ["station_id", "weekday", "hour"]


def fit_baseline(train):
    return {
        "station_weekday_hour": train.groupby(KEYS)["departures"].mean().rename("pred"),
        "station": train.groupby("station_id")["departures"].mean().rename("pred_station"),
        "overall": train["departures"].mean(),
    }


def predict_baseline(lookup, df):
    merged = df[KEYS].merge(lookup["station_weekday_hour"], left_on=KEYS, right_index=True, how="left")
    pred = pd.Series(merged["pred"].to_numpy(), index=df.index)  # keep the index of df
    station = df["station_id"].map(lookup["station"])
    return pred.fillna(station).fillna(lookup["overall"])
