# Data Engineering

This document describes the data preparation, integration, quality validation, and reproducibility procedures for **Should I Open Here?**, developed by Team NextBlock.

The data engineering pipeline provides the historical datasets and prediction-time eligibility indicators used by the modeling, evaluation, and dashboard components.

## 1. Data Sources

The project uses two datasets from Seoul Open Data Plaza:

| Dataset | Source |
| --- | --- |
| Estimated Sales by Business District | [OA-15572](https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do) |
| Store Statistics by Business District | [OA-15577](https://data.seoul.go.kr/dataList/OA-15577/S/1/datasetView.do) |

### Data Scope

| Item | Description |
| --- | --- |
| Geographic coverage | Seoul, South Korea |
| Industry | Cafés and beverage shops (`CS100010`) |
| Historical period | 2021 Q1 – 2025 Q4 |
| Analytical unit | Commercial district × quarter |

For detailed source information and licensing conditions, see [Data License and Attribution](DATA_LICENSE_AND_ATTRIBUTION.md).

## 2. Data Preparation Pipeline

The data engineering process consists of the following stages:

1. Collect the original estimated sales and store statistics datasets.
2. Standardize column names, district identifiers, and quarterly representations.
3. Filter records for the café and beverage industry (`CS100010`).
4. Integrate sales and store statistics using district, quarter, and industry identifiers.
5. Validate data quality, join coverage, and numerical consistency.
6. Exclude matched records with zero stores from per-store sales calculations.
7. Calculate estimated sales per store.
8. Enrich the historical dataset with district names and district categories.
9. Prepare prediction-time eligibility indicators for downstream modeling.

The resulting datasets support historical analysis, predictive modeling, evaluation, and dashboard visualization.

## 3. Processed Datasets

### Historical Café Dataset

**File:** `data/public/historical_cafe_dataset_v1_1.csv`

- 21,516 valid positive-store district-quarter records.
- Historical coverage from 2021 Q1 to 2025 Q4.
- Eight columns, including district names and district types.
- Includes historical estimated sales, store counts, and derived per-store sales indicators.

Estimated sales per store is calculated by dividing total district estimated sales by the number of stores.

This dataset is used for historical trend analysis, feature engineering, outcome-label construction, and dashboard visualization.

### Prediction Candidate Flags

**File:** `data/public/prediction_candidate_flags_v1.csv`

This dataset contains prediction-time eligibility indicators.

- Eligibility is based on information available at the prediction reference quarter.
- The file does not contain model risk scores or future outcome labels.
- A total of 776 districts are eligible at the 2025 Q4 prediction reference quarter.

The candidate flags provide a consistent prediction population for downstream modeling and evaluation.

For detailed variable definitions and eligibility conditions, see:

- [Data Dictionary](DATA_DICTIONARY_v1_1.md)
- [Data Quality and Eligibility](DATA_QUALITY_AND_ELIGIBILITY.md)

## 4. Data Quality and Validation

The `quality/` directory contains diagnostic reports and supporting evidence generated during data preparation.

These files document:

- Sales and store data join coverage.
- Excluded records.
- District-quarter completeness.
- District name consistency.
- Historical label feasibility.
- Quarterly data quality profiles.

A total of 56 matched records with zero stores were excluded from the processed historical dataset because estimated sales per store cannot be calculated for these observations.

Missing observations should not automatically be interpreted as zero sales or zero business activity.

### Validate the Processed Datasets

Run the following command from the NextBlock project directory containing the main `README.md`:

```bash
python tests/check_public_data.py
```

The expected result is `PASS` when the included processed datasets satisfy the implemented validation checks.

This test does not independently validate model predictions or establish historical geographic boundary consistency.

## 5. Data Engineering Scripts

The data preparation scripts are located in `src/data/`.

| Script | Purpose |
| --- | --- |
| `prepare_raw.py` | Prepare and extract the original raw-data archive |
| `original_audit.py` | Audit and integrate the original sales and store datasets |
| `build_dataset_v1.py` | Construct the processed historical dataset |
| `enrich_historical_v1_1.py` | Enrich historical records with district names and categories |

These scripts document the main historical dataset preparation and reconstruction procedures.

## 6. Raw-Data Reconstruction

The original raw-data archive is not included in the submitted repository.

The source datasets can be obtained from Seoul Open Data Plaza using the links provided in Section 1.

To reconstruct the historical dataset using the original archive, install the project dependencies and place `raw data.zip` next to the NextBlock project directory.

Run the following commands from the project directory.

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Prepare the Raw Data

```bash
python src/data/prepare_raw.py "../raw data.zip" ./raw_split
```

### Reconstruct the Historical Dataset

```bash
mkdir rebuild
cd rebuild

python ../src/data/original_audit.py --sales ../raw_split/sales --stores ../raw_split/stores --code CS100010

python ../src/data/build_dataset_v1.py --audit-dir . --out-dir .

python ../src/data/enrich_historical_v1_1.py ./historical_cafe_dataset_v1.csv ../quality/district_names_by_quarter.csv ./historical_cafe_dataset_v1_1.csv
```

The original source archive reference and SHA-256 hash are recorded in `RAW_DATA_REFERENCE.json`.

The reconstructed dataset should be compared with the included processed dataset before claiming source-equivalent reproduction.

### Reproducibility Scope

The included processed datasets and candidate flags support downstream predictive modeling, evaluation, and dashboard execution.

The historical dataset reconstruction scripts are included in the repository. However, the complete independent generation procedure for `prediction_candidate_flags_v1.csv` is not included in the current submission package.

## 7. Data Availability and Redistribution

The project includes processed district-level datasets required for modeling, evaluation, and dashboard execution.

The original raw-data archive and separately maintained restricted outcome-label files are not included.

Future outcome information must not be used as a prediction feature. Historical outcome labels required for evaluation are calculated separately from the available historical observations.

The original datasets are documented as being available under the Korea Open Government License (KOGL), Type 1, subject to applicable attribution and redistribution conditions.

The `data/public/` directory identifies the processed datasets intended for downstream use. The directory name itself does not establish independent redistribution rights.

See [Data License and Attribution](DATA_LICENSE_AND_ATTRIBUTION.md) for applicable source information and publication considerations.

## 8. Limitations

- Estimated sales are aggregate estimates rather than verified individual-store revenues.
- Estimated sales per store does not represent individual café profitability.
- Commercial district definitions and geographic boundaries may change over time.
- Missing district-quarter observations should not be treated as zero business activity.
- Differences in source versions may affect exact historical dataset reconstruction.
- The complete independent candidate-flag generation procedure is not included in the current submission package.

These limitations should be considered when interpreting historical trends, model predictions, and evaluation results.

## 9. Related Documentation

| Document | Description |
| --- | --- |
| [Main README](../README.md) | Project overview and execution instructions |
| [Data Dictionary](DATA_DICTIONARY_v1_1.md) | Dataset structure and variable definitions |
| [Data Quality and Eligibility](DATA_QUALITY_AND_ELIGIBILITY.md) | Quality checks and prediction eligibility |
| [Data License and Attribution](DATA_LICENSE_AND_ATTRIBUTION.md) | Original data sources and licensing conditions |
| [Predictive Modeling](../models/README.md) | Model implementation and prediction generation |
| [Evaluation Plan](EVALUATION_PLAN.md) | Temporal evaluation and ranking methodology |
| [Evaluation Report](EVALUATION_REPORT.md) | Detailed evaluation results |

---

Developed by Team NextBlock as part of the Business Intelligence course at Chung-Ang University, Fall 2026.