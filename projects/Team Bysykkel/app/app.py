# Dashboard "Tomorrow's refill plan" for the operations team at Oslo City Bike.
# Pick a day in Sep-Oct 2025 and see the plan they would have got the evening before.
# Only uses saved files, so no Frost key is needed. Start it with: streamlit run app/app.py
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from metrics import add_weather, demand_covered, rain_day, right_stops_per_day  # noqa: E402

TOP_K = 20

st.set_page_config(page_title="Tomorrow's refill plan", layout="wide")


# Hourly predictions with the weather joined on, same as in step 9
@st.cache_data
def load_data():
    preds = pd.read_csv(ROOT / "results" / "predictions_test.csv")
    table = pd.read_parquet(ROOT / "data" / "processed" / "station_hour_weather.parquet", columns=[
        "station_id", "hour_utc", "latitude", "longitude",
        "temperature_c", "precipitation_mm", "wind_speed_ms"])
    df = add_weather(preds, table).rename(columns={"actual": "departures"})
    rain = rain_day(df)
    biz = pd.read_csv(ROOT / "results" / "business_results.csv", index_col=0)
    return df, rain, biz


def day_label(date, rain, rain_mm):
    d = pd.Timestamp(date)
    weather = f"rainy, {rain_mm:.0f} mm" if rain else "dry"
    return f"{d:%a %d %b %Y} ({weather})"


df, rain, biz = load_data()
dates = sorted(df["date"].unique())
rain_mm = df.groupby(["date", "hour_utc"])["precipitation_mm"].first().groupby("date").sum()
typical_error = biz.loc["RF B", "daily_total_error_all"]

# Header and day picker
ACCENT = "#ff4b4b"  # same red as in the figures
st.markdown(f"""<style>
  div[data-testid="stMetric"] {{
    background: #fafafa; border: 1px solid #e6e6e6; border-radius: 10px;
    padding: 14px 18px; }}
  .note-box {{ background: #fafafa; border: 1px solid #e6e6e6; border-left: 4px solid {ACCENT};
    border-radius: 8px; padding: 12px 16px; margin: 6px 0 14px; }}
</style>""", unsafe_allow_html=True)

BIKE_ICON = f"""<svg width="58" height="40" viewBox="0 0 58 40" fill="none" stroke="{ACCENT}"
  stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <circle cx="12" cy="27" r="9"/><circle cx="46" cy="27" r="9"/>
  <path d="M12 27 L22 12 L37 12 L27 27 Z"/><path d="M27 27 L20 6"/><path d="M16 6 L24 6"/>
  <path d="M46 27 L37 12 L35 6"/><path d="M32 6 L39 6"/></svg>"""
st.markdown(f"""<div style="display:flex; align-items:center; gap:16px; margin-bottom:4px;">
  {BIKE_ICON}<span style="font-size:2.6rem; font-weight:700; line-height:1.2;">
  Tomorrow's refill plan</span></div>""", unsafe_allow_html=True)
st.caption("For the operations team at Oslo City Bike. Every evening, the plan shows where to "
           "refill first tomorrow and how much demand to expect. The forecast (model B) uses the "
           "weather, while the old plan only uses what is normal for that station, weekday and hour.")

left, right = st.columns([1, 2])
with left:
    show = st.radio("Days", ["All days", "Rainy days", "Dry days"], horizontal=True)
dates_shown = {
    "All days": dates,
    "Rainy days": [d for d in dates if rain[d]],
    "Dry days": [d for d in dates if not rain[d]],
}[show]
with right:
    date = st.selectbox("Plan for", dates_shown, format_func=lambda d: day_label(d, rain[d], rain_mm[d]))

day = df[df["date"] == date]

# How much: the city total
st.subheader("Expected pickups")
total_b, total_base, total_real = day["pred_B"].sum(), day["pred_baseline"].sum(), day["departures"].sum()
c1, c2, c3 = st.columns(3)
c1.metric("Expected with weather (model B)", f"{total_b:,.0f}")
c2.metric("Old plan (baseline)", f"{total_base:,.0f}")
c3.metric("Actual pickups (for comparison)", f"{total_real:,.0f}")
st.markdown(f"""<div class="note-box"><b>Weather:</b> {rain_mm[date]:.1f} mm rain over the day,
  {day['temperature_c'].mean():.0f} °C on average, wind {day['wind_speed_ms'].mean():.0f} m/s.
  The old plan expects <b>{total_base - total_b:+,.0f}</b> pickups compared with model B.</div>""",
            unsafe_allow_html=True)

# Where: the 20 stations to refill first
per_station = day.groupby(["station_id", "station_name"]).agg(
    pred_B=("pred_B", "sum"), pred_A=("pred_A", "sum"),
    pred_baseline=("pred_baseline", "sum"), real=("departures", "sum"),
    latitude=("latitude", "first"), longitude=("longitude", "first")).reset_index()
# Weather effect = B minus A, since the weather is the only difference between them
per_station["weather_effect"] = per_station["pred_B"] - per_station["pred_A"]
per_station["weather_effect_pct"] = (
    100 * per_station["weather_effect"] / per_station["pred_A"].where(per_station["pred_A"] > 0))

plan = per_station.nlargest(TOP_K, "pred_B").reset_index(drop=True)
plan.index = plan.index + 1

st.subheader("Stations to refill")
st.dataframe(
    plan[["station_name", "pred_B", "pred_baseline", "weather_effect", "weather_effect_pct"]],
    column_config={
        "station_name": "Station",
        "pred_B": st.column_config.NumberColumn("Expected pickups (model B)", format="%.0f"),
        "pred_baseline": st.column_config.NumberColumn("Old plan (baseline)", format="%.0f"),
        "weather_effect": st.column_config.NumberColumn(
            "Weather effect (pickups)", format="%+.0f",
            help="Model B minus model A: the only difference between them is the weather"),
        "weather_effect_pct": st.column_config.NumberColumn("Weather effect (%)", format="%+.0f %%"),
    },
    height=(TOP_K + 1) * 35 + 3,
)

# Biggest weather effects, over all stations with some demand
effects = per_station[per_station["pred_A"] >= 5].sort_values("weather_effect")
fmt = lambda rows: ", ".join(f"{r.station_name} ({r.weather_effect:+.0f})" for r in rows.itertuples())
down, up = effects[effects["weather_effect"] <= -0.5], effects[effects["weather_effect"] >= 0.5]
parts = [f"Biggest drops: {fmt(down.head(3))}." if len(down) else "No station goes down."]
parts.append(f"Biggest rises: {fmt(up.tail(3)[::-1])}." if len(up) else "No station goes up because of the weather.")
st.markdown('<div class="note-box"><b>Weather effect today</b> (model B minus model A). '
            + " ".join(parts) + "</div>", unsafe_allow_html=True)

# How good was the plan, and the map
left, right = st.columns([1, 1])
with left:
    st.subheader("How good was the plan?")
    st.caption("Only known afterwards. Shown here to compare the plans.")
    stops_b = right_stops_per_day(day, "pred_B", TOP_K).iloc[0]
    stops_base = right_stops_per_day(day, "pred_baseline", TOP_K).iloc[0]
    cov_b = demand_covered(day, "pred_B", TOP_K).iloc[0]
    cov_base = demand_covered(day, "pred_baseline", TOP_K).iloc[0]
    m1, m2 = st.columns(2)
    m1.metric("Right stops, model B", f"{stops_b} of {TOP_K}")
    m2.metric("Right stops, old plan", f"{stops_base} of {TOP_K}")
    m1.metric("City total off by, model B", f"{abs(total_b - total_real):,.0f}")
    m2.metric("City total off by, old plan", f"{abs(total_base - total_real):,.0f}")
    m1.metric("Demand covered, model B", f"{100 * cov_b:.0f} %")
    m2.metric("Demand covered, old plan", f"{100 * cov_base:.0f} %")
with right:
    st.subheader("Map")
    map_df = per_station[["latitude", "longitude"]].copy()
    in_plan = per_station["station_id"].isin(plan["station_id"])
    map_df["color"] = in_plan.map({True: ACCENT, False: "#9c9c9c66"})
    map_df["size"] = in_plan.map({True: 60, False: 25})
    st.map(map_df, latitude="latitude", longitude="longitude", color="color", size="size")
    st.caption("Red: the 20 stations in the plan. Grey: the other stations.")

# Uncertainty, and the dispatcher makes the final call
st.info(f"These are estimates. Over September–October, model B's city total was off by about "
        f"**{typical_error:,.0f} pickups a day** on average. The plan uses the observed weather, "
        f"so a real plan from a weather forecast would be a little less accurate. "
        f"**The dispatcher decides** which stations to visit.")
