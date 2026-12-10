# Data License and Attribution

**Project:** Should I Open Here? — Predicting Future Per-Store Sales Decline Risk in Seoul's Café Districts  
**Team:** NextBlock  
**Course:** Business Intelligence, Chung-Ang University, Fall 2026  
**Data Coverage:** 2021 Q1 – 2025 Q4  
**Last License Review:** November 24, 2026

---

## 1. Original Data Sources

This project uses publicly available business district datasets provided through the **Seoul Open Data Plaza**.

### Dataset 1: Estimated Sales by Business District

- **Original dataset name:** 서울시 상권분석서비스(추정매출-상권)
- **English description:** Seoul Commercial District Analysis Service — Estimated Sales by Business District
- **Copyright holder:** Seoul Metropolitan Government
- **Data provider:** Seoul Credit Guarantee Foundation
- **Dataset ID:** OA-15572
- **Period used:** 2021–2025
- **Official source:** https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do
- **License:** Korea Open Government License (KOGL), Type 1 — Attribution Required

This dataset provides estimated sales information for businesses within Seoul's commercial districts.

### Dataset 2: Store Statistics by Business District

- **Original dataset name:** 서울시 상권분석서비스(점포-상권)
- **English description:** Seoul Commercial District Analysis Service — Store Statistics by Business District
- **Copyright holder:** Seoul Metropolitan Government
- **Data provider:** Seoul Credit Guarantee Foundation
- **Dataset ID:** OA-15577
- **Period used:** 2021–2025
- **Official source:** https://data.seoul.go.kr/dataList/OA-15577/S/1/datasetView.do
- **License:** Korea Open Government License (KOGL), Type 1 — Attribution Required

This dataset provides store statistics for businesses within Seoul's commercial districts.

---

## 2. License and Permitted Use

Both datasets are listed under the **Korea Open Government License (KOGL), Type 1 — Attribution Required**.

Under this license, the original public works may generally be:

- Used for non-commercial and commercial purposes.
- Copied, shared, and redistributed.
- Modified, transformed, and incorporated into derivative works.
- Used for research, data analysis, visualization, and software development.

These permissions are subject to the applicable license terms, including proper attribution.

**Official license information:**  
https://www.kogl.or.kr/info/licenseType1.do

The public availability of the datasets does not eliminate the obligation to acknowledge their sources or to comply with any applicable third-party rights and legal restrictions.

---

## 3. Data Processing and Modifications

Team NextBlock collected, processed, and integrated the original datasets for an academic Business Intelligence project.

The processing pipeline included:

1. Collecting annual estimated sales and store statistics files covering 2021–2025.
2. Filtering records for the café and beverage industry (`CS100010`).
3. Standardizing column names, district identifiers, and quarterly time representations.
4. Integrating estimated sales and store statistics using district, quarter, and industry identifiers.
5. Checking duplicate records, missing values, join coverage, and invalid numerical values.
6. Excluding matched records with zero stores from per-store calculations.
7. Calculating estimated sales per store.
8. Preserving district names and district categories for interpretation and dashboard use.
9. Preparing analysis eligibility indicators and documentation for downstream modeling and evaluation.

The primary derived metric is:

**Estimated Sales per Store = District-Level Estimated Sales / Number of Stores**

The processed historical dataset contains 21,516 district-quarter records for the café and beverage industry.

The processed dataset and associated analysis outputs were created by Team NextBlock. They are **not official datasets or official predictions published by Seoul Metropolitan Government or Seoul Credit Guarantee Foundation**.

---

## 4. Attribution Statement

This project uses the following public datasets:

- "서울시 상권분석서비스(추정매출-상권)"
- "서울시 상권분석서비스(점포-상권)"

**Copyright holder:** Seoul Metropolitan Government  
**Data provider:** Seoul Credit Guarantee Foundation  
**Source:** Seoul Open Data Plaza (https://data.seoul.go.kr/)  
**License:** Korea Open Government License (KOGL), Type 1 — Attribution Required

The original datasets were modified and integrated by Team NextBlock for the academic project *Should I Open Here?*

The original public data, the processed datasets, and the resulting analysis should not be interpreted as an endorsement or official assessment by Seoul Metropolitan Government or Seoul Credit Guarantee Foundation.

---

## 5. Data Quality and Limitations

The following limitations should be considered when using or interpreting the processed data.

### 5.1 Estimated Sales

The sales figures are estimates provided by the original public data source.

They should not be interpreted as verified revenue from individual cafés.

### 5.2 Estimated Sales per Store

Estimated sales per store is calculated by dividing district-level estimated sales by the number of stores.

It is an aggregate indicator and does not measure:

- Actual revenue of an individual café.
- Business operating costs.
- Rent or labor expenses.
- Net profit or profitability.
- The probability of business success.

### 5.3 Geographic and Temporal Consistency

Commercial district definitions, geographic boundaries, aggregation methods, and historical data may change over time.

Seoul's commercial district analysis data has undergone spatial-unit and historical data provision changes.

Therefore, district identifiers and time-series records should not automatically be interpreted as proof that geographic boundaries and underlying measurement methods remained identical throughout the entire analysis period.

### 5.4 Missing and Excluded Records

Not all store statistics records have corresponding estimated sales records.

Matched records with zero stores were excluded from per-store sales calculations.

Missing district-quarter observations should not automatically be interpreted as zero sales or zero business activity.

### 5.5 Prediction and Evaluation

The project's predictive models estimate the risk of a future year-over-year decline in district-level estimated sales per store.

Predictions are evaluated using historical data and time-based evaluation procedures.

Model scores and rankings should not automatically be interpreted as calibrated probabilities or guarantees of future outcomes.

The project supports preliminary business district comparison and further investigation rather than automated investment or business-opening decisions.

---

## 6. Redistribution of Processed Data

The processed datasets derived from the two identified Seoul Open Data Plaza datasets may generally be redistributed under the applicable KOGL Type 1 attribution conditions.

Any redistribution should:

1. Clearly identify the original data sources and copyright holder.
2. Include links to the original dataset pages.
3. State the applicable KOGL Type 1 license.
4. Describe material modifications made by Team NextBlock.
5. Avoid representing processed data or model predictions as official government findings.
6. Respect any additional legal restrictions or third-party rights that may apply.

The original annual source files are not required to be included in every project distribution. Users may obtain the original data from the official Seoul Open Data Plaza pages, subject to the provider's current access procedures.

---

## 7. Third-Party Materials and Software

The KOGL Type 1 terms described above apply to the identified Seoul public datasets. They do not automatically grant redistribution rights for all materials in this repository.

Other project materials, including third-party source code, images, maps, fonts, icons, and external datasets, must be reviewed under their respective licenses and terms.

Open-source Python libraries used in the project retain their own licenses. The repository's dependency declarations do not replace those licenses.

Materials with unclear publication rights should not be included in the public repository until their permitted use is confirmed.

---

## 8. Privacy and Security

This project primarily analyzes aggregated, district-level public business statistics rather than individual customer-level records.

Nevertheless, public repository submissions must not contain:

- Passwords or authentication credentials.
- API keys or access tokens.
- Private `.env` files or configuration secrets.
- Personal information that is not authorized for publication.
- Restricted datasets or third-party materials that cannot legally be redistributed.

The public release of a file should be reviewed independently of whether that file was previously available in a private development repository.

---

## 9. Academic Purpose and Disclaimer

This project was developed by Team NextBlock as part of the Business Intelligence course at Chung-Ang University.

Its objective is to explore whether historical changes in commercial district sales and store counts can help identify districts at risk of a subsequent decline in estimated sales per store.

The project is intended for academic research, data analysis, and exploratory decision support.

It does not provide financial, investment, legal, or professional business advice.

Team NextBlock does not guarantee the accuracy of future predictions, the profitability of a specific business location, or the commercial success of opening a café.

The findings and interpretations are those of Team NextBlock and do not necessarily represent the views of the original data providers or Chung-Ang University.

---

## 10. Official References

1. **Seoul Open Data Plaza — Estimated Sales by Business District**  
   https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do

2. **Seoul Open Data Plaza — Store Statistics by Business District**  
   https://data.seoul.go.kr/dataList/OA-15577/S/1/datasetView.do

3. **Korea Open Government License — Type 1 (Attribution Required)**  
   https://www.kogl.or.kr/info/licenseType1.do

4. **Seoul Open Data Plaza**  
   https://data.seoul.go.kr/

---

**Prepared by:** Team NextBlock  
**Project:** Should I Open Here?  
**License review date:** November 24, 2026
