# Feedback log: requested improvements and their status

Team TripSignal · BI course (Prof. Jason J. Jung) · updated for the Dec 8 progress check

Status: **Done** = in the repository and runnable · **In progress** = started, evidence below · **Next** = planned before the final presentation

## From our project meeting with the professor (Nov 25–27)

| # | Requested improvement | What we changed | Evidence in this repo | Status |
|---|---|---|---|---|
| 1 | Cleaner, more focused dataset | Official YouTube Data API only. Scope cut to English + Japanese and three categories (cafes, clothing, skincare). Duplicate, spam, emoji-only and wrong-language comments removed. No usernames stored. Reddit read by hand (its API closed to new requests on Oct 31, 2026). | `Team_Global_YouTube_Collection.ipynb`, `DATA.md` (9,982 raw → 8,224 clean: 5,874 EN, 2,350 JA), `tools/import_team_csv.py` | Done |
| 2 | A comparison metric and baseline | Baseline = one popularity list for everyone. Time-split test with Precision@5, Recall@5, NDCG@5 and coverage. Plus agreement with the KTO visitor survey and a blind user satisfaction test. | `05_evaluate.py`, satisfaction test mode in `site/index.html` | Done (code) · results after real data |
| 3 | [Add any other point the professor raised] | | | |

## From the Dec 1 review checklist

| Checklist item | What we have | Evidence | Status |
|---|---|---|---|
| Course concept | Recommendation: places ranked per language community, compared with a same-for-everyone list | `04_match_and_score.py` | Done |
| Service scenario | Traveler picks a language and a category → system ranks places from that language's comments → a 3–4 stop route with reasons | `site/index.html` | Done |
| Technical challenge | Matching one place written in Korean, English and Japanese, including brand names without a branch | `places_seed.csv` aliases, `match()` in `04_match_and_score.py` | Done (first version) |
| Reproducible pipeline | Five scripts, standard library only, demo mode without API keys | `README.md` | Done |
| Ranking metrics vs baseline | Precision@K, Recall@K, NDCG@K, held-out later comments | `05_evaluate.py` | Done (code) |
| Expert-based recommendation (Dec 1 lecture) | Comments showing first-hand experience (visited, bought, ate, specific details) get more weight; λ blends plain and experience-weighted ratings; λ chosen on validation data; all λ values reported | `experience_weight()` in `04_match_and_score.py`; `lambda_sensitivity.csv` | Prototype |
| Collaboration evidence | Roles split by pipeline step; GitHub issues and commits per member; Notion board with the professor as observer | GitHub issues, Notion | In progress |

## Who does what

| Member | Owns | Files |
|---|---|---|
| 락바노민에르덴 (leader) | Data gathering and cleaning, Reddit check set | `01_collect_youtube.py`, `02_clean_comments.py`, `queries.csv` |
| 조예진 | Place list, matching, scoring, website, evaluation | `03_build_places.py`, `places_seed.csv`, `04_match_and_score.py`, `05_evaluate.py`, `site/` |
