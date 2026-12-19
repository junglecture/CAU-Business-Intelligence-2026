# TheLook synthetic eCommerce: dataset findings

This study evaluates fixed featured products on later baskets. It does not estimate incremental sales. TheLook is synthetic, not independent real-commerce replication.

The canonical population has 63,841 item lines, 43,884 orders, 36,955 identified customers and 25,732 products. Preprocessing and the exact source are recorded in the dataset quality/provenance files.

## Main outcomes

All operational strategies share target baskets and candidates. Percentages below pool each market across periods before equal-market weighting. Local and collective methods retain disclosed fallbacks.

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

The evidence-aware policy's order-weighted difference from global is +0.00 percentage points (pointwise 95% paired interval +0.00 to +0.00). Global greedy coverage differs by +0.00 percentage points (pointwise 95% paired interval +0.00 to +0.00); continuous product transfer differs by +0.02 percentage points (pointwise 95% paired interval -0.04 to +0.08). Read these alongside simultaneous exploratory bounds and period-specific results in the technical appendix.

## Decision interpretation

Local popularity can represent minority-market demand that a volume-weighted global list misses, but its reliability depends on available history. The original policy demands pooled and monthly validation support; the revised policy instead shrinks a paired local advantage and penalizes its uncertainty. A changed policy frequency alone does not establish better decisions. The hindsight bound uses future outcomes and cannot be deployed.

Greedy selection addresses overlap among featured products rather than localization itself. A larger historical marginal gain does not guarantee later improvement. Related-market methods use collective purchasing distributions; customer communities are separate descriptive fits and weak separation does not establish natural segments.

## Audit interpretation

Global popularity covers 5 of 11,199 test orders; local covers 6, hybrid 4, continuous product similarity 7 and local greedy 9. A uniform random ten-product list drawn without replacement from each historical catalog would cover 5.62 orders in expectation (0.050%). Thus near-zero historical-popularity performance is plausible at this scale; these counts provide no convincing evidence of learned product preference.

Historical catalogs grow from 13,369 to 20,879 products. At least one historical product occurs in 56.8%–78.6% of test baskets, so identifier incompatibility or complete product turnover cannot explain the result. Between 49.8% and 72.1% of historical products occur in only one order. Even the most frequent historical product occurs in only 6–8 orders. Repeat customer-product purchasing is almost absent. Raw identifier joins and basket availability times are checked separately against source records.

Hindsight top-ten popularity and hindsight greedy, each restricted to that origin's historical catalog, both cover 84 orders in total (0.750%) using one global list per origin. These are retrospective diagnostics; greedy is not the exact optimum, and the unlimited historical-catalog basket coverage is the actual eligibility ceiling. Category distributions are much more stable, but coverage by three categories is a separate, much coarser task.

The placed-intent sensitivity gives global 0.062% and local 0.040%. The ordering reverses while absolute coverage remains very low. TheLook is best treated as a stress test of sparse synthetic purchasing and a useful secondary analytical environment, not independent commercial validation.

The decision counts include 2 contexts without test orders. Among 37 contexts with observed targets, 37 choose global. Policies are selected at K=10 and reused at K=5 and K=20, so these are budget-transfer sensitivities rather than separately optimized policies. Revised selection considers only global, local and hybrid popularity; it does not test adaptation over greedy or continuous similarity methods. The K=10 validation estimate and hybrid tuning share validation data, which can make selection evidence optimistic.

For m validation customer clusters, w=m/(m+50), raw paired gain g and its cluster-robust standard error s, the evidence-aware score is w*g - s. The penalty uses the **unshrunk** standard error; it is deliberately more conservative than w*(g-s). It is not a standard error or confidence bound for the shrunk estimate. The 50-cluster prior, ten-cluster minimum and 0.5-point margin are operational assumptions, not calibrated significance or financial break-even rules. No thresholds were tuned during this audit.

All 40 of 40 pooled all-market/non-UK macro bounds are unavailable. The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. Independent 5,000-replicate checks change the selected micro interval endpoints by at most 0.000 percentage points relative to 1,000 replicates; seed 43 gives the same substantive interpretation.

Bonferroni normal bounds use a family of 120 method/budget/population/weighting contrasts per dataset against global. Additional policy, greedy and cross-dataset contrasts remain pointwise exploratory comparisons outside that family. Normal approximations are weak for theLook's few discordant hits, even when total customer support is large. A [0, 0] interval means all observed paired hit differences are zero; it does not prove identical rankings, future equality or practical equivalence. No equivalence margin was specified. Intervals condition on the fitted rankings and omit refitting, selection and temporal-shock uncertainty.

## Limits

Gross fully delivered baskets at max(order creation, item creation, all delivery timestamps); includes subsequent returns. Final status and future returns do not filter purchases.

These outcomes are observational basket representation, not profit, conversion, culture or influence. See the [combined report](../report.md) for TheLook, or `report/report.md` from the project root for UCI, and `technical_appendix.md` for complete comparison tables.
