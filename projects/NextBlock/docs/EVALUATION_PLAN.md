# Evaluation Plan — Model Evaluation & Validation

## 1. Objective
Evaluate whether machine learning models (`LogisticRegression`, `HistGradientBoosting`) outperform simple heuristic baselines (`sales_growth_only`, `per_store_yoy_trend`) at flagging Seoul café districts at high risk of a next-quarter year-over-year decline in per-store sales.

## 2. Evaluation Populations & Cohorts
- **Eligible Districts (`eligible_at_prediction_min5`):** Café/beverage districts (`industry == "CS100010"`) with at least 5 active stores and positive sales at both reference quarter `t` and `t-4` (`stores(t) >= 5`, `stores(t-4) >= 5`, `sales(t) > 0`, `sales(t-4) > 0`).
- **`all`:** All eligible districts in reference quarter `t`.
- **`currently_growing`:** Subset of eligible districts in reference quarter `t` where total district sales grew year-over-year (`sales(t) > sales(t-4)`).
- **Ground Truth (`actual_down`):** `1` if `per_store_sales(t+1) < per_store_sales(t-3)` — evaluated via exact integer cross-multiplication `sales(t+1) * stores(t-3) < sales(t-3) * stores(t+1)` to avoid floating-point rounding or zero-growth ties — and `0` otherwise, whenever both `t-3` and `t+1` records are observed.

## 3. Time-Split & Data Leakage Rules
- **Expanding-Window Chronological Splits:** Models are trained strictly on historical rows whose target outcome quarter was already observed prior to reference quarter `t` (`target_quarter < reference_quarter`).
- **No Future Information & No Test-Based Tuning:** Features at quarter `t` use only current and lagged data (`t`, `t-1`, `t-4`). Model hyperparameters and feature sets are fixed prior to holdout evaluation with zero tuning on `2025Q1`–`2025Q4`.
- **Retrospective Holdout Quarters:** `2025Q1` (target `2025Q2`), `2025Q2` (target `2025Q3`), and `2025Q3` (target `2025Q4`).
- **Operational Forecast Quarter (`2025Q4 → 2026Q1`):** Because `2026Q1` ground-truth outcomes are unobserved at prediction time, `2025Q4` rows are excluded from all accuracy metrics and retained solely as a frozen operational forecast for dashboard screening.

## 4. Missing Outcome Label & Coverage Policy
To prevent denominator mismatches across models when a small number of districts lack observed `t+1` records (e.g., districts that closed or dropped out in `t+1`, or the unobserved `2026Q1` boundary), our evaluation explicitly separates two outputs:
1. **Frozen Operational Rankings (`predictions_v1.csv`):** At prediction time `t`, every model ranks all eligible candidates (`candidate_count`) by descending `risk_score` (ties broken deterministically by ascending `area` code), without peeking at whether `t+1` will be observed.
2. **Labelable-Only Backtest Evaluation (`evaluation_metrics_v1.csv`):** For historical holdout quarters (`2025Q1`–`2025Q3`), accuracy metrics are computed strictly on the **labelable candidate set** (`actual_down` is non-null: `781/781` in `2025Q1`, `777/780` in `2025Q2`, `775/780` in `2025Q3` for `all`; `246/246`, `242/243`, and `363/364` for `currently_growing`). Labelable candidates are ranked in their exact predicted `risk_score` order so every model is evaluated on the **exact same denominator** (`labelable_candidates`) across every quarter and `K`, without dropping `(quarter, model, K)` rows when an unlabelable district appears in the raw top-K (`label_coverage_v1.csv` logs raw top-K missingness separately for auditability).

## 5. Ranking Metrics (`K = 10, 20, 50`)
On each holdout quarter's labelable candidate set (`N = labelable_candidates`, where `K <= N`), models are evaluated at `K ∈ {10, 20, 50}`:
- **Hits@K:** Count of districts among the top `K` labelable candidates where `actual_down == 1`.
- **Precision@K:** `Hits@K / K` (share of top-`K` flagged districts that experienced a per-store sales decline in `t+1`).
- **Recall@K:** `Hits@K / total_actual_down` (share of all true declining districts captured in top `K`; `NA` if `total_actual_down == 0`).
- **Lift@K:** `Precision@K / (total_actual_down / N)` (multiplicative improvement over random selection at the cohort's base decline rate).

## 6. Evaluation Methodology Review & Timeline
Following instructor feedback questioning whether our initial evaluation design was appropriate for a forward-looking prediction service, we audited our methodology and separated existing modeling safeguards from evaluation-stage refinements:

- **Limitations Identified in the Initial Approach:**
  1. *Retrospective vs. Operational Ambiguity:* Historical backtesting alone did not clearly distinguish unobserved forward forecasts (`2025Q4 → 2026Q1`) from verified holdout quarters (`2025Q1`–`2025Q3`).
  2. *Missing-Label Denominator Distortion:* In `2025Q2` and `2025Q3`, 3–5 eligible districts lacked `t+1` outcome records; omitting entire `(quarter, model, K)` rows whenever a raw top-`K` list contained an unlabelable district created missing cells and uneven model comparisons.
  3. *Labelable-Only Conditioning Trade-Off:* Evaluating only on `labelable_candidates` ensures equal denominators across all four models, but conditions on `t+1` outcome observability (excluding districts that exit or change boundaries between `t` and `t+1`), whereas frozen rankings at time `t` include all eligible candidates before `t+1` attrition is known.
  4. *Aggregate Cohort Masking:* Evaluating only all districts together could mask whether ML adds real decision value in `currently_growing` districts where headline total sales look healthy.
- **Alternative Evaluation Methods Investigated:**
  - *Threshold-Based Classification Metrics (Accuracy, Precision, Recall, F1 at `0.50`):* Rejected because our models produce relative risk rankings rather than calibrated failure probabilities, and prospective café owners inspect a short list of candidate districts rather than applying an arbitrary `0.50` cutoff across ~780 districts.
  - *Global Threshold-Free Metrics (ROC-AUC, PR-AUC):* Considered, but full-ranking AUC weights low-risk bottom-ranked districts equally with top-ranked candidate districts, whereas user due diligence focuses on the highest-risk `Top-K` candidates.
  - *Expanding-Window Out-of-Time Holdout + Dual-Cohort Top-K Ranking:* Selected as the cleanest fit for our decision-support workflow.
- **Safeguards & Timeline (Pipeline vs. Evaluation Updates):**
  - *Already Implemented in the Modeling Pipeline (`models/export_predictions.py`):* Strict expanding-window chronological splits (`target_quarter < reference_quarter`), fixed hyperparameters with zero test-set tuning, exact integer cross-product labels (`actual_down`), and `label_coverage_v1.csv` tracking.
  - *Introduced in This Evaluation Update (`src/evaluation/evaluate.py`, `src/evaluation/plot_results.py`):* Retained `Precision@K`, `Recall@K`, and `Lift@K` (`K = 10, 20, 50`) for shortlist screening, separated frozen operational forecasts (`2025Q4 → 2026Q1`) from labelable-only backtest metrics (`2025Q1`–`2025Q3`), standardized equal denominators across all 4 models, and added subgroup tracking on `currently_growing` districts.

## 7. Reproducibility
From the repository root (`should-i-open-here`) with Python 3.11–3.13 and prediction exports in results/predictions_v1.csv:
```bash
pip install -r requirements.txt
python src/evaluation/evaluate.py
python src/evaluation/plot_results.py
```
Outputs are written to results/ (`evaluation_metrics_v1.csv`, `evaluation_summary_v1.csv`, and PNG figures).