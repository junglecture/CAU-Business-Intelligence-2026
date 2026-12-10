import altair as alt
import pandas as pd
import streamlit as st

from integration_data import (
    NOT_RANKED_NOTE,
    directory,
    fmt_quarter,
    history,
    model_label,
    ordered_models,
    population_label,
    predictions,
    ranking_controls,
    show_data_notes,
    show_sample_banner,
    show_target_status,
)

MAX_DISTRICTS = 4
# Four colors that stay distinguishable for color-blind viewers when used in
# this order. Each district keeps its color while selected.
SERIES_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
DEFAULT_PAIR = ["3001491", "3120103"]  # Itaewon, Hongdae (aliases on Historical Trends)
METRICS = (
    ("per_store_sales", "Estimated sales per store", 1_000_000, "KRW millions per store"),
    ("sales", "Estimated sales", 1_000_000_000, "KRW billions"),
    ("stores", "Stores", 1, "Store count"),
)


def add_district(code: str) -> None:
    st.session_state["_compare_codes"] = [*st.session_state["_compare_codes"], code]


def pick_districts(districts: pd.DataFrame) -> list[str]:
    """Multiselect that survives page switches and starts from the user's district."""
    current = st.session_state.get("district_code")
    if current not in districts.index:
        current = None
    default = list(dict.fromkeys(c for c in [current, *DEFAULT_PAIR] if c in districts.index))[:2]

    # Follow the district chosen on other pages until the selection is edited
    # here or set by the Area Map button; after that, only offer to add it.
    saved = st.session_state.get("_compare_codes", st.session_state.get("compare_codes"))
    if saved is None or saved == st.session_state.get("compare_default"):
        saved = default
        st.session_state["compare_default"] = default
    st.session_state["_compare_codes"] = [c for c in saved if c in districts.index][:MAX_DISTRICTS]
    selected = st.multiselect(
        f"Districts to compare (2 to {MAX_DISTRICTS})",
        options=districts.index.tolist(),
        key="_compare_codes",
        max_selections=MAX_DISTRICTS,
        format_func=lambda c: f"{districts.at[c, 'label']} ({c})",
        placeholder="Search by name or district code",
    )
    st.session_state["compare_codes"] = selected
    if current and current not in selected and len(selected) < MAX_DISTRICTS:
        st.button(
            f"Add {districts.at[current, 'short_label']}", icon=":material/add:",
            on_click=add_district, args=(current,),
            help="The district you last viewed on Historical Trends.",
        )
    return selected


def assign_colors(selected: list[str]) -> dict[str, str]:
    """Keep each district on the same color slot while it stays selected."""
    slots = {c: s for c, s in st.session_state.get("compare_color_slots", {}).items() if c in selected}
    for code in selected:
        if code not in slots:
            slots[code] = min(set(range(MAX_DISTRICTS)) - set(slots.values()))
    st.session_state["compare_color_slots"] = slots
    return {code: SERIES_COLORS[slot] for code, slot in slots.items()}


def render_metric(trends: pd.DataFrame, metric: tuple, color_scale: alt.Scale, indexed: bool, height: int) -> None:
    column, label, divisor, unit = metric
    data = trends[["quarter_label", "series", column, "index_" + column]].copy()
    if indexed:
        data["value"] = data["index_" + column]
        axis_title, axis = "Index (first quarter = 100)", alt.Axis(format="~f", tickCount=5)
    else:
        data["value"] = data[column] / divisor
        axis_title = unit
        axis = alt.Axis(format=",d" if column == "stores" else "~f", tickCount=5)
    quarter_order = trends["quarter_label"].drop_duplicates().tolist()

    with st.container(border=True, gap="small"):
        st.markdown(f"**{label}**")
        chart = (
            alt.Chart(data)
            .mark_line(point={"size": 36}, strokeWidth=2)
            .encode(
                x=alt.X("quarter_label:O", title=None, sort=quarter_order,
                        axis=alt.Axis(labelAngle=0, labelOverlap="greedy")),
                y=alt.Y("value:Q", title=axis_title, scale=alt.Scale(zero=False), axis=axis),
                color=alt.Color("series:N", scale=color_scale, legend=alt.Legend(
                    title=None, orient="top", labelLimit=200, symbolType="stroke")),
                tooltip=[
                    alt.Tooltip("series:N", title="District"),
                    alt.Tooltip("quarter_label:O", title="Quarter"),
                    alt.Tooltip(f"{column}:Q", title=label, format=",.0f"),
                    alt.Tooltip(f"index_{column}:Q", title="Index (first quarter = 100)", format=".0f"),
                ],
            )
            .properties(height=height)
        )
        st.altair_chart(chart)


def trends_frame(hist: pd.DataFrame, selected: list[str], series_names: dict[str, str]) -> pd.DataFrame:
    """Selected districts on a full quarter grid; missing quarters stay blank (never zero)."""
    quarters = pd.period_range(hist["quarter"].min(), hist["quarter"].max(), freq="Q").astype(str)
    frames = []
    for code in selected:
        rows = hist.loc[hist["area"].eq(code)].set_index("quarter")[["sales", "stores", "per_store_sales"]]
        rows = rows.reindex(quarters).rename_axis("quarter").reset_index()
        rows["series"] = series_names[code]
        frames.append(rows)
    trends = pd.concat(frames, ignore_index=True)
    # Index each district to its own first observed quarter so very different
    # sized districts can share one axis.
    for column in ("sales", "stores", "per_store_sales"):
        first = trends.groupby("series")[column].transform(lambda s: s.dropna().iloc[0] if s.notna().any() else float("nan"))
        trends["index_" + column] = trends[column] / first * 100
    trends["quarter_label"] = trends["quarter"].str.replace("Q", " Q", regex=False)
    return trends


def snapshot_table(hist: pd.DataFrame, selected: list[str], districts: pd.DataFrame, series_names: dict[str, str]) -> pd.DataFrame:
    rows = []
    for code in selected:
        own = hist.loc[hist["area"].eq(code)].set_index("quarter")
        latest_q = own.index.max()
        latest = own.loc[latest_q]
        year_ago = str(pd.Period(latest_q, freq="Q") - 4)
        before = own.loc[year_ago] if year_ago in own.index else None
        rows.append({
            "District": series_names[code],
            "Type": districts.at[code, "type_label"],
            "Quarter": fmt_quarter(latest_q),
            "Per store (₩)": round(latest["per_store_sales"]),
            "Per store, 1-yr change": None if before is None else latest["per_store_sales"] / before["per_store_sales"] - 1,
            "Sales (₩)": round(latest["sales"]),
            "Stores": int(latest["stores"]),
            "Stores, 1-yr change": None if before is None else latest["stores"] / before["stores"] - 1,
        })
    return pd.DataFrame(rows)


def risk_section(preds: pd.DataFrame, selected: list[str], series_names: dict[str, str],
                 color_scale: alt.Scale, history_end: str) -> None:
    st.subheader("Future decline risk")
    choice = ranking_controls(preds, include_model=False)
    group = preds.loc[
        preds["population"].eq(choice["population"]) & preds["prediction_quarter"].eq(choice["quarter"])
    ]
    if group.empty:
        st.info("No rankings for this quarter and district group.")
        return
    target = group["target_quarter"].iloc[0]
    show_target_status(choice["quarter"], target, history_end)

    models = ordered_models(group)
    chosen = group.loc[group["area"].isin(selected)]
    table = pd.DataFrame({"District": [series_names[c] for c in selected]}, index=selected)
    for model in models:
        rows = chosen.loc[chosen["model_name"].eq(model)].set_index("area")
        total = int(group.loc[group["model_name"].eq(model), "candidate_count"].iloc[0])
        table[model_label(model)] = [
            f"#{int(rows.at[c, 'risk_rank']):,} of {total:,}" if c in rows.index else "Not ranked"
            for c in selected
        ]
    st.dataframe(table, hide_index=True)

    unranked = [series_names[c] for c in selected if c not in set(chosen["area"])]
    if unranked:
        st.caption(f"{', '.join(unranked)}: {NOT_RANKED_NOTE}")

    if not chosen.empty:
        bars = chosen.assign(
            series=chosen["area"].map(series_names),
            model=chosen["model_name"].map(model_label),
        )
        with st.container(border=True, gap="small"):
            st.markdown("**How each method ranks these districts**")
            st.caption("Bar length = share of ranked districts this one is riskier than. Longer = higher risk.")
            chart = (
                alt.Chart(bars)
                .mark_bar(cornerRadiusEnd=4, height={"band": 0.8})
                .encode(
                    y=alt.Y("model:N", title=None, sort=[model_label(m) for m in models],
                            axis=alt.Axis(labelLimit=260, ticks=False, domain=False, labelOverlap=False)),
                    yOffset=alt.YOffset("series:N", sort=[series_names[c] for c in selected]),
                    x=alt.X("riskier_than_pct:Q", title="Riskier than this % of ranked districts",
                            scale=alt.Scale(domain=[0, 100]), axis=alt.Axis(tickCount=5)),
                    color=alt.Color("series:N", scale=color_scale, legend=alt.Legend(
                        title=None, orient="top", labelLimit=240)),
                    tooltip=[
                        alt.Tooltip("series:N", title="District"),
                        alt.Tooltip("model:N", title="Method"),
                        alt.Tooltip("risk_rank:Q", title="Rank"),
                        alt.Tooltip("candidate_count:Q", title="Districts ranked"),
                        alt.Tooltip("riskier_than_pct:Q", title="Riskier than (%)", format=".0f"),
                    ],
                )
                .properties(height=len(models) * (16 * len(selected) + 24))
            )
            st.altair_chart(chart)
    st.caption(
        f"{population_label(choice['population'])}, data through {fmt_quarter(choice['quarter'])}, "
        f"predicting {fmt_quarter(target)}. Ranks are compared instead of raw scores because each "
        "method scores on its own scale. Scores are relative and are not probabilities of decline."
    )


def main() -> None:
    st.title("District Comparison")
    st.caption("Compare café districts side by side: how they have performed, and how each method ranks their risk.")

    try:
        hist = history()
        preds, notes = predictions()
    except FileNotFoundError as error:
        st.error(f"Could not find a data file: `{error.filename}`. Check the paths in `dashboard/integration_data.py`.")
        return
    except ValueError as error:
        st.error(str(error))
        return
    districts = directory()

    selected = pick_districts(districts)
    if len(selected) < 2:
        st.info("Choose at least two districts to compare.")
        return

    labels = {c: districts.at[c, "short_label"] for c in selected}
    duplicated = {name for name in labels.values() if list(labels.values()).count(name) > 1}
    series_names = {c: f"{n} ({c})" if n in duplicated else n for c, n in labels.items()}
    colors = assign_colors(selected)
    color_scale = alt.Scale(
        domain=[series_names[c] for c in selected], range=[colors[c] for c in selected]
    )

    st.divider()
    heading, toggle = st.columns([3, 1], vertical_alignment="bottom")
    with heading:
        st.subheader("Quarterly trends")
    with toggle:
        indexed = st.toggle("Show as index", key="compare_indexed",
                            help="Rescale each district to 100 at its first observed quarter, "
                            "so growth can be compared between large and small districts.")
    trends = trends_frame(hist, selected, series_names)
    render_metric(trends, METRICS[0], color_scale, indexed, height=220)
    left, right = st.columns(2)
    with left:
        render_metric(trends, METRICS[1], color_scale, indexed, height=180)
    with right:
        render_metric(trends, METRICS[2], color_scale, indexed, height=180)
    st.caption(
        f"{fmt_quarter(hist['quarter'].min())} to {fmt_quarter(hist['quarter'].max())}. "
        "Gaps mean the district has no record that quarter; they are not zero sales. "
        "Source: Seoul Open Data Plaza (estimated sales OA-15572, store counts OA-15577)."
    )

    st.subheader("Latest figures")
    st.dataframe(
        snapshot_table(hist, selected, districts, series_names),
        hide_index=True,
        column_config={
            "Per store (₩)": st.column_config.NumberColumn(format="localized"),
            "Sales (₩)": st.column_config.NumberColumn(format="localized"),
            "Per store, 1-yr change": st.column_config.NumberColumn(format="percent"),
            "Stores, 1-yr change": st.column_config.NumberColumn(format="percent"),
        },
    )

    st.divider()
    show_sample_banner()
    risk_section(preds, selected, series_names, color_scale, hist["quarter"].max())
    show_data_notes(notes)


if __name__ == "__main__":
    main()
