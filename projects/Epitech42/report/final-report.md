# Do big updates bring players back? Steam update impact dashboard

Final report · Team Epitech42 · Business Intelligence, Fall 2026 · Chung-Ang University

Yanis Senovic (project leader) · Luc Simon (developer) · Aloys Mangin (documentation)

All numbers in this report come from the snapshot of 17 November 2026 and the files in this folder. Each section says which file holds the details.

## 1. Problem

A game studio that keeps a game alive after launch has to choose, again and again, what to ship next: one big content update, or a run of smaller patches. A big update costs months of work. The people who make that call, a producer or a community manager, rarely have a clear picture of how players reacted to past updates, because review counts move all the time for other reasons: sales, holidays, the age of the game.

Our research question:

> For five Steam games, how do the number of reviews and the share of positive reviews change around major updates, compared with each game's usual trend?

The BI decision it supports: for a given game, ship a big content update or patches only. The dashboard recommends one of the two for each game, says what change in reviews to expect and how wide the usual range is, and shows the tests that tell how far the advice can be trusted. The final call stays with the studio: the advice covers player reaction, not cost or the roadmap (`docs/research-question.md`).

We decided in advance what would count as an answer:

- Volume and positive share both above the trend after major updates, and more often than after patch months: big updates look worth it for how players react.
- Only volume above the trend: big updates bring players back, but they don't change what players think of the game.
- Nothing moves: the choice has to rest on something else, such as cost or the roadmap.

## 2. Data

Details in `docs/data-description.md`.

### Sources

Two public Steam endpoints, with no account and no API key:

| What | Endpoint | Notes |
| --- | --- | --- |
| Reviews by month | `store.steampowered.com/appreviewhistogram/<appid>` | Positive and negative review counts for every month since release. Steam does not document it. |
| Game announcements | `api.steampowered.com/ISteamNews/GetNewsForApp/v2/` | The `steam_community_announcements` feed, which is what the developers post themselves. 100 posts per call, so we page back with `enddate`. |

A third endpoint, the store search, is only used by the dashboard when someone looks up a game outside our five.

From the reviews we keep, for each month, the number of positive and negative reviews. From the announcements we keep the id, date, title and link of each post. We drop everything else, including the post text and author names. We collect nothing about players.

### The five games

| Game | App id | Review months | Complete months | Reviews | Positive | Posts after removing duplicates |
| --- | --- | --- | --- | --- | --- | --- |
| Terraria | 105600 | May 2011 to Nov 2026 | 186 | 1,351,975 | 97.2% | 134 |
| Cyberpunk 2077 | 1091500 | Dec 2020 to Nov 2026 | 71 | 971,526 | 84.4% | 121 |
| No Man's Sky | 275850 | Aug 2016 to Nov 2026 | 123 | 335,391 | 80.5% | 131 |
| Stardew Valley | 413150 | Feb 2016 to Nov 2026 | 129 | 957,967 | 98.1% | 59 |
| Helldivers 2 | 553850 | Feb 2024 to Nov 2026 | 33 | 920,252 | 61.2% | 171 |

We picked games with many reviews and years of updates, so that each one has enough months to draw a trend. They also differ: Stardew Valley is at 98.1% positive, Helldivers 2 at 61.2%. We wanted Deadlock too, but its review histogram comes back empty.

### Snapshot

`src/collect.py` saved all the raw data on 17 November 2026 at 09:15 UTC in `data/raw/2026-11-17/`, one JSON file per game. It never overwrites an older folder. Steam keeps changing: a few hours earlier the same day, the totals were 5 to 81 reviews lower per game. With a dated snapshot, anyone can rerun the analysis and get the same numbers.

### Known gaps

- No review text. The page that serves it redirected to the Steam home page for every game we tried, so we only work with counts.
- Counts are monthly. A patch released on the 28th lands in a month where most reviews came before it.
- The month of collection is not over, so the analysis leaves it out.
- Announcements do not cover the whole life of every game. Terraria's posts start in February 2014, three years after its first reviews, with none between April 2017 and April 2019. Stardew Valley has only two posts after December 2024.
- Steam returns some posts twice, with different ids but the same title on the same day. We keep one of each.

## 3. Method

The pipeline is a chain of small Python programs: extract, transform, load. `docs/etl-diagram.md` draws it, with the data model. `python src/pipeline.py` runs every step on the latest snapshot. Details in `docs/method.md` and `docs/recommendation.md`.

### 3.1 Clean (`src/clean.py`)

Reviews are grouped by calendar month (UTC). We add the total and the share of positive reviews, and mark the current month as incomplete. Each announcement gets its month, and duplicate posts (same title, same day) are removed. Result: one table per game, one row per month (`data/processed/monthly_<appid>.csv`).

### 3.2 Label each announcement (`src/labels.py`)

Steam does not say which post is an update, so every post gets one label from its title:

- `major`: a content update that is out, such as "1.4 Content Update -- Now Available!"
- `patch`: a fix or a small version step, such as "Hotfix 1.12"
- `other`: everything else (teasers, sales, merchandise, events, blog posts)

The rules are regular expressions tried in order; the first one that matches wins. They sit in `config/label_rules.json`, each with a `why` field, so anyone can read and change them without touching the code.

### 3.3 Compare each update with the trend (`src/impact.py`)

Looking at the month after an update tells little by itself, because review counts move anyway. So for each month with a major update, or with a patch but no major update, we:

1. take the 6 complete months before it,
2. fit a straight line through them, one for the share of positive reviews and one for the log of the review count,
3. extend the line over the update month and the 2 months after,
4. measure how far the real numbers land from the line.

That line is the game's usual trend. To judge whether a gap is large, we compute the same gap for every month of the game with no major update. A gap counts as "unusual" when it is at least twice the standard deviation of those ordinary months. Patch-only months serve as a comparison group: if reviews rose just as often after patches, big updates would not be special.

### 3.4 Recommend what to ship next (`src/recommend.py`)

Every complete month of every game is compared with its own trend in the same way, and classed as a big update month, a patch-only month or a month with no update (`data/processed/months.csv`). For a game and an update type, the expected gap is

```
expected = (1 - λ) × median of the game's own past updates + λ × median of the past updates of all five games
```

The recommended update is the type with the higher expected gap. The dashboard also shows the middle half of past results as a range, and the expected change in the share of positive reviews as a guardrail. λ was chosen on the updates of 2019 to 2021 only, among 0, 0.25, 0.5, 0.75 and 1; the smallest error there was for λ = 0.5. A game with no past update of a type, such as a game found with the search page, falls back on all five games.

### 3.5 Test the advice

Five checks, all computed by `src/recommend.py` and written to `data/processed/validation.json`:

1. **Placebo**: run the same method on months with no update. If it were biased, those months would also land above the trend.
2. **Chance**: shuffle the update types inside each game 2,000 times and count how often the gap is as large as the real one.
3. **Updates the tool has never seen**: replay history from January 2022, using only the updates that were already over at each point.
4. **A game the tool has never seen**: hide each game in turn and predict it from the other four.
5. **Sales and overlapping updates**: compare big updates released in a Steam sale month with the others, and keep only big updates with no other big update nearby.

### 3.6 Check the labels by hand (`src/check_labels.py`)

We drew 50 announcements, 10 per game, with a fixed random seed. For each one we opened the post on Steam, wrote the real label by hand, and compared it with the rules (`docs/label-check.md`).

### 3.7 Dashboard (`dashboard/app.py`)

A Streamlit app with six pages: Overview, What to ship next, Update history, How reliable, Any Steam game, For developers. It reads the saved tables, so it works offline, except the "Any Steam game" page, which fetches a game from Steam and runs the same pipeline on it.

## 4. Results

### 4.1 Reviews after an update

| | Months compared | Above the trend | Median gap |
| --- | --- | --- | --- |
| Big update | 61 | 70% (43 of 61) | +54% |
| Patch only | 55 | 42% (23 of 55) | -9% |
| No update (placebo) | 386 | 50% | -0.2% |

Months with no update land above the trend half of the time, so the method does not invent rises. Big updates are clearly above that; patch-only months are slightly below.

The share of positive reviews barely moves: a median of -0.1 points after big updates and -0.5 after patches. It goes up after 29 of the 61 big update months, about half of them.

Few single updates pass the "unusual" bar. Review counts swing a lot from month to month, so one update rarely stands out on its own. The pattern only shows when updates are pooled.

### 4.2 Is it luck?

Shuffling the update types inside each game 2,000 times: big update against no update, p = 0.0005; big update against patches, p = 0.002. Shuffling inside each game stops No Man's Sky, which has 35 of the 61 big updates, from deciding alone. Nearby updates share months, so the true p values are somewhat larger.

### 4.3 Sales and overlapping updates

Big updates released in a Steam sale month (January, June, July, December) beat the trend 71% of the time, against 70% in other months, so sale months do not explain the result. The 20 big updates with no other big update nearby beat the trend 85% of the time, with a median of +105%.

### 4.4 The advice on updates it had never seen

For the 70 updates from January 2022 on, the tool only used the updates that were over before each one:

| | Updates | Above the trend | Median gap |
| --- | --- | --- | --- |
| The studio did what the tool would have advised | 37 | 68% | +34% |
| The studio did the opposite | 33 | 39% | -12% |

The direction holds. The size is much harder to predict:

| Version | Error of the tool | Error of the trend alone | Right direction | Inside the range |
| --- | --- | --- | --- | --- |
| The tool (λ = 0.5) | 0.298 | 0.280 | 51% | 51% |
| Own game only (λ = 0) | 0.357 | 0.280 | 47% | 44% |
| All games only (λ = 1) | 0.269 | 0.280 | 63% | 61% |
| Big updates only (λ = 0.5) | 0.237 | 0.273 | 74% | 52% |
| Patches only (λ = 0.5) | 0.347 | 0.285 | 33% | 51% |

The error is the mean absolute gap between predicted and real, in log10. The tool beats the trend alone on big updates, not on patches, and not overall. The range holds the real result about half the time, as intended. λ = 1 did better than the λ chosen on 2019 to 2021; we report that rather than change λ after seeing the test.

### 4.5 A game it had never seen

Predicting each game from the other four, the tool beat the trend alone for Cyberpunk 2077 (0.286 against 0.318), Stardew Valley (0.372 against 0.402) and Terraria (0.305 against 0.375), and did slightly worse for Helldivers 2 and No Man's Sky. It got the direction right for 56% to 86% of the updates, depending on the game.

### 4.6 Label quality

The rules got 44 of the 50 hand-checked posts right: an error rate of 12%, or 16% if two close calls went the other way.

| By hand ↓ / by the rules → | major | other | patch |
| --- | --- | --- | --- |
| major | 9 | 2 | 1 |
| other | 0 | 24 | 0 |
| patch | 0 | 3 | 11 |

All six mistakes go the same way: each is a real release the rules did not recognise. All 9 posts the rules called `major` really were major updates, but the rules missed 3 of the 12 major updates in the sample.

## 5. Discussion

Our result matches the second case we set in advance: **big updates bring players back, but they don't change what players think of the game.** Review volume rises above the trend after most big updates, much more often than after patches or months with no update, while the share of positive reviews stays where it was.

For a producer, that means a big update is a way to get attention and bring players back, for example before a busy season. It is not a way to raise the game's score. A studio that wants a better score needs something other than the size of the update.

The tests change how the advice should be read. The direction is robust: it holds against the placebo, against chance, and on later updates the tool never saw (68% against 39%). The size of the effect is not: on later updates the tool does not beat the plain trend overall, and does worse on patches. That is why the dashboard gives a range instead of a single number, and why the "How reliable" page shows every test, including the ones marked as limits.

The label errors most likely work against our result rather than for it (`report/error-analysis.md`). A missed big update counts as an ordinary month, which raises the bar for "unusual". If it falls just before another update, it bends that update's trend upward. And a big update labelled as a patch lifts the patch group. All three make big updates look weaker compared with patches.

## 6. Limitations

Details in `report/error-analysis.md`.

- **Link, not cause.** Studios choose when to release, and often put the game on sale with a big update. Our data has no price history, and comparing with a trend is not a controlled test. We can say reviews rose after big updates more often than after patches. We cannot say the updates caused the rise.
- **One point per month.** Two updates in the same month cannot be told apart, and short effects disappear in the monthly total. Of the 61 big update months, only 20 have no other big update in the nine months around them, so the windows overlap and the months are not independent.
- **Seasons.** A straight line through six months does not know about holidays. The course's seasonal-naive baseline (the value of the same month the year before) could serve as a second reference.
- **Review bombing.** Helldivers 2 had one in May 2024, over a PlayStation Network account requirement. Its share of positive reviews is so jumpy that the gap to its trend has a spread of 27 points even in ordinary months. We did not check whether Steam's monthly counts include reviews it marks as off-topic.
- **Who is counted.** Only players who write a review. More reviews means more attention, not a count of players. Steam's player count API has no history, so we could not check against real player numbers.
- **Labels.** 12% error on a sample of 50 with only 12 major updates. Helldivers 2 has the weakest labels: its studio often ships big content under a patch number, so only 4 of its posts are labelled major. We saw the rule labels while labelling by hand, which could have pulled close calls toward the rules.
- **Five hits.** The results say nothing about small games, new games or games with no update history.
- **An undocumented source.** The monthly review counts come from a Steam page with no documentation. Steam can change or remove it at any time; the snapshot protects this analysis, not a tool used day to day.

**Next steps:** mark the sale months to separate sales from updates; add the seasonal-naive baseline; fix the Helldivers 2 labels and rerun with corrected labels; analyse review text if it becomes available.

## 7. Use of AI tools

We used Claude (Anthropic) to help us write the documents of this project and to help us write the code. The research question, the choice of games, the method and the conclusions are ours. The team read, ran and checked everything before adding it to the repository.

## 8. References

1. Steam review histogram: `https://store.steampowered.com/appreviewhistogram/<appid>` (undocumented). Accessed 17 November 2026.
2. Steam Web API, ISteamNews/GetNewsForApp v2: `https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/`. Accessed 17 November 2026.
3. Steam store search: `https://store.steampowered.com/api/storesearch/`.
4. Python libraries, versions pinned in `requirements.txt`: requests 2.34.2, pandas 3.1.1, NumPy 2.5.5, Matplotlib 3.11.2, Streamlit 1.67.0, Altair 6.3.0.

Project files referred to: `docs/research-question.md`, `docs/data-description.md`, `docs/etl-diagram.md`, `docs/method.md`, `docs/recommendation.md`, `docs/label-check.md`, `report/error-analysis.md`.

## Appendix: contributions record

Every piece of work below is a commit in the course repository (`projects/Epitech42`, branch `epitech42-deliverables`), under the name of the person who made it, except where a row says otherwise. The task owners come from the task list in `README.md`.

### Yanis Senovic, project leader

| Task (README) | Commits |
| --- | --- |
| Project overview and task plan | `b475736` |
| Python environment and project folders | `64dcd3d`, `ff2fb9f` |
| Data description | `211538f`, `8b57c07` |
| Research question and BI decision | `3179bcb`, `434a129` |
| Hand check of 50 labels | `4c92ae5` |
| Error analysis and limits | `4701efc` |
| Demo video | `c842ecc`, `9993047` |
| Week 15 slides (added to the repository) | `d42a305`, `ad2e1f7`, `bcf7d84` |
| Run instructions (newer data and label check) | `a79f7ef` |
| Task plan update | `9d7a35d` |
| Text fixes in README, method and error analysis | `0818c5f` |
| New dashboard built around the recommendation (six pages) | written by Yanis, added to the course folder by Aloys in `ec841b0` |

### Luc Simon, developer

| Task (README) | Commits |
| --- | --- |
| Steam data collection script | `54d33f0` |
| 17 November snapshot | `fe28356` |
| Cleaning: one monthly table per game | `d1d31ef` |
| Labels from announcement titles | `5dcc65c` |
| Baseline and comparison with the trend | `1a28e7d` |
| Tables and figures from the snapshot | `7d82d8f` |
| Streamlit dashboard | `13fa289`, `9a331d6` |
| Recommendation and its tests | `da92fea`, `243a4bd`, `d2d587b` |
| Run instructions | `0fa9a92` |

### Aloys Mangin, documentation

| Task (README) | Commits |
| --- | --- |
| Data model and ETL pipeline diagram | `8560c32` |
| Yanis's new dashboard copied into the course folder and checked (all six pages run) | `ec841b0` |
| Final report and contributions record | this file |
| ETL diagram updated with the recommendation step | this commit |

### Commits per person

| | Yanis | Luc | Aloys |
| --- | --- | --- | --- |
| Commits in `projects/Epitech42`, this report included | 17 | 12 | 4 |

This counts commits, not hours, and commits differ in size: building the pipeline and the dashboard took far longer than setting up the folders.
