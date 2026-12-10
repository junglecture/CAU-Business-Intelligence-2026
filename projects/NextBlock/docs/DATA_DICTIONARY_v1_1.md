# NextBlock — Data Dictionary v1.1 (reviewed 2026-11-19)

**Status:** historical-data schema reviewed; **not** final model-feature schema. Dataset: `historical_cafe_dataset_v1_1.csv` (21,516 district-quarter rows, 2021Q1–2025Q4, 1,183 unique district codes, `CS100010`). Primary grain: **one business district × reference quarter × industry**; unique key `(area, quarter, industry)`; with single fixed industry `(area, quarter)` is unique.

## Column dictionary
| Output | Source field (2021–24 / 2025 store) | Type | Unit | Definition and usage | Verification |
|---|---|---|---|---|---|
| `area` | `상권_코드` / `trdar_cd` | string | none | Commercial-district identifier. Join key, not a geographic polygon. | Source headers/code inspected |
| `area_name` | `상권_코드_명` / corresponding 2025 source name | string | none | Name recorded for the source quarter; may change spelling. UI label, not unique key. | Source metadata-enrichment verified |
| `area_type` | `상권_구분_코드_명` / corresponding 2025 source type | string | none | District category, e.g., 골목상권/발달상권/전통시장/관광특구. | Source metadata-enrichment verified |
| `quarter` | `기준_년분기_코드` / `stdr_yyqu_cd` | string | `YYYYQn` | Reference quarter; e.g., raw `20251` standardized to `2025Q1`. | Source code and outputs verified |
| `industry` | `서비스_업종_코드` / `svc_induty_cd` | string | none | `CS100010` (커피-음료) only. Seoul neighborhood-service classification, not necessarily tax-industry code. | Source files & Seoul FAQ verified |
| `sales` | `당월_매출_금액` / corresponding source field | numeric (float in CSV) | KRW | **Estimated** district-industry sales reported for reference quarter; not individual café realized revenue or profit. Despite field name `당월`, official FAQ refers to quarterly total: use *quarterly estimated sales* with a definition footnote. | Official dataset lists currency 원 and quarterly data; underlying estimation and sales/store population alignment are not independently established |
| `stores` | `점포_수` (2021–24), `stor_co` (2025) | numeric integer-valued | stores | Store count used as denominator for matching district-quarter-industry. Do **not** substitute `유사_업종_점포_수`/`similr_induty_stor_co`. Official current-page `전체_점포_수 = 일반_점포_수 + 프랜차이즈_점포_수` is confirmed, but equivalence to historic field `점포_수` is **not independently proven**. | Source field mapping checked; official equivalence unresolved |
| `per_store_sales` | calculated | numeric | KRW/store | `sales / stores` for `stores > 0`; district-level ratio only, not mean of directly reported individual receipts. | Recalculated for all 21,516 rows: 0 mismatches |

## Source-of-truth URLs / license
- Official Sales, OA-15572: https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do — units: 원, public 2021–2025 annual downloads, source Seoul Credit Guarantee Foundation; public license 공공누리 1유형 (attribution).
- Official Stores, OA-15577: https://data.seoul.go.kr/dataList/OA-15577/S/1/datasetView.do — store counts, openings/closures, franchise data; public license 공공누리 1유형 (attribution).
- The original `raw data.zip` archive is the project's source-data copy and is not included in the submitted repository. Its archive reference and SHA-256 hash are documented in `RAW_DATA_REFERENCE.json`. The current official website state does not establish the original retrieval date or historical release vintage of each source file.
- See [Data License and Attribution](DATA_LICENSE_AND_ATTRIBUTION.md) for source attribution and redistribution considerations.

## Join / cleaning / limitations
1. Filter `industry == CS100010` in both sources. Standardize field aliases and quarter format. Join on `(quarter, area, industry)` with one-to-one validation. Sales rows: 21,572; store rows: 30,228; matched: 21,572; stores-only: 8,656; sales-only: 0. **No sales record is not evidence of zero actual revenue.**
2. Among matched rows, 56 with `stores=0` were excluded before division. Output history: 21,516 rows. Preserve excluded rows separately in exception audit.
3. Keep all valid historical rows; **do not delete** districts with fewer than five stores at this layer. Screening at five stores is an *analysis/evaluation* policy to be applied downstream and explicitly documented at the relevant comparison periods.
4. 2024 onward standard-area unit change and July 3, 2026 restatement notice appear in both official dataset pages. Source vintages and actual polygon stability remain limits. A stable code is not proof of a stable boundary; do not claim observed changes solely reflect market dynamics.
5. `area=3110024` has quarter-varying spelling `혜회동주민센터` vs `혜화동주민센터`. Use `area` as key, not the name.
6. Data retrieved or revised after the historical quarter may have **information-vintage leakage** even when model features correctly use only past *quarter values*. Interpret past evaluation as retrospective until release-lag/revision history is substantiated.
7. Both numerator and denominator are aggregated official statistics; exact alignment of their estimation universe is not yet verified. This ratio is a useful research indicator but not true per-business realized sales.

## Downstream safety contract
- `historical_cafe_dataset_v1_1.csv` supports historical visualization and feature construction. District names and categories may be used for display, but unverified future metadata must not be included in time-based model features.
- Retrospective outcome-audit files, including `modeling_label_audit_v1.csv`, contain outcome-derived fields and are not included in the submitted repository. Such fields must never be used as prediction features.
- The outcome label for prediction quarter `t` is `1` if `per_store_sales(t+1) < per_store_sales(t-3)`, and `0` if both observations exist and the comparison is false. Otherwise, the label is missing.
- For example, the label for `2025Q1` compares `2025Q2` with `2024Q2`. The included dataset has no `2026Q1` outcome for evaluating the `2025Q4` forecast.
- Prediction-time eligibility requires at least five stores and positive estimated sales at both `t` and `t-4`.
- Prediction results use the key `(population, area, prediction_quarter, model_name)` and include separate `risk_score` and `risk_rank` fields.
- Outcome labels and their availability must remain separate from prediction-time candidate selection.

See the [Data Contract](DATA_CONTRACT_DRAFT.md) and [Evaluation Plan](EVALUATION_PLAN.md) for the implemented downstream interfaces and temporal evaluation rules.

## Verification summary
- 21,516 rows; 1,183 areas; 20 quarters; 8 columns; only `CS100010`.
- 0 missing keys/names; 0 duplicate `(area,quarter,industry)`; 0 nonpositive stores; 0 negative sales; 0 formula mismatches.
- A single district code has a change in display name; no district has a changing `area_type` in the retained file.

## Remaining limitations and future considerations
1. The equivalence of historical `점포_수` and `stor_co` fields to the current official `전체_점포_수` definition remains independently unverified.
2. District names are preserved as quarter-specific source metadata. A stable district identifier does not establish geographic boundary stability.
3. The implemented minimum-store threshold is applied at reference quarter `t` and `t-4`, together with positive estimated sales at both quarters. Historical records below this threshold remain available for descriptive analysis.
4. Historical data-release timing and revision histories remain limitations of the retrospective evaluation.
5. Further investigation of geographic boundary changes and pre/post-2024 sensitivity could strengthen future analyses.

For the complete implemented eligibility and evaluation rules, see [Data Quality and Eligibility](DATA_QUALITY_AND_ELIGIBILITY.md) and the [Evaluation Plan](EVALUATION_PLAN.md).