# Step 4: the table with departures per station per hour, with the weather joined on.
# One row per station and hour while the station was in use, 0 if no trips started.
# Saved as data/processed/station_hour_weather.parquet (and .csv)
import holidays
import pandas as pd

from config import LOCAL_TZ, PROCESSED_DIR
from prep import PERIOD_END, clean_trips, clean_weather, read_raw_trips, read_weather_raw


def main():
    trips, _ = clean_trips(read_raw_trips())
    weather, _ = clean_weather(read_weather_raw())

    trips["hour_utc"] = trips["started_at_utc"].dt.floor("h")
    counts = (trips.groupby(["start_station_id", "hour_utc"]).size()
              .rename("departures").reset_index()
              .rename(columns={"start_station_id": "station_id"}))

    # Most common name and the location of each station
    info = (trips.groupby("start_station_id")
            .agg(station_name=("start_station_name", lambda s: s.mode().iat[0]),
                 latitude=("start_station_latitude", "median"),
                 longitude=("start_station_longitude", "median"))
            .rename_axis("station_id").reset_index())

    # When the station was in use, from the first to the last trip (start or end)
    used = pd.concat([
        trips[["start_station_id", "hour_utc"]].rename(columns={"start_station_id": "station_id"}),
        trips.assign(hour_utc=trips["ended_at_utc"].dt.floor("h"))[["end_station_id", "hour_utc"]]
            .rename(columns={"end_station_id": "station_id"}),
    ])
    active = used.groupby("station_id")["hour_utc"].agg(["min", "max"])
    active = active[active.index.isin(info["station_id"])]
    last_hour = PERIOD_END.tz_convert("UTC") - pd.Timedelta(hours=1)
    active["max"] = active["max"].clip(upper=last_hour)  # some trips end after 1 November

    grid = pd.concat([
        pd.DataFrame({"station_id": sid, "hour_utc": pd.date_range(row["min"], row["max"], freq="h")})
        for sid, row in active.iterrows()
    ], ignore_index=True)

    table = (grid.merge(counts, on=["station_id", "hour_utc"], how="left")
             .fillna({"departures": 0})
             .astype({"departures": int})
             .merge(info, on="station_id", how="left")
             .merge(weather, on="hour_utc", how="left"))

    table["hour_local"] = table["hour_utc"].dt.tz_convert(LOCAL_TZ)
    table["date"] = table["hour_local"].dt.date
    table["hour"] = table["hour_local"].dt.hour
    table["weekday"] = table["hour_local"].dt.day_of_week  # 0 = Monday
    table["is_weekend"] = table["weekday"] >= 5
    table["month"] = table["hour_local"].dt.month
    table["is_holiday"] = table["date"].isin(holidays.Norway(years=2025))

    # Closed at night: only 19 trips in hours 01-04 in the whole season, so we use a fixed rule
    closed = table["hour"].isin([1, 2, 3, 4])
    rows_closed = int(closed.sum())
    table = table[~closed]

    cols = ["station_id", "station_name", "latitude", "longitude",
            "hour_utc", "hour_local", "date", "hour", "weekday", "is_weekend", "is_holiday", "month",
            "departures", "temperature_c", "precipitation_mm", "wind_speed_ms"]
    table = table[cols].sort_values(["station_id", "hour_utc"]).reset_index(drop=True)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    table.to_parquet(PROCESSED_DIR / "station_hour_weather.parquet", index=False)
    table.to_csv(PROCESSED_DIR / "station_hour_weather.csv", index=False)

    print(f"Rows: {len(table):,}  |  stations: {table['station_id'].nunique()}  |  "
          f"total departures: {table['departures'].sum():,}")
    print(f"Share of hours with 0 departures: {(table['departures'] == 0).mean():.1%}")
    print(f"Rows removed for closed hours (01–04): {rows_closed:,}")
    print(f"Holiday rows: {table['is_holiday'].sum():,}")
    print(f"Rows without weather: {table['temperature_c'].isna().sum():,}")
    print(table.head().to_string())


if __name__ == "__main__":
    main()
