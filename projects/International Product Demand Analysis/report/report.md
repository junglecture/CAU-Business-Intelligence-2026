# When should international assortments be localized?

International Product Demand Analysis · Business Intelligence, Chung-Ang University · December 2026

## The merchandising problem

A manager has ten featured-product slots for each online market. A global bestseller list is easy to maintain, but a large market may dominate it. Local rankings can reflect different purchasing patterns, while small histories can produce unstable choices. The question is **under what conditions adapting featured assortments to a market outperforms a global strategy**.

Our BI system connects descriptive demand, collective purchasing patterns and chronological evaluation to an explainable assortment planner. It shows the chosen products, earlier evidence and fallback reason, and lets a manager compare global, local and hybrid lists. The objective is representation of observed baskets, not a forecast of additional sales.

## Data and information boundaries

| Dataset | Lines | Orders | Customers | Products | Markets |
| --- | --- | --- | --- | --- | --- |
| uci | 1003357 | 39516 | 5852 | 4725 | 43 |
| thelook | 63841 | 43884 | 36955 | 25732 | 14 |

UCI contains 1,067,371 original transaction lines from one UK-based retailer in 2009–2011. The primary preparation retains valid anonymous purchases and removes exact original-line duplicates, cancellations, nonpositive purchases and explicit administrative codes. Positive invoices do not verify fulfillment. The UK supplies about 91.57% of canonical orders, so an order-weighted result alone cannot answer an international-market question.

The local TheLook archive comes from the [Kaggle Looker Ecommerce BigQuery Dataset](https://www.kaggle.com/datasets/mustafakeser4/looker-ecommerce-bigquery-dataset). It contains seven tables: 125,226 orders, 181,759 items, 29,120 products, 100,000 users, 490,705 inventory items, ten distribution centers and 2,431,963 events. Required joins and item counts pass integrity checks. The archive has no reliable extraction/version timestamp. It is a synthetic Google-origin dataset, not a second set of independent real commercial transactions.

For TheLook, final order status would reveal future outcomes at creation time. Instead, a fully delivered basket enters only when all creation and delivery timestamps are observable, including later-returned deliveries. This gives gross delivered demand, not net revenue. Some item timestamps occur after order creation or delivery; the maximum across the whole basket prevents an item from entering history prematurely. A separately labeled placed-intent sensitivity uses positive-priced baskets at creation without final-status filters. Recorded customer country and product category lack historical change logs. Names, demographics, addresses, inventory and browsing data are excluded from recommendation features.

## Research design and collective purchasing

The study retains seven research questions about market demand, global representation, localization, sparse-history hybrids, collective behavior, associations and temporal stability. Expectations H1–H7 are investigated rather than assumed true.

UCI has three two-month validation/test pairs in 2011. TheLook has non-overlapping test windows in March–April, July–August and November–December 2023, with a 2022 initial history. Intervals are half-open and contain complete baskets; the incomplete final month is excluded. Each recommendation is fitted before its test campaign. Hyperparameters, eligibility and policy choices use training/validation only. Earlier UCI findings motivated the revision, so the revised UCI analysis is reanalysis rather than untouched confirmation.

Global and local popularity use distinct-order penetration. Hybrids shrink local evidence toward global patterns. Customer communities use normalized customer/product profiles, SVD and K-means; cross-market transfer instead combines related markets' purchasing distributions. The revised continuous approach uses normalized square-root distributions, reliable donors and local shrinkage. Category similarity is available only in TheLook; UCI has no verified category field. Basket rules and item CF provide separate complementary-product and personalized tasks. These methods use collective purchases, without asserting social connections or influence.

The original adaptive policy requires substantial validation support and nonnegative gains in both months. The revised evidence-aware policy estimates paired local advantages, shrinks them toward zero and subtracts a cluster-robust standard error. Its prior, support minimum and practical margin were declared before revised tests. A mean-only sensitivity checks the cost of that uncertainty penalty. A hindsight bound selects the best global/local/hybrid using future outcomes and is explicitly unattainable.

## Main experimental results

All results below use K=10 and include operational fallbacks. Order-weighted results pool baskets; equal-market results pool each market across periods and then give it equal weight. They answer different management questions.

### UCI: historical commercial purchases

| Strategy | Equal-market % | Order-weighted % |
| --- | --- | --- |
| Global popularity | 45.090 | 41.418 |
| Global without UK history | 47.198 | 27.869 |
| Local (with fallback) | 47.968 | 42.977 |
| Selected hybrid | 47.409 | 42.587 |
| Original policy | 45.830 | 41.954 |
| Evidence-aware policy | 46.203 | 42.198 |
| Shrunk mean sensitivity | 46.609 | 42.285 |
| Customer communities | 46.187 | 41.925 |
| Cosine transfer | 46.753 | 36.558 |
| Continuous product similarity | 49.748 | 42.626 |
| Category similarity | 45.090 | 41.418 |
| Global greedy coverage | 49.524 | 44.399 |
| Local greedy coverage | 48.014 | 44.974 |
| Global/local/hybrid hindsight bound (unattainable) | 48.899 | 43.230 |

The evidence-aware policy differs from global by +0.78 percentage points (pointwise 95% paired interval +0.53 to +1.07). The original policy differs by +0.54 percentage points (pointwise 95% paired interval +0.29 to +0.80). Always-local and hybrid results remain essential checks: a more elaborate decision rule is useful only if its choices improve the intended market objective, rather than merely changing selection frequencies.

Relative to the original policy, the revised policy changes order-weighted coverage by +0.24 percentage points (pointwise 95% paired interval +0.12 to +0.38); relative to always-local it changes coverage by -0.78 percentage points (pointwise 95% paired interval -1.25 to -0.36). These paired contrasts make the cost of conservatism visible rather than treating a positive global-baseline gain as proof that adaptation is best.

### TheLook: synthetic delivered baskets

| Strategy | Equal-market % | Order-weighted % |
| --- | --- | --- |
| Global popularity | 0.028 | 0.045 |
| Global without UK history | 0.028 | 0.045 |
| Local (with fallback) | 0.077 | 0.054 |
| Selected hybrid | 0.013 | 0.036 |
| Original policy | 0.028 | 0.045 |
| Evidence-aware policy | 0.028 | 0.045 |
| Shrunk mean sensitivity | 0.028 | 0.045 |
| Customer communities | 0.009 | 0.027 |
| Cosine transfer | 0.022 | 0.036 |
| Continuous product similarity | 0.069 | 0.063 |
| Category similarity | 0.089 | 0.089 |
| Global greedy coverage | 0.028 | 0.045 |
| Local greedy coverage | 0.065 | 0.080 |
| Global/local/hybrid hindsight bound (unattainable) | 0.103 | 0.089 |

The evidence-aware policy differs from global by +0.00 percentage points (pointwise 95% paired interval +0.00 to +0.00). Continuous product similarity differs by +0.02 percentage points (pointwise 95% paired interval -0.04 to +0.08). Sparse, largely small baskets and synthetic purchasing generation can limit what collective models learn. These outcomes test the workflow under another structure; they do not confirm or refute real national purchasing preferences.

TheLook's revised policy retains global for every evaluated market-origin decision and provides no improvement over that fixed strategy. Absolute hit counts are very small: a few additional covered baskets can create large relative changes. Interpret absolute effects, support and intervals rather than claiming commercial success from a relative percentage.

![Comparison of order-weighted and equal-market outcomes](figures/revised_comparison.png)

Global popularity covers 5 of 11,199 test orders; local covers 6, hybrid 4, continuous product similarity 7 and local greedy 9. A uniform random ten-product list drawn without replacement from each historical catalog would cover 5.62 orders in expectation (0.050%). Thus near-zero historical-popularity performance is plausible at this scale; these counts provide no convincing evidence of learned product preference.

The placed-intent sensitivity gives global 0.062% and local 0.040%. The ordering reverses while absolute coverage remains very low. TheLook is best treated as a stress test of sparse synthetic purchasing and a useful secondary analytical environment, not independent commercial validation.

## Does UK dominance change the conclusion?

| Population | Weighting | Global % | Local gain pp | Hybrid gain pp | Non-UK global gain pp |
| --- | --- | --- | --- | --- | --- |
| all | micro | 41.418 | 1.559 | 1.169 | -13.550 |
| all | macro | 45.090 | 2.878 | 2.320 | 2.108 |
| non_UK | micro | 42.361 | 10.714 | 10.913 | 9.127 |
| non_UK | macro | 45.204 | 2.949 | 2.387 | 2.658 |
| UK | micro | 41.316 | 0.562 | 0.108 | -16.019 |
| UK | macro | 41.316 | 0.562 | 0.108 | -16.019 |

The non-UK local gain represents 108 additional covered orders out of 1,008. Pooled gains are positive in 7 non-UK markets and negative in 3; many other markets share the global fallback. Germany and France contribute 77 of the 108 net additional hits. This is a concentrated retailer-specific pattern, not a uniform national effect. Excluding EIRE leaves a +11.56 percentage-point local gain; excluding the largest gain-contributing customer leaves +10.33 points with predictions fixed.

EIRE has 160 test orders from only 3 identified customers plus anonymous orders. One customer accounts for 67.5% of its orders. Its local gain changes from +6.25 to -9.62 points when its largest gain-contributing customer is excluded. This diagnostic was selected after observing outcomes; it is a concentration warning, not a new fitted model or causal estimate.

Compare the local/hybrid gains across all orders, non-UK orders and equal-market weighting before recommending a universal localization policy. The separate non-UK-trained global baseline tests dominant-market influence without changing the test population. Macro outcomes emphasize smaller markets; they can also be sensitive to sparse markets and therefore belong alongside support groups and uncertainty. No test demand was artificially balanced.

In UCI's 200–999 historical-order band, hybrid hit rate is 58.00% versus global's 41.82%. Below 50 orders, unsupported local methods share the global fallback. The 1000+ band is dominated by the UK, where global demand already closely represents the market. These bands describe different markets and cannot establish a causal minimum number of orders.

## Why do the policies make different choices?

| Dataset | Policy | Selected strategy | Decisions |
| --- | --- | --- | --- |
| uci | Original policy | global | 124 |
| uci | Original policy | hybrid | 2 |
| uci | Original policy | local | 2 |
| uci | Evidence-aware | global | 123 |
| uci | Evidence-aware | hybrid | 5 |
| uci | Shrunk mean | global | 120 |
| uci | Shrunk mean | hybrid | 4 |
| uci | Shrunk mean | local | 4 |
| thelook | Original policy | global | 39 |
| thelook | Evidence-aware | global | 39 |
| thelook | Shrunk mean | global | 39 |

The original policy can fall back even when pooled validation gains are positive because its monthly minimum and stability conditions are not met. The revised policy replaces hard monthly agreement with shrinkage and a paired uncertainty penalty, while still rejecting unsupported local methods. The mean-only comparison separates uncertainty conservatism from shrinkage itself. Neither higher localization frequency nor a lower hindsight gap establishes future commercial value. Market-level evidence, support bands and policy regret are provided in the technical appendices.

The full decision counts include contexts without test orders. uci: 79 global, 5 hybrid across 84 observed contexts, plus 44 without test orders. thelook: 37 global across 37 observed contexts, plus 2 without test orders. Revised policy selection at K=10 is reused at K=5 and K=20 and only considers global/local/hybrid. Therefore the experiment does not establish the best budget-specific policy or adaptation over greedy and continuous methods. The revised policy's improvement over the original does not justify its complexity against always-local.

## Are collective relationships useful?

| Dataset | Origin | k | Silhouette | Mean seed ARI |
| --- | --- | --- | --- | --- |
| uci | UCI-1 | 12 | 0.051 | 0.532 |
| uci | UCI-2 | 12 | 0.049 | 0.597 |
| uci | UCI-3 | 12 | 0.050 | 0.423 |
| thelook | THELOOK-1 | 4 | 0.027 | 0.000 |
| thelook | THELOOK-2 | 4 | 0.025 | 0.000 |
| thelook | THELOOK-3 | 4 | 0.024 | 0.000 |

Against local popularity, continuous product similarity changes order-weighted hit rate by -0.35 percentage points (exploratory 95% paired interval -0.63 to -0.07); customer communities change it by -1.05 points (-1.53 to -0.59). These fixed-prediction 5,000-replicate contrasts were added after outcome inspection. Improving on global alone does not establish additional value beyond geographic popularity. Equal-market superiority cannot be inferred from the unavailable full-population macro bounds.

Silhouette and seed ARI describe different properties: separation and reproducibility. Weak values do not support claims of natural customer segments. Continuous market similarity avoids imposing discrete clusters, but related markets need not improve the featured list. Its UCI order-weighted difference is +1.21 percentage points (pointwise 95% paired interval +0.75 to +1.75); TheLook's is +0.02 percentage points (pointwise 95% paired interval -0.04 to +0.08). Category-level transfer, cosine transfer and global baselines remain visible even when they outperform the newer method.

Association evaluation uses historical rules to hide and recover other items in later baskets. Minimum pair counts and underlying support accompany lift; rare high-lift rules are not commercial proof. Future reproduction and neighbor stability are reported by period. Where the catalog and basket sparsity prevent supported rules, popularity fills and their frequency are recorded rather than creating patterns.

## Does choosing for basket coverage help?

Global greedy selection differs from global popularity by +2.98 percentage points (pointwise 95% paired interval +2.37 to +3.61) in UCI and +0.00 percentage points (pointwise 95% paired interval +0.00 to +0.00) in TheLook. The greedy objective rewards newly covered baskets, so it avoids spending several slots on products bought together by the same orders. This is a distinct assortment objective, not evidence that localization itself works. All configured budgets, recall/quantity/value coverage, product coverage, historical marginal gains, paired intervals and measured prediction costs remain in the result tables. The procedure is a heuristic for historical coverage and does not guarantee an optimal future assortment.

Local greedy selection differs from local popularity by +2.00 percentage points (pointwise 95% paired interval +1.32 to +2.65) in UCI and +0.03 percentage points (pointwise 95% paired interval -0.02 to +0.07) in TheLook. This comparison holds the local context fixed. The full descriptive data have mean distinct basket sizes of 25.11 and 1.45, respectively. With little overlap among popular products in TheLook's sparse baskets, global greedy has less opportunity to improve over ranking by frequency. This structural difference helps explain why a coverage objective need not help equally in the two datasets.

## Stability, sparse markets and sensitivity

| Dataset | Origin | Global % | Local gain pp | Evidence-aware gain pp | Global greedy gain pp |
| --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | 48.415 | 3.998 | 1.716 | -0.242 |
| uci | UCI-2 | 44.162 | 4.082 | 0.627 | 5.834 |
| uci | UCI-3 | 44.118 | 3.283 | 1.544 | 5.783 |
| thelook | THELOOK-1 | 0.000 | 0.370 | 0.000 | 0.000 |
| thelook | THELOOK-2 | 0.064 | -0.046 | 0.000 | 0.000 |
| thelook | THELOOK-3 | 0.018 | -0.005 | 0.000 | 0.000 |

UCI's equal-market local gain is positive in 3 of three periods; its global greedy gain is positive in 2. TheLook's local gain is positive in 1 of three periods. This supports a more consistent localization pattern within UCI than in the supplied synthetic snapshot, while showing that the greedy result does not repeat in every UCI campaign.

Period-specific gains show whether a pooled result repeats or depends on one campaign. Three periods remain too few to establish long-term stability. All target markets are included operationally; unsupported local/behavioral strategies fall back explicitly. A wholly unseen market has no behavioral representation and uses global evidence. A fully hidden-country sensitivity removes all of its orders and exclusive historical products. Direct applicability is reported separately from fallback performance, without granting restrictive methods an easier target cohort.

The complete local-history grids retain five sizes and ten seeds. Sampling variation is summarized separately from bootstrap uncertainty. Recency catalogs, alternate demand measures, customer identification, support thresholds and dominant-order/customer removal test other assumptions. The duplicate sensitivity retains every identical paid UCI line. Binary basket sets and their association statistics are invariant when the order universe is unchanged; quantity/value weighting can change and is evaluated separately. Repetition alone cannot establish whether a source row was genuine or accidental.

The following controlled-history comparison holds market/origin composition fixed across 50, 100 and 200 orders. Mean seed standard deviation measures sensitivity to the retained historical sample, not a confidence interval. Full five-size common cohorts and the exact included markets appear in the appendix; only markets feasible at every displayed size contribute.

| Dataset | Retained orders | Strategy | Mean gain pp | Mean seed SD pp | Defined market-origin units |
| --- | --- | --- | --- | --- | --- |
| uci | 50 | hybrid | 10.104 | 3.064 | 12 |
| uci | 50 | local | 11.440 | 4.741 | 12 |
| uci | 200 | hybrid | 13.136 | 2.434 | 12 |
| uci | 200 | local | 14.643 | 2.916 | 12 |
| thelook | 50 | hybrid | 0.004 | 0.050 | 30 |
| thelook | 50 | local | 0.029 | 0.102 | 30 |
| thelook | 200 | hybrid | 0.021 | 0.064 | 30 |
| thelook | 200 | local | 0.041 | 0.085 | 30 |

uci: hybrid has lower mean seed standard deviation than local in 3 of 3 shared sizes; thelook: hybrid has lower mean seed standard deviation than local in 3 of 3 shared sizes. This addresses H4 as sensitivity to retained history within the fixed cohort, rather than a universal sample-size threshold or a guarantee of better future coverage.

## Implications and limits

All 40 of 40 pooled all-market/non-UK macro bounds are unavailable. The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. Independent 5,000-replicate checks change the selected micro interval endpoints by at most 0.040 percentage points relative to 1,000 replicates; seed 43 gives the same substantive interpretation.

TheLook's identical observed hit differences can produce [0, 0] intervals. This does not establish future or practical equivalence. Its sparse discordant hits also weaken normal approximations despite a large total customer count. Additional pointwise policy/greedy contrasts are outside the 120-comparison simultaneous family per dataset.

Use a global assortment when local history is absent, method eligibility is not met, or paired validation does not justify a practical change. Consider local or hybrid lists when supported purchasing differences persist and validate better on the market objective. A manager focused on representing distinct baskets should also compare greedy coverage, independently of whether the list is global or localized. Similarity and communities deserve adoption only when they improve later outcomes, not because their visualizations appear convincing.

Pointwise intervals use 1,000 paired customer-cluster bootstrap replicates; customers remain linked across origins, and anonymous orders are singletons. Simultaneous normal-approximation family bounds in the appendix help qualify exploratory comparisons. Low-support intervals, unobserved dependence among anonymous purchases and only three campaigns limit precision. Confidence within these recorded populations is distinct from uncertainty about another retailer. Country/category snapshot histories, exposure, inventory and merchandising interventions are unavailable. Recorded value is neither profit nor incremental revenue.

The answer to the main question is conditional: localization is useful when sufficiently supported historical market differences translate into later basket representation. Global evidence remains a defensible fallback under weak information. The relative gains must be assessed under both actual order volume and equal-market objectives, and adaptation, clustering or transfer must earn their complexity against fixed baselines. The supplied synthetic experiment broadens methodological inspection but cannot establish external commercial validity.

## Evidence and reproducibility

Full tables: [UCI appendix](technical_appendix.md), [TheLook appendix](thelook/technical_appendix.md). The [final research audit](evaluation_audit.md) maps every question/hypothesis to evidence and records corrections and limitations. Methods: [declared revision protocol](revision_methodology.md). Execution and tests: [reproducibility](reproducibility.md). Source fingerprints, exact dates, exclusions, complete grids and independent arithmetic checks remain in `results/<dataset>/`. The README gives complete acquisition, execution and app commands.
