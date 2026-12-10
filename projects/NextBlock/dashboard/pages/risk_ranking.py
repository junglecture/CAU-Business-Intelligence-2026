import altair as alt
import pandas as pd
import streamlit as st

from integration_data import (
    NOT_RANKED_NOTE,
    SCORE_MEANINGS,
    directory,
    fmt_quarter,
    history,
    model_label,
    per_store_yoy,
    population_label,
    predictions,
    ranking_controls,
    show_data_notes,
    show_sample_banner,
    show_target_status,
)

BAR_COLOR = "#245547"  # theme primaryColor in .streamlit/config.toml


def render_top_chart(top: pd.DataFrame) -> None:
    # ML scores fit 0-1; baseline scores (negative growth) can fall far outside it.
    in_unit_range = top["risk_score"].between(0, 1).all()
    scale = alt.Scale(domain=[0, 1]) if in_unit_range else alt.Scale(zero=True, nice=True)
    chart = (
        alt.Chart(top)
        .mark_bar(cornerRadiusEnd=4, height={"band": 0.72}, color=BAR_COLOR)
        .encode(
            y=alt.Y(
                "chart_label:N", sort=top["chart_label"].tolist(), title=None,
                axis=alt.Axis(labelLimit=260, ticks=False, domain=False, labelOverlap=False),
            ),
            x=alt.X(
                "risk_score:Q", title="Relative risk score (higher = riskier)",
                scale=scale, axis=alt.Axis(format=".2~f", tickCount=5),
            ),
            tooltip=[
                alt.Tooltip("risk_rank:Q", title="Rank"),
                alt.Tooltip("label:N", title="District"),
                alt.Tooltip("area:N", title="Code"),
                alt.Tooltip("type_label:N", title="Type"),
                alt.Tooltip("risk_score:Q", title="Relative risk score", format=".3f"),
            ],
        )
        .properties(height=max(160, 26 * len(top)))
    )
    st.altair_chart(chart)


def main() -> None:
    st.title("Risk Ranking")
    st.caption(
        "Which café districts are most at risk of lower estimated sales per store "
        "next quarter than in the same quarter last year?"
    )
    show_sample_banner()

    try:
        preds, notes = predictions()
        hist = history()
    except FileNotFoundError as error:
        st.error(f"Could not find a data file: `{error.filename}`. Check the paths in `dashboard/integration_data.py`.")
        return
    except ValueError as error:
        st.error(str(error))
        return
    districts = directory()

    choice = ranking_controls(preds)
    ranking = preds.loc[
        preds["model_name"].eq(choice["model"])
        & preds["population"].eq(choice["population"])
        & preds["prediction_quarter"].eq(choice["quarter"])
    ].sort_values("risk_rank")
    if ranking.empty:
        st.info("This model has no ranking for the selected quarter and district group.")
        show_data_notes(notes)
        return

    target = ranking["target_quarter"].iloc[0]
    total = int(ranking["candidate_count"].iloc[0])
    ranking = ranking.join(districts[["label", "type_label"]], on="area")
    ranking["label"] = ranking["label"].fillna(ranking["area"])
    ranking["type_label"] = ranking["type_label"].fillna("Unknown")
    ranking["per_store_yoy"] = ranking["area"].map(per_store_yoy(hist, choice["quarter"]))

    st.markdown(
        f"**{model_label(choice['model'])}** · {population_label(choice['population'])} · "
        f"data through **{fmt_quarter(choice['quarter'])}**, predicting **{fmt_quarter(target)}** · "
        f"{total:,} districts ranked"
    )
    show_target_status(choice["quarter"], target, hist["quarter"].max())
    if choice["model"] in SCORE_MEANINGS:
        st.caption(f"**Score for this method:** {SCORE_MEANINGS[choice['model']]}")

    # The district picked on Historical Trends, if any.
    code = st.session_state.get("district_code")
    if code in districts.index:
        name = districts.at[code, "label"]
        row = ranking.loc[ranking["area"].eq(code)]
        with st.container(border=True):
            if row.empty:
                st.markdown(f"**{name}** ({code}), your selected district: {NOT_RANKED_NOTE}")
                if choice["population"] == "currently_growing":
                    st.caption("It may also be left out because its total sales were not growing year over year.")
            else:
                rank = int(row["risk_rank"].iloc[0])
                pct = row["riskier_than_pct"].iloc[0]
                st.markdown(
                    f"**{name}** ({code}), your selected district, is ranked "
                    f"**#{rank:,} of {total:,}**: riskier than {pct:.0f}% of ranked districts."
                )

    with st.expander("How to read this ranking"):
        st.markdown(
            """
- **The relative risk score is only for ordering districts.** A higher score
  means this method expects a per-store sales decline *more* than for
  lower-scoring districts. It is **not a probability**: 0.80 does not mean an
  80% chance of decline. The models have not been validated yet.
- **Compare models by rank, not by score.** Each method produces scores on its
  own scale: the ML models give values between 0 and 1, while the baselines
  use negative growth and can go far below 0. A 0.6 from one method is not
  comparable to a 0.6 from another.
- **Decline** means estimated sales per store in the predicted quarter are
  lower than in the same quarter a year earlier.
- **Which districts are ranked:** only districts with at least 5 stores in
  the prediction quarter and a year earlier. Smaller districts are left out
  because one opening or closure would swing their per-store figures.
- Use this to choose which districts **to look into further**. It does not say
  whether a particular café will succeed.
"""
        )

    st.subheader("Highest-risk districts")
    types = ["All types", *sorted(ranking["type_label"].unique())]
    filter_col, size_col = st.columns([2, 1])
    with filter_col:
        district_type = st.selectbox("District type", types, key="risk_type_filter")
    with size_col:
        top_n = st.select_slider("Show top", options=[10, 15, 20, 30, 50], value=15, key="risk_top_n")
    shown = ranking if district_type == "All types" else ranking.loc[ranking["type_label"].eq(district_type)]
    if district_type != "All types":
        st.caption(f"Ranks are still out of all {total:,} ranked districts; other types are hidden.")
    top = shown.head(top_n).copy()
    top["chart_label"] = "#" + top["risk_rank"].astype(str) + "  " + top["label"]
    with st.container(border=True):
        render_top_chart(top)

    st.subheader("Full ranking")
    query = st.text_input("Search by district name or code", key="risk_search", placeholder="e.g. 이태원 or 3001491")
    table = shown
    if query.strip():
        q = query.strip()
        table = shown.loc[
            shown["label"].str.contains(q, case=False, regex=False)
            | shown["area"].str.contains(q, regex=False)
        ]
    st.dataframe(
        table[["risk_rank", "label", "type_label", "area", "risk_score", "riskier_than_pct", "per_store_yoy"]],
        hide_index=True,
        height=420,
        column_config={
            "risk_rank": st.column_config.NumberColumn("Rank", format="%d"),
            "label": st.column_config.TextColumn("District", width="large"),
            "type_label": "Type",
            "area": "Code",
            "risk_score": st.column_config.NumberColumn(
                "Relative risk score", format="%.3f",
                help="On this method's own scale (see the note above the ranking). "
                "For ordering only; not a probability of decline.",
            ),
            "riskier_than_pct": st.column_config.ProgressColumn(
                "Riskier than", min_value=0.0, max_value=100.0, format="%.0f%%",
                help="Share of other ranked districts with a lower rank under this model.",
            ),
            "per_store_yoy": st.column_config.NumberColumn(
                "Per-store sales, 1-yr change",
                format="percent",
                help=f"Estimated sales per store in {fmt_quarter(choice['quarter'])} vs. the same quarter a year earlier. Past data, not a prediction.",
            ),
        },
    )
    st.caption(
        f"Showing {len(table):,} of {total:,} ranked districts. Estimated sales are "
        "district-level estimates from Seoul Open Data Plaza, not individual café revenue."
    )
    show_data_notes(notes)


if __name__ == "__main__":
    main()
