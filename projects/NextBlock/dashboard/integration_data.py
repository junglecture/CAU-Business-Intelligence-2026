"""Data loading for Risk Ranking, District Comparison and Model Evaluation.

Owner: New Member B (Dashboard Integration).

Everything that changes when a new prediction or evaluation file arrives is in
the SWAP-IN CONFIG block directly below. The page files never refer to a path,
a source column name or a model code directly, so swapping data sources should
not require touching them.

Prediction file format follows docs/DATA_CONTRACT_DRAFT.md, section 6:
    population, area, prediction_quarter, target_quarter, model_name,
    risk_score, risk_rank, candidate_count
`risk_rank` and `candidate_count` are recomputed here if absent, and
`target_quarter` is derived from `prediction_quarter` if absent, so a minimal
export (area, prediction_quarter, model_name, risk_score) still loads.

Evaluation file format follows section 7 of the same contract:
    population, prediction_quarter, target_quarter, model_name, k,
    eligible_areas, actual_down, hits, precision_at_k, recall_at_k, lift_at_k
Metric values are displayed as delivered and never recalculated or filled in.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

# The historical loader (history_data.py) and district labels
# (historical_trends.py) belong to Sungwon's pages. Reuse them instead of
# keeping a second copy that could drift.
from history_data import DATA_PATH as HISTORY_PATH, load_history
from pages.historical_trends import DISTRICT_ALIASES, DISTRICT_TYPES, district_label

REPO_ROOT = Path(__file__).resolve().parents[1]

# =============================================================================
# SWAP-IN CONFIG -- the only section to edit when a new results file arrives.
# =============================================================================

# Prediction / risk-score file from the Modeling team (models/README.md).
# Set PREDICTIONS_ARE_SAMPLE to True only for test data: it makes both pages
# show a "sample data" warning.
PREDICTIONS_PATH = REPO_ROOT / "results/predictions_v1.csv"
PREDICTIONS_ARE_SAMPLE = False

# If the real export uses other column names, map them here:
# {"name in their file": "name the dashboard expects"}. For example the older
# top-10 scripts used {"method": "model_name", "score": "risk_score",
# "rank": "risk_rank", "quarter": "prediction_quarter"}.
PREDICTIONS_RENAME: dict[str, str] = {}

# Display names for model codes. Codes not listed here are shown as-is, so a
# new model appears automatically; add a label when the code is final.
# Codes confirmed by the Modeling handoff (models/README.md).
# The order here is the order on every page, and the first model is the
# default on Risk Ranking. The tree-based model is the team's main model.
MODEL_LABELS = {
    "HistGradientBoosting": "Tree-based model (ML)",
    "LogisticRegression": "Logistic regression (ML)",
    "sales_growth_only": "Baseline: total sales growth",
    "per_store_yoy_trend": "Baseline: per-store sales growth",
}

# What one model's raw risk_score means, shown under the ranking. Scores are
# on different scales per method (models/export_predictions.py), so the pages
# never assume a 0-1 range.
SCORE_MEANINGS = {
    "LogisticRegression": "Model output between 0 and 1, used only to order districts. "
    "It is not a calibrated probability of decline.",
    "HistGradientBoosting": "Model output between 0 and 1, used only to order districts. "
    "It is not a calibrated probability of decline.",
    "sales_growth_only": "Score = total estimated sales growth vs. a year earlier, with the "
    "sign flipped: 0.25 means sales fell 25%; −1.00 means they doubled.",
    "per_store_yoy_trend": "Score = per-store sales growth vs. a year earlier, with the sign "
    "flipped: 0.25 means per-store sales fell 25%; −1.00 means they doubled.",
}

POPULATION_LABELS = {
    "all": "All eligible districts",
    "currently_growing": "Currently growing districts",
}

# Evaluation metrics shown on Model Evaluation: the Evaluation team's final
# file (branch feature/evaluation, src/evaluation/evaluate.py). It has a result
# for every group, quarter, method and K, so EVALUATION_GAP_REASON is empty.
# Verified by Daniel on December 6, 2026, so the EVALUATION_STATUS_NOTE warning
# is off. Set EVALUATION_IS_PRELIMINARY to True to show it for a new file.
EVALUATION_PATH = REPO_ROOT / "results/evaluation_metrics_v1.csv"
EVALUATION_IS_PRELIMINARY = False
EVALUATION_STATUS_NOTE = (
    "**Awaiting verification.** These are the Evaluation team's final results. "
    "They are still being checked and may change."
)
EVALUATION_GAP_REASON = ""

# Same idea as PREDICTIONS_RENAME: {"name in their file": "contract name"}.
# The final file names the districts with a known outcome "labelable_areas";
# the contract (section 7) calls them "eligible_areas".
EVALUATION_RENAME: dict[str, str] = {"labelable_areas": "eligible_areas"}

# Methods that are simple baselines; every other method is shown as ML.
BASELINE_MODELS = {"sales_growth_only", "per_store_yoy_trend"}

# =============================================================================

REQUIRED_PREDICTION_COLUMNS = ["area", "prediction_quarter", "model_name", "risk_score"]
RANK_GROUP = ["population", "prediction_quarter", "model_name"]
EVALUATION_KEY = ["population", "prediction_quarter", "model_name", "k"]
EVALUATION_METRICS = ["precision_at_k", "recall_at_k", "lift_at_k"]
EVALUATION_COUNTS = ["eligible_areas", "actual_down", "hits"]

# Text for districts that have no score in the selected ranking.
NOT_RANKED_NOTE = (
    "Not ranked for this quarter. Districts are ranked only when they had at "
    "least 5 stores in both the prediction quarter and the same quarter a year "
    "earlier."
)


def fmt_quarter(quarter: str) -> str:
    """'2025Q4' -> '2025 Q4', matching the Historical Trends page."""
    return str(quarter).replace("Q", " Q")


def next_quarter(quarter: str) -> str:
    return str(pd.Period(quarter, freq="Q") + 1)


def model_label(code: str) -> str:
    return MODEL_LABELS.get(code, code)


def population_label(code: str) -> str:
    return POPULATION_LABELS.get(code, code)


def history() -> pd.DataFrame:
    return load_history(HISTORY_PATH, HISTORY_PATH.stat().st_mtime_ns)


@st.cache_data
def district_directory(_history: pd.DataFrame, history_mtime: int) -> pd.DataFrame:
    """One row per district code with its latest name, type and display label."""
    directory = (
        _history.drop_duplicates("area", keep="last")
        .set_index("area")[["area_name", "area_type", "quarter"]]
        .rename(columns={"quarter": "last_quarter"})
    )
    directory["type_label"] = (
        directory["area_type"].map(DISTRICT_TYPES).fillna("Other commercial district")
    )
    directory["label"] = [
        district_label(code, name) for code, name in directory["area_name"].items()
    ]
    # Shorter name for chart legends: the English alias if there is one.
    directory["short_label"] = [
        DISTRICT_ALIASES.get(code, name) for code, name in directory["area_name"].items()
    ]
    return directory.sort_values(["area_name"])


def directory() -> pd.DataFrame:
    return district_directory(history(), HISTORY_PATH.stat().st_mtime_ns)


@st.cache_data
def _load_predictions(path: Path, modified_at: int) -> tuple[pd.DataFrame, list[str]]:
    """Read the predictions CSV and normalize it to the contract shape.

    Returns the frame plus human-readable notes about anything that was
    repaired or dropped, so the page can show them instead of failing silently.
    """
    notes: list[str] = []
    df = pd.read_csv(path, dtype={"area": str}, encoding="utf-8-sig")
    if PREDICTIONS_RENAME:
        df = df.rename(columns=PREDICTIONS_RENAME)
        if "area" in df.columns:
            df["area"] = df["area"].astype(str)

    missing = [c for c in REQUIRED_PREDICTION_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Prediction file is missing required columns {missing}. "
            "Map the real names in PREDICTIONS_RENAME in dashboard/integration_data.py."
        )

    if "population" not in df.columns:
        df["population"] = "all"
        notes.append("No `population` column found; treated every row as `all`.")
    if "target_quarter" not in df.columns:
        df["target_quarter"] = df["prediction_quarter"].map(next_quarter)
        notes.append("No `target_quarter` column found; used the next calendar quarter.")

    df["risk_score"] = pd.to_numeric(df["risk_score"], errors="coerce")
    no_score = df["risk_score"].isna()
    if no_score.any():
        notes.append(f"{no_score.sum():,} rows had no usable risk score and were left out.")
        df = df.loc[~no_score]

    key = ["population", "area", "prediction_quarter", "model_name"]
    dupes = df.duplicated(key, keep="first")
    if dupes.any():
        notes.append(
            f"{dupes.sum():,} duplicate rows for the same district, quarter, model "
            "and population were dropped (first row kept)."
        )
        df = df.loc[~dupes]

    # Recompute rank and candidate count unless the file supplies both. Rank 1
    # is highest risk; ties are broken by district code, as the contract says.
    if "risk_rank" not in df.columns or "candidate_count" not in df.columns:
        df = df.sort_values(RANK_GROUP + ["risk_score", "area"], ascending=[True] * 3 + [False, True])
        df["risk_rank"] = df.groupby(RANK_GROUP).cumcount() + 1
        df["candidate_count"] = df.groupby(RANK_GROUP)["area"].transform("size")
        notes.append("Ranks were computed by the dashboard from `risk_score`.")

    df["risk_rank"] = df["risk_rank"].astype(int)
    df["candidate_count"] = df["candidate_count"].astype(int)
    # Share of other ranked districts this one is riskier than. Unlike raw
    # scores, this is comparable across models ranked on the same districts.
    denominator = (df["candidate_count"] - 1).clip(lower=1)
    df["riskier_than_pct"] = (df["candidate_count"] - df["risk_rank"]) / denominator * 100
    return df.reset_index(drop=True), notes


def predictions() -> tuple[pd.DataFrame, list[str]]:
    return _load_predictions(PREDICTIONS_PATH, PREDICTIONS_PATH.stat().st_mtime_ns)


@st.cache_data
def _load_evaluation(path: Path, modified_at: int) -> tuple[pd.DataFrame, list[str]]:
    """Read the evaluation CSV and check it without changing any metric value."""
    notes: list[str] = []
    df = pd.read_csv(path, encoding="utf-8-sig").rename(columns=EVALUATION_RENAME)
    required = EVALUATION_KEY + EVALUATION_COUNTS + EVALUATION_METRICS
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(
            f"Evaluation file is missing required columns {missing}. "
            "Map the real names in EVALUATION_RENAME in dashboard/integration_data.py."
        )
    if "target_quarter" not in df.columns:
        df["target_quarter"] = df["prediction_quarter"].map(next_quarter)
    for column in ["k", *EVALUATION_COUNTS, *EVALUATION_METRICS]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.dropna(subset=["k"]).astype({"k": int})

    if df.duplicated(EVALUATION_KEY).any():
        raise ValueError(
            "Evaluation file has more than one result for the same district group, "
            "quarter, method and K, so it is unclear which one to show."
        )
    if (df[["precision_at_k", "recall_at_k"]] > 1).any().any():
        raise ValueError(
            "Precision and recall must be fractions from 0 to 1, but the evaluation "
            "file has values above 1 (possibly percentages)."
        )
    # Report, but do not repair, metrics that disagree with the file's counts.
    expected = pd.DataFrame({
        "precision_at_k": df["hits"] / df["k"],
        "recall_at_k": df["hits"] / df["actual_down"],
        "lift_at_k": (df["hits"] / df["k"]) / (df["actual_down"] / df["eligible_areas"]),
    })
    mismatched = ((df[EVALUATION_METRICS] - expected).abs() > 0.005).any(axis=1)
    if mismatched.any():
        notes.append(
            f"{mismatched.sum():,} results do not match the counts in the same row "
            "(contract section 7 formulas). They are shown as delivered."
        )
    return df.reset_index(drop=True), notes


def evaluation() -> tuple[pd.DataFrame, list[str]]:
    return _load_evaluation(EVALUATION_PATH, EVALUATION_PATH.stat().st_mtime_ns)


def per_store_yoy(history_df: pd.DataFrame, quarter: str) -> pd.Series:
    """Per-store sales change vs. the same quarter a year earlier, by area.

    Uses only data at or before `quarter`, so it is safe to show next to a
    prediction made at that quarter.
    """
    year_ago = str(pd.Period(quarter, freq="Q") - 4)
    now = history_df.loc[history_df["quarter"].eq(quarter)].set_index("area")["per_store_sales"]
    before = history_df.loc[history_df["quarter"].eq(year_ago)].set_index("area")["per_store_sales"]
    return (now / before - 1).dropna()


def show_sample_banner() -> None:
    if PREDICTIONS_ARE_SAMPLE:
        st.warning(
            "**Sample risk scores.** These rankings are generated test data, "
            "not model output. They will be replaced by the Modeling team's "
            "predictions. District names and historical figures are real.",
            icon=":material/science:",
        )


def show_data_notes(notes: list[str]) -> None:
    if notes:
        with st.expander("Data loading notes"):
            for note in notes:
                st.markdown(f"- {note}")


def persistent_selectbox(label: str, options: list, state_key: str, default=None, **kwargs):
    """A selectbox that keeps its value when the user switches pages.

    Same pattern as the district picker on Historical Trends: Streamlit clears
    page-local widget state on navigation, so the value is mirrored to a plain
    session_state key.
    """
    widget_key = f"_{state_key}"
    current = st.session_state.get(widget_key, st.session_state.get(state_key, default))
    if current not in options:
        current = default if default in options else options[0]
    st.session_state[widget_key] = current
    value = st.selectbox(label, options=options, key=widget_key, **kwargs)
    st.session_state[state_key] = value
    return value


def ordered_models(preds: pd.DataFrame) -> list[str]:
    """Models in MODEL_LABELS order, then any unlisted codes alphabetically."""
    present = set(preds["model_name"].unique())
    known = [m for m in MODEL_LABELS if m in present]
    return known + sorted(present - set(known))


def ranking_controls(preds: pd.DataFrame, include_model: bool = True) -> dict:
    """Model / population / prediction-quarter pickers shared by both pages."""
    models = ordered_models(preds)
    populations = sorted(preds["population"].unique(), key=lambda p: (p != "all", p))
    quarters = sorted(preds["prediction_quarter"].unique(), reverse=True)

    columns = st.columns(3 if include_model else 2)
    selection = {}
    position = 0
    if include_model:
        with columns[position]:
            selection["model"] = persistent_selectbox(
                "Model", models, "risk_model", format_func=model_label,
                help="Two simple baselines and two ML models rank the same districts.",
            )
        position += 1
    with columns[position]:
        selection["population"] = persistent_selectbox(
            "Districts ranked", populations, "risk_population", default="all",
            format_func=population_label,
            help="'Currently growing' ranks only districts whose total sales were "
            "higher than in the same quarter a year earlier.",
        )
    with columns[position + 1]:
        selection["quarter"] = persistent_selectbox(
            "Prediction made at", quarters, "risk_quarter",
            format_func=lambda q: f"{fmt_quarter(q)} → predicts {fmt_quarter(next_quarter(q))}",
            help="Rankings use data up to and including this quarter.",
        )
    return selection


def show_target_status(prediction_quarter: str, target_quarter: str, history_end: str) -> None:
    """State plainly whether the target quarter is still in the future."""
    if target_quarter > history_end:
        st.info(
            f"{fmt_quarter(target_quarter)} is not in the data yet. This ranking "
            "looks ahead and has not been checked against actual results.",
            icon=":material/schedule:",
        )
    else:
        st.caption(
            f"This is a past prediction: {fmt_quarter(target_quarter)} has since "
            "been observed. How well each method ranked past quarters is reported "
            "on the Model Evaluation page, not here."
        )
