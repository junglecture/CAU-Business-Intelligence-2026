# Epitech42

Business Intelligence, Fall 2026 · Chung-Ang University

**Steam update impact dashboard**

## Project overview

For five Steam games, how do the number of reviews and the share of positive reviews change after a major update, compared with each game's usual trend?

A producer or community manager at a game studio could use the answer when choosing what to ship next: a big content update or smaller patches. For each game, the dashboard recommends what to ship next and says what to expect, with the tests that show how far the advice can be trusted. It also shows how players reacted to past updates of the five games.

### Data

We use public Steam pages, with no account and no personal data. For each game we collect the monthly count of positive and negative reviews, and the date and title of every announcement. We could not get the text of the reviews.

| Game | Months of data | Reviews | Positive |
| --- | --- | --- | --- |
| Stardew Valley | 130 | 957,967 | 98.1% |
| Terraria | 187 | 1,351,975 | 97.2% |
| Cyberpunk 2077 | 72 | 971,526 | 84.4% |
| No Man's Sky | 124 | 335,391 | 80.5% |
| Helldivers 2 | 34 | 920,252 | 61.2% |

We checked these figures on 17 November 2026. We left Deadlock out because Steam shows no review data for it.

### Method

1. Date each update from its announcement.
2. Label it as a major update, a patch or other, using its title.
3. Compare the months before and after each major update.
4. Compare with a baseline: the game's review trend without an update.
5. Recommend the update type that did better in the past, for this game and across all five, and test the advice on months with no update, against chance and on later updates it never saw.

We check a sample of labels by hand and report the error rate.

### Main results

- After a big update, 70% of the months got more reviews than the trend predicted (median +54%, 61 big update months). After patch months: 42% (median -9%, 55 months).
- Months with no update land above the trend 50% of the time, so the method does not invent rises. The gap between big updates and those months is very unlikely to be luck (p = 0.0005).
- On updates from 2022 on, which the advice never saw, studios that did what it would have said beat the trend 68% of the time, against 39% for the others.
- The share of positive reviews barely moves (median -0.1 points after big updates). Big updates bring players back; they don't change what players think of the game.
- The direction holds, the exact size of the effect does not, so the dashboard gives a range. Details in `docs/recommendation.md`.

### Limits

- The numbers are monthly, so the short effect of a small patch disappears in the month's total.
- A change after an update does not prove the update caused it. Sales, seasons and review bombing also move reviews.
- Only players who write reviews are counted.

## Team

| Member | Role | Main tasks |
| --- | --- | --- |
| Yanis Senovic | Project leader | question, BI decision, Python environment, data description, label check, error analysis, demo video, submission |
| Luc Simon | Developer | data collection and cleaning, labels, baseline, dashboard, slides file |
| Aloys Mangin | Documentation | ETL diagram, final report, contributions record |

## Plan and tasks

| Week | Target date | Goal |
| --- | --- | --- |
| 1 | 23 Nov | pick the games, test and save the data, write the data description |
| 2 | 30 Nov | clean the data, label the updates, build the baseline and the before/after comparison |
| 3 | 7 Dec | build the dashboard, check errors, prepare the slides for the week 15 presentation |
| 4 | 14 Dec | demo video, final report, README, submission |

We track the work as 26 issues in our team repository. Each one has a single owner:

### Yanis

- Week 1: confirm the five games; write the research question and the BI decision on one page; set up the Python environment and the folders; write the data description; ask the professor about the demo format
- Week 2: check a sample of labels by hand and measure the error rate
- Week 3: write the error analysis and the limits; review the slides and rehearse the 7-minute talk (with Aloys)
- Week 4: record the demo video; submit the final package

### Luc

- Week 1: write the collection script; save a dated snapshot of the raw data
- Week 2: clean the data into one monthly table per game; label each update; build the baseline; compute the before/after comparison
- Week 3: build the interactive dashboard; create the presentation file; bonus: search any game by name
- Week 4: write the run instructions and test a clean install; check the code from a fresh clone

### Aloys

- Week 2: draw the data model and ETL diagram
- Week 3: review the slides and rehearse (with Yanis)
- Week 4: write the final report and the contributions record; collect the supporting files

## Code and reproducibility

The pipeline and the dashboard are in this folder. A short video of the dashboard is in `demo/dashboard-demo.mp4`.

### Run it

We use Python 3.14. Run every command inside `projects/Epitech42`.

1. Install:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the pipeline. It reads the latest snapshot in `data/raw/` and rebuilds the tables in `data/processed/` and the figures in `report/figures/`. It needs no internet connection:

```
python src/pipeline.py
```

3. Start the dashboard. It opens in your browser at http://localhost:8501:

```
streamlit run dashboard/app.py
```

On Windows, run `.venv\Scripts\activate` instead of the `source` line. `requirements.txt` pins the versions we tested with, and git ignores the `.venv` folder.

The processed tables are already in the repository, so you can skip step 2 if you only want to look at the dashboard. The pipeline takes about ten seconds. Stop the dashboard with Ctrl+C.

### Get newer data

```
python src/collect.py
python src/pipeline.py
```

`collect.py` downloads the five games from Steam again into a new folder, `data/raw/<today>/`. It never overwrites an older folder. `pipeline.py` uses the most recent folder, or the one you give it: `python src/pipeline.py data/raw/2026-11-17`. Every number in this README comes from the 17 November snapshot, so newer data will give slightly different results.

### Check the labels by hand

`python src/check_labels.py score` compares our hand labels in `data/label_check.csv` with the labels from the rules and prints the error rate. `python src/check_labels.py sample` draws a new sample of 50 announcements, but only after you delete the old file. The results are in `docs/label-check.md`.

| Folder | What goes in it |
| --- | --- |
| `config/` | the list of games and the labelling rules |
| `src/` | collection, cleaning, labelling and comparison code |
| `data/raw/` | dated snapshots of the Steam data |
| `data/processed/` | monthly tables built from a snapshot |
| `dashboard/` | the Streamlit dashboard |
| `docs/` | data description, method, ETL diagram, recommendation and its tests |
| `report/` | figures and the final report |
| `slides/` | the week 15 presentation slides |
| `demo/` | the dashboard demo video |

## Deliverables

- [x] Proposal: this README
- [ ] Source code and run instructions
- [x] Presentation slides (week 15): `slides/`
- [x] Demo video: `demo/dashboard-demo.mp4`
- [ ] Final report, with the contributions record

## Data and licensing

We only use public Steam data, collected without an account. This folder holds no credentials and no personal information.
