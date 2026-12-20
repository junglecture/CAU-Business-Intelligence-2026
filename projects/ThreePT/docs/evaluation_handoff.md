# Validation evaluation data

Run `prepare_handoff.py` then `evaluate_budgets.py` after model training.
All outputs are local and ignored. The handoff contains validation requests,
labels, scores, metadata and source/artifact hashes. Do not publish it.

Validation is 2024 H1; training is 2023. Test scores (2024 H2) come from
src/generate_test_predictions.py and are evaluated in notebooks/final_evaluation.ipynb.
Rows are individual requests, including all channels. No case deduplication.
Ranking uses score descending, created_date ascending, unique_key ascending.
Budgets are 10, 50 or ceil(10% of each weekly cohort). If fewer requests exist,
select all. Recall is missing for weeks with no positives. Report both weekly
means and pooled counts. All/type/borough scopes each have separate budgets.
The volume baseline is the prior-seven-day same-type ZIP count at arrival.
The historical baseline uses only 2023 type/ZIP delay rates, smoothed with a
20-observation type-rate prior, falling back to the type rate for unseen ZIPs.
Oldest-first in evaluate_weekly.py means oldest arrival in the new weekly cohort,
not age within a reconstructed open backlog.

Repeated groups may cross time splits. Do not use future group information as
features. Closure is not necessarily field resolution. Models must not use
closed_date, resolution_hours, is_open, long_delay or ID/group columns as inputs.
