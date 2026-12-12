# Team Bysykkel

Business Intelligence, Fall 2026, Chung-Ang University

## Project overview

We forecast how many bikes are picked up at each Oslo City Bike station per hour, with and without weather data.

**Research question:** Can weather data make the demand forecast per station more accurate, so the operator can rebalance bikes better?

**Service:** "Tomorrow's refill plan". Every evening the operations team gets the expected number of pickups in the whole city tomorrow, the 20 stations to refill first, and what the weather changes compared with a normal day.

**Team**

| Name | Role |
|---|---|
| Conrad Pundsnes | Team leader |
| Attal Ahmadjan | Data lead |
| Anja Pedersen | Method lead |
| Aurora Nordseth Fredriksen | Evaluation and demo lead |

## Methodology

- **Data:** all Oslo City Bike trips from April to October 2025 and hourly weather from Oslo Blindern, combined into one table with the number of pickups per station per hour.
- **Split by time:** the models learn from April to August and are tested once on September and October. All settings were chosen on August.
- **Baseline (the old plan):** the average pickups for the same station, weekday and hour.
- **Model A:** a Random Forest that uses the time, the station and recent history, but no weather.
- **Model B:** the same model with temperature, precipitation and wind added. The weather is the only difference between A and B.
- **Measures:** MAE per station and hour (main measure), right stations of 20 (Precision@20), and the error in the city's total pickups per day.

## Key results

Test period September and October 2025:

| | Baseline | Model A (no weather) | Model B (with weather) |
|---|---:|---:|---:|
| MAE | 0.721 | 0.716 | 0.663 |
| MAE, rainy hours | 0.666 | 0.679 | 0.508 |
| Right stations of 20 | 13.3 | 13.6 | 13.4 |
| Error in the city total per day | 970 | 1,026 | 397 |

The weather does not change which stations to refill first, but it makes the forecast of tomorrow's city total much closer. The full results are in `reports/results_table.md`, and the figures are in `results/figures/`.

![Dashboard: Tomorrow's refill plan](results/figures/dashboard_screenshot.png)

## Code and reproducibility

### Setup

You need Python 3.10 or newer.

```bash
git clone https://github.com/ConHolPun/CAU-Business-Intelligence-2026.git
cd "CAU-Business-Intelligence-2026/projects/Team Bysykkel"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

To download the weather data you need a free client ID from https://frost.met.no. Copy `.env.example` to `.env` and add your ID there. The `.env` file is not pushed to GitHub.

### Run the dashboard

The processed data and the predictions are already in the repository, so the dashboard runs without downloading anything:

```bash
streamlit run app/app.py
```

### Run everything from scratch

Run all commands from the `Team Bysykkel` folder.

```bash
python run_all.py
python src/05c_lag_features.py
python src/05d_august_checks.py
python src/06_models_final.py
python src/07_weather_sensitivity.py
python src/08_weather_ablation.py
python src/09_business_numbers.py
python src/10_problem_size.py
python src/11_figures.py
python src/12_results_table.py
python src/13_error_analysis.py
streamlit run app/app.py
```

- `run_all.py` downloads the trip and weather data, checks it and builds the table in `data/processed/`.
- `05c` and `05d` choose the model settings on August. The chosen settings are saved in `results/lag_chosen_settings.json`, so you can skip these two and start at `06`.
- `06` trains the models and makes the test predictions, `07` finds the weather-sensitive stations and `08` runs the weather ablation.
- `09` to `13` make the business numbers, figures, result tables and error analysis.
- `05_models_tune.py` and `05b_compare_models.py` are earlier experiments and do not need to be run.
- With another version of scikit-learn, the HGB robustness check can give slightly different numbers.

All results are saved in `results/` and `reports/`.

## Deliverables

- Proposal: `slides/Team_Bysykkel_Proposal.pdf`
- Presentation: `slides/Team_Bysykkel_Status_Week15.pdf`
- Source code: `run_all.py`, `src/` and `app/`, with the run instructions above
- Demo video: [Tomorrow's refill plan on Google Drive](https://drive.google.com/file/d/1xZbfoGPYhzHw0Fwtv1Uk2WD2IMPmVe2b/view?usp=sharing)
- Final report: `reports/Final_report.pdf`
- Supporting files: data checks in `reports/data_check.md`, environment in `requirements.txt`, figures in `results/figures/` and the experiment log in `reports/experiment_log.md`
- Contributions: the team table above and Table 7 in the final report

## Data and licensing

- Trip data: Oslo City Bike open data, April to October 2025, under the Norwegian Licence for Open Government Data (NLOD 2.0).
- Weather data: hourly weather at Oslo Blindern from The Norwegian Meteorological Institute (MET Norway), Frost API, under CC BY 4.0.
- The raw data is not in the repository. `run_all.py` downloads it. The data checks and cleaning steps are described in `reports/data_check.md`.
- We only use the number of trips per station and hour. No personal data is used.
