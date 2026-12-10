from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from integration_data import (
    BASELINE_MODELS,
    EVALUATION_COUNTS,
    EVALUATION_GAP_REASON,
    EVALUATION_IS_PRELIMINARY,
    EVALUATION_METRICS,
    EVALUATION_STATUS_NOTE,
    evaluation,
    fmt_quarter,
    model_label,
    ordered_models,
    persistent_selectbox,
    population_label,
    show_data_notes,
)

ML_COLOR = "#245547"  # theme primaryColor in .streamlit/config.toml
BASELINE_COLOR = "#8A8F82"
AVERAGE = "average"
TIE = 0.0005  # differences smaller than the three decimals on screen


def select_results(results: pd.DataFrame, population: str, quarter: str) -> pd.DataFrame:
    """One row per method and K. Results missing from the file stay missing."""
    group = results.loc[results["population"].eq(population)]
    grid = pd.MultiIndex.from_product(
        [ordered_models(results), sorted(results["k"].unique())], names=["model_name", "k"]
    )
    columns = EVALUATION_COUNTS + EVALUATION_METRICS
    if quarter != AVERAGE:
        rows = group.loc[group["prediction_quarter"].eq(quarter)].set_index(["model_name", "k"])
        return rows[columns].reindex(grid).reset_index()
    # Average only methods with a result in every quarter; otherwise a method
    # could look better just because its harder quarters are missing.
    by_method = group.groupby(["model_name", "k"])
    complete = by_method["precision_at_k"].count().eq(results["prediction_quarter"].nunique())
    means = by_method[columns].mean().where(complete)
    return means.reindex(grid).reset_index()


def metric_chart(rows: pd.DataFrame, metric: str, percent: bool, reference: float | None) -> alt.LayerChart:
    data = rows[["model_name", metric]].copy()
    data["method"] = data["model_name"].map(model_label)
    data["kind"] = data["model_name"].isin(BASELINE_MODELS).map({True: "Baseline", False: "ML"})
    number = "{:.1%}" if percent else "{:.2f}×"
    data["text"] = [number.format(v) if pd.notna(v) else "Not available" for v in data[metric]]
    data["value"] = data[metric].fillna(0)
    top = max(data["value"].max(), reference or 0)
    base = alt.Chart(data).encode(
        y=alt.Y("method:N", title=None, sort=data["method"].tolist(),
                axis=alt.Axis(labelLimit=220, ticks=False, domain=False, labelOverlap=False)),
        x=alt.X("value:Q", title=None, scale=alt.Scale(domain=[0, top * 1.5 or 1], nice=False),
                axis=alt.Axis(format=".0%" if percent else ".1f", tickCount=4)),
        tooltip=[alt.Tooltip("method:N", title="Method"), alt.Tooltip("text:N", title="Result")],
    )
    bars = base.mark_bar(cornerRadiusEnd=4, height=18).encode(
        color=alt.Color("kind:N", legend=None,
                        scale=alt.Scale(domain=["ML", "Baseline"], range=[ML_COLOR, BASELINE_COLOR]))
    )
    layers = [bars, base.mark_text(align="left", dx=5, color="#24312B").encode(text="text:N")]
    if reference is not None:
        line = alt.Chart(pd.DataFrame({"value": [reference]}))
        layers.insert(1, line.mark_rule(strokeDash=[4, 3], color="#B33A35", strokeWidth=1.5).encode(x="value:Q"))
    return alt.layer(*layers).properties(height=150)


def best_methods(scores: pd.Series) -> str:
    """Every method that shares the top score, so ties are not hidden."""
    names = [model_label(m) for m in scores.index[scores.ge(scores.max() - TIE)]]
    return f"{' and '.join(names)} {scores.max():.1%}"


def verdict(rows: pd.DataFrame, k: int) -> str:
    """State who found more declining districts, whichever way it goes."""
    scores = rows.set_index("model_name")["precision_at_k"]
    missing = [model_label(m) for m in scores.index[scores.isna()]]
    if missing:
        return f"**Top {k}: no fair comparison.** No result for {', '.join(missing)}."
    is_baseline = scores.index.isin(BASELINE_MODELS)
    ml, baseline = scores[~is_baseline], scores[is_baseline]
    if ml.empty or baseline.empty:
        return f"**Top {k}: no comparison.** The file needs both ML models and baselines."
    gap = ml.max() - baseline.max()
    if abs(gap) < TIE:
        outcome = "ML and baseline tie"
    else:
        outcome = "ML is ahead" if gap > 0 else "the baseline is ahead"
    return f"**Top {k}: {outcome}.** {best_methods(ml)} vs. {best_methods(baseline)}."


def main() -> None:
    st.title("Model Evaluation")
    st.caption(
        "Do the ML models find districts with falling sales per store better than simple rules? "
        "Each method ranked districts in a past quarter, and the ranking was then checked against what happened."
    )
    if EVALUATION_IS_PRELIMINARY:
        st.warning(EVALUATION_STATUS_NOTE, icon=":material/pending:")

    try:
        results, notes = evaluation()
    except FileNotFoundError as error:
        st.error(f"Could not find a data file: `{error.filename}`. Check the paths in `dashboard/integration_data.py`.")
        return
    except ValueError as error:
        st.error(str(error))
        return
    if results.empty:
        st.info("The evaluation file has no results yet.")
        return

    quarters = sorted(results["prediction_quarter"].unique())
    targets = results.drop_duplicates("prediction_quarter").set_index("prediction_quarter")["target_quarter"]
    populations = sorted(results["population"].unique(), key=lambda p: (p != "currently_growing", p))
    ks = sorted(results["k"].unique().tolist())

    group_col, quarter_col, k_col = st.columns(3)
    with group_col:
        population = persistent_selectbox(
            "Districts ranked", populations, "eval_population", format_func=population_label,
            help="'Currently growing' covers only districts whose total sales were higher than a year "
            "earlier. These are the districts that look attractive today.",
        )
    with quarter_col:
        options = ([AVERAGE] if len(quarters) > 1 else []) + quarters[::-1]
        quarter = persistent_selectbox(
            "Quarter tested", options, "eval_quarter",
            format_func=lambda q: f"Average of {len(quarters)} quarters" if q == AVERAGE
            else f"{fmt_quarter(q)} → checked in {fmt_quarter(targets[q])}",
            help="The average gives each quarter equal weight.",
        )
    with k_col:
        k = persistent_selectbox(
            "Districts flagged (K)", ks, "eval_k", default=20 if 20 in ks else ks[0],
            format_func=lambda value: f"Top {value}",
            help="K is how many of the highest-risk districts you would look into.",
        )

    selected = select_results(results, population, quarter)
    rows = selected.loc[selected["k"].eq(k)]
    with st.container(border=True):
        st.markdown("**Best ML model vs. best baseline, by precision**")
        st.markdown("\n".join(f"- {verdict(selected.loc[selected['k'].eq(each)], each)}" for each in ks))

    # Counts are shared by all methods in one quarter, so any row supplies them.
    known = rows.dropna(subset=["eligible_areas", "actual_down"])
    base_rate = best_recall = None
    if not known.empty and quarter != AVERAGE:
        eligible, declined = known[["eligible_areas", "actual_down"]].iloc[0]
        if eligible > 0 and declined > 0:
            base_rate = declined / eligible
            best_recall = min(k, declined) / declined
            st.caption(
                f"In {fmt_quarter(targets[quarter])}, {declined:,.0f} of {eligible:,.0f} districts with a known "
                f"outcome declined ({base_rate:.1%})."
            )

    precision, recall, lift = st.columns(3)
    with precision, st.container(border=True, gap="small"):
        st.markdown(f"**Precision@{k}**")
        st.caption(f"Of the {k} districts flagged as riskiest, how many really declined?")
        st.altair_chart(metric_chart(rows, "precision_at_k", True, base_rate))
        if base_rate is not None:
            st.caption(f"Dashed line: {base_rate:.1%}, what picking districts at random would give.")
    with recall, st.container(border=True, gap="small"):
        st.markdown(f"**Recall@{k}**")
        st.caption(f"Of all districts that declined, how many were among the {k} flagged?")
        st.altair_chart(metric_chart(rows, "recall_at_k", True, best_recall))
        if best_recall is not None:
            st.caption(f"Dashed line: {best_recall:.1%}, the most any method could reach with {k} picks.")
    with lift, st.container(border=True, gap="small"):
        st.markdown(f"**Lift@{k}**")
        st.caption("How many times better than picking districts at random?")
        st.altair_chart(metric_chart(rows, "lift_at_k", False, 1.0))
        st.caption("Dashed line: 1×, no better than random.")
    st.caption("Green bars are ML models. Gray bars are simple baselines.")

    st.subheader("All results for this selection")
    table = selected.assign(method=selected["model_name"].map(model_label)).sort_values(["k", "model_name"])
    order = {model_label(m): i for i, m in enumerate(ordered_models(results))}
    table = table.sort_values(["k", "method"], key=lambda c: c.map(order) if c.name == "method" else c)
    st.dataframe(
        table[["k", "method", "hits", *EVALUATION_METRICS]],
        hide_index=True,
        height=35 * (len(table) + 1) + 3,
        column_config={
            "k": st.column_config.NumberColumn("K", format="%d"),
            "method": st.column_config.TextColumn("Method", width="medium"),
            "hits": st.column_config.NumberColumn(
                "Declines found" if quarter != AVERAGE else "Declines found (average)",
                format="%d" if quarter != AVERAGE else "%.1f",
                help="Flagged districts that really declined.",
            ),
            "precision_at_k": st.column_config.NumberColumn("Precision@K", format="%.3f"),
            "recall_at_k": st.column_config.NumberColumn("Recall@K", format="%.3f"),
            "lift_at_k": st.column_config.NumberColumn("Lift@K", format="%.2f"),
        },
    )
    gaps = int(selected["precision_at_k"].isna().sum())
    if gaps:
        reason = EVALUATION_GAP_REASON
        if quarter == AVERAGE:
            reason += " An average is shown only for methods with a result in every quarter."
        st.caption(f"{gaps} of {len(selected)} results are not available (shown as None). {reason}".strip())
    st.caption(
        "Only districts with a known outcome are scored. A district is left out when it has no café "
        "record in the checked quarter or in the same quarter a year earlier. The top K is taken from "
        "the remaining districts, and recall and lift are based on them too."
    )

    with st.expander("How to read these results"):
        st.markdown(
            f"""
- **Decline** means estimated sales per store were lower than in the same
  quarter a year earlier.
- **Precision matters most for a café owner with time to check a few places.**
  It shows how often a warning was right.
- **Recall is low by design when K is small.** Flagging 10 districts cannot
  catch hundreds of declines, so compare methods rather than judging the number.
- **Small K means small samples.** At K = 10, one district changes precision by
  10 percentage points, so small gaps between methods are not conclusive.
- **These are tests on past quarters** ({fmt_quarter(quarters[0])} to
  {fmt_quarter(quarters[-1])}). They do not measure the 2026 Q1 ranking, because
  2026 Q1 results are not in the data yet.
- Precision here is a measured result for a group of districts. A single
  district's risk score is still only a relative score, not a probability.
"""
        )
    show_data_notes(notes)


if __name__ == "__main__":
    main()
