# Recommendation and how we test it

The dashboard does not stop at describing past updates. For each game it recommends what to ship next, a big content update or patches only, and says what to expect. This page explains how the advice is built (`src/recommend.py`) and the five checks that tell whether it can be trusted. All numbers come from the snapshot of 17 November 2026 and are written to `data/processed/validation.json` by `python src/pipeline.py`.

## The advice

Every complete month of every game is compared with its own trend, as in `impact.py`: a straight line through the 6 months before, extended over the month and the 2 after. The result is the gap in review count, in log10 (0.30 is about twice the trend). Each month is a big update month, a patch-only month or a month with no update (`data/processed/months.csv`).

For a game and an update type, the expected gap is

```
expected = (1 - λ) × median of the game's own past updates + λ × median of the past updates of all five games
```

A game with no past update of that type falls back on all five games, which is what happens for a game found with the search page. The recommended update is the type with the higher expected gap. The page also shows the middle half of past results as a range (the game's own results when it has at least 5, all games otherwise), and the expected change in the share of positive reviews as a guardrail.

λ is chosen on the updates of 2019 to 2021 only, among 0, 0.25, 0.5, 0.75 and 1. The smallest error there was for λ = 0.5.

## The checks

### 1. Placebo

If the trend method were biased, months with no update would also land above the trend. Of the 386 months with no update, 50% did, with a median gap of -0.2%. Big update months: 70%, median +54%. Patch-only months: 42%, median -9%.

### 2. Chance

We shuffled the update types inside each game 2,000 times and counted how often the gap between the medians was as large as the real one. Big update against no update: p = 0.0005. Big update against patches: p = 0.002. Shuffling inside each game stops No Man's Sky, which has 35 of the 61 big updates, from deciding alone. Nearby updates share months, so the months are not fully independent and the true p values are somewhat larger.

### 3. Updates the tool has never seen

We replayed history. For each of the 70 updates from January 2022 on, the tool only used the updates whose three months after were over before it.

| | Updates | Above the trend | Median gap |
| --- | --- | --- | --- |
| The studio did what the tool would have advised | 37 | 68% | +34% |
| The studio did the opposite | 33 | 39% | -12% |

The size of the gap is much harder to predict than its direction:

| Version | Error of the tool | Error of the trend alone | Right direction | Inside the range |
| --- | --- | --- | --- | --- |
| The tool (λ = 0.5) | 0.298 | 0.280 | 51% | 51% |
| Own game only (λ = 0) | 0.357 | 0.280 | 47% | 44% |
| All games only (λ = 1) | 0.269 | 0.280 | 63% | 61% |
| Big updates only (λ = 0.5) | 0.237 | 0.273 | 74% | 52% |
| Patches only (λ = 0.5) | 0.347 | 0.285 | 33% | 51% |

The error is the mean absolute gap between predicted and real, in log10. The trend alone predicts no change. The tool beats it on big updates, not on patches, and not overall. The range holds the real result about half the time, as it should. λ = 1 did better than the λ chosen on 2019 to 2021: with only five games, a game's own history is short and noisy, and we report that rather than change λ after seeing the test.

### 4. A game the tool has never seen

We hid each game in turn and predicted its updates from the other four. The tool beat the trend alone for Cyberpunk 2077 (0.286 against 0.318), Stardew Valley (0.372 against 0.402) and Terraria (0.305 against 0.375), and did slightly worse for Helldivers 2 and No Man's Sky. It got the direction right for 56% to 86% of the updates, depending on the game.

### 5. Sales and overlapping updates

Big updates released in a Steam sale month (January, June, July, December) beat the trend 71% of the time, against 70% in other months, so sale months do not explain the result. The 20 big updates with no other big update nearby beat the trend 85% of the time, with a median of +105%.

## What we conclude

The advice "ship a big content update rather than patches" holds on months with no update, against chance, and on later updates it never saw. The share of positive reviews barely moves either way (median -0.1 points after big updates), so the advice is about attention, not about the score. The tool cannot say how big the effect of one update will be, so it gives a range. It shows a link and not a cause: studios choose when to release, and the labels from announcement titles have 12% errors.
