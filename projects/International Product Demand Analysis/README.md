# International Product Demand Analysis

A Business Intelligence study of when market-specific featured products represent later purchase baskets better than a global assortment. The planner explains its decisions and fallbacks; evaluation views keep retrospective outcomes separate from historical decision evidence.

Read the [research report](report/report.md), [specification](PROJECT.md), [methodology](report/revision_methodology.md) and [reproducibility evidence](report/reproducibility.md). UCI is historical commercial data; TheLook is a separate synthetic dataset. Neither experiment measures incremental sales.

## Start on Windows

Open PowerShell **in this project directory**, not the repository or workspace root:

```powershell
cd "<your checkout>\projects\International Product Demand Analysis"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Open http://localhost:8501 and keep the terminal running. The editor's normal Run Python File button does not start Streamlit. If Plotly is reported missing, select this project's `.venv/Scripts/python.exe` as the editor interpreter. Committed aggregate artifacts support the app without raw data.

After setup, double-click **`run_dashboard.cmd`** or run it from PowerShell. It selects the project's directory and Python environment automatically, even when the terminal starts elsewhere.

The remaining commands assume activation with `.\.venv\Scripts\Activate.ps1`. If activation is restricted, use `.\.venv\Scripts\python.exe` instead of `python` in every command. Linux/macOS: `source .venv/bin/activate`. Recorded runs use Python 3.12 and pinned dependencies.

## Obtain and prepare data

UCI acquisition processes both official worksheets:

```powershell
python -m scripts.prepare_data --dataset uci
```

For TheLook, download the [Kaggle Looker Ecommerce BigQuery Dataset](https://www.kaggle.com/datasets/mustafakeser4/looker-ecommerce-bigquery-dataset) and supply your local path:

```powershell
python -m scripts.prepare_data --dataset thelook --local-source "<download directory>\archive.zip" --source-url "https://www.kaggle.com/datasets/mustafakeser4/looker-ecommerce-bigquery-dataset"
```

A CSV directory, including nested directories, is also accepted. Alternatively set `$env:IPDA_THELOOK_SOURCE="<ZIP or CSV directory>"`. Required tables: orders, order_items, users and products. Inventory, distribution centers and events are audited when present. Missing, duplicate, malformed or inconsistent inputs fail explicitly. `--expected-sha256` verifies the archive. Local acquisition requires no Google authentication, billing, CLI, project or Kaggle API credentials.

Raw files remain in ignored `data/raw/`; canonical Parquet and category mappings remain in ignored `data/processed/`. Only aggregates are committed. TheLook's observed dates do not establish an official snapshot date. Its primary definition is gross fully delivered baskets dated when every item and delivery is observable, including later returns; this is not net completed revenue. See `results/thelook/data_quality.json`, `local_validation.json` and `provenance.json`.

BigQuery remains optional: omit `--local-source`, supply authorized `--project`, `--start`, `--end` and `--max-bytes-billed`. The zero-byte default refuses positive scan estimates. Only this alternative requires credentials. Schemas are inspected and queries dry-run before extraction.

## Reproduce the full study

Run separately for `uci` and `thelook`:

```powershell
python -m scripts.run_analysis --dataset uci
python -m scripts.run_evaluation --dataset uci --phase validate
python -m scripts.run_evaluation --dataset uci --phase freeze
python -m scripts.run_evaluation --dataset uci --phase test
python -m scripts.run_revision --dataset uci
python -m scripts.benchmark_methods --dataset uci
python -m scripts.association_fallbacks --dataset uci
python -m scripts.run_evaluation --dataset uci --phase robustness
python -m scripts.run_evaluation --dataset uci --phase local-history --workers 3
python -m scripts.summarize_volume_sensitivity --dataset uci
python -m scripts.validate_revision --dataset uci
python -m scripts.audit_evaluation --dataset uci
python -m scripts.audit_secondary_tasks --dataset uci
python -m scripts.build_dashboard_artifacts --dataset uci
python -m scripts.verify_results --dataset uci
python -m scripts.build_dashboard_artifacts --dataset uci
```

Replace `uci` with `thelook` for the second dataset. Its dates come from `results/thelook/origins.json`. `--phase all` runs validation, freeze, test, robustness and local history; the separate revision, validation and publication commands are still needed. Full history grids are computationally substantial. All five sizes and ten seeds remain in scope. Memory-aware workers, compatible caches and atomic checkpoints permit resuming interrupted runs.

For TheLook, also run these commands after preparation and chronological evaluation, before publishing its artifact manifest:

```powershell
python -m scripts.audit_thelook_snapshot
python -m scripts.semantic_sensitivity
```

The first audits timestamp/status consistency, inventory relationships and distinct item units. The second evaluates the separately labeled placed-intent definition alongside gross delivered demand. The worker count above is a request: the memory guard records and uses the feasible count without reducing the experiment grid.

The revision compares weighting schemes, UK exclusion, a non-UK-trained baseline, original/improved policies, hindsight policy regret, continuous product/category transfer, greedy coverage, cold-start fallbacks, duplicate handling and paired uncertainty. Settings are declared in the methodology document, without tuning on test results. Earlier UCI findings were known, so this is reanalysis rather than independent confirmation.

The [final evaluation audit](report/evaluation_audit.md) records verified limitations and hypothesis assessments. `audit_evaluation` independently checks primary metric arithmetic, saved per-order hits/recalls, catalog boundaries, budget applicability, assortment breadth, sampled association rules and the global/local/hybrid hindsight bound. It adds fixed-prediction 5,000-replicate and seed sensitivity checks, concentration diagnostics and theLook retrospective catalog benchmarks. `audit_secondary_tasks` independently recomputes personalized outcomes and reconstructs gross delivered theLook baskets from raw source tables. Neither command changes fitted rankings or tunes policy settings.

Manifests reject changed or incompatible files. Republish after generating public outputs. Association publication retains exact top-30 rule prefixes per anchor; complete mined tables stay private and top-five evaluation predictions are preserved. Personalized examples exclude individual historical baskets.

## Checks and research materials

```powershell
python -m scripts.check_project
python -m scripts.reproducibility_summary
python -m scripts.build_dashboard_artifacts --dataset uci
python -m scripts.build_dashboard_artifacts --dataset thelook
python -m scripts.build_report --dataset uci
python -m scripts.build_report --dataset thelook
python -m scripts.build_revision_report
```

`check_project` runs the full pytest suite with a JUnit receipt, Ruff, compilation and dependency checks. Dashboard tests use committed aggregates; full replay requires raw acquisition. Shared repository-level GitHub Actions files are outside project scope, so checks use this isolated command. `python -m scripts.audit_order_times` audits original UCI timestamps after acquisition.

`build_report` executes four notebooks per dataset and generates supporting figures. `build_revision_report` creates the concise combined narrative, technical tables, updated slides and cross-dataset contrasts. Numerical claims read actual results. Receipts record commands, exits, runtime, grid completion and independent arithmetic checks.

## Application and demonstration

Choose dataset, target market, historical campaign and featured slots; inspect the recommendation and historical evidence; compare global/local/hybrid; export the displayed list. Research views include weighting, uncertainty, greedy comparisons and sparse-market availability. Missing results are unavailable, not zero. Rankings remain fixed through each test window.

With the app running and Chromium/Edge installed:

```powershell
python -m scripts.capture_dashboard --dataset uci --origin UCI-3 --country France --verify-export
python -m scripts.capture_dashboard --dataset thelook --origin THELOOK-3 --country France --verify-export
python -m pip install -r requirements-video.txt
python -m scripts.render_demo
```

Use `report/demo_configuration.json` for the final demonstration markets and anchor. Browser exports are checked against the selected saved ranking. The annotated MP4 uses actual application screenshots without spoken narration; source hashes and decoded-frame checks are in `report/video_receipt.json`. Narration guidance is in `report/demo_script.md`.

## Layout, sources and limitations

`src/`: data/models/evaluation; `config/`: fixed settings; `scripts/`: executable steps; `dashboard/`: seven modules; `tests/`: deterministic fixtures; `results/<dataset>/`: public aggregates; `notebooks/` and `report/`: executed research materials.

UCI: [Chen (2012), Online Retail II](https://doi.org/10.24432/C5CG6D), CC BY 4.0. TheLook: synthetic Google-origin data redistributed on the linked Kaggle page; archive/version provenance is qualified in its receipt. Product exposure, stock and merchandising actions are unobserved. Static country/category histories cannot be reconstructed. Three periods and customer clustering do not establish stable national preferences. Numerous exploratory comparisons require restrained interpretation.

The proposal PDF remains unchanged. Component references and verification commands are in `report/team_review.md`.
