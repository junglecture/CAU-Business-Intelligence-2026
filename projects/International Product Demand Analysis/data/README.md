# Data provenance and preparation

The primary source is [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), Chen (2012), DOI [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D), licensed CC BY 4.0. The original ZIP and its two-worksheet Excel workbook remain under ignored `data/raw/uci/`. The canonical transaction lines are written to ignored `data/processed/uci.parquet`. Aggregate quality reports and checksums are published under `results/uci/`.

From the project directory, run:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_data --dataset uci
.\.venv\Scripts\python.exe -m scripts.run_analysis --dataset uci
```

On Linux, substitute `.venv/bin/python` for the Python executable. The acquisition checks ZIP CRC, records SHA-256 and checks the extracted workbook against its archive member. A configured source checksum is enforced; `--expected-sha256` can explicitly pin another verified snapshot.

Both source worksheets are read in full. Exact duplicates of the original eight fields are removed across and within worksheets, keeping the first occurrence. Identical records cannot reveal whether a duplicate was an accidental repetition or a genuine repeated invoice line; this cleaning assumption can undercount genuinely repeated equal lines. `uci_keep_duplicates.parquet` retains them for the executed sensitivity. Binary baskets are empirically compared; quantity/value demand and rankings are rerun. Nonidentical lines for the same order/product remain for quantity and value calculations. Binary baskets and order popularity count each order/product pair once.

Positive paid purchases require a valid timestamp, invoice, country, product, finite positive quantity and finite positive price. Cancellation invoices, negative returns, zero quantities/prices and explicitly identified administrative stock codes are excluded from the primary dataset. These include `ADJUST`, `ADJUST2`, `AMAZONFEE`, `B`, `BANK CHARGES`, `C2`, `C3`, `CRUK`, `D`, `DOT`, `M`, `POST`, `S`, `GIFT` and `GIFT_` vouchers, and `TEST001`/`TEST002`. Excluded codes, source descriptions and affected line counts are reported. Code format alone does not identify merchandise: actual source inspection confirmed that `DCGS0003` is a boxed glass ashtray, other `DCGS` codes include bags and dog collars, `PADS` contains cushion inserts, and `SP1002` is a child's chalkboard/easel. These positive paid merchandise lines are retained and separately summarized. No statistical popularity or activity filter is learned globally. Missing customer IDs remain missing and valid anonymous purchases remain in order-level analyses.

Order keys combine the source invoice, country and recorded customer ID (or an anonymous marker). Length-prefixed invoice/country segments avoid accidental delimiter collisions. Conflicting invoice/customer/country mappings become separate complete keys; no identity is imputed. Every key receives its earliest source timestamp. Quality reports count conflicting mappings and changed timestamps. These deterministic rules prevent canonical orders from crossing temporal partitions. Positive UCI invoices are recorded purchases, not verified fulfilled orders.

Descriptions are normalized within each line. A display name is selected from descriptions observed in the applicable input period, using frequency then lexical tie-breaking. Recommendation code must pass historical data to this function; full-history descriptive names must not become a historical candidate-eligibility signal.

## Local TheLook snapshot and optional BigQuery adapter

[TheLook](https://www.kaggle.com/datasets/mustafakeser4/looker-ecommerce-bigquery-dataset) is synthetic and is evaluated independently. Supply a local ZIP or CSV directory:

```powershell
python -m scripts.prepare_data --dataset thelook --local-source "<local archive or directory>" --source-url "https://www.kaggle.com/datasets/mustafakeser4/looker-ecommerce-bigquery-dataset"
```

Local acquisition requires no Google Cloud or Kaggle API credentials. The original archive is preserved. Required tables are orders, order_items, users and products; optional inventory, distribution centers and events are inspected when available. The audit records all file hashes, schemas, missingness, dates, primary IDs, order item counts, foreign-key integrity and status distributions. Browsing, inventory and personal attributes do not enter recommendation features. Events are processed in chunks for validation without publishing personal data.

The source URL identifies the user-supplied Kaggle dataset, but the archive has no reliable export/version date. Observed dates do not make it the latest official BigQuery snapshot. The original CSVs remain under ignored `data/raw/thelook/local/`, with canonical and category Parquet under ignored `data/processed/`.

The primary definition is gross fully delivered baskets. Every required item must have delivery evidence and a positive finite sale price. Canonical time is the maximum order creation, item creation and delivery timestamp over all items, stored as timezone-naive UTC after explicit conversion. This handles observed timestamps after order creation or delivery conservatively. Include later-returned deliveries: final status and future return timestamps do not select historical purchases. This is gross delivered demand, not net revenue or demand observed at original order placement. A separate placed-intent sensitivity includes all positive-priced created baskets without final-status filters.

A distinct item ID is one unit, even when merchandise fields match. Invalid item IDs or incomplete orders are rejected. Sale price defines recorded value; USD is inherited from TheLook because CSV files lack a currency field. Country aliases use a fixed documented mapping. Users.country is a recorded snapshot label without historical address changes; product categories likewise lack a change log. No names, addresses, demographics, session/IP information or individual purchase profiles are published.

The optional BigQuery path inspects actual schemas, dry-runs parameterized SQL and enforces a scan cap before extraction. It uses the same gross-delivery availability definition. Only that alternative requires Application Default Credentials and an authorized query project; the zero-byte default refuses positive scan estimates. Live BigQuery access is not needed for the local study.

Three relative origins use the latest 24 complete months, with 12-month initial training, two-month validation and two-month tests spaced four months apart. Shortened initial training requires at least 13 consecutive complete months and explicit disclosure. Freeze dates and the initial reference market in provenance. Fixtures never substitute for missing real dataset access, although TheLook itself is synthetic.

## Published aggregate schemas

- `market_profiles.parquet`: country totals, basket/value means, coverage, concentration and descriptive bulk-purchase indicators.
- `monthly.parquet`: country/month orders, customers, value, units, product count and identified/anonymous order counts.
- `product_demand.parquet`: all observed country/product counts, all four demand measures, local/global penetration, lift and a flag requiring at least five local orders for highlighted lift.
- `global_product_demand.parquet`: global product demand distributions.
- `market_similarity.parquet`: long-form cosine similarity of sparse normalized distinct-order frequency vectors.
- `similarity_over_time.parquet` and `temporal_changes.parquet`: descriptive changes by year and adjacent observed market months.
- `order_distribution.parquet` and `customer_distribution.parquet`: aggregate quantiles without individual order/customer identifiers.

Full-history descriptive thresholds use the strict `>` 99th-percentile rule with linear quantiles. Historical model sensitivities must independently learn thresholds before their own cutoff. Neither country differences nor market similarity establishes cultural differences. Historical purchases do not measure product exposure, inventory availability, causal sales uplift or current consumer demand.
