# NextBlock — Data Quality & Analysis Eligibility

This document summarizes the historical data quality audit and the eligibility rules implemented in **Should I Open Here?**

The original historical data quality audit was reviewed on November 19, 2026. The prediction and evaluation rules described below reflect the implemented project pipeline.

## 1. Inputs and Data Grain

- Historical dataset: `data/public/historical_cafe_dataset_v1_1.csv`
- Prediction candidate flags: `data/public/prediction_candidate_flags_v1.csv`
- Historical coverage: `2021Q1`–`2025Q4`
- Industry: `CS100010` (cafés and beverage shops)
- Analytical unit: one commercial district × quarter × industry

The historical dataset contains 21,516 valid observations.

The original source integration produced 21,572 matched records. Among these, 56 records with zero stores were excluded before calculating estimated sales per store.

An additional 8,656 store-source records did not have matching sales records. Missing sales observations must not be interpreted as zero sales.

## 2. Verified Historical Data Quality Checks

| Verification item | Audit result |
| --- | ---: |
| Valid historical records | 21,516 |
| Duplicate `(area, quarter, industry)` keys | 0 |
| Reconstructed historical outcome labels available | 16,639 |
| Disagreements with the original label audit | 0 |
| Observations with historical YoY data and future labels | 15,451 |
| Districts with at least one interior missing quarter | 89 |
| Total interior missing district-quarter observations | 328 |
| Districts with historical name variations | 1 |
| Districts with historical category variations | 0 |

Interior missing quarters are missing observations between a district's first and last observed quarters.

They are not necessarily evidence of data corruption. Missing sales or store counts must not be forward-filled or treated as zero without supporting evidence.

A stable district identifier does not establish geographic boundary stability.

Supporting audit files are retained in the `quality/` directory.

## 3. Original Retrospective Eligibility Audit

The original data quality audit evaluated historical observation availability using exact calendar-quarter alignment.

For a reference quarter `t`:

- `has_yoy_base`: the historical observation at `t-4` exists.
- `has_future_label`: both comparison observations at `t+1` and `t-3` exist.
- `eligible_feature_and_label`: both conditions above are satisfied.

The original audit identified 15,451 observations satisfying these feature and outcome availability conditions.

Applying an additional minimum-store threshold of five stores at both `t` and `t-4` reduced this historical audit population to 11,603 observations.

### Historical Audit Counts

| Data layer | Rows | Definition |
| --- | ---: | --- |
| Matched source records | 21,572 | Matched sales and store observations |
| Valid historical observations | 21,516 | Matched records excluding 56 zero-store rows |
| Historical YoY and outcome availability | 15,451 | Required `t-4`, `t-3`, and `t+1` observations exist |
| Historical minimum-five-store audit population | 11,603 | Previous layer plus at least five stores at `t` and `t-4` |

A total of 3,848 observations from the historical feature-and-label availability population failed the additional minimum-store threshold.

The 11,603 count refers to the original retrospective audit population across all applicable districts and quarters.

It is not the final model training sample size, the number of currently growing districts, or the number of prediction-time candidates.

## 4. Implemented Prediction-Time Eligibility

The final predictive modeling pipeline uses a separate eligibility rule that depends only on information available at reference quarter `t`.

A district is eligible when all of the following conditions are satisfied:

- Historical observations exist at `t` and `t-4`.
- `stores(t) >= 5`.
- `stores(t-4) >= 5`.
- `sales(t) > 0`.
- `sales(t-4) > 0`.

The minimum-five-store threshold is a project-specific analytical screening policy, not an official Seoul Metropolitan Government standard.

All valid historical observations remain available for descriptive analysis, including districts with fewer than five stores.

Prediction-time eligibility must not require:

- An observation at `t+1`.
- An observed future outcome label.
- Future outcome availability.
- Retrospective label-based eligibility.

### Prediction Populations

| Population | Definition |
| --- | --- |
| `all` | All districts satisfying prediction-time eligibility |
| `currently_growing` | Eligible districts whose total estimated sales increased year-over-year |

The currently growing population satisfies:

```text
sales(t) > sales(t-4)
```

The prediction candidate flags are stored in:

```text
data/public/prediction_candidate_flags_v1.csv
```

## 5. Outcome Label Construction

The prediction target is a next-quarter year-over-year decline in estimated sales per store.

```text
actual_down = 1 if per_store_sales(t+1) < per_store_sales(t-3)
actual_down = 0 otherwise, when both observations exist
```

If either comparison observation is unavailable, the outcome label is missing.

The evaluation pipeline uses integer cross-multiplication to avoid floating-point rounding issues when comparing per-store sales:

```text
sales(t+1) * stores(t-3) < sales(t-3) * stores(t+1)
```

Quarter alignment uses exact calendar-quarter identifiers rather than positional row shifts.

Outcome-derived fields must remain separate from prediction features.

Missing labels must not be replaced with assumed positive or negative outcomes.

## 6. Prediction and Evaluation Population Separation

The project distinguishes between two populations used at different pipeline stages.

### Frozen Prediction Rankings

Every prediction method ranks all eligible candidates within the selected reference quarter and population.

Future outcome availability must not determine which districts appear in these rankings.

### Labelable-Only Retrospective Evaluation

Historical evaluation includes only candidates with observable outcome labels.

All four prediction methods are compared on the same labelable population within each reference quarter and population.

The evaluation-stage filtering preserves the predicted risk ordering of labelable candidates without modifying the original frozen rankings.

Historical reference quarters:

- `2025Q1`
- `2025Q2`
- `2025Q3`

The latest forecast uses `2025Q4` as the reference quarter and `2026Q1` as the target quarter.

The included dataset does not contain `2026Q1` outcomes. Consequently, this forecast is excluded from measured model performance.

See the [Evaluation Plan](EVALUATION_PLAN.md) for the implemented temporal evaluation methodology and coverage policy.

## 7. Data Quality and Governance Limitations

- Estimated sales and store counts are aggregate district-level statistics.
- Estimated sales per store is not the actual revenue or profitability of an individual café.
- The equivalence of historical store-count fields to current official total-store definitions remains unresolved.
- The exact alignment of the sales and store-count estimation populations has not been independently established.
- Commercial district definitions and geographic boundaries may change over time.
- Missing district-quarter observations must not be interpreted as zero business activity.
- Historical data-release timing and revisions may affect prediction-time information availability.
- The historical data quality audit alone does not establish leakage-free model fitting.
- Retrospective evaluation does not establish real-time deployment performance.
- Labelable-only evaluation conditions the measured performance on future outcome observability.
- The complete independent generation procedure for the candidate flags is not included in the current submission package.

## 8. Validation

Run the following command from the NextBlock project directory:

```bash
python tests/check_public_data.py
```

The expected result is `PASS` when the processed datasets satisfy the implemented validation checks.

## 9. Related Documentation

| Document | Purpose |
| --- | --- |
| [Data Dictionary](DATA_DICTIONARY_v1_1.md) | Historical dataset definitions |
| [Data Engineering](DATA_ENGINEERING_README.md) | Data preparation and reconstruction |
| [Data Contract](DATA_CONTRACT_DRAFT.md) | Implemented dataset interfaces |
| [Data License and Attribution](DATA_LICENSE_AND_ATTRIBUTION.md) | Original data sources and licensing conditions |
| [Predictive Modeling](../models/README.md) | Prediction implementation |
| [Evaluation Plan](EVALUATION_PLAN.md) | Temporal evaluation methodology |
| [Evaluation Report](EVALUATION_REPORT.md) | Measured evaluation results |

---

Developed by Team NextBlock as part of the Business Intelligence course at Chung-Ang University, Fall 2026.