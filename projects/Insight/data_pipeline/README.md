# Buzz vs Intent: data pipeline

Data part of Buzz vs Intent, by 딩정 (Data Lead).

Collects YouTube comments on Seoul travel videos and exports the CSV the method code reads:

```
place,lang,published_at,text
Gwangjang Market,en,2026-02-01,"going next month, is it cash only?"
```

The comment data and the API key are not in this repository. The steps below rebuild the data.

## Setup (once)

1. **API key.** In Google Cloud Console: create a project, open *APIs & Services > Library*,
   enable **YouTube Data API v3**, then *Credentials > Create credentials > API key*.
2. Put the key in a file named `.env` in this folder (never commit or share it):
   ```
   YOUTUBE_API_KEY=your-key-here
   ```
3. Install: `pip install -r requirements.txt` (Python 3.9+).

## Run

```bash
python collect.py --estimate                              # how many quota units / days it will take
python collect.py --only "Gwangjang Market"               # small test run first (~400 units)
python collect.py                                          # full run; re-run the next day if it stops
python collect_vi_supplement.py                            # extra Vietnamese search, period-1 videos (35 searches)
python build_dataset.py                                    # clean, detect language, export
python tests/test_offline.py                               # offline test with a fake API, no key needed
python tests/test_vi_supplement.py                         # offline test of the Vietnamese supplement
```

Quota (Google's defaults, quota page updated 2026-11-12): `search.list` has its own limit of
**100 calls a day**; everything else (`videos.list`, `commentThreads.list`, 1 unit per call) shares
**10,000 units a day**. The full run needs 140 searches (35 places x 4 languages), so it takes two quota
days; comments need only about 1,500-3,000 units. Quotas reset at midnight Pacific time = **17:00 Korea
time** in winter (16:00 in summer). `collect.py` stops cleanly at either limit (`--daily-searches`,
`--daily-budget`); every API response is cached in `data/raw/cache`, so running the same command after the
reset continues where it stopped without paying twice.

## Outputs (`data/`)

| File | What it is |
|---|---|
| `comments.csv` | `place, lang, published_at, text`: hand this to the Method role |
| `comments_full.csv` | same rows + comment_id, video_id, pseudonymous author, likes, period, video title, YouTube category (use it to sample the 300 comments for hand-labelling) |
| `summary_place_lang.csv` | comments per place, language and period, whether period 1 has at least 20 (the method's `MIN_COMMENTS`), and `largest_video_share` (how much of the cell comes from its biggest video) |
| `cleaning_log.json` | rows left after each cleaning step, language counts; numbers for the report's data section |

## Design decisions (for the report)

- **Window**: comments from 2024-11-01 to 2026-10-31 (24 months); period 2 starts 2026-01-01.
  The team chose this date because both periods then hold about the same number of comments
  (24,235 and 24,271; in the five project languages 22,803 and 22,736). A place and language cell is used
  when it has at least 20 period-1 comments, the same `MIN_COMMENTS` as the method. Change the window with
  `--start/--end` in `collect.py` and the split with `--split` in `build_dataset.py`.
- **Search**: one `search.list` per place and language (`en, zh, ja, vi`), videos published inside the window,
  up to 50 per search. Search language only finds videos; it is not the comment's language.
- **Vietnamese supplement** (`collect_vi_supplement.py`). This was done with the first settings (period 2 from
  2025-11-01, at least 30 comments). After the main run only 8 places had at least 30
  Vietnamese comments in period 1, below the 10 places the method needs to compare a language's top-10.
  Nearly all Vietnamese comments (963 of 968 in period 1) came from videos the Vietnamese search found, and
  that search, ranked by relevance over 24 months, favoured recent videos (564 of 1,658 results published in
  period 1). So each place gets one more Vietnamese search with the same query, limited to videos published
  in period 1. Title matching, comment window, per-video cap and cleaning are unchanged. Videos it found are
  tagged `<place>|vi-p1` in `data/raw/videos.json`; `videos.before_vi_supplement.json` keeps the state
  before it.
  The `relevanceLanguage=vi` hint does not restrict results to Vietnamese videos: the 386 new videos with
  comments held 24,326 comments, only 143 of them Vietnamese (the rest mostly English and Korean, including
  idol clips). So `build_dataset.py` keeps **only the Vietnamese comments** from videos that only the
  supplement found, so other languages keep the sample the main collection drew. Result: Vietnamese
  places with at least 30 period-1 comments went from 8 to 10 (Gyeongbokgung from 28 to 105, Mangwon Market
  from 28 to 30).
  Other languages are unchanged apart from 4 English comments: their author had posted the same text
  earlier under a supplement video, the duplicate rule kept that earlier copy, and the Vietnamese-only rule
  then dropped it. Places passing per language were the same as before (en 22, ko 15, ja 12, zh 11).
  `--supplement-all-langs` keeps every language instead.
  With the final settings (period 2 from 2026-01-01, at least 20 comments) the cells that pass are
  en 29, ko 25, ja 16, zh 16, vi 11: 97 cells over 34 places, the same as the method's `panel.csv`.
- **Place**: from the video title, matched against all names and aliases in `places.csv` (edit that file to
  add places or aliases). Titles naming two or more places are dropped so each comment has exactly one
  place. A name inside a longer one does not count ("Lotte World Tower" is not also "Lotte World").
- **Off-topic videos**: some titles name a place without being about visiting it (the Squid Game 3 song
  "Dongdaemun", the drama *Itaewon Class*, coverage of the 2022 Itaewon crowd crush, the "Hongdae guy"
  meme, idol shows, games). `build_dataset.py` drops videos whose title matches a rule in
  `exclude_titles.csv` (place, regex, reason); edit that file and re-run `build_dataset.py` (no new API
  calls needed). The removed videos are listed in `cleaning_log.json`. News about a place (e.g. overcharging
  at Gwangjang Market) is kept: it is about the place and carries friction comments.
- **Comments**: top-level comments only (no replies), newest first, at most 2,000 per video
  (`--max-comments-per-video`) so one viral video cannot dominate a place.
- **Cleaning**: duplicate IDs; comments by the video's own channel; empty text; comments with links (spam,
  self-promotion; `--keep-links` to keep); casino spam that spells site names in stylized math-alphabet
  letters ("𝘈G𝐔S𝙏𝑂𝐓𝐎"); comments outside the window; the same author posting the same
  text again. `@handles` in the text are replaced by `@user`; author IDs are stored only as salted hashes.
- **Language** (`lang`, ISO 639-1): per comment, from the text itself. Japanese / Korean / Chinese / Thai by
  script (kana means ja, Hangul means ko, Han without kana means zh); other text by the `lingua` detector, with a rule that
  a comment made mostly of common English words is English (statistical detectors mislabel short informal
  English such as "omg so good"). Comments with fewer than 3 letters or no clear language (emoji-only,
  "ok") are `und` and removed. Malay is reported as Indonesian.
- **Dates**: `published_at` is the comment's posting date in UTC, `YYYY-MM-DD`.
