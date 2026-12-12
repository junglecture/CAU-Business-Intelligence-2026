# Step 10: how big is the problem? Open hours with 0 pickups at the 50 busiest stations, training months only.
# 0 pickups can also just be a quiet hour and not an empty station, so this is an upper bound.
# Saved as results/problem_size.csv
from pathlib import Path

import pandas as pd

from metrics import busiest_stations

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "data" / "processed" / "station_hour_weather.parquet"
RESULTS_DIR = ROOT / "results"
TRAIN_MONTHS = [4, 5, 6, 7, 8]


def main():
    table = pd.read_parquet(TABLE, columns=["station_id", "month", "hour", "departures"])
    train = table[table["month"].isin(TRAIN_MONTHS)]
    busy = train[train["station_id"].isin(busiest_stations(train, n=50))]

    zero = busy["departures"] == 0
    # Daytime leaves out the early morning, when 0 pickups is normal
    day = busy["hour"].between(7, 21)
    per_month = pd.DataFrame({
        "station_hours": busy.groupby("month").size(),
        "zero_hours": zero.groupby(busy["month"]).sum(),
        "zero_hours_daytime_07_21": (zero & day).groupby(busy["month"]).sum(),
    })
    per_month["zero_share_pct"] = 100 * per_month["zero_hours"] / per_month["station_hours"]
    per_month.loc["average"] = per_month.mean()
    per_month = per_month.round(1)
    per_month.to_csv(RESULTS_DIR / "problem_size.csv")

    print("The 50 busiest stations, training months (April–August):")
    print(per_month.to_string())
    avg = per_month.loc["average"]
    print(f"\nAbout {avg['zero_hours']:,.0f} station hours per month with 0 pickups "
          f"({avg['zero_share_pct']:.0f}% of their open hours), "
          f"of which about {avg['zero_hours_daytime_07_21']:,.0f} in daytime (07–21).")


if __name__ == "__main__":
    main()
