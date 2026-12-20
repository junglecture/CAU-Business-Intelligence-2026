# Team Global — TripSignal: Seoul place recommendations by language

Business Intelligence
Team: 락바노민에르덴 (data collection, cleaning, evaluation) · 조예진 (place list, scoring, creating the UI for website)

## Project overview

Foreign visitors ccoming to Seoul often don't know where to go, and most travel guides show every visitor the same famous places. Finding a place on Korean map apps is also hard without its Korean name.

**TripSignal** recommends cafes, clothing stores and skincare shops in Seoul **based on what people who speak the visitor's language actually recommend** in YouTube travel comments. A visitor picks a language (English or Japanese) and a category, and gets a 3–4 stop route. Each stop shows its Korean name to search and a one-tap Naver Map link.

**BI question:** should a Seoul tourism promoter feature *different* places for each language community instead of one translated list?

| BI element | This project |
|---|---|
| Data | 8,224 cleaned YouTube comments (English and Japanese) |
| Insight | Each language community prefers different places |
| Decision-maker | A tourism promoter or tour operator choosing which places to feature on each language page |
| Action | Feature language-specific places instead of one shared list |
| Measurement | Ranking metrics against a one-list-for-everyone baseline, plus a blind user satisfaction test |

## Methodology

1. **Collect** (`Team_Global_YouTube_Collection_2.ipynb`): official YouTube Data API v3 only; 26 searches in English and Japanese about Seoul cafes, clothing, skincare and general travel (videos since Jan 2024). Hand-picked videos can be added with `pipeline/01_collect_youtube.py --videos`.
2. **Clean**: removed Korean, Chinese, emoji-only, very short and duplicate comments; detected each comment's language. No usernames are stored.
3. **Place list** (`pipeline/places_seed.csv`): 41 places, 16 cafes, 13 clothing and 12 skincare, with English, Japanese and Korean names and spelling variants. 25 are shops and 16 are neighborhoods, because commenters mostly name neighborhoods.
4. **Match and score** (`pipeline/04_match_and_score.py`): find place names in each comment, score sentiment with English and Japanese word lists, then rank places per language:
   **score = share of mentions × positive rate**, where positive rate = (positive + 1) / (positive + negative + 2).
   *Expert-based extension (Dec 1 lecture):* comments that show first-hand experience ("we went", 「行ってきました」) or specific details can count more, blended with weight λ.
5. **Routes and website** (`pipeline/site/`): top places per language and category, ordered into a route by distance. A static website with a language and category picker, a Korean name and Naver Map link for each stop, a comparison with the general list, and a built-in blind A/B satisfaction test.
6. **Evaluate** (`pipeline/05_evaluate.py`): older comments (before 10 Aug 2026) build the rankings; newer comments are the test set. Compared against a popularity baseline (one list for everyone) using Precision@5, Recall@5, NDCG@5 and coverage. λ is chosen on a validation slice, and all values are reported.

## Key results

**Data**

| Stage | Count |
|---|---|
| Videos | 242 |
| Raw comments | 9,982 |
| Clean comments | 8,224 (5,874 English, 2,350 Japanese) |
| Comments that name one of our places | 332, giving 366 place mentions (142 English, 224 Japanese) |

Only about **4%** of clean comments (332 of 8,224) name a usable place; most react to the video itself. Japanese comments name places far more often (224 mentions from 2,350 comments) than English ones (142 from 5,874).

**Language communities prefer different places**

| Category | English speakers | Japanese speakers |
|---|---|---|
| Cafes | Seongsu-dong, Onion Anguk | Anguk, London Bagel Museum, Bukchon, Ikseon-dong |
| Clothing | Seongsu-dong, Haus Dosan, Myeongdong, Hongdae | Dongdaemun, Myeongdong, Hongdae, Seongsu-dong |
| Skincare | Olive Young Myeongdong, Daiso Myeongdong, Olive Young Seongsu | Olive Young Myeongdong, Daiso Myeongdong, Sulwhasoo Flagship, Olive Young Seongsu |

**Evaluation** (273 training and 93 test mentions; a place counts as relevant with at least 1 positive test mention)

| Ranking | Precision@5 | Recall@5 | NDCG@5 | Coverage |
|---|---|---|---|---|
| Popularity (baseline) | 0.467 | 0.751 | 0.821 | 0.37 |
| General list (pooled score) | 0.500 | 0.784 | 0.838 | 0.37 |
| **Language-aware (ours)** | 0.467 | 0.729 | **0.858** | **0.49** |
| Language-aware + experience (λ = 0) | 0.467 | 0.729 | 0.858 | 0.49 |

Our ranking puts the most-praised places higher (best NDCG@5) and recommends a wider range of places (coverage 0.49 vs 0.37). It doesn't beat the pooled general list on Precision or Recall. With only 93 test mentions, **these results are an early sign, not proof**. The validation set chose λ = 0, so experience weighting showed no benefit yet. Higher λ looked better on the test set, but choosing λ from the test set would be cheating, so we report it only as sensitivity.

**Limitations:** small number of place mentions; word-list sentiment finds very few negative comments (9 of 366); language is not nationality; place coordinates are approximate; the satisfaction test has been built but not yet run with users.

## Repository contents

```
projects/Global/
├── README.md                              this file
├── DATA.md                                dataset summary and why comments are not published
├── requirements.txt                       packages for the notebooks
├── Team_Global_YouTube_Collection_2.ipynb YouTube collection and cleaning (notebook)
├── Team_Global_Reddit_Collection.ipynb    Reddit check set (API access was not granted)
├── pipeline/                              scoring, evaluation and website (Python scripts)
│   ├── README.md                          detailed step-by-step instructions
│   ├── 01_collect_youtube.py … 05_evaluate.py
│   ├── places_seed.csv, queries.csv, videos_to_add.csv, config.py
│   ├── tools/
│   └── site/                              the website (index.html + data.json)
└── docs/
    ├── TeamGlobal BI Proposal.pdf
    ├── Team Global Progress Presentation.pdf
    └── Team Global Final Report.pdf
    └── Team Global Final Presentation.pdf
```

## How to run

**Requirements:** Python 3.9 or newer.
- The `pipeline/` scripts use only Python's standard library.
- The notebooks need `pip install -r requirements.txt` (pandas, requests).
- Better sentiment is optional: `pip install transformers torch`, then run step 4 with `--model`.
- A YouTube Data API v3 key is needed only for collecting new comments.

**See the website now:** open `pipeline/site/index.html` in a browser. No install is needed.

**Try the whole pipeline without an API key** (generated sample data), from the `pipeline/` folder:

```bash
# Windows PowerShell: $env:TRIPSIGNAL_DATA="demo_data"   (and $env:PYTHONUTF8="1")
export TRIPSIGNAL_DATA=demo_data
python tools/make_demo_comments.py
python 02_clean_comments.py
python 03_build_places.py
python 04_match_and_score.py --demo
python 05_evaluate.py
python tools/embed_data.py
```

**Rebuild with real data:**
1. Run `Team_Global_YouTube_Collection_2.ipynb` with your own API key to produce `youtube_comments_clean.csv` (see DATA.md).
2. From `pipeline/`:

```bash
python tools/import_team_csv.py path/to/youtube_comments_clean.csv
python 03_build_places.py
python 04_match_and_score.py --no-quotes
python 05_evaluate.py --min-rel 1
python tools/embed_data.py
```

To add hand-picked videos, see `pipeline/README.md` (section 2c). API keys are read from environment variables (`YT_API_KEY`) and are never stored in files.

## Data and licensing

Comment text is **not** included in this repository: it was written by YouTube users, and the YouTube API terms do not allow republishing it. The website shows only place names, scores and counts (built with `--no-quotes`). See `DATA.md`.

## Links

- Demo video: https://youtu.be/9dK6ubdzGXw
- Live website: [open `pipeline/site/index.html`]
- Final report: `docs/Team Global Final Report.pdf`
