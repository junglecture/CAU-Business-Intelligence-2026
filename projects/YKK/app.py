"""ROLE C (Thomas) - the demo. A 14-day calendar a planner reads at a glance.

    streamlit run app.py

Reads data/processed/forecast.csv if role B has produced it, the mock file
otherwise. It never recomputes index or flag - those come from role B.
Three tabs: the calendar (C1), a what-if on the weather (C8) and a replay of a
past fortnight against what happened (C9). The last two call role B's own model
and flag functions through src/scenario.py; they never change forecast.csv.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import config, model, scenario

COLOUR = {
    "MAINTAIN": ("#1b4a6b", "#8ecbf0"),    # quiet - send maintenance
    "NORMAL": ("#f1f1f1", "#555555"),      # muted, so flagged days stand out
    "REINFORCE": ("#6b2b1b", "#f0a68e"),   # busy - add rebalancing
}
# A word on every day, so the flag survives a projector that washes out colour.
LABEL = {"MAINTAIN": "MAINTAIN", "NORMAL": "NORMAL", "REINFORCE": "REINFORCE"}

st.set_page_config(page_title="Seoul bike - 14-day plan", layout="wide")


@st.cache_data
def load() -> tuple[pd.DataFrame, bool]:
    path = config.forecast_path()
    # Synthetic if either input is: B's model writes data/processed/forecast.csv
    # even when it was trained on data/mock/daily.csv.
    return pd.read_csv(path, parse_dates=["date"]), config.using_mock()


def contract_problems(df: pd.DataFrame) -> list[str]:
    """Check forecast.csv against CONTRACTS.md. Reads only; never recomputes."""
    problems = []
    if list(df.columns) != config.FORECAST_COLUMNS:
        problems.append(f"columns are {list(df.columns)}, "
                        f"expected {config.FORECAST_COLUMNS}")
        return problems
    if len(df) != config.HORIZON_DAYS:
        problems.append(f"{len(df)} rows, expected {config.HORIZON_DAYS}")
    unknown = set(df["flag"]) - set(config.FLAGS)
    if unknown:
        problems.append(f"unknown flag values {sorted(unknown)}")
    if not df["date"].is_monotonic_increasing:
        problems.append("dates are not sorted")
    return problems


forecast, is_mock = load()

st.title("Seoul public bikes - expected demand, next 14 days")
st.caption("Index: 100 = a typical day over the last 365 days. "
           "The tool ranks days; the planner decides.")

if is_mock:
    source = ("the forecast itself is mock data"
              if config.forecast_path().parent == config.MOCK
              else "the model was trained on mock data/mock/daily.csv")
    st.error("SYNTHETIC DATA - these are not real predictions: "
             f"{source}. Do not use them in the report, slides or video.",
             icon=":material/warning:")

problems = contract_problems(forecast)
if problems:
    st.error("forecast.csv breaks the contract in CONTRACTS.md: "
             + "; ".join(problems), icon=":material/error:")
    st.stop()

st.markdown(
    " &nbsp; ".join(
        f'<span style="background:{COLOUR[f][0]};color:{COLOUR[f][1]};'
        f'border-radius:4px;padding:2px 8px;font-size:13px">{f}</span> {meaning}'
        for f, meaning in [
            ("MAINTAIN", f"quiet (index < {config.MAINTAIN_BELOW}): send maintenance"),
            ("NORMAL", "usual crews"),
            ("REINFORCE", f"busy (index > {config.REINFORCE_ABOVE}): add rebalancing"),
        ]),
    unsafe_allow_html=True,
)


def cell(row: pd.Series, note: str = "", outline: bool = False) -> None:
    """One day. `note` adds a last line; `outline` rings a day that changed."""
    bg, fg = COLOUR[row["flag"]]
    ring = "outline:3px solid #e8b100;outline-offset:-3px;" if outline else ""
    extra = (f'<div style="font-size:11px;margin-top:4px">{note}</div>'
             if note else "")
    # One line: a blank line inside the HTML would end it as Markdown.
    st.markdown(
        f'<div style="background:{bg};color:{fg};border-radius:8px;{ring}'
        f'padding:10px;text-align:center;min-height:134px">'
        f'<div style="font-size:12px;opacity:.75">{row["date"]:%a %d %b}</div>'
        f'<div style="font-size:30px;font-weight:600;line-height:1.15">{row["index"]}</div>'
        f'<div style="font-size:12px">{row["yhat"]:,} rentals</div>'
        f'<div style="font-size:11px;opacity:.75">80%: {row["lo80"]:,}–{row["hi80"]:,}</div>'
        f'<div style="font-size:11px;font-weight:600;margin-top:4px">{LABEL[row["flag"]]}</div>'
        f'{extra}</div>',
        unsafe_allow_html=True,
    )


def calendar(df: pd.DataFrame, draw=cell) -> None:
    for week_start in range(0, len(df), 7):
        week = df.iloc[week_start:week_start + 7]
        for col, (_, row) in zip(st.columns(7), week.iterrows()):
            with col:
                draw(row)
        st.write("")


tab_plan, tab_whatif, tab_replay = st.tabs(
    ["14-day plan", "What-if weather", "Replay a past fortnight"])

with tab_plan:
    calendar(forecast)

    st.divider()
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Predicted rentals")
        st.line_chart(forecast.set_index("date")[["lo80", "yhat", "hi80"]])
    with right:
        st.subheader("Flagged days")
        flagged = forecast[forecast["flag"] != "NORMAL"]
        st.dataframe(flagged[["date", "index", "flag"]], hide_index=True,
                     width="stretch",
                     column_config={"date": st.column_config.DateColumn(
                         format="ddd DD MMM")})
        st.caption(f"MAINTAIN below index {config.MAINTAIN_BELOW}, "
                   f"REINFORCE above {config.REINFORCE_ABOVE}.")


@st.cache_resource(show_spinner="Fitting role B's model (a few seconds)...")
def fitted_model():
    daily = model.load_daily()
    return daily, scenario.fit(daily)


@st.cache_data(ttl=3 * 3600, show_spinner="Fetching the weather for these days...")
def calendar_weather(dates: tuple) -> tuple[pd.DataFrame, str]:
    daily, _ = fitted_model()
    return scenario.weather_for(pd.Series(dates), daily)


@st.cache_data(show_spinner="Replaying the fortnight...")
def replayed(start) -> scenario.Replay:
    daily, _ = fitted_model()
    return scenario.replay(daily, start)


with tab_whatif:
    st.markdown("**What if the weather turns out different?** Move the sliders: "
                "the same model re-predicts the days and the same thresholds "
                "re-flag them. Days whose flag changes are ringed in yellow. "
                "The plan in the first tab is not modified.")
    daily, fitted = fitted_model()
    weather, source = calendar_weather(tuple(forecast["date"]))
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        temp_shift = st.slider("Temperature change (°C)", -10.0, 10.0, 0.0, 0.5,
                               help="Added to the daily mean, max and min.")
    with c2:
        extra_rain = st.slider("Extra rain (mm per day)", 0.0, 50.0, 0.0, 1.0,
                               help="Added to the forecast precipitation.")
    with c3:
        labels = {d: f"{d:%a %d %b}" for d in forecast["date"]}
        chosen = st.multiselect("Apply to", list(labels), default=list(labels),
                                format_func=labels.get)
    adjusted = scenario.adjust(weather, temp_shift, extra_rain, chosen)
    base = scenario.forecast(fitted, weather)
    what = scenario.forecast(fitted, adjusted)
    changed = what["flag"] != base["flag"]
    st.caption(f"Model: {fitted.name}, retrained on all of daily.csv. "
               f"Base weather: {source}. "
               f"{int(changed.sum())} of {len(what)} flags change.")
    if (base["index"].to_numpy() != forecast["index"].to_numpy()).any():
        st.warning("With no change, this tab does not reproduce forecast.csv: "
                   "the weather forecast has moved since it was written. "
                   "Rerun `python -m src.model` to refresh the plan.")
    for i in range(0, len(what), 7):
        for col, j in zip(st.columns(7), range(i, min(i + 7, len(what)))):
            with col:
                note = (f"was {base['index'][j]} {base['flag'][j]}"
                        if changed[j] or base["index"][j] != what["index"][j] else "")
                cell(what.iloc[j], note, outline=bool(changed[j]))
        st.write("")
    with st.expander("Weather used"):
        st.dataframe(pd.DataFrame({
            "date": weather["date"], "temp_mean °C": weather["temp_mean"],
            "what-if temp °C": adjusted["temp_mean"],
            "rain mm": weather["precip_mm"],
            "what-if rain mm": adjusted["precip_mm"],
            "holiday": weather["is_holiday"]}),
            hide_index=True, width="stretch")

with tab_replay:
    st.markdown("**Would the calendar have been right?** Pick a fortnight in the "
                "test year. The model is trained on the years before it only, "
                "then predicts the 14 days as a planner would have seen them. "
                "Each day shows the predicted index and flag; the last line is "
                "what really happened.")
    daily, _ = fitted_model()
    first, last = scenario.replay_window(daily)
    start = st.date_input("Fortnight starting", value=first + pd.Timedelta(days=60),
                          min_value=first, max_value=last)
    r = replayed(pd.Timestamp(start))
    sc = r.scores
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Flags right", f"{sc['flags_right_model']} / {config.HORIZON_DAYS}",
              f"{sc['flags_right_model'] - sc['flags_right_b1']:+d} vs B1")
    m2.metric("MAE (rentals/day)", f"{sc['mae_model']:,.0f}",
              f"{sc['mae_model'] - sc['mae_b1']:+,.0f} vs B1", delta_color="inverse")
    m3.metric("Rank correlation", f"{sc['rank_model']:.2f}",
              f"{sc['rank_model'] - sc['rank_b1']:+.2f} vs B1")
    m4.metric("80% interval coverage", f"{sc['coverage']:.0%}")
    for i in range(0, len(r.days), 7):
        for col, (_, row) in zip(st.columns(7), r.days.iloc[i:i + 7].iterrows()):
            with col:
                ok = row["flag"] == row["actual_flag"]
                cell(row, f"{'✓' if ok else '✗'} actual {row['actual_index']} "
                          f"{row['actual_flag'].lower()}", outline=not ok)
        st.write("")
    st.line_chart(r.days.set_index("date")[["actual", "yhat", "b1", "lo80", "hi80"]])
    st.caption(f"Model {sc['model']}; B1 = same weekday and month in past years. "
               f"Index 100 = {sc['typical']:,.0f} rentals, the mean of the 365 days "
               "before the window. Observed weather is used, so this is the "
               "best case: a real 14-day forecast is less accurate.")

with st.expander("Sources and limits"):
    st.markdown("""
- Rentals: Seoul Open Data Plaza, Ddareungi daily usage (KOGL type 1).
- Weather: Open-Meteo (CC BY 4.0, non-commercial).
- Trained on observed weather, used on forecast weather, which is less accurate.
- Rentals are not unmet demand: an empty station hides it.
- One city, no event data.
""")
