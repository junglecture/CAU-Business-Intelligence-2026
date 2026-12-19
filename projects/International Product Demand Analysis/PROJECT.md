# International Product Demand Analysis — Final Research Specification v4

> **Final methodology, December 2026.** This revision retains the research questions, method families and seven BI modules, and integrates offline TheLook acquisition, balanced evaluation, support-aware policies and full assortment experiments.

**Course:** Business Intelligence (52718)

**University:** Chung-Ang University

**Team:** JaeHakJin, Roni, 배수홍, Deividas, 에이데다소이

**Primary dataset:** UCI Online Retail II

**Secondary dataset:** TheLook eCommerce

**Development environment:** Python, GitHub, Notion, Streamlit

## 0. Purpose and main research question

**One-line purpose:** Using collective purchasing behavior, our system tells merchandising managers when to adapt their featured products to a market and when a global assortment is enough.

**Primary research question:** Under what conditions does adapting product assortments to individual markets improve their relevance compared with a standardized global assortment?

All other research questions (section 7) support this one. Every analysis, method and dashboard page must support the main decision or a clearly identified complementary merchandising decision. Collective purchasing behavior (social computing, section 6) stays an explicit part of the purpose. In this project, relevance means representation of subsequently observed purchases, not incremental sales, causal demand or promotional uplift.

**Professor confirmation:** send the revised scenario, primary research question and social computing approach to the professor before final development, and record his reply in the Notion Decisions Log.

## 1. Project overview

Develop a Business Intelligence system that analyzes international purchasing behavior and supports data-driven product assortment, merchandising and promotional decisions across different markets.

Use historical retail transactions to identify differences in product demand, discover shared purchasing preferences among customers, identify relationships between products and determine which product recommendation strategies are most suitable for individual markets.

Integrate international demand analysis, collective purchasing intelligence, recommendation methods and experimental evaluation into an interactive decision-support application.

The system must enable business users to understand:

- Which products should be prioritized in a particular market.
- Which locally popular products are overlooked by global rankings.
- Which products have strong international demand.
- Which products are frequently purchased together.
- Whether customers exhibit shared purchasing preferences across national boundaries.
- Whether a global, localized or hybrid merchandising strategy is appropriate for a selected market.
- How reliable the available evidence is.

Connect every major analytical component to a specific business decision. Do not develop visualizations or recommendation methods without establishing their practical purpose.

## 2. Business problem

International retailers must make decisions about product assortments, promotional campaigns and product placement across markets with different purchasing characteristics.

Applying the same product selection strategy across all markets simplifies business operations but may overlook important differences in local demand. Global product rankings can also be disproportionately influenced by the retailer’s largest markets.

However, developing separate strategies for every country creates additional operational complexity. Local purchasing histories may be insufficient, unstable or disproportionately influenced by a small number of customers.

Geographic location is also an incomplete representation of purchasing preferences. Customers in different countries may exhibit similar purchasing behavior, while customers within the same country may have substantially different preferences.

Develop a system that addresses these limitations by combining global demand, local demand and collective behavioral information.

Determine when localization provides meaningful benefits and when businesses should retain a global strategy or combine global and local information.

## 3. Business Intelligence objectives

Position the project as a Business Intelligence application rather than solely a recommendation system.

Implement the following four analytical layers:

**Descriptive analytics:** Identify what customers purchased, how product demand differs between markets and how demand changes over time.

**Diagnostic analytics:** Investigate factors associated with differences in observed demand, including market size, customer concentration, purchasing patterns and product relationships.

**Predictive analytics:** Evaluate how effectively historical purchasing patterns identify products purchased in subsequent periods.

**Prescriptive analytics:** Translate analytical findings into recommendations regarding product selection, market localization and product bundling.

Connect the analytical workflow to the following decision-making process:

Historical transactions → Purchasing behavior analysis → Demand intelligence → Recommendation strategies → Performance evaluation → Business decision.

The primary deliverable is a system that supports business decisions through measurable evidence rather than a collection of unrelated analytical experiments.

## 4. Target stakeholders and business decisions

Design the application for international retail businesses, particularly merchandising managers, marketing managers and market expansion teams.

Support the following decisions:

| Business decision | System contribution |
| --- | --- |
| Selecting featured products | Rank products according to expected relevance within a market. |
| Localizing promotions | Identify products with unusually strong local demand. |
| Maintaining a global assortment | Identify products with consistently strong international demand. |
| Developing product bundles | Identify frequently co-purchased products and market-specific associations. |
| Entering or expanding markets | Examine observed demand and behavioral similarities with established markets. |
| Allocating analytical resources | Identify markets where insufficient data makes localization unreliable. |

Treat recommendations as decision-support information. Do not claim that the system directly optimizes inventory, profit, marketing expenditure or conversion rates without the necessary data.

## 5. Business scenario

Use the following scenario as the primary application and demonstration throughout the project.

An international online gift retailer operates in the United Kingdom and several European markets. The company is preparing its next promotional campaign and has a limited number of featured product slots available on each country’s online storefront.

The merchandising manager currently selects products using company-wide best-seller rankings. Most transactions originate from the United Kingdom, meaning that global rankings may primarily reflect British purchasing behavior.

The manager must decide whether to continue using a standardized global assortment or customize the assortment for individual markets.

The manager uses the International Product Demand Analysis application to:

1. Select a target market.
2. Examine its historical demand and purchasing characteristics.
3. Compare local and global product rankings.
4. Identify products with strong local demand but limited global visibility.
5. Examine product associations and shared customer preferences.
6. Compare the historical performance of global, local and hybrid recommendations.
7. Review the amount and reliability of available purchasing evidence.
8. Generate a recommended assortment for the upcoming campaign.
9. Identify potential product bundles and complementary products.
10. Export the resulting product selection and supporting evidence.

The system must explain the recommended action and its supporting evidence.

A market with extensive and consistent local purchasing history may benefit from a localized assortment. A smaller market with limited purchasing history may benefit from a hybrid or global strategy.

Determine these outcomes through experiments rather than assuming that localization is always beneficial.

## 6. Social computing

Use collective customer purchasing behavior as the central social computing component.

Represent customers as contributors to a shared information system through their historical product interactions. Use these interactions to discover collective preferences and relationships that are not directly available from individual product descriptions or geographic information.

Implement three complementary representations of collective behavior.

### 6.1 Geographic communities

Treat customers within the same market as a geographically defined group.

Analyze aggregated purchasing behavior to identify products that are particularly relevant to that group.

Compare geographic groups without assuming that country-level differences represent cultural differences.

### 6.2 Behavioral communities

Construct customer purchasing profiles from historical product interactions.

Identify groups of customers with similar purchasing preferences regardless of their country.

Use these groups to investigate whether collective behavioral similarities provide information beyond geographic segmentation.

For each sufficiently supported behavioral group:

- Identify its characteristic products.
- Examine its geographic composition.
- Compare its purchasing patterns with other groups.
- Generate group-specific product rankings.

Allow customers from different countries to belong to the same behavioral group.

### 6.3 Collective product relationships

Construct product relationships from customer purchase histories and shopping baskets.

Represent products as related when they are repeatedly purchased together or purchased by customers with similar historical preferences.

Implement item-based collaborative filtering and market basket analysis to extract useful information from collective customer interactions. Both are planned deliverables, evaluated as separate tasks from market-level assortment selection. Behavioral community recommendations remain a primary market-level method.

Use collaborative information to identify complementary products, alternative recommendations and opportunities that are not visible through popularity rankings alone.

### 6.4 Geographic versus behavioral intelligence

Compare recommendations generated using geographic information with recommendations generated using collective behavioral information.

Investigate whether geographically defined markets provide sufficient information or whether behavioral similarities improve product selection.

Integrate behavioral recommendations into the merchandising application by allowing managers to examine the purchasing communities represented within a selected market.

Keep the distinction between collective purchasing behavior and direct social interaction explicit. The datasets do not contain friendship networks, social influence measurements or interpersonal communication. Do not interpret product associations as evidence that customers influence one another.

## 7. Research questions

**Primary research question:** Under what conditions does adapting product assortments to individual markets improve their relevance compared with a standardized global assortment?

Supporting research questions:

**RQ1.** How does observed product demand differ across international markets?

**RQ2.** To what extent do global product rankings represent the purchasing behavior of individual markets?

**RQ3.** Under what conditions do country-specific recommendations outperform global recommendations?

**RQ4.** Can hybrid recommendation methods improve product selection in markets with limited purchasing histories?

**RQ5.** Can collective behavioral information provide additional recommendation value beyond geographic segmentation?

**RQ6.** How do product associations and customer purchasing communities differ across markets?

**RQ7.** How stable are recommendation strategies across different historical evaluation periods?

Translate the answers into practical merchandising guidance.

## 8. Originality and technical contribution

Develop an integrated market-adaptive Business Intelligence framework rather than a standard sales dashboard or isolated recommendation model.

Establish the project’s contribution through the following components:

- Direct comparison of global, geographic and collective behavioral recommendation strategies.
- Analysis of the conditions under which localization is beneficial.
- Identification of purchasing communities that extend across geographic boundaries.
- Adaptation of recommendations according to the amount and reliability of local data.
- Comparison of product associations across markets.
- Chronological evaluation of recommendation performance.
- Conversion of experimental findings into actionable merchandising recommendations.
- Integration of analysis, recommendations and evaluation into a single business-oriented application.

The individual analytical algorithms do not need to be novel. The contribution is their integration into a comparative framework that addresses international merchandising decisions. In addition to independent product popularity, compare greedy order-coverage assortment selection under the same global and local contexts. This tests whether accounting for overlap between products in baskets improves the use of limited promotional slots, separately from the effect of localization.

Do not introduce unnecessarily complicated algorithms solely to increase technical complexity.

## 9. Dataset strategy

### 9.1 Primary dataset: UCI Online Retail II

Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii

Use UCI Online Retail II as the primary research dataset.

The dataset contains 1,067,371 historical transaction-line records from a UK-based online retailer between December 2009 and December 2011.

The available information includes:

| Field | Purpose |
| --- | --- |
| Invoice | Identify shopping baskets and transactions. |
| StockCode | Identify individual products. |
| Description | Display and interpret products. |
| Quantity | Measure purchased quantities. |
| InvoiceDate | Establish chronological purchasing behavior. |
| Price | Calculate recorded transaction value. |
| Customer ID | Construct customer purchasing profiles. |
| Country | Identify geographic markets. |

Use both years of the dataset.

Download the data directly from the official source and document its license, original structure and preprocessing requirements.

Preserve the original data separately from processed datasets.

### 9.2 Secondary dataset: TheLook eCommerce

The supplied [Kaggle export](https://www.kaggle.com/datasets/mustafakeser4/looker-ecommerce-bigquery-dataset) is a separate synthetic supplementary dataset. Accept local ZIP or CSV directories using `--local-source` or `IPDA_THELOOK_SOURCE`; local use requires no cloud or Kaggle API credentials. Preserve the optional schema-inspected, dry-run and billing-capped BigQuery alternative.

Validate actual schemas, all primary/foreign keys, order completeness, timestamps, statuses, country, product, category and pricing semantics. Inspect inventory, distribution centers and events when present; exclude browsing, inventory availability and personal attributes from model features. Preserve archive/file checksums and observed coverage. An unknown snapshot/version date remains unknown, not the latest official BigQuery snapshot.

Use gross fully delivered baskets, including later-returned deliveries. Canonical time is the maximum order creation, item creation and delivery timestamp over all order items. This conservatively handles items created after order creation or delivery. Final status and future returns do not select historical purchases. Distinct source item IDs represent units; sale price determines value. USD is an inherited convention because the CSV has no currency field. Snapshot country/category have no historical change log; disclose that limitation.

Do not apply UCI cancellation, duplicate-line or administrative-code rules mechanically to this dataset. Evaluate datasets independently; synthetic behavior does not establish commercial replication.

### 9.3 Multi-dataset requirements

Process the datasets independently.

Reuse the same analytical pipeline, method interfaces and evaluation definitions wherever applicable.

Keep dataset-specific product identifiers, customer identifiers, monetary values and market statistics separate.

Do not merge unrelated retail businesses into a single customer population or product catalog.

The full project includes both datasets. Develop and validate the common pipeline against UCI and run the same applicable experiments independently on the fixed TheLook snapshot. Dataset-specific exceptions, unavailable fields, sample restrictions and any failed eligibility checks must be recorded, not silently ignored.

## 10. Data preparation

Create a reproducible preprocessing pipeline.

Perform the following operations:

1. Inspect the original files and column definitions.
2. Combine the required UCI worksheets.
3. Standardize column names and data types.
4. Parse transaction dates.
5. Preserve identifiers as identifiers rather than numerical measurements.
6. Identify cancellations, returns and invalid transactions.
7. Identify exact duplicate records and document the treatment of duplicates.
8. Identify non-merchandise product codes, including administrative charges where applicable.
9. Normalize product descriptions while preserving product identifiers.
10. Investigate missing customer identifiers.
11. Create consistent transaction and basket representations. Verify that each canonical order maps to one country, at most one identified customer and one partition; investigate conflicting invoice/customer mappings and use a documented stable order key where needed. Never treat transaction lines as independent orders.
12. Calculate recorded transaction value.
13. Produce data quality and market coverage summaries.

Do not remove all transactions with missing customer identifiers from the entire project.

Retain otherwise valid anonymous transactions for demand analysis, global and local rankings, and basket-level analysis. Restrict customer-level behavioral modeling to records with valid customer identifiers.

Separate positive purchases from cancellations and returns. Use positive completed purchase records for the primary demand and recommendation analysis. For UCI, exclude cancellation invoices and nonpositive quantity/price from the paid-purchase analysis; do not describe positive invoices as verified fulfilled orders. Report return-related information separately where appropriate. Count an order-product pair only once for binary metrics and baskets; aggregate quantity and value across valid lines. Keep identified and anonymous order counts distinct. Perform only deterministic row-level cleaning globally; learn frequency-based filters, catalog activity, customer profiles, eligibility and any fitted transformations using data available at the corresponding origin.

Document the reasoning behind each consequential cleaning decision.

### 10.1 Common analytical schema

Use the following standardized transaction structure:

| Column | Type | Description |
| --- | --- | --- |
| dataset_id | String | Source dataset identifier |
| order_id | String | Transaction or invoice identifier |
| customer_id | Nullable string | Customer identifier |
| product_id | String | Product identifier |
| product_name | String | Product description |
| country | String | Market identifier |
| order_datetime | Datetime | Purchase timestamp |
| quantity | Numeric | Purchased quantity |
| unit_price | Numeric | Recorded unit price |
| transaction_value | Numeric | Quantity multiplied by unit price |
| currency | String | Dataset-specific currency |

Store the canonical processed dataset in Parquet format.

Maintain optional dataset-specific fields separately.

### 10.2 Market eligibility

For UCI, use the United Kingdom as the dominant-market reference. For TheLook, identify the reference market using the largest valid order count in its initial training period and keep that reference fixed across origins. Include every market that meets the eligibility rules at a given historical origin. Use approximately three to five non-reference markets for the main UCI presentation, not as an arbitrary restriction on evaluation. Report the selection rule and all eligible market results in the dashboard and report.

Separate eligibility by task:

| Task | Required historical evidence |
| --- | --- |
| Descriptive analytics and global fallback | Any valid historical orders; show counts and flag limited support. |
| Local and hybrid recommendations | At least 50 valid historical orders for strategy-selection eligibility; generate exploratory local rankings below that level but do not automatically select them. |
| Behavioral market recommendation | At least 200 valid historical orders, 30 distinct identified customers and at least 50 identified orders in the market. The fitted community model must also meet the checks in Method D. |
| Market-specific association rules | At least 200 historical baskets and the minimum co-purchase support in section 13. |
| Automatic adaptive strategy selection | Historical eligibility for the method plus validation support specified in section 14. |

The thresholds are predefined operational defaults for this experiment, not established industry standards. Use the same thresholds for both datasets; evaluate sensitivity to training-order counts (25, 50, 100, 200, 500 and 1,000 where feasible). Determine eligibility at each training cutoff and record it; do not use future activity to select countries. Freeze the eligible methods and market universe for that origin before the final test; report future orders from newly observed markets separately as a global-fallback diagnostic.

For the primary market comparison, use a common country-window cohort for the methods being compared and report the eligible subset and its order coverage. Also report the operational results with documented fallbacks for all historically observed markets that have test orders. If a historical market has zero test orders, its test metric is undefined, not zero. Do not drop small markets from descriptive analysis or hide low-support results.

### 10.3 Wholesale influence

Investigate the effect of bulk purchases and customer concentration.

Use distinct-order frequency as the primary popularity measure rather than total quantity.

Compare alternative demand measures based on:

- Distinct orders.
- Distinct customers.
- Units purchased.
- Recorded transaction value.

Examine how results change when unusually large orders or dominant customers are excluded or downweighted. Define a high-volume order as one above the training-period 99th percentile of total positive units per order; define a dominant identified customer as one above the training-period 99th percentile of cumulative positive units per customer. Learn thresholds within each origin from the applicable historical fit period; report counts, customer and order shares, and tie handling. Apply the frozen order-size threshold to held-out orders only to construct a labeled sensitivity subset, never to select or tune models on test outcomes. For the customer-exclusion sensitivity, remove the historical IDs flagged as dominant from training and evaluation; anonymous orders remain. Report both full-population and filtered metrics on identical cohorts for all compared methods.

Do not classify customers as wholesalers solely because they have large transactions. Refer to them as high-volume or bulk-purchasing customers unless sufficient supporting information is available.

## 11. Exploratory data analysis

Produce a structured analysis of the retail environment before implementing the final recommendation strategies.

### 11.1 Global demand

Analyze:

- Total orders and transaction lines.
- Unique products and customers.
- Recorded purchase value.
- Purchased quantities.
- Monthly and seasonal purchasing patterns.
- Distribution of product popularity.
- Customer and order concentration.

### 11.2 International demand

For each eligible market, analyze:

- Number of orders and customers.
- Recorded purchase value.
- Average basket size.
- Average transaction value.
- Product diversity.
- Product popularity concentration.
- Market share within the retailer’s observed transactions.
- Purchasing activity over time.

### 11.3 Relative product demand

Calculate local product penetration as the proportion of orders in a selected country containing a particular product.

Calculate global product penetration using the equivalent measure across the global training dataset.

Define local demand lift as:

Local product penetration / Global product penetration.

Use this measure to identify products that are disproportionately popular within particular markets.

Require at least five local orders containing a product before highlighting it as high-lift; retain the unfiltered product statistics for transparency. Treat zero-denominator lift as undefined and display the local/global counts alongside lift. For interpretation, optionally compare with the rest-of-world penetration excluding the target country; the primary global baseline still includes the target country.

Display both lift and underlying order counts.

### 11.4 Market similarity

Construct market-level product preference vectors using normalized purchasing frequencies.

Calculate similarities between markets using cosine similarity.

Visualize the results using a similarity matrix.

Identify markets with similar purchasing patterns and investigate whether their similarity remains stable across different periods.

Do not interpret observed market similarity as cultural similarity.

## 12. Recommendation methods

Implement all recommendation methods through a consistent interface.

Every method must produce a ranked list of eligible products and their scores for a defined recommendation context. Use the same historical candidate catalog within each origin and dataset for fair global/local comparisons. Use deterministic descending-score ordering with product_id as the final tie-breaker; rank positive method scores first and use the global ranking to fill any unfilled slots with positive historical support, exclude duplicates, and report fallback counts. If fewer than K candidates exist, return all available products and flag the shortfall. Fit each method only on its historical input. Market-level scores are order penetration or an explicitly labeled alternative score, not purchase probabilities or expected revenue.

Use historical data available before the recommendation date; all method parameters, filtering rules and fit state must be associated with a specific cutoff and configuration.

### Method A: Global popularity baseline

Rank products using the proportion of all valid historical orders containing each product, including the target market, anonymous orders and markets not individually eligible for local modeling. This is the retailer-wide business-as-usual baseline, not an equal-weighted country average.

Recommend the same global top-K products to every market.

Use this method as the primary baseline.

### Method B: Country-specific popularity

Rank products according to historical order penetration within the selected country.

Generate a separate recommendation list for each market.

Compare each local ranking with the global baseline.

### Method C: Hybrid global-local popularity

Combine global and local order penetration on the same scale:

Hybrid score = w × local penetration + (1 − w) × global penetration.

Implement fixed-weight candidates w ∈ {0, 0.25, 0.50, 0.75, 1}. Also implement an evidence-adaptive variant with w = n / (n + τ), where n is the number of valid historical orders in the selected market and τ ∈ {50, 200, 500, 1000}. Zero local orders implies w = 0.

At each origin, fit all candidates on training data and evaluate them on the validation period at K = 10. Select one shared hybrid configuration (fixed weight or adaptive τ) by maximizing the unweighted mean validation Order Hit Rate@10 across markets with at least 50 training orders and adequate validation support (section 14). Resolve equal scores by preferring the adaptive variant, then the stronger global shrinkage (smaller fixed weight or larger τ). If no markets meet validation support, use adaptive τ = 200 and label the default. Freeze the selected configuration before test evaluation and recompute n using the full historical fit period when refitting. Report fixed and adaptive variant results separately as diagnostics; the selected hybrid family is Method C in the main comparison. Do not choose weights using final test results.

### Method D: Behavioral community recommendations

Construct a sparse binary customer-product matrix using identified customers and historical positive purchases only. Use dataset-specific customer IDs and the historical product catalog. L2-normalize customer profiles to reduce the influence of purchase volume. Use TruncatedSVD with up to 50 components (bounded by matrix dimensions), followed by L2 normalization and K-means (random_state = 42, n_init = 10). Fit all transformations and cluster assignments on the historical fit data only.

Compare feasible cluster counts in {4, 8, 12}. Use the best training-only silhouette score on a deterministic sample of up to 2,000 customers, subject to all groups containing at least 10 identified customers; break ties in favor of fewer groups. Require finite positive silhouette and at least two valid groups. Report cluster sizes, silhouette, characteristic products, geographic composition and stability across seeds 42, 43 and 44 (adjusted Rand index on the same customers). Report instability; do not assume clusters correspond to meaningful cultures or social relationships.

For each group, calculate product penetration over the identified historical orders belonging to its members. For each market, calculate the fraction of identified historical orders belonging to each group (order-weighted composition). The behavior-informed score is the sum of group-level product penetrations weighted by those fractions. Compare customer-weighted composition as a sensitivity experiment. Report identified-order coverage by country and an identified-order-only popularity comparison to assess the effect of missing IDs. Market-level evaluation still includes all valid future orders, including anonymous orders.

To account for incomplete customer coverage, blend the community score with the chosen hybrid popularity score: final behavioral score = q × community score + (1 − q) × hybrid score, where q is the market's fraction of identified historical orders. Report q and both score components. This uses anonymous purchases through the hybrid component without inventing identities. Use only historically assigned customers and their historical orders; do not infer group membership from test purchases. Refit clusters and market compositions at each permitted cutoff.

If clustering fails the feasibility checks or a market is ineligible, return an explicitly flagged hybrid fallback for operational use; do not count that fallback as evidence for clustering. Also implement the following independent collective-intelligence fallback experiment to preserve social computing in the event of unusable communities: form market preference vectors from historical identified and anonymous orders, use cosine similarity to select up to three other historically observed markets with at least 50 orders and positive similarity, and combine their order-penetration vectors with normalized similarity weights. If no qualifying neighbors exist, use the hybrid ranking and flag the fallback. Evaluate this cross-market behavioral transfer against global, local and hybrid rankings under the same protocol; never silently relabel it as the customer-community method. The fallback is not an automatic substitute in the primary four-method comparison; if used for strategy selection, report it separately as a predefined alternative variant.

### Method E: Item-based collaborative filtering

Construct product similarities from customer-product interactions.

Use cosine similarity on sparse binary customer-product interactions. Retain at most 100 positive-similarity neighbors per product, require at least three identified customers purchasing both products, and rank candidates by the sum of similarities to the products in the customer’s historical profile divided by the number of profile products. Use the same deterministic tie-breaking and candidate rules as other methods.

Recommend products based on their relationships with products in a customer’s historical purchasing profile.

Use minimum interaction requirements and sparse calculations to maintain computational efficiency.

Provide a popularity-based fallback for customers with insufficient historical interactions.

Evaluate this method separately as a personalized recommendation task. Do not directly compare personalized recommendation scores with market-level recommendation scores as if they represented identical business decisions.

Incorporate its results into the application as a product-discovery feature with anonymized example profiles. Do not expose customer-level identifiers or imply that personalized scores answer the market-level assortment question.

### Method F: Greedy order-coverage assortments

Implement two variants using the same historical catalog and budget: global greedy and country-specific greedy. Starting with an empty set S, select the product that covers the largest number of historical orders not already covered by S. Repeat until K products are selected. Use sparse binary order-product representations or efficient inverted indices. Resolve equal marginal gains using historical global penetration and then product_id. If remaining marginal gains are zero, fill from the ordinary popularity ranking and record the fallback.

This directly optimizes the historical counterpart of Order Hit Rate@K, accounting for overlapping baskets. Compare global greedy with global popularity and local greedy with local popularity; compare global greedy with local greedy to distinguish localization from the ranking objective. Use the same validation and test windows, catalog and K values. Keep these comparisons separate from the primary A–D strategy selector so that its agreed comparison remains interpretable. Report marginal coverage gain per selected product. No claim of optimal future coverage or causal promotional effect is permitted.

## 13. Product association analysis

Identify relationships between products frequently purchased within the same invoice.

Construct binary basket-product representations.

Use FP-Growth or another suitable frequent itemset algorithm to identify product associations.

Calculate:

- Support.
- Confidence.
- Lift.
- Co-purchase count.

Generate global and market-specific association results.

Mine pairwise rules (maximum itemset length = 2) for the primary implementation, with at least 10 global co-purchase baskets or 5 local co-purchase baskets and positive lift above 1. Use FP-Growth or sparse pair counting with equivalent results; avoid dense basket-product matrices. Retain directional rules A → B with support = n(A,B)/N, confidence = n(A,B)/n(A), lift = confidence/(n(B)/N). Use confidence as the primary complementary ranking score, then lift, co-purchase count and product_id as tie-breakers. Show support counts and do not treat high lift alone as reliability. For sparse local markets, show global rules with a fallback label. Compare local and global rules using the same held-out baskets where both are eligible.

Identify associations that are consistently observed rather than relying exclusively on unusually high lift values.

For a selected anchor product, display complementary products and the supporting association statistics.

Support the following applications:

- Product bundles.
- Cross-selling suggestions.
- Complementary promotional campaigns.
- Comparison of market-specific product relationships.

Use a separate evaluation procedure to determine whether associations identified historically are reproduced in future baskets.

Do not claim that offering a bundle will increase sales without experimental evidence.

## 14. Original market-adaptive strategy selection

This policy remains a baseline. Section 30 defines the principal revised evidence-aware policy and comparative evaluation.

Develop a reproducible decision policy, not a hindsight ranking of test results. At each origin, compare A (global), B (local), C (validation-selected hybrid) and D (behavioral communities). The primary selector uses Order Hit Rate@10 and a predefined minimum meaningful improvement of 1 percentage point (0.01 absolute). This is an experimental decision threshold, not a claim about financial break-even. Report sensitivity at 0, 0.005, 0.02 and 0.05 without using final tests to select the deployed rule.

Apply the following procedure for each market:

1. Assess eligibility from the training period (section 10.2). Fit all eligible candidates and generate validation lists using training data only. A candidate that merely returns another method's fallback is not independently eligible for selection.
2. Require at least 50 validation orders overall and at least 20 orders in each of the two calendar-month validation blocks. If this condition is not met, select the global baseline and flag insufficient validation evidence. This support criterion applies to automatic selection, not descriptive rankings.
3. Calculate each candidate's pooled validation hit rate and its paired difference from the global baseline on the identical orders. A non-global method qualifies only if its pooled improvement is at least 0.01 and its improvement is nonnegative in both monthly blocks.
4. Among qualifying methods, find the highest pooled validation hit rate. Choose the simplest qualifying method within 0.01 of that value, using the predefined complexity order global, local, hybrid, behavioral. If no non-global method qualifies, retain global. Simplicity is a practical proxy for implementation and maintenance complexity, not a measured monetary cost.
5. Freeze the selected strategy, hyperparameters and eligibility for that country-origin. Refit the chosen model using training plus validation data, then generate a recommendation before the test period begins. Refit historical statistics, but do not change the selected strategy based on test information. If the refit cannot produce a valid model, use its documented fallback and record the actual method used.
6. Evaluate this adaptive policy as a separate method on unseen orders, against the fixed global baseline and the fixed individual strategies. Report chosen-method frequencies, performance gains and losses, support and fallback reasons. An oracle that selects the best test method may be shown only as a clearly labeled retrospective upper bound, never as the policy's achieved result.

The policy is validated at K = 10; use the same selected strategy for K = 5 and 20 sensitivity experiments to assess whether the decision generalizes across slot budgets. Do not reselect strategies on test data. For user-selected K outside those values, allow ranking generation but label the strategy evidence as validated at K = 10 only.

Use market size, customer coverage, repeat purchasing, local-global ranking overlap, market similarity and historical stability to explain the selected strategy and analyze the research question. Do not insert these features into an unvalidated decision score. Report bootstrap uncertainty (section 15.7) alongside the validation decision, not as a post-hoc rule for changing it.

Store the selection evidence per market and origin: candidate methods, eligibility, validation counts, monthly hit rates, pooled hit rates, paired improvements, configured threshold, selected and actual method, fallback reason, training cutoff and configuration ID. Generate explanations directly from these outputs. Never hardcode a preferred country-specific strategy.

## 15. Evaluation framework

Conduct a chronological, reproducible evaluation of all primary recommendation methods.

Define the experimental protocol before reviewing final test results.

### 15.1 Chronological split

Use a single predefined expanding-window (rolling-origin) evaluation protocol instead of mixing a 60/20/20 split with separately defined seasonal experiments. All boundaries are half-open intervals [start, end), in the dataset's documented time convention. The entire order belongs to the partition determined by its canonical timestamp.

For UCI Online Retail II, use the following calendar windows:

| Origin | Training period | Validation period | Final test period |
| --- | --- | --- | --- |
| UCI-1 | 2009-12-01 to 2010-12-01 | 2010-12-01 to 2011-02-01 | 2011-02-01 to 2011-04-01 |
| UCI-2 | 2009-12-01 to 2011-04-01 | 2011-04-01 to 2011-06-01 | 2011-06-01 to 2011-08-01 |
| UCI-3 | 2009-12-01 to 2011-08-01 | 2011-08-01 to 2011-10-01 | 2011-10-01 to 2011-12-01 |

This gives three non-overlapping two-month test windows, including Q4 and non-Q4 periods. Use both source worksheets. Exclude the incomplete December 2011 month from the main test windows; retain its observations for descriptive analysis and a separately labeled partial-period diagnostic if desired. Verify source coverage and order counts before execution; if a documented data issue requires a boundary change, record the reason and revised dates before accessing final results.

For TheLook, use the same relative 12-month initial training, two-month validation and two-month test schedule with successive origins four months apart, based on the most recent 24 consecutive complete calendar months available in the fixed snapshot. If fewer than 24 complete months are available, use the longest feasible complete-month history, retain three non-overlapping two-month test windows and two-month validation windows if possible, and record any shortened initial training period; if fewer than 13 consecutive complete months are available, report the dataset as insufficient for the full comparable protocol and run only explicitly labeled feasible experiments. Freeze dates in configuration before running final tests. Keep monetary units, markets and results separate by dataset.

At each origin:

- Fit candidate models, candidate eligibility, customer transformations, market eligibility, association rules and preprocessing statistics using training data only.
- Generate one fixed recommendation list per market and K before the validation period; use the validation period to select permitted hyperparameters and the policy in section 14. Do not update recommendations within that validation period.
- Freeze settings, then refit using training plus validation data where applicable. Generate the final lists before the test start and evaluate against the complete test period without updating them mid-period.
- Apply identical boundaries, target order definitions and budgets to all methods. Test windows are disjoint; earlier test transactions may enter a later origin's historical training period because they are then legitimately known. The entire protocol, hyperparameter grids and decision rules must be frozen before inspecting any final test outcomes. Do not use earlier test performance to revise later rules.
- Store per-origin artifacts, configuration hashes, data cutoffs, counts, candidate lists and evaluation outputs. Keep development/validation results separate from final tests; after opening final results, any method changes must be labeled exploratory rather than an untouched confirmatory evaluation.

Use the three origins for primary conclusions; report each separately and aggregate as described in section 15.7. Do not claim a causal seasonal effect from only three periods; time, market composition and assortment can also change.

### 15.2 Market-level evaluation

Evaluate the global, local, hybrid and behavioral market-level recommendation methods using identical recommendation budgets.

Use K = 10 as the primary recommendation budget.

Include K = 5 and K = 20 as sensitivity analyses.

Generate recommendations before the evaluation period and measure how well they represent subsequent purchases. Evaluate A–D, the adaptive strategy policy and the paired greedy variants; keep personalized and complementary-product tasks separate. Use every valid positive held-out order in each comparison cohort, regardless of customer ID or presence of historically unseen items. Use paired order-level hit indicators, identical denominators and the same K for all methods. For unavailable local or behavioral methods, report both common-cohort direct method comparisons and operational fallback-inclusive results. Include a dedicated A–D common-cohort table and A–C common-cohort table, with their coverage, alongside the policy-versus-global comparison over the full historically observed market cohort. Record requested K, actual list size and fallback status.

### 15.3 Evaluation metrics

For market-level comparisons, K refers to the number of featured products per market, not the number of products purchased in an order. Save order-level hit indicators and the corresponding order and customer keys for internal paired evaluation; publish aggregated results rather than customer identifiers.

**Primary metric: Order hit rate@10**

Calculate the proportion of held-out orders containing at least one recommended product: sum of 1[recommended set intersects distinct order products] divided by the number of eligible held-out orders. This is binary per order and not directly weighted by quantity; frequent customers can still contribute many orders. The greedy method directly optimizes its historical analogue; independent popularity is a simple baseline rather than an exact optimizer of set coverage.

**Revenue coverage@K (additional business metric)**

Calculate the proportion of recorded future purchase value associated with the recommended K products.

Interpret this as the proportion of observed future purchase value represented by the selected assortment, not additional revenue generated by recommendations. Report it with and without high-volume orders, because bulk purchases dominate revenue.

**Recall@K**

For each held-out order, calculate the proportion of its distinct purchased products included in the recommendation list. Average across orders.

**Quantity coverage@K**

Calculate the proportion of future purchased quantities represented by recommended products.

**Product coverage**

Report the number of unique recommended product IDs across markets divided by the size of the common eligible historical catalog, plus the number of unique products as a count. Use a fixed dataset-origin cohort for comparisons.

**Ranking overlap**

Compare the similarity of global, local, hybrid and behavioral recommendation lists using Jaccard similarity of top-K sets; report overlap counts as well. Treat a comparison of two empty sets as undefined.

**Relative improvement**

Measure the percentage change in performance relative to the global popularity baseline: (method − baseline) / baseline × 100. Report absolute differences in percentage points alongside relative changes; when the baseline is zero, relative change is undefined. Return undefined (not zero) for all metrics with zero denominators. Save numerator and denominator where applicable. Report quantity and value coverage as ratios of totals, and order recall as the mean of per-order fractions.

### 15.4 Candidate eligibility

Use as the primary catalog all merchandise product IDs observed in valid purchases before the corresponding recommendation cutoff. All methods share this catalog within a dataset-origin; local support may be zero. Do not use test purchases to decide availability, select candidates or remove historically unpopular products.

Implement a second, recency-filtered experiment restricting the catalog for every method to products purchased at least once globally in the 90 days before the cutoff. Recompute lists and evaluation under this restriction, preserving the same held-out order denominator; use the same policy configuration rules in validation and test for this separate experiment. This is a proxy for likely active merchandise, not verified inventory or actual storefront availability.

Report catalog size, actual recommendation list length, the share of test product occurrences and recorded value outside each historical catalog, and orders containing only unseen/excluded products. Keep these purchases in primary coverage denominators. Also report a warm-item diagnostic that intersects held-out baskets with the eligible catalog, excludes baskets empty after intersection and clearly reports the changed denominator. Do not compare metrics across different denominators as if they were equivalent.

### 15.5 Personalized evaluation

Evaluate Method E independently using the same chronological origins and shared catalog. Construct one profile per identified customer using only purchases before the cutoff. Generate one fixed top-K list per customer and compare against their later orders; repeat purchases are permitted in the primary experiment because this retailer may sell replenishable or repeatedly purchased goods. Add a novel-item-only sensitivity experiment with previously purchased products removed from both recommendation candidates and targets; report the resulting denominator.

Compare against global and country-specific popularity under the same profile, candidate and repeat-purchase rules. For warm customers, use their most recent historically known country for the country-specific baseline (deterministic tie-breaking if needed). For Method E, fill missing positively scored slots from global popularity and report the fallback count. For cold customers or customers with insufficient history, use the global fallback; a country-specific cold-start comparison is permitted only if country is explicitly provided as a query-time context, not inferred from their future purchases. Exclude anonymous records from personalized metrics and report their share separately. Define warm as at least one valid identified historical purchase and cold as none; report profile size and fallback reason. Report macro-average per-customer recall@K of distinct future target products, order hit rate@K, cohort size and fallback rate separately for warm and cold customers. Keep personalized findings separate from market-level conclusions.

### 15.6 Association evaluation

**Owner:** 에이데다소이, using the shared split and evaluation functions from the Evaluation Lead.

Learn rules from historical data only. For each future basket with at least two distinct products, use each distinct historically eligible product in turn as an anchor; hide all other basket products. Rank up to K = 5 complementary products using the historical rules for that anchor, excluding the anchor itself. Use the same anchors and targets for every method; rank the popularity baseline by historical order penetration excluding the anchor. Fill missing global rule slots from global popularity and missing local rule slots from local popularity, then global popularity if necessary; report fallback frequency. Compare global rules, eligible local rules and corresponding popularity baselines; include the UK and at least one eligible non-UK market for UCI, and the reference market and at least one other eligible market for TheLook, if supported.

For each anchor compute recall@5 of the hidden products and a binary hit indicator; average across anchors within each basket, then across baskets so large baskets do not dominate. Keep unseen hidden items in the denominator; report anchor eligibility and the number of excluded baskets. Report co-purchase support/lift in future baskets for historically selected rules (undefined when relevant denominators are zero), not rules discovered by mining test data and then retrospectively claiming success. Keep this task separate from market assortment evaluation.

### 15.7 Robustness analysis

Run the following experiments with fixed configurations and identical comparison cohorts:

- Per-country and per-origin results, unweighted country-average performance, and order-weighted overall performance. Within an origin, macro-average over countries with defined metrics; for a pooled cross-origin country result, sum its order-level numerators and denominators for ratio metrics (or average order-level contributions for mean metrics). Then report the macro-average over countries and micro-average across all orders, with explicit cohort counts. Also show the three origin-level macro scores and their range. Do not average percentages with incompatible denominators.
- K = 5 and 20, high-volume order and dominant-customer sensitivity, alternate demand measures, catalog recency, and behavioral customer-weight versus order-weight sensitivity.
- Historical data availability: for each sufficiently large market, repeatedly restrict local historical orders to n ∈ {50, 100, 200, 500, 1000} using complete-order sampling without replacement and 10 fixed seeds (42–51). Keep other countries and the held-out target population unchanged. Remove omitted local orders from all method inputs for that experiment, including global statistics, community fitting and candidate construction, to avoid giving one method hidden access to restricted data. Within an origin and seed use a common reduced catalog and training set. Use the same validation protocol and maintain the corresponding restriction when refitting (sample from all permitted pre-test orders at the same n); report infeasible cells. A separate fixed-global-catalog experiment may be labeled as transfer from a retailer that retains central history. Plot improvement versus n, report means and variability; these are simulated information constraints, not independent countries or causal effects.
- Compare conditions associated with localization benefit using pre-cutoff market order count, identified-order share, repeat purchasing, product concentration, local-global ranking overlap and market similarity. Show paired gains and supporting plots; with a small number of markets/origins, treat associations as exploratory, not a general predictive law. Evaluate the adaptive policy on test data as its own method.
- Estimate paired uncertainty for the primary hit-rate difference versus global, for each main eligible country-origin and the pooled operational policy where feasible. Use 1,000 bootstrap replicates (seed 42). For identified orders resample customer clusters with replacement, keeping all that customer's relevant orders together; treat each anonymous order as its own cluster and disclose the unobservable dependence. For pooled results, preserve customer clusters across included origins and markets within a dataset, use the same sampled clusters for all compared methods and recompute the stated aggregation. Report percentile 95% intervals, point differences, counts and low-support warnings; do not interpret them as causal effects or use final intervals to tune selection. Report undefined replicates and do not report an interval if fewer than 95% are valid. Bootstrap is descriptive uncertainty under the assumed dependence structure, not a guarantee of future stability.

Report weak, unstable and negative findings rather than excluding them. If computational constraints affect an experiment, record the actual limitation and affected outputs; do not replace missing results with fabricated values.

## 16. Hypotheses

Evaluate the following hypotheses:

**H1:** Product demand distributions differ across international markets.

**H2:** Global product rankings disproportionately reflect purchasing behavior in the retailer’s largest markets.

**H3:** Country-specific recommendations improve future purchase coverage in at least some markets.

**H4:** Hybrid recommendations provide more stable performance than purely local recommendations in markets with limited historical data.

**H5:** Collective behavioral recommendations provide additional information beyond geographic popularity.

**H6:** Product associations differ across markets but some relationships remain internationally consistent.

**H7:** The preferred recommendation strategy depends on market characteristics and historical data availability.

Treat these hypotheses as research expectations rather than predetermined conclusions.

## 17. Interactive Business Intelligence application

Develop the final prototype using Streamlit and Plotly.

Design the application for a business user rather than a machine learning researcher.

Provide clear navigation between the following modules.

### 17.1 Executive overview

Display:

- Historical purchase value.
- Number of orders and customers.
- Number of observed markets.
- Product catalog size.
- Demand trends.
- International demand distribution.
- Summary of recommendation performance.

Allow filtering by dataset, market and historical period. Treat descriptive date filters as reporting filters only; they must not silently change the historical cutoff of a recommendation or the comparison cohort of an evaluation. Show observed date range and dataset currency.

### 17.2 Market intelligence

Allow users to select a target country and examine:

- Market size and purchasing activity.
- Local best-selling products.
- Comparison with global product popularity.
- Products with high local demand lift.
- Market similarity.
- Historical demand trends.
- Customer concentration.

### 17.3 Assortment planner

Make this the primary business application.

Allow users to select:

- Target market.
- Number of available product slots (5, 10 or 20 for evaluated results; other budgets from 1 to 50 may be generated from the precomputed historical ranking or greedy selection sequence, but must be labeled unevaluated).
- Recommendation strategy.
- Supported historical campaign origin (the three configured test starts, with the last observed cutoff optionally added for a clearly labeled historical demonstration). Do not offer arbitrary dates unless a leakage-safe artifact for that cutoff exists.

Display:

- Ranked recommended products.
- Global and local popularity.
- Historical support.
- Local demand lift.
- Recommendation scores.
- Relevant recorded purchase values.
- Reasons for product inclusion.
- Selected strategy and supporting evidence.

Provide an option to compare global and localized assortments side by side.

Allow the recommended product list to be exported as CSV.

Clearly distinguish historical evaluation results from recommendations intended for future business use. For each origin, show only pre-cutoff evidence in the assortment planner; display future test outcomes exclusively in the evaluation view, marked retrospective. Default to the latest evaluated origin and K = 10; display the active origin, catalog, method, support, fallback reason and whether the chosen K has been evaluated. For an arbitrary supported slot count, use precomputed top-50 lists from the same frozen origin; never retrain on demand or silently extrapolate evaluation scores. Explain that historical product availability is unknown.

### 17.4 Collective purchasing intelligence

Display:

- Behavioral customer communities.
- Characteristic products of each community.
- Geographic composition of each community.
- Behavioral community distribution within markets.
- Market similarities.
- Behavior-informed product recommendations.

Explain how collective customer behavior contributes to the resulting recommendations.

### 17.5 Product relationships

Allow users to select a product and market.

Display related products, commonly purchased combinations and supporting association statistics.

Distinguish global relationships from locally observed relationships.

Provide an interactive product relationship network using a bounded set of at most 30 products around the selected anchor and display the underlying rule table. Use a global fallback label when local support is insufficient. Include a product-discovery view for item-based collaborative filtering using anonymized example profiles, and clearly distinguish personalized similarity scores from basket rules.

### 17.6 Strategy evaluation

Display:

- Recommendation performance by method.
- Performance across markets.
- Results for different recommendation budgets.
- Historical period comparisons.
- Data availability and reliability indicators.
- Differences relative to the global baseline.
- Selected market strategy, validation decision evidence and actual fallback method.
- Paired uncertainty intervals, cohort counts and data-availability sensitivity.
- Separate greedy coverage, personalized and complementary-product evaluation panels.
- Separate UCI and TheLook results; never pool currencies or datasets.

Use evaluation results to explain the practical trade-off between standardized and localized merchandising.

### 17.7 Data quality and limitations

Provide access to:

- Dataset information and source.
- Historical coverage.
- Cleaning summaries.
- Missing customer information.
- Market eligibility.
- Important methodological limitations.

Do not crowd the main business interface with technical implementation details.

## 18. Demonstration requirements

Construct the final presentation and demo around the merchandising scenario.

Demonstrate the following workflow using actual project results:

1. Introduce the international retailer and its limited promotional product slots.
2. Show the existing global product assortment.
3. Select an eligible international market.
4. Identify products overlooked by the global ranking.
5. Examine local demand and collective purchasing evidence.
6. Compare the global, local, hybrid and behavioral strategies.
7. Examine which strategy performed most reliably on historical data.
8. Display the recommended market-specific assortment.
9. Select one recommended product and discover complementary products.
10. Explain the resulting business decision.
11. Compare the decision with that of another market.

Use the scenario to demonstrate why the system is useful rather than presenting disconnected visualizations.

Select demonstration markets after examining actual results.

Include at least one example where a more complicated localized approach provides little benefit or where the available local evidence is insufficient, if observed. If all eligible markets benefit, report that result and demonstrate the explicitly labeled low-support fallback rather than inventing a negative finding. Demonstration market selection may use final outcomes for illustrative storytelling, not to change the experimental cohort or reported results.

## 19. System architecture

The project uses Python, Pandas, NumPy, sparse SciPy operations and scikit-learn; Streamlit and Plotly provide the BI application. Association rules use binary sparse matrix co-occurrence. Artifacts use Parquet/CSV and JSON manifests.

- `src/data/`: acquisition, source validation and dataset-specific preparation.
- `src/analytics/`: demand, similarity and associations.
- `src/recommendations/`: shared sparse historical models.
- `src/evaluation/`: chronological targets, metrics, experiments, uncertainty and robustness.
- `src/strategy/`: original and paired-shrinkage policies.
- `src/artifacts.py`: publication, integrity and export interfaces.
- `scripts/`: executable acquisition, experiments, checks, verification and research materials.
- `dashboard/app.py`, `dashboard/views.py`: seven application modules.
- `config/`, `tests/`, `results/`, `notebooks/`, `report/`: settings, verification and deliverables.

No separate backend, production database or cloud service is required for the local workflow.

## 20. Shared technical interfaces

Establish the data schema, function contracts and output formats before developing individual components.

All recommendation methods must accept a historical dataset, recommendation context and recommendation budget.

Use a common market-level recommendation interface conceptually equivalent to:

```python
recommend(
    training_data,
    country,
    k,
    config
)
```

Return a standardized recommendation table containing:

- dataset_id
- country
- method
- product_id
- product_name
- rank
- score
- historical_support
- origin_id
- fit_cutoff
- catalog_id
- requested_k
- actual_method
- fallback_reason (nullable)
- config_id

Personalized recommendation methods must additionally accept a customer identifier or historical customer profile.

Use a standardized evaluation result table containing:

- dataset_id
- experiment_id
- country
- method
- evaluation_period
- k
- metric
- value
- evaluation_order_count
- origin_id
- partition (validation or test)
- fit_cutoff
- catalog_id
- cohort_id
- numerator (nullable)
- denominator (nullable)
- eligible_market_count (nullable)
- actual_method / fallback_count where applicable
- config_id

Define separate schemas for market profiles, behavioral communities and product associations.

Store analytical outputs using predictable filenames and documented schemas.

Require the dashboard to operate on versioned precomputed analytical artifacts (Parquet/CSV and a JSON manifest), not retrain methods when a user changes a filter. Store top-50 ranking lists or greedy selection sequences per supported origin, dataset, market and method. Store evaluated metrics for K = 5, 10, 20 only (K = 5 for associations). Each manifest records the source snapshot checksum, configuration hash, origin cutoffs, generation timestamp, schemas, row counts and artifact paths. Verify matching dataset, origin, catalog and configuration IDs before joining tables. Distinguish missing artifacts, unsupported features and valid zero values. Reject mismatched/stale artifacts rather than silently combining incompatible results.

Use a shared configuration file for:

- Dataset paths.
- Historical split boundaries.
- Market eligibility thresholds.
- Recommendation budgets.
- Method parameters.
- Association thresholds.
- Random seeds.

Avoid hardcoding experiment-specific settings throughout the codebase. Store all declared defaults in versioned configuration and export the resolved configuration with each run. Document one command sequence to prepare datasets, run development/validation, freeze the protocol, run final tests, generate dashboard artifacts and launch the application. Use fixed random seeds, pinned compatible dependencies, sparse operations, caching of repeated historical fits, and bounded worker counts. Cache keys must include source snapshot, cutoff, method, catalog and configuration; never reuse a fitted model from a later cutoff. Separate quick fixture/smoke runs from full experiments. Fixtures must never be shown as real results.

## 21. Review responsibilities

Review domains are organized by project component.

| Member | Review domain |
| --- | --- |
| JaeHakJin | Architecture, integration, adaptive policy and reproducibility |
| Roni | Acquisition, preprocessing, demand and market intelligence |
| 배수홍 | Recommendations, customer communities, CF, greedy and transfer |
| Deividas | Experimental design, baselines, metrics and uncertainty |
| 에이데다소이 | Application, product associations, report, presentation and demo |

## 22. Integration contracts

Shared canonical data, recommendation/evaluation schemas and artifact manifests connect all components. Tests cover individual methods, full workflows and their historical information boundaries. Fixtures remain separate from actual research data.

## 23. Version control and collaboration

Only `projects/International Product Demand Analysis/` in the Jjin123-dev/CAU-Business-Intelligence-2026 fork may change. Preserve the proposal PDF; exclude raw data, archives, credentials, caches and unnecessary temporary outputs. Use logical commits and normal pushes to main. Do not alter shared workflows, other teams or upstream history.

## 24. Execution evidence

Implementation status comes from actual dataset validation, successful command receipts, completed experimental cells, independent arithmetic checks and final tests. Computational cost does not justify reducing the configured grid without disclosure. Compatible checkpoints and equivalent optimizations support full execution. Every numerical research claim must match generated artifacts.

## 25. Full implementation scope, fallback behavior and acceptance tests

All functionality listed below is part of the planned final implementation. Build in parallel where interfaces allow. Distinguish the primary UCI research analysis from supplementary experiments because they answer different questions, not because supplementary features may be silently omitted.

### 25.1 Planned functionality

- Reproducible UCI Online Retail II and fixed TheLook eCommerce acquisition/standardization, with independent dataset configurations and results.
- Descriptive international demand, data quality, product lift, market similarity and purchasing concentration analysis.
- Global, local, fixed/adaptive hybrid, behavioral community, personalized collaborative filtering, greedy global/local order coverage and cross-market collective-intelligence transfer methods.
- Market basket rules, global/local complementary-product suggestions and independent association evaluation.
- Three chronological origins, all applicable robustness experiments, paired uncertainty estimates, and validation-based adaptive strategy selection evaluated as a separate method.
- Interactive Streamlit application with all seven modules, product relationship network, CSV export, versioned artifacts and a business-centered demonstration.
- Reproducible code, configuration, automated tests, report, slides and demo video.

### 25.2 Explicit fallback plan

The largest analytical dependency is sufficiently supported, meaningful customer communities; the largest external dependency is access to the fixed TheLook snapshot. Neither should prevent an operational UCI BI system. Implement the fallbacks even when the advanced methods work, and verify them with controlled fixtures.

| Failure condition | Operational fallback | Reporting requirement |
| --- | --- | --- |
| Sparse market or inadequate validation evidence | Global ranking, as defined in section 14 | Display counts and reason; do not claim localization failed empirically if it was not eligible. |
| Invalid community model or inadequate customer coverage | Hybrid ranking; separately evaluate cross-market collective-intelligence transfer | Clearly label actual method and community failure; preserve substantive collective analysis through co-purchases and transfer. |
| Insufficient local association support | Global rules and popularity fill | Show rule support and fallback status. |
| Insufficient personalized history | Global ranking | Report cold-start and fallback rates separately. |
| TheLook inaccessible or insufficient date coverage | Continue UCI analysis; retain executable adapter and tests | Record source/access error, attempted extraction and unavailable results; do not fabricate a snapshot. |
| No valid catalog, no test orders or missing artifacts | Return empty/undefined outputs or a clear unavailable state | Do not display zeros, stale results or synthetic findings as actual evidence. |

The smaller demonstrable fallback required by the course is the UCI-based global/local/hybrid comparison, explicit validation-based strategy selection, collective product relationships and cross-market transfer, chronological evaluation and an assortment-planning dashboard. This is a contingency, not a replacement for the full project scope.

### 25.3 Automated verification and acceptance tests

Implement automated tests using small deterministic fixtures with manually calculated expected results. At minimum verify:

- Schema types, unique order keys, complete-order grouping, duplicate handling, cancellations, anonymous-order retention, correct currency/value calculations and independence of dataset IDs.
- Half-open date boundaries, disjoint test windows, no order splitting, and assertions that no fitted component sees transactions at or after its fit cutoff. Modify future transactions in a fixture and verify that historical recommendations and eligibility do not change.
- Global/local penetration, hybrid formula and endpoints, adaptive shrinkage at n = 0 and large n, community weights summing to one, deterministic tie-breaking, and sparse-model fallbacks.
- Known overlapping-basket fixture: products A and B cover 50 and 45 of 100 orders with 40 shared orders; C covers 30 orders disjoint from A. For K = 2, ordinary popularity chooses A/B (55% coverage) and greedy chooses A/C (80%). Ensure feasible fixture memberships and verify incremental gain, uniqueness and budget constraints.
- Hand-calculated hit rate, recall, value and quantity coverage, overlap, zero-denominator handling, candidate unseen-item handling and identical evaluation denominators across methods.
- Strategy-selection threshold boundary, monthly stability, insufficient validation support, simplicity tie-breaker, unavailable candidate handling and frozen test-time selection. Confirm that altering test outcomes cannot change selected methods or hyperparameters.
- Personalized warm/cold profiles, repeat and novel-item protocols, historical country context, anonymous exclusion and cold-start fallback.
- Association support/confidence/lift, directional rules, hidden-target recovery, anchor exclusion and basket-level aggregation.
- Reproducibility across repeated runs with identical seeds/configurations, dataset/origin artifact isolation, correct manifest checks and no fixture contamination of real results.
- Dashboard start-up, every module's main path, dataset/origin filters, unsupported budgets, missing artifacts, fallback labels, CSV export and readable explanations from actual result tables.

Run the test suite and real UCI pipeline end to end. Run the real TheLook pipeline when data access and coverage permit. Save commands, exit codes, runtime, test counts and material warnings in a reproducibility summary. Verify at least one exported assortment against its source artifact and at least one reported metric against manually inspected evaluation records. Fix reproducible failures before final submission; explicitly document unresolved blockers. Do not create fabricated performance values or claim successful execution based on source inspection alone.

### 25.4 Out of scope

- A complete e-commerce website, real-time transaction processing, deep learning, production deployment infrastructure or automated purchasing/inventory management.
- Causal claims about sales uplift, cultural differences, customer influence or financial returns without supporting data.

Do not introduce infrastructure or algorithms unrelated to the main research and business questions.

## 26. Final report

Structure the final report around the project objectives, methodology, evidence and business implications.

Use the following structure:

1. Introduction and business problem.
2. Business Intelligence objectives and application scenario.
3. Social computing and collective purchasing behavior.
4. Dataset and preprocessing.
5. International product demand analysis.
6. Recommendation methods.
7. Product association analysis.
8. Experimental methodology.
9. Results and interpretation.
10. Market-adaptive strategy selection.
11. Interactive BI application.
12. Business implications.
13. Limitations and future improvements.
14. Conclusion.
15. References.

Include actual experimental findings, including results that do not support the hypotheses. Distinguish the fixed primary four-method comparison and adaptive policy from greedy, personalized, association and TheLook experiments. Report configuration, eligibility, denominators, fallback rates, uncertainty and actual completed experiments. Cite the original dataset sources and relevant analytical methods; do not invent references.

Explain why the preferred strategy differs between markets where applicable.

Distinguish observed findings from assumptions and hypothetical business benefits.

## 27. Final deliverables

Submit:

- Complete project source code.
- Reproducible data preparation and evaluation instructions.
- Working interactive BI application.
- Documented analytical methods.
- Experimental results.
- Final project report.
- Final presentation slides.
- Demonstration video.
- Shared collaboration workspace.

Provide concise instructions for installing dependencies, acquiring both datasets, running validation and final experiments, regenerating artifacts, running tests and launching the application. Include a resolved configuration, data/source checksums and the reproducibility summary. Clearly label any unavailable results and avoid generated development commentary in the business-facing app or final report.

## 28. Limitations

Explicitly acknowledge the following limitations:

- UCI transactions originate from one historical retailer.
- The primary dataset does not represent contemporary international retail demand.
- Market sizes are substantially unequal.
- Purchasing patterns may reflect the retailer’s customer acquisition, distribution and product availability rather than national consumer preferences.
- Some customers purchase in unusually large quantities.
- Customer identifiers are incomplete.
- Product availability and exposure information are limited.
- Recorded purchases cannot distinguish customer demand from historical merchandising effects.
- Historical recommendation accuracy does not establish causal revenue improvements.
- Geographic differences do not establish cultural differences.
- Collective purchasing behavior does not establish interpersonal influence.
- TheLook contains synthetic purchasing behavior.
- A historical catalog or 90-day activity filter cannot establish actual product availability.
- Order hit rate measures observed basket representation, not the causal effect of featuring products.
- Limited validation support, repeated customers, anonymous orders and only three primary origins constrain the strength of generalization; decision thresholds are operational assumptions, not measured business costs.
- Behavioral clusters and simulated reductions in local history are analytical constructs, not independently observed communities or market interventions.

Use these limitations to define appropriate conclusions rather than treating them as reasons to discard the project.

## 29. Success criteria

Consider the project complete when the system can:

1. Process the primary dataset reproducibly.
2. Explain international product demand differences using actual transaction data.
3. Compare global, local, hybrid and collective behavioral recommendation strategies.
4. Identify meaningful product relationships.
5. Evaluate recommendation methods using future-period transactions.
6. Explain the effect of market size and data availability.
7. Select a supported merchandising strategy for an eligible market.
8. Generate a business-oriented product assortment with supporting evidence.
9. Demonstrate the complete decision-making workflow through an interactive application.
10. Clearly communicate limitations and uncertainty.
11. Complete and report the greedy, personalized, association and cross-market transfer experiments using their specified protocols.
12. Execute the supplementary TheLook experiments when verified access and coverage permit; otherwise document the blocker and provide the tested adapter.
13. Pass the automated acceptance tests and verify the integrated real-data application and reproducibility instructions. All planned features remain in scope; an activated fallback must be disclosed rather than counted as a successful advanced method.

Do not define project success solely by whether the proposed methods outperform the global baseline.

A finding that localization provides limited benefits in certain markets remains useful when supported by a valid evaluation.

The final contribution is a Business Intelligence framework that helps international retailers understand collective purchasing behavior and make informed decisions about when, where and how to adapt their product assortment strategies.


## 30. Revised comparative methodology

The original policy remains a baseline. The principal evidence-aware policy uses paired per-market validation hit differences, a zero-gain prior of 50 effective customer clusters, at least ten validation clusters, historical eligibility and a 0.5 percentage-point practical margin after deducting one cluster-robust standard error. A shrunk-mean sensitivity omits the uncertainty penalty. Local wins a simplicity tie within the practical margin. These settings are declared before revised test execution; test results never select them.

Compare always global, local with explicit fallback, always hybrid, original policy, both revised policies and an unattainable hindsight oracle. The oracle chooses the best global/local/hybrid separately per held-out market, origin and K; policy regret uses that same action set. Report selections by market, period and training support. Simpler strategies may outperform adaptation.

Preserve order-weighted micro outcomes and add equal-market macro outcomes, UK-only, non-UK and training-support groups: unseen, fewer than 50, 50–199, 200–999 and 1000+ orders. Pool a market's periods before equal weighting. A separate global baseline excludes UK history; do not replace the original strategy or balance test demand artificially.

Include every target market operationally, including newly observed markets. Report direct applicability, fallback quality, market/order coverage and reasons separately. Fully hidden-country sensitivity removes its orders and exclusive products before constructing a global fallback. Full history-reduction grids retain all configured sizes and seeds.

Continuous related-market purchasing uses square-root normalized product distributions, three supported donors, donor reliability n/(n+50), and local/transfer shrinkage n/(n+200). Compare cosine transfer, global popularity and verified category-level similarity. UCI lacks category labels and uses a disclosed fallback. Construct representations from history only; report neighbor stability across periods. A wholly unseen market cannot obtain behavior-derived neighbors.

Greedy order-coverage selection is evaluated alongside global/local/hybrid and collective approaches on the same candidates, budgets, markets, targets and periods. Include paired uncertainty, recall/value/product coverage, marginal gains and measured runtime. A heuristic is not an optimal future assortment.

Retain exact-duplicate removal primarily and compare retaining identical paid lines. Verify binary basket invariance empirically; rerun quantity/value weighting, demand distributions and recommendation outcomes. Identical lines alone cannot reveal whether repetition was accidental or genuine.

Paired uncertainty retains customer clusters across periods and anonymous singleton orders. Report pointwise bootstrap intervals and approximate simultaneous family bounds where support allows. Numerous comparisons remain exploratory, and low-support bounds remain unavailable. Cross-dataset uncertainty describes different recorded populations, not generalization to commerce.

Checkpoint identities include effective code/configuration, preprocessing/source fingerprints, cutoffs, features, seeds, method parameters and upstream validation hashes. Use atomic writes. Scope model caches to actual model dependencies so presentation edits do not trigger refitting. Manifests include pipeline identity and reject incompatible or stale outputs.

The manager-facing workflow selects dataset, market, campaign and slots; explains the recommended strategy and evidence; displays featured products; compares global/local/hybrid; and exports exactly the displayed list. Detailed diagnostics remain in research views. Displayed small community groups are suppressed; anonymized personal examples omit historical purchase profiles.

Deliver a concise combined research narrative, technical appendix, figures, four executed notebooks per dataset, updated presentation and genuine application captures/video. Provide isolated project checks instead of modifying shared CI. The methodology document records operational assumptions, and execution receipts establish completed work separately. Earlier UCI results informed this revision; describe the revised UCI study as reanalysis, not untouched confirmation.

## 31. Final evaluation interpretation

The [final research audit](report/evaluation_audit.md) records evidence for each question/hypothesis, confirmed corrections and remaining limits. Additional catalog, customer-concentration and higher-replicate uncertainty checks are exploratory diagnostics on fixed predictions, not new validation-selected strategies.

Use the term **global/local/hybrid hindsight bound**. It cannot bound methods outside that family. The original policy can consider behavioral recommendations; the revised policies select only among the three popularity actions. K=10 policy decisions are reused at K=5 and K=20. The implemented revised score is `w*g - s`, using the unshrunk cluster-robust standard error; this is a conservative operational score rather than calibrated inference on the shrunk mean.

Report no-target contexts separately from observed decisions, and report unavailable macro intervals explicitly. Treat theLook as a sparse synthetic stress test: random, catalog-ceiling and test-informed diagnostic lists clarify product-level performance, while category coverage remains a separate task. Preserve negative sensitivities and customer concentration evidence; no commercial, cultural or causal generalization follows from implementation completion.
