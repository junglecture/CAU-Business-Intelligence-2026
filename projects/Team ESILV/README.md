# Team ESILV – What makes hotel guests unhappy?

Business Intelligence, Fall 2026, Chung-Ang University
Nelson Gaume (team leader) · Wael Gazel · Yoran Emmanuel Adjavon · Florian Luximon

## Final deliverables

| Deliverable | File |
| --- | --- |
| Source code | `notebooks/` (01–04, with outputs), `app/app.py` |
| Demo video (72 s) | [`demo/Team_ESILV_demo.mp4`](demo/Team_ESILV_demo.mp4) |
| Dashboard, no installation needed | [`app/hotel_dashboard_team_esilv.html`](app/hotel_dashboard_team_esilv.html): download it and open it in any browser |
| Final report | [`docs/final_report.pdf`](docs/final_report.pdf) |
| Final presentation (Dec 18) | [`docs/final_presentation_slides.pdf`](docs/final_presentation_slides.pdf) |
| Progress update (Dec 8) | [`docs/progress_update_slides_dec8.pdf`](docs/progress_update_slides_dec8.pdf) |
| Proposal | [`docs/proposal_slides.pdf`](docs/proposal_slides.pdf) |
| Results tables | `results/` |
| Contributions | [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) |

## Project overview

A hotel's average score tells the manager *how* unhappy guests are, not *why*. Two hotels at 8.1/10 can have
completely different problems (street noise vs. rude staff), and they need completely different fixes.

We use 515K Booking.com reviews to answer one question for each hotel:
**which three complaint topics should the manager fix first?**

- **User:** hotel general manager / operations team
- **Decision:** where to spend the improvement budget this quarter
- **Output:** a dashboard with each hotel's top 3 issues, how much each one costs on the score, and its trend

## Originality

Most review dashboards count what guests talk about. **We rank problems by what they cost on the score.**
Food is mentioned in 18% of reviews but costs 0.11 points; cleanliness is mentioned in 6% but costs 1.20.
Two more points: the topic model is trained without the keywords, so it finds complaints that never use the obvious
word, and the priorities are tested on the following year, not on the data they come from.

## Service scenario

Sophie (fictional) is the general manager of a 4-star hotel in London. Her hotel is real: the most-reviewed hotel in
our data, 4,789 reviews, 6.83 average.

1. **Open:** before her quarterly plan, she opens the dashboard and selects her hotel.
2. **Read:** top 3 to fix: staff (23% of reviews, −1.12 points), room (28%, −0.84), cleanliness (12%, −1.20).
3. **Decide:** she funds front-desk training and a housekeeping audit first and postpones the breakfast upgrade,
   because food costs almost nothing on the score.
4. **Follow:** next quarter, she checks the trend chart to see if staff complaints go down.

## Method

| Step | What we do | Notebook |
| --- | --- | --- |
| 1. Clean | Remove duplicates and empty reviews ("No Negative"), parse dates, get the hotel country | `01_data_preparation` |
| 2. Detect | Tag each negative review with 8 topics: noise, cleanliness, staff, room, food, price, facilities, location | `02_topic_detection` |
| 3. Weigh | Linear regression of the reviewer score on the topics: points lost per topic | `03_impact_and_priorities` |
| 4. Rank | Priority of a topic for a hotel = share of its reviews mentioning it × points lost | `03_impact_and_priorities` |
| 5. Show | Streamlit dashboard | `app/app.py` |

**Topic detection.** The baseline is a keyword list per topic. Our model is a TF-IDF + logistic regression
classifier per topic, trained on the keyword labels of all reviews **with the keywords removed from the
vocabulary**. The model has to learn the context words of each complaint, so it also finds reviews that never use
the obvious word. Examples of words it learned: *neighbours, earplugs, corridor* (noise), *musty, damp, sewage*
(cleanliness), *lumpy, firm, sofa* (room), *extortionate, worth, considering* (price).

**Expertise weighting (lecture of Dec 1, expert-based recommendation).** Not every review is equally informative.
We give more weight to reviewers who have written more reviews:
`weight = (1 − λ) + λ × expertise`, with expertise in [0, 1] from the log of the reviewer's review count.
λ = 0 is the plain version. λ is chosen on a validation period, never on the test period.

## Data

[515K Hotel Reviews Data in Europe](https://www.kaggle.com/datasets/jiashenliu/515k-hotel-reviews-data-in-europe)
(Kaggle, scraped from Booking.com, data owned by Booking.com). The raw file is **not** in this repository.

| | |
| --- | --- |
| Reviews after cleaning | 515,212 (526 duplicates removed) |
| Hotels / countries | 1,492 / 6 (UK, France, Spain, Netherlands, Austria, Italy) |
| Reviewer nationalities | 227 |
| Period | Aug 2015 – Aug 2017 |
| Reviews with no complaint | 25% |
| Reviews scored 6/10 or less | 10.2% |

## Results

**Points lost per topic** (all reviews, `results/topic_impact.csv`)

| Topic | Share of reviews | Points lost |
| --- | --- | --- |
| Cleanliness | 5.7% | 1.20 |
| Staff | 14.1% | 1.12 |
| Room | 22.3% | 0.84 |
| Noise | 7.0% | 0.61 |
| Price | 12.7% | 0.57 |
| Facilities | 19.1% | 0.41 |
| Location | 7.4% | 0.34 |
| Food | 18.2% | 0.11 |

Food is mentioned often but costs almost nothing; cleanliness is rare but costs the most. This is why ranking by
frequency alone is not enough.

**Do the priorities hold over time?** We rank each hotel's topics with reviews before 2017, then check them against
the topics of its bad reviews (≤ 6/10) in 2017. Precision@3 = how many of our top 3 are in the real top 3.
446 hotels with at least 10 bad reviews in 2017.

| Method | Precision@3 (test, 2017) |
| --- | --- |
| Popularity: same global top 3 for every hotel | 0.540 |
| Keyword frequency (baseline from our proposal) | 0.626 |
| Model frequency, no impact | 0.626 |
| **Frequency × impact, λ = 0.25 (chosen on validation)** | **0.677** |
| Frequency × impact, λ = 0 (no expertise weighting) | 0.678 |

**Ablation on λ** (validation: rank before July 2016, check on July–Dec 2016): 0.670 (λ=0), 0.674 (0.25),
0.674 (0.5), 0.673 (0.75), 0.672 (1.0). The expertise weighting does not change the result in a meaningful way.
Our reading: on Booking.com most people write very few reviews (median 3), so review count is a weak signal of
expertise. The gain comes from weighting topics by their impact on the score.

**Can the topics predict a bad review?** Logistic regression trained before 2017, tested on 2017:
AUC 0.759 with keyword topics, 0.769 with model topics (`results/eval_auc.csv`).

**Topic detection quality** on 300 random reviews (`notebooks/04_label_evaluation`, `results/eval_labels_*.csv`).
The 300 labels were produced with an AI assistant (Claude) from the topic definitions; a team member re-labelled
50 of them by hand, without seeing the AI labels, to check them: 96% of topic decisions agree, Cohen's kappa
between 0.80 (facilities) and 1.00 (noise, location), 0.90 on average (`results/eval_label_check.csv`).

| | Keywords | Model |
| --- | --- | --- |
| Macro precision | 0.785 | 0.769 |
| Macro recall | 0.763 | **0.812** |
| Macro F1 | 0.767 | **0.784** |
| Micro F1 | 0.750 | **0.774** |

The model finds more complaints (recall +5 points) for a small loss in precision. The biggest gains are on room
(F1 0.66 → 0.73), staff (0.77 → 0.80) and facilities (0.70 → 0.74), where people describe the problem without the
obvious keyword. Location stays the weakest topic (F1 0.65).

**Can a manager use it?** We built a user test on a web version of the dashboard: 3 tasks (find a hotel's first
issue and its cost, read the trend, choose between a frequency ranking and our ranking shown in random order) and
five 1–5 ratings, with answers and task times recorded. It was designed for 5 people in moderated sessions but was
**not run before the submission**, so no user-test results are reported.

## How to run

On Kaggle (easiest, no download): create a notebook, attach the dataset above, upload the notebooks and run
`01` → `02` → `03` in order.

Locally (Python 3.10+):

```bash
pip install -r requirements.txt
export HOTEL_REVIEWS_CSV=/path/to/Hotel_Reviews.csv
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 01_data_preparation.ipynb 02_topic_detection.ipynb 03_impact_and_priorities.ipynb
```

Outputs are written to `notebooks/results/`. The run takes about 5 minutes on a laptop.
The results used in this README are already in `results/`.

Dashboard:

- Easiest: download `app/hotel_dashboard_team_esilv.html` and open it in a browser (data included, works offline).
- Streamlit version:

```bash
streamlit run app/app.py
```

## Repository content

```
app/app.py          Streamlit dashboard (reads results/)
app/hotel_dashboard_team_esilv.html   same dashboard as one HTML file (data included)
demo/               demo video
data/               ids of the 300 sampled reviews and their topic labels
docs/               proposal, progress and final slides, final report (PDF)
notebooks/          01 data, 02 topics, 03 impact/priorities/evaluation, 04 label evaluation (with outputs)
results/            all tables used in the report and the dashboard
```

## Limitations

- English reviews only, luxury hotels only, one platform, 2015–2017.
- The test labels come from an AI assistant, checked by a human on 50 reviews only.
- The topic model learns from keyword labels, so it inherits some of their mistakes.
- Points lost per topic are an association, not a causal effect.
- Nationality is shown as a market view, not as a cultural profile.
- The user test was designed but not run before the submission.

## AI use

We used Claude (Anthropic) to help write and debug code and documentation, and to produce the 300 test labels
(checked by hand on 50 reviews, see above). Every result in this README comes from the notebooks in this folder.
