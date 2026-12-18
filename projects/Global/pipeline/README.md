# TripSignal data kit

Seoul cafés, clothing and skincare routes for English and Japanese speakers, built from YouTube travel comments.

Everything here uses only Python's standard library (Python 3.9 or newer). Nothing needs installing.

```
01_collect_youtube.py   collect comments            (락바노민에르덴)
02_clean_comments.py    clean + detect language     (락바노민에르덴)
03_build_places.py      place list (+ TourAPI)      (조예진)
04_match_and_score.py   match, sentiment, routes    (조예진)
05_evaluate.py          ranking metrics vs baseline (조예진)
FEEDBACK.md             requested improvements and their status
places_seed.csv         starter list: 30 places, EN/JA/KO names and aliases
queries.csv             24 YouTube searches (12 EN, 12 JA)
videos_to_add.csv       hand-picked video links to collect (link, lang, category)
site/index.html         the website (reads site/data.json)
tools/make_demo_comments.py   synthetic comments for the mock demo
tools/embed_data.py           puts data.json inside index.html (single-file version)
tools/import_team_csv.py      loads the team notebook's youtube_comments_clean.csv
tools/find_new_places.py      frequent names not yet in the place list
```

## 1. Get the API keys (15 minutes, do this first)

**YouTube Data API v3**
1. Go to console.cloud.google.com and create a project ("TripSignal").
2. APIs & Services → Library → search "YouTube Data API v3" → Enable.
3. APIs & Services → Credentials → Create credentials → API key. Restrict it to YouTube Data API v3.

**TourAPI (Korea Tourism Organization, data.go.kr)**
1. Log in to data.go.kr and apply (활용신청) for both:
   - 한국관광공사_영문 관광정보서비스_GW (EngService2)
   - 한국관광공사_일문 관광정보서비스_GW (JpnService2)
2. Development accounts are usually approved automatically. It can take an hour before the key works.
3. Use the **Decoding** key (일반 인증키 Decoding).

Put the keys in your terminal session (never in the code or on GitHub):

```bash
export YT_API_KEY="your-youtube-key"
export TOUR_API_KEY="your-tourapi-decoding-key"
```
Windows PowerShell: `$env:YT_API_KEY="..."`, and run `$env:PYTHONUTF8="1"` in every new terminal so Japanese text doesn't crash Python on Korean Windows.

## 2. Collect and clean (락바노민에르덴)

```bash
python 01_collect_youtube.py --max-queries 2   # quick test: should print videos and comment counts
python 01_collect_youtube.py                   # full run, safe to stop and re-run
python 02_clean_comments.py                    # prints the cleaning report
```

- Search has a limit of about 100 calls a day; the 24 queries use 24. Comments are cheap (1 unit per 100 comments).
- Re-running skips videos already collected, so you can add queries to `queries.csv` later.
- Target: about 10,000 clean comments per language. If one category is thin, add 2–3 more queries for it.
- `data/clean/cleaning_report.txt` has the numbers for the slides (kept, removed, per language).
- Hand-off to 조예진: `data/clean/comments_clean.csv` (first batch by the end of Week 2).

## 2b. Or: use the team's collected dataset (skip steps 1–2)

The team notebook (`projects/Global/Team_Global_YouTube_Collection.ipynb` in the class repository) already
collected and cleaned 8,224 comments (5,874 English, 2,350 Japanese). The CSV is not on GitHub (YouTube terms),
so get `youtube_comments_clean.csv` from 락바노민에르덴 and run:

```powershell
$env:PYTHONUTF8="1"
python tools/import_team_csv.py "C:\path\to\youtube_comments_clean.csv"
python tools/find_new_places.py      # names people mention that aren't in places_seed.csv yet
```

Then continue with step 3. The notebook's "general" category (Seoul travel vlogs) is kept: shop mentions in
those comments still count.

## 2c. Add more videos to the team dataset

1. Put the videos you picked in `videos_to_add.csv` (open it in VS Code or Excel), one per row:
   ```
   link,lang,category
   https://www.youtube.com/watch?v=XXXXXXXXXXX,en,cafe
   https://youtu.be/XXXXXXXXXXX,ja,skincare
   ```
   - `lang`: `en` or `ja` (the language of the comments you expect)
   - `category`: `cafe`, `clothing`, `skincare` or `general`
   - Any link form works: watch, youtu.be, shorts, or the bare 11-character ID.
2. Collect, clean, then add the team's comments on top:
   ```powershell
   $env:PYTHONUTF8="1"
   $env:YT_API_KEY="your-youtube-key"
   python 01_collect_youtube.py --videos videos_to_add.csv --skip-team "C:\path\to\youtube_comments_clean.csv"
   python 02_clean_comments.py
   python tools/import_team_csv.py "C:\path\to\youtube_comments_clean.csv" --append
   ```
   `--skip-team` avoids collecting a video the team already has; `--append` merges and drops duplicates.
3. Continue with step 3 below (places, scoring, evaluation, website).

Each video costs about 1 quota unit per 100 comments, so even 50 videos with 500 comments each use only ~250 of the 10,000 daily units.

## 3. Place list (조예진)

```bash
python 03_build_places.py --tourapi    # downloads English/Japanese TourAPI listings for Seoul
```

1. Open `data/out/tourapi_candidates.csv`. Copy useful cafés and shops into `places_seed.csv`.
2. Grow the list to about 15–20 places per category. Skincare and clothing shops are mostly not in TourAPI, so add them by hand.
3. **Check coordinates.** The starter coordinates are approximate (`coords_checked = no`). Look each place up on Naver or Kakao Map, fix `lat` / `lon`, and set `coords_checked = yes`.
4. Add the spellings people actually use to `aliases` (separated by `|`), for example `olive young myeongdong|オリーブヤング明洞|올리브영 명동`.
   - Brand names without a branch (e.g., "Olive Young") go in `brand_aliases` on the flagship row. The script assigns them to the branch whose area is named in the same comment, otherwise to the flagship.
   - `kind = area` rows (e.g., Myeongdong) only count in comments from that category's videos, and not when a shop in the same area is also named.

## 4. Score and build the website (조예진)

```bash
python 03_build_places.py          # re-merge after editing places_seed.csv
python 04_match_and_score.py
python tools/embed_data.py         # optional: single-file version of the site
```

Outputs in `data/out/`:
- `mentions.csv`: every (comment, place) match
- `place_scores.csv`: mentions, positive rate, score and lift per language, plus the general list
- `label_sample.csv`: 100 random matches per language. Fill in the two empty columns by hand; that is the 200-comment quality check (target ≥ 0.80).

For better sentiment than the built-in word lists: `pip install transformers torch`, then `python 04_match_and_score.py --model`.

## 5. Evaluate (조예진)

```bash
python 05_evaluate.py
```

- Splits mentions by date: older comments score the places, newer comments are the test set.
- Compares four rankings: popularity (one list for everyone), the general list, language-aware, and language-aware + experience weighting.
- Reports Precision@5, Recall@5, NDCG@5 and coverage, and every λ value (0 to 1) for the experience weighting.
- λ is chosen on a validation slice of the older comments, never on the test set. Put the chosen value in `config.py` (`LAMBDA`) and re-run step 4.

**Experience weighting (expert-based recommendation, Dec 1 lecture).** We don't store who wrote a comment, so expertise is judged per comment: first-hand experience ("we went", "行ってきました") +0.5, specific detail (price, item) +0.2, 5+ likes +0.1, on a 0.2 base. "I want to go" counts as curiosity, not experience.

## 6. Look at the site

```bash
cd site
python -m http.server 8000         # then open http://localhost:8000
```
(Opening `index.html` by double-click also works, using the data embedded by `tools/embed_data.py`.)

**Put the project on GitHub (Windows):**
1. Install Git for Windows (git-scm.com), then in VS Code's terminal:
   ```powershell
   git init
   git add .
   git commit -m "TripSignal pipeline, demo site and evaluation"
   ```
2. On github.com create an empty repository called `tripsignal` and copy the commands it shows under "push an existing repository" (`git remote add origin ...` and `git push -u origin main`).
3. `.gitignore` already keeps `data/` and `demo_data/` (raw comments) out of GitHub.
4. For a live demo link: Settings → Pages → deploy from branch `main`, folder `/ (root)`, then open `https://<your-username>.github.io/tripsignal/site/`.
5. Each member commits their own files and opens GitHub issues for tasks, so contributions are visible.

The site has a **Satisfaction test** button for the user study. It shows both routes as A and B in random order, saves ratings in that browser, and copies all answers as CSV.

## Mock demo (no API keys needed)

```bash
export TRIPSIGNAL_DATA=demo_data
python tools/make_demo_comments.py
python 02_clean_comments.py
python 03_build_places.py
python 04_match_and_score.py --demo
python 05_evaluate.py
python tools/embed_data.py
unset TRIPSIGNAL_DATA
```
This runs the real pipeline on generated comments. The demo evaluation numbers mean nothing: the generator itself gives each language different favourites, so the language-aware ranking wins by construction. The site shows a "Demo data" bar whenever `data.json` was made with `--demo`. The demo preferences are invented, so never present them as findings.

## Data rules
- No usernames are stored. Only comment text, time, likes and IDs.
- Keep `data/` out of GitHub. Delete raw comments after the project, following YouTube's API terms.
- Reddit: read about 30 threads by hand. Reddit stopped accepting new API access requests on Oct 31, 2026.
