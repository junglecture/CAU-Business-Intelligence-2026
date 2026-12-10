# Reproducibility evidence

Final suite: **180 passed**, zero failures, errors or skips (64.85 seconds).

Checks also passed for Ruff, compilation and installed dependency consistency. Python 3.12.10.

| Dataset | Executed command | Exit | Runtime seconds |
| --- | --- | --- | --- |
| uci | `python -m scripts.prepare_data --dataset uci` | 0 | 57.79 |
| uci | `python -m scripts.run_analysis --dataset uci` | 0 | 14.50 |
| uci | `python -m scripts.run_evaluation --dataset uci --phase validate` | 0 | 47.08 |
| uci | `python -m scripts.run_evaluation --dataset uci --phase freeze` | 0 | 0.08 |
| uci | `python -m scripts.run_evaluation --dataset uci --phase test` | 0 | 785.03 |
| uci | `python -m scripts.run_revision --dataset uci` | 0 | 1026.73 |
| uci | `python -m scripts.run_evaluation --dataset uci --phase robustness` | 0 | 1942.82 |
| uci | `python -m scripts.run_evaluation --dataset uci --phase local-history --workers 2` | 0 | 6196.58 |
| uci | `python -m scripts.run_revision --dataset uci --uncertainty-only` | 0 | 181.63 |
| uci | `python -m scripts.association_fallbacks --dataset uci` | 0 | 67.55 |
| uci | `python -m scripts.benchmark_methods --dataset uci` | 0 | 241.47 |
| uci | `python -m scripts.audit_evaluation --dataset uci` | passed | 87.04 |
| uci | `python -m scripts.audit_secondary_tasks --dataset uci` | passed | 89.06 |
| thelook | `python -m scripts.prepare_data --dataset thelook --local-source <local-source>` | 0 | 49.34 |
| thelook | `python -m scripts.run_analysis --dataset thelook` | 0 | 3.53 |
| thelook | `python -m scripts.run_evaluation --dataset thelook --phase validate` | 0 | 48.82 |
| thelook | `python -m scripts.run_evaluation --dataset thelook --phase freeze` | 0 | 0.08 |
| thelook | `python -m scripts.run_evaluation --dataset thelook --phase test` | 0 | 644.34 |
| thelook | `python -m scripts.run_revision --dataset thelook` | 0 | 700.43 |
| thelook | `python -m scripts.run_evaluation --dataset thelook --phase robustness` | 0 | 2576.87 |
| thelook | `python -m scripts.run_evaluation --dataset thelook --phase local-history --workers 5` | 0 | 3441.16 |
| thelook | `python -m scripts.semantic_sensitivity` | 0 | 61.94 |
| thelook | `python -m scripts.run_revision --dataset thelook --uncertainty-only` | 0 | 265.12 |
| thelook | `python -m scripts.association_fallbacks --dataset thelook` | 0 | 6.74 |
| thelook | `python -m scripts.benchmark_methods --dataset thelook` | 0 | 245.01 |
| thelook | `python -m scripts.audit_thelook_snapshot` | 0 | 1.77 |
| thelook | `python -m scripts.audit_evaluation --dataset thelook` | passed | 127.59 |
| thelook | `python -m scripts.audit_secondary_tasks --dataset thelook` | passed | 133.13 |

Test warnings: 14; categories: PyparsingDeprecationWarning. Full diagnostic logs remain project-local under `results/private/`.

## Complete configured grids

**uci**: three primary origins, budgets 5/10/20, 39 robustness configurations; 640 feasible history cells completed and 5610 infeasible cells explicitly recorded. Every expected market/origin/size/seed combination was checked against the canonical training population.

Independent revised-policy set-intersection checks: 18. Original policy check: 19 / 46 baskets. Micro/macro totals, exported scores and representative hybrid replay also agree.

Canonical SHA-256: `4a26e5a2ce3a680aaaabb292ad5f81313e69a43a938b3cc47ca51306191beafa`.

Final independent audit: 23,040 primary metric rows, all individual saved hit/recall values and customer-cluster identities, 351 assortment-coverage rows, 150 sampled historical rules and 108 personalized aggregate rows agree. K=5/10/20 availability and global/local/hybrid regret are verified. The 5,000-replicate and seed-43 checks reuse fixed outcomes; no model is tuned on test diagnostics.

**thelook**: three primary origins, budgets 5/10/20, 39 robustness configurations; 1300 feasible history cells completed and 600 infeasible cells explicitly recorded. Every expected market/origin/size/seed combination was checked against the canonical training population.

Independent revised-policy set-intersection checks: 18. Original policy check: 0 / 126 baskets. Micro/macro totals, exported scores and representative hybrid replay also agree.

Canonical SHA-256: `bc6bae13cb35ba41099a66b3df04221f518d87a490f4d7c9cae11d98bac9beaa`.

Final independent audit: 7,020 primary metric rows, all individual saved hit/recall values and customer-cluster identities, 351 assortment-coverage rows, 0 sampled historical rules and 108 personalized aggregate rows agree. K=5/10/20 availability and global/local/hybrid regret are verified. The 5,000-replicate and seed-43 checks reuse fixed outcomes; no model is tuned on test diagnostics.

## Interpretation and provenance

Both datasets were acquired, prepared, analyzed and evaluated independently. TheLook uses the supplied local Kaggle archive without authentication or billing. Its archive/CSV checksums, schemas and relationship audits are retained. Synthetic findings do not establish independent commercial replication.

The revised UCI study was motivated by known earlier results. Original and effective analytical hashes remain in each frozen protocol. Output-equivalent performance corrections and stopped attempts are disclosed; weights, seeds, policy settings and targets were not chosen from test outcomes.

Runtime receipts describe individual invocations. A resumed local-history command does not include elapsed time from earlier compatible invocations. Private checkpoints preserve all completed cells.

Browser exports and actual application captures are under `report/screenshots/`; each video receipt records source hashes and decoded-frame verification. Eight notebooks contain executed outputs. Raw purchases, individual historical profiles, credentials and fitted caches are not committed.

The isolated project check command is `python -m scripts.check_project`; shared repository-level CI workflows were not modified.
