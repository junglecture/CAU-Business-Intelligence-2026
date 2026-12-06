"""ROLE C (Thomas) - the demo. A 14-day calendar a planner reads at a glance.

    streamlit run app.py

Reads data/processed/forecast.csv if role B has produced it, the mock file
otherwise. It never recomputes index or flag - those come from role B.
This is a working skeleton; role C owns it from here.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import config

COLOUR = {
    "MAINTAIN": ("#1b4a6b", "#8ecbf0"),    # quiet - send maintenance
    "NORMAL": ("#2a2a2a", "#cfcfcf"),
    "REINFORCE": ("#6b2b1b", "#f0a68e"),   # busy - add rebalancing
}
LABEL = {"MAINTAIN": "MAINTAIN", "NORMAL": "", "REINFORCE": "REINFORCE"}

st.set_page_config(page_title="Seoul bike - 14-day plan", layout="wide")


@st.cache_data
def load() -> tuple[pd.DataFrame, bool]:
    path = config.forecast_path()
    return pd.read_csv(path, parse_dates=["date"]), path.parent == config.MOCK


forecast, is_mock = load()

st.title("Seoul public bikes - expected demand, next 14 days")
st.caption("Index: 100 = a typical day over the last 365 days. "
           "The tool ranks days; the planner decides.")

if is_mock:
    st.error("SYNTHETIC DATA - these are not real predictions. "
             "Role B has not produced data/processed/forecast.csv yet.", icon="!")


def cell(row: pd.Series) -> None:
    bg, fg = COLOUR[row["flag"]]
    st.markdown(
        f"""<div style="background:{bg};color:{fg};border-radius:8px;
             padding:10px;text-align:center;min-height:118px">
          <div style="font-size:12px;opacity:.75">{row['date']:%a %d %b}</div>
          <div style="font-size:30px;font-weight:600;line-height:1.3">{row['index']}</div>
          <div style="font-size:11px;opacity:.75">{row['lo80']:,}-{row['hi80']:,}</div>
          <div style="font-size:11px;font-weight:600;margin-top:4px">{LABEL[row['flag']]}</div>
        </div>""",
        unsafe_allow_html=True,
    )


for week_start in range(0, len(forecast), 7):
    week = forecast.iloc[week_start:week_start + 7]
    for col, (_, row) in zip(st.columns(7), week.iterrows()):
        with col:
            cell(row)
    st.write("")

st.divider()
left, right = st.columns([2, 1])
with left:
    st.subheader("Predicted rentals")
    st.line_chart(forecast.set_index("date")[["lo80", "yhat", "hi80"]])
with right:
    st.subheader("Flagged days")
    flagged = forecast[forecast["flag"] != "NORMAL"]
    st.dataframe(flagged[["date", "index", "flag"]], hide_index=True,
                 use_container_width=True)
    st.caption(f"MAINTAIN below index {config.MAINTAIN_BELOW}, "
               f"REINFORCE above {config.REINFORCE_ABOVE}.")

with st.expander("Sources and limits"):
    st.markdown("""
- Rentals: Seoul Open Data Plaza, Ddareungi daily usage (KOGL type 1).
- Weather: Open-Meteo (CC BY 4.0, non-commercial).
- Trained on observed weather, used on forecast weather, which is less accurate.
- Rentals are not unmet demand: an empty station hides it.
- One city, no event data.
""")
