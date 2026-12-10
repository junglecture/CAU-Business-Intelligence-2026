# What should a café owner check before keeping a candidate district?

## Service scenario slide

**User need.** A prospective café owner near Heukseok has two candidate districts: Chung-Ang University and Noryangjin Station Exit 6. They want to know what to investigate about each one before deciding.

| District | 2025 Q4 estimated average sales per store | Change since 2024 Q4 (per store) | 2026 Q1 relative risk rank |
| --- | ---: | ---: | ---: |
| Chung-Ang University | ₩41.7M | −3.0% | 284 of 776 |
| Noryangjin Station Exit 6 | ₩20.4M | +6.4% | 575 of 776 |

**System decision support.** NextBlock flags risks to investigate. It does not choose a district. Rank 1 represents the highest estimated risk under the tree-based model, and both candidates are in the middle band.

- **Chung-Ang:** estimated average sales per store fell 3.0% while more cafés opened.
- **Noryangjin:** estimated average sales per store rose only because the café count fell faster than total sales. Total estimated sales fell 17.2% and cafés dropped from 9 to 7.

**User outcome.** The owner investigates each flag, checks rent and foot traffic, then keeps or drops each candidate.

## Presenter and recording sequence

1. Open **Area Map**. Show the two nearby reference pins and the quarterly trends. Pin locations refer to a campus or station. Colors show relative predicted risk across all eligible Seoul districts. Red marks the 25% of districts with the highest predicted risk of a year-over-year decline in estimated average sales per store. Yellow marks the middle 50% and green the lowest-risk 25%. The smaller percentage shows observed year-over-year change in estimated average sales per store.
2. Click **Compare Chung-Ang and Noryangjin** on the map. Compare quarterly estimated average sales per store and the tree-based model ranks for the two preselected districts.
3. Open **Risk Ranking**. It opens on the tree-based model, all eligible districts and the 2025 Q4 snapshot. Show the 2026 Q1 target and 776 candidates, then explain what each flag asks the owner to check.
4. Explain that actual outcomes for 2026 Q1 are unavailable in this release. Report model performance using the evaluation team's verified historical holdouts.

Values are rounded for display. Historical figures come from the v1.1 café dataset. Estimated average sales per store are district-level estimates divided by the store count, not the revenue of any one café. Ranks come from `results/predictions_v1.csv`, filtered to `all`, `2025Q4`, and `HistGradientBoosting`.