# Component reference

Project components and verification commands are listed below.

| Team member | Components | Evidence and commands |
| --- | --- | --- |
| JaeHakJin | `src/common.py`, `config/`, `src/strategy/`, `src/artifacts.py`, integrated `dashboard/` | `selection.parquet`, frozen protocol, artifact manifest; `python -m pytest tests/test_evaluation.py tests/test_artifacts.py` |
| Roni | `src/data/`, `src/analytics/demand.py`, `market_similarity.py`, acquisition/extraction scripts | `data_quality.json`, `local_validation.json`, `provenance.json`, market profiles, executed data/demand notebooks; `python -m scripts.prepare_data --help`, `python -m pytest tests/test_data.py tests/test_demand.py` |
| 배수홍 | `src/recommendations/models.py`: local/hybrid/community/CF/greedy/transfer | `recommendations.parquet`, community diagnostics/composition, history sensitivity, executed behavioral notebook; `python -m pytest tests/test_methods.py` |
| Deividas | `src/evaluation/`, global baseline, chronological runs and uncertainty | `revision_summary.parquet`, policy regret, paired uncertainty, full grids and run receipts; `python -m pytest tests/test_evaluation.py` |
| 에이데다소이 | `src/analytics/associations.py`, `dashboard/`, `scripts/build_report.py`, notebooks/report/slides/demo | Association/future-rule evaluation, dashboard tests, CSV export, `report/results_presentation.pptx`, `report/demo_script.md`; `python -m pytest tests/test_dashboard.py` |
