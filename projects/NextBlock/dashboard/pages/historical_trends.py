import altair as alt
import pandas as pd
import streamlit as st

from history_data import DATA_PATH, load_history

METRICS = (
    ("sales", "Estimated sales"),
    ("stores", "Stores"),
    ("per_store_sales", "Estimated sales per store"),
)
DISTRICT_TYPES = {
    "골목상권": "Neighborhood commercial district",
    "관광특구": "Special tourist zone",
    "발달상권": "Established commercial district",
    "전통시장": "Traditional market",
}
DISTRICT_ALIASES = {
    "3001491": "Itaewon Special Tourist Zone",
    "3110828": "Noryangjin Station Exit 6",
    "3110836": "Sangdo Station Exit 5",
    "3110837": "Soongsil Univ. Exit 1",
    "3110840": "Chung-Ang University",
    "3120028": "Myeongdong Shopping Street",
    "3110564": "Hongik University Station Exit 3 (Hongdae)",
    "3120103": "Hongik University Station (Hongdae)",
}
DEFAULT_DISTRICT = "3001491"


def district_label(code: str, name: str) -> str:
    alias = DISTRICT_ALIASES.get(code)
    return f"{alias} · {name}" if alias else name


def render_trend(trends: pd.DataFrame, metric: tuple[str, str], height: int) -> None:
    column, label = metric
    chart_data = trends[["quarter", column]].copy()
    quarters = chart_data["quarter"].tolist()
    last_index = len(quarters) - 1
    # Keep the endpoints and limit the labels so the smaller charts remain readable.
    quarter_labels = list(dict.fromkeys(quarters[step * last_index // 3] for step in range(4)))
    if column == "stores":
        chart_data["axis_value"] = chart_data[column]
        axis_title, tooltip_unit = "Store count", "stores"
        axis = alt.Axis(format=",d", tickCount=5, tickMinStep=1)
    else:
        divisor = 1_000_000_000 if column == "sales" else 1_000_000
        chart_data["axis_value"] = chart_data[column] / divisor
        axis_title = "KRW billions" if column == "sales" else "KRW millions per store"
        tooltip_unit = "KRW" if column == "sales" else "KRW/store"
        axis = alt.Axis(format="~f", tickCount=5)

    with st.container(border=True, gap="small"):
        st.markdown(f"**{label}**")
        chart = (
            alt.Chart(chart_data)
            .mark_line(point={"size": 28}, strokeWidth=2.3)
            .encode(
                x=alt.X(
                    "quarter:O", title=None, sort=quarters,
                    axis=alt.Axis(values=quarter_labels, labelAngle=0, labelOverlap=False, labelFlush=True),
                ),
                y=alt.Y("axis_value:Q", title=axis_title, scale=alt.Scale(zero=False), axis=axis),
                tooltip=[
                    alt.Tooltip("quarter:O", title="Quarter"),
                    alt.Tooltip(f"{column}:Q", title=f"{label} ({tooltip_unit})", format=",.0f"),
                ],
            )
            .properties(height=height)
        )
        st.altair_chart(chart)


def main() -> None:
    heading, controls = st.columns([5, 6], gap="medium", vertical_alignment="center")
    with heading:
        st.title("Should I Open Here?")
        st.caption("Explore quarterly sales and store counts across Seoul’s café districts.")

    try:
        history = load_history(DATA_PATH, DATA_PATH.stat().st_mtime_ns)
    except FileNotFoundError:
        st.error("Could not find the historical district CSV. Check the data/public folder.")
        return

    # Use the latest display name while keeping the district code as the key.
    districts = (
        history.drop_duplicates("area", keep="last")
        .sort_values(["area_name", "area"])
        .set_index("area")
    )
    districts["type_label"] = districts["area_type"].map(DISTRICT_TYPES).fillna("Other commercial district")
    with controls:
        type_control, search = st.columns([1, 2])
    with type_control:
        st.session_state.setdefault("_district_type", st.session_state.get("district_type", "All types"))
        selected_type = st.selectbox(
            "District type",
            options=["All types", *sorted(districts["type_label"].unique())],
            key="_district_type",
        )
    st.session_state["district_type"] = selected_type
    available = districts if selected_type == "All types" else districts.loc[
        districts["type_label"].eq(selected_type)
    ]
    codes = available.index.tolist()
    if not codes:
        st.info("No districts are available.")
        return

    # Keep the selection after Streamlit clears page-local widget state.
    district_code = st.session_state.get("_district_code", st.session_state.get("district_code"))
    if district_code not in codes:
        district_code = DEFAULT_DISTRICT if DEFAULT_DISTRICT in codes else codes[0]
    st.session_state["_district_code"] = district_code
    with search:
        area = st.selectbox(
            "Find a district",
            options=codes,
            key="_district_code",
            placeholder="Name or district code",
            format_func=lambda code: f"{district_label(code, districts.at[code, 'area_name'])} ({code})",
        )

    if area is None:
        st.info("No districts are available.")
        return
    st.session_state["district_code"] = area

    district = districts.loc[area]
    selected = history.loc[history["area"].eq(area)]
    first_quarter = selected["quarter"].iloc[0]
    last_quarter = selected["quarter"].iloc[-1]
    period = first_quarter.replace("Q", " Q")
    latest_period = last_quarter.replace("Q", " Q")
    if first_quarter != last_quarter:
        period = f"{period}–{latest_period}"
    st.divider()
    st.header(DISTRICT_ALIASES.get(area, district["area_name"]))
    metadata = [district["type_label"], f"District {area}", f"Observed {period}"]
    if area in DISTRICT_ALIASES:
        metadata.insert(0, district["area_name"])
    st.caption(" · ".join(metadata))
    st.caption(f"Latest observed quarter · {latest_period}")
    latest = selected.iloc[-1]
    for card, (column, label) in zip(st.columns(len(METRICS)), METRICS):
        prefix = "" if column == "stores" else "₩"
        card.metric(label, f"{prefix}{latest[column]:,.0f}")

    st.subheader("Quarterly trends")
    # Keep missing quarters blank instead of treating them as zero sales.
    quarters = pd.period_range(first_quarter, last_quarter, freq="Q").astype(str)
    missing = len(quarters) - len(selected)
    coverage_notes = []
    if len(selected) == 1:
        coverage_notes.append("Only one quarter is available for this district.")
    if missing:
        noun = "quarter has" if missing == 1 else "quarters have"
        coverage_notes.append(f"{missing} {noun} no observations in this period.")
    if last_quarter < history["quarter"].max():
        data_end = history["quarter"].max().replace("Q", " Q")
        coverage_notes.append(f"This district’s last observation is {latest_period}. The dataset runs through {data_end}.")
    if coverage_notes:
        st.caption(" ".join(coverage_notes))

    trends = selected.set_index("quarter").reindex(quarters).rename_axis("quarter").reset_index()
    trends["quarter"] = trends["quarter"].str.replace("Q", " Q", regex=False)
    render_trend(trends, METRICS[2], height=185)
    sales, stores = st.columns(2)
    with sales:
        render_trend(trends, METRICS[0], height=165)
    with stores:
        render_trend(trends, METRICS[1], height=165)
    st.caption(
        "Estimated sales per store divides the district’s quarterly estimated sales by its store count. "
        "Source [Seoul Open Data Plaza sales](https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do) "
        "and [store counts](https://data.seoul.go.kr/dataList/OA-15577/S/1/datasetView.do)."
    )


if __name__ == "__main__":
    main()
