# Test record (v2 dashboard)

Plan: run every page, test controls and slider, test positive / negative / mixed / very short / empty inputs, compare with the BI Analyst's notebook, record the results.

## A. Automated: `python tests/test_dashboard.py`: 66 / 66 passed (real data, Python 3.12.16)

The dashboard chart backend uses Matplotlib and Seaborn, as specified in the project plan and team presentation. A chart-rendering pass produced 21 chart previews; the dark neon palette and representative category, threshold, and product charts were visually checked. The automated page checks also rendered the dashboard charts through Matplotlib.

| Group | Checks | What it proves |
|---|---|---|
| Team results | 7 | Test set 2,264 reviews / 410 not recommended. At 0.29: TP 346, FP 137, FN 64, TN 1,717, F1 0.775, Macro-F1 0.860. At 0.50: TP 257, FP 44, FN 153, TN 1,810. Baseline accuracy 0.819, recall 0. Probabilities equal the ML Engineer's `test_predictions.csv` (6 decimals); her 0/1 predictions are identical. |
| Consistency | 10 | Metrics agree with scikit-learn; recall never rises with the threshold; label encoding correct; category counts add up; age bands add up; review text is HTML-escaped; complaint themes load. |
| Pages x thresholds | 24 + 3 | All six pages run with no error at 0.50, 0.29, 0.05, 0.95; Reviews Analysis works at Division / Department / Class. |
| Dashboard content | 4 | F1 and total reviews shown, recommendations generated, 6 KPI cards, rating distribution and 5+ charts present. |
| Try a Review | 13 | Empty, spaces, 1-2 words, unknown words, positive, negative, mixed, HTML / emoji, very long, non-English: no crash, correct message or prediction; the slider flips the label of a review with P between 0.29 and 0.50. |
| Robustness | 4 | Missing `data/` shows an error; missing or broken `team_model.joblib` falls back to a trained model with a notice. |

## B. Teammates' work is used unchanged (verified 4 Dec 2026)

| Owner | Check | Result |
|---|---|---|
| Data Engineer | `data/train.csv`, `validation.csv`, `test.csv`, raw Kaggle CSV vs the files he delivered | byte-identical (18,107 / 2,263 / 2,264 = 22,634 rows) |
| Data Engineer | Split quality | no row or review text appears in two splits; not-recommended share 18.1% in each split; no empty text; no duplicate rows |
| Data Engineer | 23,486 raw -> 22,634 | `src/preprocess_data.py` removes 845 reviews without review text (22,641) and 7 duplicate review texts (22,634); missing categories become "Unknown" |
| Data Engineer | `src/preprocess_data.py`, `src/inspect_data.py` | re-run on the raw Kaggle CSV: `train.csv`, `validation.csv`, `test.csv` are rebuilt byte-for-byte identical |
| ML Engineer | `models/team_model.joblib`, `model_settings.json`, `results/*.csv` vs her delivery | byte-identical |
| ML Engineer | `src/train_team_model.py` | byte-identical to her original |
| ML Engineer | Retrained from scratch with her script on the Data Engineer's data | all four results files identical in content; same settings; threshold 0.29; shipped model's probabilities differ from the retrained model by < 1e-11 |
| BI Analyst | `evaluation_analysis.py`, notebook, 10 figures, 18 tables, results section | byte-identical (results section is in `docs/`) |
| BI Analyst | `evaluation_analysis.py` rerun inside this project | all 18 tables identical |
| BI Analyst | Dashboard vs her tables | category tables (4 / 7 / 21 rows), top-20 over-represented words, top-40 / top-20 model terms, 15 high-feedback reviews, problem products (by count and by rate, same IDs and order), actual vs predicted by department, threshold table (0.29 and 0.50 rows), misclassified counts at 0.29 (64 FN, 137 FP): all identical |

Files added by the Application Developer only: `app.py`, `dashboard_core.py`, `charts.py`, `theme.py`, `tests/`, `docs/TEST_REPORT.md`, `.streamlit/config.toml`, `.gitignore`, `.gitattributes`, `run_dashboard.bat`, `run_dashboard.sh`, `check_setup.py`, README, and the dashboard lines added to `requirements.txt` (all teammate pins unchanged).

## C. Browser check (the stand-in `streamlit` module cannot show layout)
Done on the demo recording (4:14, 1080p, captions): `streamlit run app.py` starts with the model online; all six pages open and charts are readable; moving the sidebar threshold from 0.50 to the team-selected 0.29 changes the threshold chip, the metric cards, the comparison table and the charts; Try a Review shows the example buttons, a negative review flagged (P = 97.8%), a positive review recommended (P = 0.1%), a mixed review below the 0.29 threshold (P = 27.2%, label Recommended), and the short-input warning. Numbers read in the captions equal the BI Analyst's report (22,634 reviews, 4,100 not recommended, average rating 4.18; test metrics at 0.50 and 0.29).

Fixed after the recording: the large numbers in the six KPI cards wrapped onto two lines at narrow widths (for example 22,63 / 4); `theme.py` now keeps each number on one line and scales its size with the window width (CSS change; not part of the recording).

## D. Result
Automated checks: 66 / 66 passed. Teammates' files verified unchanged and reproducible (section B). Browser check: section C. Date: 4 Dec 2026.

## E. Setup and sharing update (8 Dec 2026)
Added so that others can run the project without help: a rewritten `run_dashboard.bat`, a new `run_dashboard.sh` (macOS / Linux), `check_setup.py`, `.gitattributes`, and a README section on why the dashboard opens at `localhost` and how to share it (Streamlit Community Cloud, local network). No dashboard code, data, model or result file changed.

| Check | Result |
|---|---|
| `python tests/test_dashboard.py` after the update (Python 3.12.3) | 66 / 66 passed |
| `bash -n run_dashboard.sh` | syntax OK |
| `python check_setup.py` | lists missing packages and files with a fix for each; passes when everything is present |
| Launchers on Windows, macOS and a real Streamlit Community Cloud deployment | **not run** in this update (no Windows, macOS or network access was available); run them once and record the result here |

Note: the README was later rewritten around the published live demo, so the sharing section described above has been replaced. Launcher messages were updated to match.
