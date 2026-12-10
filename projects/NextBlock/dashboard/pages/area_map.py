from __future__ import annotations  # allows `float | None` hints on Python 3.9

import pandas as pd
import pydeck as pdk
import streamlit as st

from integration_data import model_label, predictions, show_data_notes
from pages.historical_trends import DISTRICT_ALIASES, render_trend
from history_data import DATA_PATH, load_history


# Campus and station reference points, ordered clockwise from Heukseok-dong.
DISTRICTS = {
    "3110840": ([126.95676, 37.50439], -82, "way/284355223"),
    "3110837": ([126.95413, 37.49569], 20, "node/6048953580"),
    "3110836": ([126.94767, 37.50322], 20, "node/6048953579"),
    "3110828": ([126.94204, 37.51424], 20, "node/5840686670"),
}
MARKER_LAYER = "commercial-districts"
SNAPSHOT = "2025Q4"
TARGET = "2026Q1"
MAP_MODEL = "HistGradientBoosting"
RISK_COLORS = {
    "Lower": [29, 112, 76, 255],
    "Middle": [181, 126, 0, 255],
    "Higher": [179, 58, 53, 255],
    "Unranked": [103, 111, 117, 255],
}


def select_marker() -> None:
    selected = st.session_state["district_map"].selection.objects.get(MARKER_LAYER, [])
    if selected:
        st.session_state["map_district"] = selected[0]["code"]


try:
    history = load_history(DATA_PATH, DATA_PATH.stat().st_mtime_ns)
except FileNotFoundError:
    history = None

quarter = SNAPSHOT
previous_quarter = f"{int(quarter[:4]) - 1}{quarter[4:]}"
observations = {}
if history is not None and not history.empty:
    subset = history.loc[
        history["area"].isin(DISTRICTS) & history["quarter"].isin([quarter, previous_quarter])
    ]
    observations = subset.set_index(["area", "quarter"]).to_dict(orient="index")

try:
    scores, notes = predictions()
    show_data_notes(notes)
    ranks = scores.loc[
        scores["model_name"].eq(MAP_MODEL) & scores["population"].eq("all")
        & scores["prediction_quarter"].eq(SNAPSHOT) & scores["target_quarter"].eq(TARGET)
    ].set_index("area")
except (FileNotFoundError, ValueError) as error:
    st.warning(f"Prediction data unavailable: {error}")
    ranks = pd.DataFrame()

map_data = []
for code, (position, label_offset, _) in DISTRICTS.items():
    name = DISTRICT_ALIASES[code]
    latest = observations.get((code, quarter))
    previous = observations.get((code, previous_quarter))
    change = None
    if latest is not None and previous is not None and previous["per_store_sales"] > 0:
        change = latest["per_store_sales"] / previous["per_store_sales"] - 1

    band, rank_text = "Unranked", "No rank"
    if code in ranks.index:
        rank, count = ranks.loc[code, ["risk_rank", "candidate_count"]]
        rank_text = f"#{rank:,} / {count:,}"
        if rank <= count * 0.25:
            band = "Higher"
        elif rank <= count * 0.75:
            band = "Middle"
        else:
            band = "Lower"
    value_label = f"Past sales/store {change:+.1%} YoY" if change is not None else "Past change unavailable"
    signal_label = f"{band} · {rank_text}"
    map_data.append(
        {
            "code": code,
            "position": position,
            "color": RISK_COLORS[band],
            "label_offset": [0, label_offset],
            "summary": f"{name}\n{value_label}\n{signal_label}",
            "card": f"{name}\n \n \n{value_label}",
            "change_text": rank_text,
            "change_offset": [0, label_offset + 26],
            "signal": signal_label,
        }
    )

st.title("Compare districts around Heukseok-dong")
st.write(f"**Predicted risk · 2026 Q1** | {model_label(MAP_MODEL)} · All eligible Seoul districts · 2025 Q4 snapshot")
st.markdown("Risk ranks show which districts are most likely to see lower sales per store in 2026 Q1 than a year earlier. **#1 = highest predicted risk.**")
st.markdown("🔴 Higher · top 25%　 🟡 Middle · middle 50%　 🟢 Lower · bottom 25%　 ⚪ Unranked")
st.caption("Past sales/store compares estimated sales per store in 2025 Q4 with 2024 Q4.")

markers = pdk.Layer(
    "ScatterplotLayer",
    map_data,
    id=MARKER_LAYER,
    get_position="position",
    get_radius=10,
    radius_units="'pixels'",
    radius_min_pixels=10,
    radius_max_pixels=10,
    pickable=True,
    auto_highlight=True,
    stroked=True,
    get_fill_color="color",
    get_line_color=[255, 255, 255, 255],
    line_width_min_pixels=2,
)
labels = pdk.Layer(
    "TextLayer",
    map_data,
    id="district-labels",
    get_position="position",
    get_text="card",
    character_set="'auto'",
    get_size=13,
    get_text_anchor="'middle'",
    get_alignment_baseline="'top'",
    get_pixel_offset="label_offset",
    get_color=[36, 49, 43, 255],
    font_family="'Arial, sans-serif'",
    line_height=1.25,
    background=True,
    background_padding=[10, 7],
    get_background_color=[255, 254, 250, 255],
    get_border_color="color",
    get_border_width=2,
)
changes = pdk.Layer(
    "TextLayer", map_data, id="district-changes",
    get_position="position", get_text="change_text", get_pixel_offset="change_offset",
    get_size=21, font_weight=700, character_set="'auto'",
    get_color="color", font_family="'Arial, sans-serif'",
)
st.pydeck_chart(
    pdk.Deck(
        layers=[markers, labels, changes],
        initial_view_state=pdk.ViewState(latitude=37.5050, longitude=126.9494, zoom=13),
        map_style=None,
        tooltip={"text": "{summary}"},
    ),
    key="district_map",
    on_select=select_marker,
    height=475,
)
st.caption("Pins use campus and station reference points. District boundaries are not shown.")

name_panel, stats_panel = st.columns([2, 3], gap="medium")
with name_panel:
    code = st.selectbox(
        "Select a marker or choose a district",
        list(DISTRICTS),
        format_func=lambda area: DISTRICT_ALIASES[area],
        key="map_district",
    )
    name = DISTRICT_ALIASES[code]
    _, _, osm_feature = DISTRICTS[code]
    latest = observations.get((code, quarter))
    selected_summary = next(row["signal"] for row in map_data if row["code"] == code)
    st.caption(f"District {code} · {selected_summary}")
    if st.button("Compare Chung-Ang and Noryangjin", type="primary"):
        for key, value in {
            "compare_codes": ["3110840", "3110828"],
            "risk_population": "all",
            "risk_quarter": SNAPSHOT,
        }.items():
            st.session_state[key] = value
            st.session_state.pop(f"_{key}", None)
        st.switch_page("pages/district_comparison.py")
    if st.button("View all historical charts"):
        st.session_state["district_code"] = code
        st.session_state["district_type"] = "All types"
        st.session_state.pop("_district_code", None)
        st.session_state.pop("_district_type", None)
        st.switch_page("pages/historical_trends.py")
    st.link_button("Open reference point in OpenStreetMap", f"https://www.openstreetmap.org/{osm_feature}")

with stats_panel:
    st.subheader(name)
    if latest is not None:
        total, stores, per_store = st.columns(3, gap="small")
        total.metric("Estimated sales", f"₩{latest['sales'] / 1_000_000:,.1f}M")
        stores.metric("Stores", f"{latest['stores']:,.0f}")
        per_store.metric("Estimated sales per store", f"₩{latest['per_store_sales'] / 1_000_000:,.1f}M")
    else:
        st.info("No observations for this district in the comparison quarter.")
    st.caption("Source: Seoul Open Data Plaza. Figures are historical estimates.")

if history is not None:
    selected = history.loc[history["area"] == code].set_index("quarter")
    if not selected.empty:
        periods = pd.period_range(selected.index.min(), selected.index.max(), freq="Q").astype(str)
        trends = selected.reindex(periods).rename_axis("quarter").reset_index()
        render_trend(trends, ("per_store_sales", f"{name} · Quarterly estimated sales per store"), height=185)
