# Dashboard setup BI

Customer Review Sentiment Analysis for Business Decision Support — Team Review Intelligence.

This folder contains the complete project package: the Streamlit dashboard, source and split data, model training and analysis scripts, saved model, results, tests, and project documentation. The virtual environment is not included; the launchers below create it.

## Live demo

**[Open the dashboard](https://review-intelligence-business-intelligence.streamlit.app/)**: https://review-intelligence-business-intelligence.streamlit.app/

Nothing to download or install. If the app is asleep, click the wake-up button and wait a moment.

## Demo video

A walkthrough of the Streamlit dashboard, model results and live review predictions (about 3:20):

**[▶ Watch the demo video](docs/demo/BI_Demo_final_v2.mp4)**

## Project owners

| Member | Role |
|---|---|
| 최마티아 | Data Engineer |
| 바발리 하얄라 | ML Engineer |
| 백학림 | BI Analyst |
| Sanya (싼야, 20222987) | Application Developer |

**Dashboard files (Application Developer):** `app.py`, `dashboard_core.py`, `charts.py`, `theme.py`, `.streamlit/`. The data, model and evaluation files are included so the dashboard runs as one project.

## Three ways to use it

| Way | Who it is for |
|---|---|
| 1. Live demo (link above) | Anyone who only wants to view and use the dashboard |
| 2. Run on your computer | Checking or changing the code |
| 3. Deploy your own copy | Publishing a separate public link |

## Run on your computer

1. Install Python **3.13** (or 3.12) from <https://www.python.org/downloads/>. On Windows, tick **Add python.exe to PATH**.
2. Download the class repository (**Code > Download ZIP**), extract it, and open `projects/Review Intelligence/Dashboard Setup BI`.
3. Windows: double-click `run_dashboard.bat`. macOS / Linux: run `bash run_dashboard.sh` in that folder.

The first run needs internet and takes a few minutes. The dashboard then opens in your browser. Its `localhost` address works only on your own computer, so to share the dashboard send the live demo link. Press `Ctrl+C` to stop.

To type the commands yourself on Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## Deploy your own copy

Deploy from your own repository, not directly from the class repository: the spaces in its folder names make Streamlit's installation fail.

1. Download and extract the class repository as above.
2. On GitHub, create a new **public** repository.
3. Click **uploading an existing file** and drag in everything **inside** `Dashboard Setup BI`, so `app.py` is on the main page. Commit.
4. Check that `.streamlit/config.toml` is there (it sets the dark theme). If not, add it with **Add file > Create new file**.
5. Sign in at <https://share.streamlit.io> and click **Create app > Deploy a public app from GitHub**.
6. Choose your repository, branch `main`, main file path `app.py`.
7. In **Advanced settings** choose **Python 3.13**, save, and click **Deploy**.

## If something goes wrong

| Symptom | Fix |
|---|---|
| Python was not found | Install Python 3.13 or 3.12, then run the launcher again. |
| A package or file is missing | Download the whole folder again. `check_setup.py` reports what is missing. |
| Port 8501 is already in use | Close the other dashboard window. |
| Deployment says "Error installing requirements" | Check that `app.py` and `requirements.txt` are on the main page of your own repository and Python 3.13 is selected. |

## Dashboard pages

| Page | What it contains |
|---|---|
| Dashboard | Summary indicators, review distributions, category views, and review examples |
| Reviews Analysis | Division, Department, and Class summaries, rates, and model comparison |
| Model Performance | Accuracy, precision, recall, F1, Macro-F1, confusion matrices, and threshold analysis |
| Business Insights | Model terms, word frequencies, exploratory themes, helpful negative reviews, product signals, and misclassified examples |
| Try a Review | Text input with prediction and probability |
| About Project | Objective, data, method, and limitations |

“Not recommended” (`Recommended IND = 0`) is treated as the positive class. The dashboard opens at threshold **0.50** and provides a control for **0.29**, the threshold selected on validation data. On the held-out test set, 0.29 gives F1 0.775 and Macro-F1 0.860; 0.50 gives F1 0.723 and Macro-F1 0.836. The lower threshold detects more not-recommended reviews and also generates more false alarms. Review flagged text before taking action.

## Data and model

The raw Kaggle file has 23,486 records. Preparation removes 845 records without usable review text and 7 duplicate review texts, leaving 22,634. The stratified split contains 18,107 training, 2,263 validation, and 2,264 test reviews. Missing Division, Department, and Class values are filled with `Unknown`; missing titles are retained and treated as empty by the model input step. The source Division value `Initmates` is preserved as found in the source file.

The model combines `Title` and `Review Text`, applies word TF-IDF features (unigrams and bigrams), and fits Logistic Regression. The selected configuration uses `C = 3`, `min_df = 3`, `max_df = 0.95`, sublinear TF, no stop-word removal, and no class weighting. See `docs/MODEL_REPORT.md` for the training and validation details and `Report.md` for the full project report.

## Project files

| Path | Contents |
|---|---|
| `app.py`, `dashboard_core.py`, `charts.py`, `theme.py`, `.streamlit/` | Streamlit pages, data/model integration, charts, styling, and configuration |
| `data/` | Raw source dataset and prepared `train.csv`, `validation.csv`, and `test.csv` |
| `src/preprocess_data.py`, `src/inspect_data.py` | Data inspection, cleaning, and split preparation |
| `src/train_team_model.py` | Baseline, validation search, final model training, and result generation |
| `models/` | Saved `team_model.joblib` and `model_settings.json` |
| `results/` | Data checks, validation search, model comparison, confusion matrices, and test predictions |
| `evaluation_analysis.py`, `model_evaluation_and_business_analysis.ipynb`, `evaluation_output/` | Business and model evaluation analysis, tables, and figures |
| `tests/`, `docs/TEST_REPORT.md` | Automated dashboard tests and recorded test results |
| `docs/MODEL_REPORT.md`, `docs/evaluation_results_section.md` | Model-development record and analysis results |
| `Report.md` | Full project report |
| `docs/demo/BI_Demo_final_v2.mp4` | Demo video of the dashboard |
| `requirements.txt`, `run_dashboard.bat`, `run_dashboard.sh`, `check_setup.py` | Dependencies, one-click launchers for Windows and macOS/Linux, and a setup checker |
| `.gitignore`, `.gitattributes` | Git settings (keeps the virtual environment out of the repository and line endings correct for the launchers) |

## Re-run project outputs

Run commands from the project folder (the folder that contains `app.py`) after installing the requirements.

### Windows PowerShell

```powershell
.\.venv\Scripts\python.exe src\inspect_data.py
.\.venv\Scripts\python.exe src\preprocess_data.py
.\.venv\Scripts\python.exe src\train_team_model.py
.\.venv\Scripts\python.exe evaluation_analysis.py
.\.venv\Scripts\python.exe tests\test_dashboard.py
```

### macOS or Linux

```bash
.venv/bin/python src/inspect_data.py
.venv/bin/python src/preprocess_data.py
.venv/bin/python src/train_team_model.py
.venv/bin/python evaluation_analysis.py
.venv/bin/python tests/test_dashboard.py
```

The business-analysis script uses the saved model and project outputs as configured by the included files. Re-running training or analysis rewrites generated files under `models/`, `results/`, and `evaluation_output/`. The included `docs/TEST_REPORT.md` records 66/66 automated checks passed on Python 3.12.16, and the same 66/66 after the setup and sharing update (section E of that file). Floating-point values can vary slightly across library versions.

## Important interpretation notes

- The dataset contains no review dates, so the implemented project does not show a review-time trend.
- Category and product complaint rates are descriptive and may be unstable for small groups.
- Text themes and model terms are exploratory associations, not proof of a cause.
- Predictions are intended to prioritize human review, not replace it.


## Dataset source

[Women's E-Commerce Clothing Reviews on Kaggle](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews). The original dataset is included under `data/` with attribution to its Kaggle source. Refer to the Kaggle listing for its current license information.
