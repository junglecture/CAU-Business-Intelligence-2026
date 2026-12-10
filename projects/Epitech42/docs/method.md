# Method

The pipeline has five steps. Each one is a file in `src/`.

## 1. Clean the data (`clean.py`)

Review counts are grouped by calendar month (UTC). We add the total and the share of positive reviews, and mark the current month as incomplete. Announcements get a month, and duplicate posts (same title, same day) are removed.

## 2. Label each announcement (`labels.py`, `config/label_rules.json`)

Every post gets one label from its title:

- `major`: a content update that is out, such as "1.4 Content Update -- Now Available!" or "Update 2.0".
- `patch`: a fix or a small version step, such as "Hotfix 1.12" or "Devoid of Liberty: 7.0.1".
- `other`: everything else, such as teasers, sales, merchandise, events and blog posts.

The rules are regular expressions tried in order, and the first one that matches wins. Each rule has a `why` field so anyone on the team can read and change them without touching the code.

Mistakes we already know about, before the check by hand:

- No Man's Sky NEXT (July 2018) is missed: its release month only has posts titled "NEXT Update 1.51" and so on, which look like patches.
- Cyberpunk 2077 calls some big updates "Patch 1.5" or "Patch 1.3", so they end up as patches.
- Helldivers 2 often releases big content under a patch title ("Patch 1.001.002 Escalation of Freedom") or a story title with no version, so only 4 of its posts are labelled major.
- Some non-updates slip through as major, for example "The Last Campfire - OUT NOW!", which is an ad for another game on the No Man's Sky page.

### Checking the labels by hand

```
python src/check_labels.py sample
```

draws 10 posts per game (50 in total, fixed random seed) into `data/label_check.csv`. Fill the `hand_label` column with `major`, `patch` or `other` without looking at `rule_label`, then run

```
python src/check_labels.py score
```

to get the error rate, the table of rule labels against hand labels, and the list of mistakes. The sample command refuses to overwrite a file that already exists, so hand work cannot be lost by accident.

## 3. Compare each update with the trend (`impact.py`)

For each month that has a major update (or a patch but no major update), we take:

- the 6 complete months before it, to fit the trend,
- the update month and the 2 months after it, to see what happened.

We fit a straight line through the share of positive reviews of the 6 months before, and another one through the log of the review count. Then we extend both lines over the 3 months and compare.

| Column in `impact.csv` | Meaning |
| --- | --- |
| `share_before`, `share_after` | Average share of positive reviews in the 6 months before and in the 3 months from the update. |
| `share_expected` | What the trend predicted for those 3 months. |
| `share_change_pp` | Real minus predicted, in percentage points. |
| `reviews_before`, `reviews_after` | Average number of reviews per month, before and after. |
| `reviews_expected` | What the trend predicted (geometric mean). |
| `reviews_change_pct` | How many more (or fewer) reviews than predicted, in percent. |
| `share_z`, `reviews_z` | The change divided by the spread of the same measure in ordinary months. |
| `share_signal`, `reviews_signal` | "unusual rise" if the z value is 2 or more, "unusual drop" if it is -2 or less, "usual range" otherwise. |
| `other_major_nearby` | True when another major update falls inside the same 9-month window, so the effects mix. |

An update needs 6 complete months before it and 3 after it, so updates in a game's first six months and in the last three months are left out.

Ordinary months are all the months of the same game with no major update, patch months included. Using them as the reference keeps the comparison fair for No Man's Sky and Helldivers 2, which have a major update every two or three months: with a stricter rule they would have almost no reference months at all.

## 4. Figures (`figures.py`)

One chart per game (share of positive reviews and review counts by month, with a green line for each major update) and one summary chart, all saved in `report/figures/`.

## 5. Recommend what to ship next (`recommend.py`)

For each game, `recommend.py` estimates the change to expect after a big update and after patches, and recommends the stronger option with a range. It then tests the advice on months with no update, on shuffled data, on updates from 2022 on and on a game it never saw. Details and results are in `docs/recommendation.md`.

## Results (snapshot of 17 November 2026)

- 61 major update months and 55 patch-only months can be compared.
- Reviews were above the trend after 43 of the 61 major update months (70%), with a median of +54%. After patch-only months it was 23 of 55 (42%), with a median of -9%.
- The share of positive reviews barely moves: a median of -0.1 points after major updates and -0.5 after patches. It goes up after 29 of the 61 major update months, about half of them.
- If we keep only the 20 major updates with no other major update in the window, reviews were above the trend 85% of the time, with a median of +105%.
- Few single updates pass the "unusual" bar. Review counts swing a lot from month to month, so one update rarely stands out on its own. The pattern only shows up when the updates are pooled.

A simple sign test says 43 positive results out of 61 would happen by chance with a probability of about 0.002 if updates made no difference. Take that number with care: the windows of nearby updates overlap, so the 61 months are not independent.

So far, big updates seem to bring more people to write reviews, but not to change what they think of the game. That fits a producer who wants attention and returning players more than a better score.

## Limits

- The data is monthly, so we see big updates, not single patches.
- A change after an update does not prove that the update caused it. Studios often run a sale when a big update comes out, and sales bring new reviews too. Seasons and review bombing also move the numbers (for Helldivers 2, the gap between the real share of positive reviews and its trend has a spread of 27 points even in ordinary months).
- Only players who write reviews are counted.
- Labels come from titles and have errors: 12% on a sample of 50 checked by hand (`docs/label-check.md`). The full error analysis is in `report/error-analysis.md`.
- A straight line through six months is a rough trend, especially for games whose review counts are still dropping after launch.
- Five successful games are not a sample of all games.
