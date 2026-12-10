# Should I Open Here?

### Predicting Future Per-Store Sales Decline Risk in Seoul's Café Districts

**Team NextBlock | Business Intelligence | Chung-Ang University | Fall 2026**

## 1. Project Overview

A growing commercial district does not necessarily mean improving sales conditions for individual stores. When the number of competing cafés grows faster than total district sales, estimated average sales per store may decline.

**Should I Open Here?** is a Business Intelligence decision-support system that uses historical commercial district data and machine learning to identify future per-store sales decline risks in Seoul's café districts.

Our objective is to help prospective café owners compare potential locations and identify districts that require further investigation.

The project particularly focuses on whether machine learning can identify future decline risks within districts where total sales are currently growing.

## 2. Data & Methodology

### Data Sources

We use two public datasets from Seoul Open Data Plaza:

- [Estimated Sales by Business District (OA-15572)](https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do)
- [Store Statistics by Business District (OA-15577)](https://data.seoul.go.kr/dataList/OA-15577/S/1/datasetView.do)

| Item | Description |
| --- | --- |
| Region | Seoul, South Korea |
| Industry | Cafés and beverage shops (`CS100010`) |
| Historical period | 2021 Q1 – 2025 Q4 |
| Analytical unit | Commercial district × quarter |
| Processed records | 21,516 |

### Analytical Pipeline

```mermaid
flowchart LR
    A[Public Data] --> B[Data Preparation]
    B --> C[Feature Engineering]
    C --> D[Predictive Modeling]
    D --> E[Risk Ranking]
    E --> F[Evaluation]
    E --> G[BI Dashboard]
    F --> G
```

### Prediction & Evaluation

Estimated sales per store is calculated by dividing total district estimated sales by the number of stores.

The prediction target is whether estimated sales per store in the following quarter will decline compared with the same quarter of the previous year.

We compare four methods:

| Method | Type |
| --- | --- |
| Total Sales Growth | Baseline |
| Per-Store YoY Trend | Baseline |
| Logistic Regression | Machine Learning |
| HistGradientBoosting | Machine Learning |

Models use historical sales, store counts, growth trends, district scale, and seasonal features.

Performance is evaluated through expanding-window chronological training and retrospective holdouts using **Precision@K, Recall@K, and Lift@K** at K = 10, 20, and 50.

Detailed methodology is available in the [Evaluation Plan](docs/EVALUATION_PLAN.md).

## 3. Key Results

The following results summarize the retrospective evaluation for currently growing districts across the 2025 Q1–Q3 reference quarters.

| Method | Precision@20 | Recall@20 | Lift@20 |
| --- | ---: | ---: | ---: |
| Total Sales Growth | 30.0% | 8.15% | 1.11× |
| Per-Store YoY Trend | 51.7% | 12.80% | 1.80× |
| Logistic Regression | 51.7% | 13.54% | 1.88× |
| **HistGradientBoosting** | **61.7%** | **15.95%** | **2.22×** |

The tree-based model improved Precision@20 by **10 percentage points** over the strongest heuristic baseline within currently growing districts.

However, simpler baselines remained competitive under some evaluation conditions. In particular, the per-store growth baseline achieved higher Precision@10 than the tree-based model within currently growing districts.

These findings suggest that machine learning can provide additional value for identifying risks that may be overlooked by conventional sales-growth indicators.

See the [Evaluation Report](docs/EVALUATION_REPORT.md) for complete results and case studies.

## 4. Interactive BI Dashboard

The Streamlit dashboard translates analytical results into practical decision support through five pages.

| Page | Function |
| --- | --- |
| Historical Trends | Explore historical sales, store counts, and per-store sales |
| Area Map | Visualize relative risk across selected districts near Heukseok-dong |
| Risk Ranking | Identify districts with higher predicted decline risk |
| District Comparison | Compare potential business locations |
| Model Evaluation | Examine historical model performance |

### Area Map

![Area Map](demo/02_area_map.png)

### District Comparison

![District Comparison](demo/03_district_comparison.png)

The dashboard helps users identify potential risks and prioritize further investigation rather than automatically recommending a business location.

Additional dashboard screenshots are available in the [demo directory](demo/).

## 5. Installation & Usage

### Requirements

- Python 3.11, 3.12, or 3.13 (Python 3.12 recommended)
- Git

### Step 1. Clone the Repository

After the project has been merged into the course repository:

```bash
git clone https://github.com/junglecture/CAU-Business-Intelligence-2026.git
cd CAU-Business-Intelligence-2026/projects/NextBlock
```

Before merging, clone the submission fork and select the submission branch:

```bash
git clone --branch nextblock-deliverables https://github.com/seongju-p/CAU-Business-Intelligence-2026.git
cd CAU-Business-Intelligence-2026/projects/NextBlock
```

Run all subsequent commands from the project directory containing this README.

### Step 2. Create a Virtual Environment

**macOS / Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4. Run the Dashboard

```bash
python -m streamlit run dashboard/app.py
```

Open http://localhost:8501 if the dashboard does not open automatically. If another port is assigned, use the URL displayed in the terminal.

The processed datasets and precomputed results are included in the project. No additional raw-data download is required to run the dashboard.

An internet connection is required for background map tiles.

## 6. Repository Structure & Reproducibility

```text
NextBlock/
├── .streamlit/            # Streamlit configuration
├── dashboard/             # Interactive BI application
├── data/                  # Processed datasets
├── deliverables/          # Reports and presentation materials
├── demo/                  # Dashboard screenshots
├── docs/                  # Technical documentation
├── models/                # Predictive modeling
├── quality/               # Data quality and audit outputs
├── results/               # Predictions and evaluation results
├── src/                   # Data engineering and evaluation
├── tests/                 # Validation scripts
├── .gitignore
├── RAW_DATA_REFERENCE.json
├── README.md
└── requirements.txt
```

### Validation

```bash
python tests/check_public_data.py
python tests/check_dashboard.py
```

### Reproduce Predictions and Evaluation

```bash
python -m pip install -r models/requirements.txt
python models/export_predictions.py
python src/evaluation/evaluate.py
python src/evaluation/plot_results.py
```

### Model Tests

```bash
python -m unittest discover -s models -p "test_*.py"
```

Predictions and evaluation results can be regenerated using the included processed datasets and candidate flags.

Raw-data reconstruction requires separately obtained source files. The complete independent generation procedure for the candidate flags is not included in the current package.

## 7. Project Documentation & Deliverables

### Project Deliverables

| Deliverable | File |
| --- | --- |
| Project Proposal | [PDF](deliverables/NextBlock_Project_Proposal.pdf) |
| Proposal Presentation | [PDF](deliverables/NextBlock_Proposal_PPT.pdf) |
| Proposal Presentation Script | [PDF](deliverables/NextBlock_Proposal_Script.pdf) |
| Final Presentation | [PDF](deliverables/NextBlock_Final_Presentation.pdf) / [HTML](deliverables/NextBlock_Final_Presentation.html) |
| Final Presentation Script | [PDF](deliverables/NextBlock_Final_Presentation_Script.pdf) |
| Final Report | [PDF](deliverables/NextBlock_Final_Report.pdf) |
| Demo Video | [MP4](deliverables/NextBlock_Demo_Video.mp4) |

To view the final presentation, download the HTML file and open it in a web browser.

### Technical Documentation

| Document | Description |
| --- | --- |
| [Data Engineering](docs/DATA_ENGINEERING_README.md) | Data preparation and reconstruction |
| [Data Dictionary](docs/DATA_DICTIONARY_v1_1.md) | Dataset structure and variable definitions |
| [Data Quality and Eligibility](docs/DATA_QUALITY_AND_ELIGIBILITY.md) | Quality checks and eligibility rules |
| [Modeling Documentation](models/README.md) | Model implementation and prediction export |
| [Evaluation Plan](docs/EVALUATION_PLAN.md) | Evaluation methodology |
| [Evaluation Report](docs/EVALUATION_REPORT.md) | Detailed experimental results |
| [Service Scenario](docs/DASHBOARD_SERVICE_SCENARIO.md) | Practical dashboard use case |
| [Data License and Attribution](docs/DATA_LICENSE_AND_ATTRIBUTION.md) | Data sources and usage conditions |

## 8. Limitations & Data Attribution

### Limitations

- Estimated sales per store is an aggregate district-level indicator, not the actual revenue or profit of an individual café.
- Commercial district definitions and geographic boundaries may change over time.
- Historical evaluation covers three retrospective holdout transitions and is restricted to candidates with observable outcomes.
- Risk scores represent relative rankings rather than calibrated probabilities.
- The 2026 Q1 forecast is based on the 2025 Q4 historical snapshot. Its outcomes are unavailable in the included dataset, and it is excluded from measured performance.
- The system supports preliminary location screening, not definitive business-opening decisions.

### Data Attribution

- **Copyright holder:** Seoul Metropolitan Government
- **Data provider:** Seoul Credit Guarantee Foundation
- **Source:** [Seoul Open Data Plaza](https://data.seoul.go.kr/)
- **Data license:** [Korea Open Government License (KOGL), Type 1](https://www.kogl.or.kr/info/licenseType1.do), as documented in the project's license review.

The original datasets were processed and integrated by Team NextBlock. The resulting analyses and predictions are not official assessments published by the original data providers.

Third-party software and materials remain subject to their respective licenses.

For further details, see [Data License and Attribution](docs/DATA_LICENSE_AND_ATTRIBUTION.md).

---

Developed by **Team NextBlock** as part of the Business Intelligence course at Chung-Ang University, Fall 2026.