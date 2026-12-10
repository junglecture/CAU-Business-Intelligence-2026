# Predictive Modeling

This directory contains the predictive modeling implementation for **Should I Open Here?**, developed by Team NextBlock.

The modeling pipeline estimates the relative risk of a next-quarter year-over-year decline in estimated sales per store across eligible café districts in Seoul.

## 1. Input Data

The modeling pipeline uses the following processed datasets:

| File | Description |
| --- | --- |
| `data/public/historical_cafe_dataset_v1_1.csv` | Historical district-level sales and store-count data |
| `data/public/prediction_candidate_flags_v1.csv` | Prediction-time eligibility indicators |

No separate private label file is required. Historical outcome labels are calculated from the available historical observations.

See the [Data Dictionary](../docs/DATA_DICTIONARY_v1_1.md) and [Data Quality and Eligibility](../docs/DATA_QUALITY_AND_ELIGIBILITY.md) for further details.

## 2. Prediction Methods

Four methods are implemented:

| Method | Type |
| --- | --- |
| `sales_growth_only` | Total sales growth baseline |
| `per_store_yoy_trend` | Per-store year-over-year growth baseline |
| `LogisticRegression` | Linear machine learning model |
| `HistGradientBoosting` | Tree-based machine learning model |

Higher risk scores indicate higher relative predicted decline risk.

Risk scores are not directly comparable across methods and should not be interpreted as calibrated probabilities.

Score ties are resolved deterministically by ascending district ID.

## 3. Modeling and Validation Rules

### Prediction Eligibility

Eligibility is determined using information from the reference quarter and exactly four quarters earlier.

Eligible districts must have:

- At least five stores in both quarters.
- Positive estimated sales in both quarters.

The eligibility rules are checked against the included prediction-candidate flags.

Two populations are considered:

- `all`: All eligible districts.
- `currently_growing`: Eligible districts with positive year-over-year total sales growth.

Machine learning models are trained on the pooled eligible population, and the currently growing subset is ranked separately.

### Temporal Training and Data Leakage Prevention

- Features use only current and prior observations.
- The prediction target is the next-quarter year-over-year decline in estimated sales per store.
- Outcome labels are calculated separately from prediction features.
- Each forecast is trained from scratch using rows whose outcome quarters strictly precede the prediction reference quarter.
- Median imputation and scaling for Logistic Regression are fitted on training data only.
- Missing outcomes are not replaced with assumed labels.
- Model hyperparameters were fixed before the evaluation run.

## 4. Run the Modeling Pipeline

Run the following commands from the NextBlock project directory containing the main `README.md`.

### Install Dependencies

```bash
python -m pip install -r models/requirements.txt
```

### Generate Predictions

```bash
python models/export_predictions.py
```

### Run Model Tests

```bash
python -m unittest discover -s models -p "test_*.py"
```

## 5. Output Files

The modeling pipeline produces prediction rankings and supporting metadata in the `results/` directory.

| File | Description |
| --- | --- |
| `predictions_v1.csv` | Risk scores and rankings by model, population, and reference quarter |
| `prediction_run_v1.json` | Data hashes, package versions, training cutoffs, and candidate counts |
| `label_coverage_v1.csv` | Rankable and labelable population sizes and missing outcome coverage |
| `model_evaluation_preview_v1.csv` | Preliminary retrospective evaluation output |

The prediction file includes eligible districts for each model, population, and reference quarter. District identifiers are represented as strings.

The preliminary evaluation output is retained for reference and does not replace the project's final evaluation results.

The final evaluation methodology and results are documented in:

- [Evaluation Plan](../docs/EVALUATION_PLAN.md)
- [Evaluation Report](../docs/EVALUATION_REPORT.md)

## 6. Dashboard Integration

The dashboard loads prediction rankings from:

```text
results/predictions_v1.csv
```

The prediction data is used by:

- Area Map
- Risk Ranking
- District Comparison

The dashboard's Model Evaluation page uses the final evaluation metrics stored in:

```text
results/evaluation_metrics_v1.csv
```

See the [Dashboard Documentation](../dashboard/pages/README.md) for integration details.

## 7. Forecast Scope and Limitations

The latest prediction reference quarter is **2025 Q4**, and its target quarter is **2026 Q1**.

The included historical dataset does not contain 2026 Q1 outcomes. Therefore, these predictions represent an unlabeled forecast generated from the historical data snapshot and are excluded from measured model performance.

Historical release vintages of the underlying data sources were not independently verified. The temporal evaluation should therefore be interpreted as a retrospective experiment rather than an as-issued historical deployment backtest.

The predicted rankings support preliminary business district screening and further investigation. They do not represent guarantees of future sales, individual café profitability, or business success.

---

For the overall project description and execution instructions, see the [main README](../README.md).