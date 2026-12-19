# Technical appendix: thelook

All tables derive from this dataset only. Undefined values are not zeros. Filters below select representative displays; full artifacts retain all rows.

Source manifest SHA-256: `881e7a54655883371c8f8445a90efd31227f7dbeb83ec73381461878bcb64fc0`.

Paired intervals are pointwise percentile bootstrap bounds. Simultaneous bounds use a Bonferroni normal approximation over the 120 global-baseline method/budget/population/weighting contrasts in revision_uncertainty per dataset. Other contrasts are pointwise exploratory analyses outside this family. Sparse discordant theLook outcomes weaken normal approximations.

All 40 of 40 pooled all-market/non-UK macro bounds are unavailable. The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. Independent 5,000-replicate checks change the selected micro interval endpoints by at most 0.000 percentage points relative to 1,000 replicates; seed 43 gives the same substantive interpretation.

Bonferroni normal bounds use a family of 120 method/budget/population/weighting contrasts per dataset against global. Additional policy, greedy and cross-dataset contrasts remain pointwise exploratory comparisons outside that family. Normal approximations are weak for theLook's few discordant hits, even when total customer support is large. A [0, 0] interval means all observed paired hit differences are zero; it does not prove identical rankings, future equality or practical equivalence. No equivalence margin was specified. Intervals condition on the fitted rankings and omit refitting, selection and temporal-shock uncertainty.

The decision counts include 2 contexts without test orders. Among 37 contexts with observed targets, 37 choose global. Policies are selected at K=10 and reused at K=5 and K=20, so these are budget-transfer sensitivities rather than separately optimized policies. Revised selection considers only global, local and hybrid popularity; it does not test adaptation over greedy or continuous similarity methods. The K=10 validation estimate and hybrid tuning share validation data, which can make selection evidence optimistic.

For m validation customer clusters, w=m/(m+50), raw paired gain g and its cluster-robust standard error s, the evidence-aware score is w*g - s. The penalty uses the **unshrunk** standard error; it is deliberately more conservative than w*(g-s). It is not a standard error or confidence bound for the shrunk estimate. The 50-cluster prior, ten-cluster minimum and 0.5-point margin are operational assumptions, not calibrated significance or financial break-even rules. No thresholds were tuned during this audit.

Requested-budget applicability is in budget_availability. strategy_availability is a legacy stored-ranking diagnostic; its flag does not establish a completely filled, fallback-free requested assortment.

[Full research audit and hypothesis assessment](../evaluation_audit.md)

## Revision period summary

| dataset_id | scope | method | k | metric | aggregation | value | markets | numerator | denominator | origin_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | UK | behavioral | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | behavioral | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | global | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | global | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | global_no_uk | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | global_no_uk | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | greedy_global | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | greedy_global | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | greedy_local | 10 | hit_rate | micro | 0.009 | 1 | 1.000 | 112.000 | THELOOK-1 |
| thelook | UK | greedy_local | 10 | hit_rate | macro | 0.009 | 1 | 1.000 | 112.000 | THELOOK-1 |
| thelook | UK | hybrid | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | hybrid | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | hybrid_adaptive | 10 | hit_rate | micro | 0.009 | 1 | 1.000 | 112.000 | THELOOK-1 |
| thelook | UK | hybrid_adaptive | 10 | hit_rate | macro | 0.009 | 1 | 1.000 | 112.000 | THELOOK-1 |
| thelook | UK | hybrid_fixed | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | hybrid_fixed | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | local | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | local | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | oracle_hindsight | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | oracle_hindsight | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | policy | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | policy | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | policy_mean | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | policy_mean | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | policy_shrinkage | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | policy_shrinkage | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | similarity_category | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | similarity_category | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | similarity_product | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | similarity_product | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | transfer | 10 | hit_rate | micro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | UK | transfer | 10 | hit_rate | macro | 0.000 | 1 | 0.000 | 112.000 | THELOOK-1 |
| thelook | all | behavioral | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | behavioral | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | global | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | global | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | global_no_uk | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | global_no_uk | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | greedy_global | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | greedy_global | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | greedy_local | 10 | hit_rate | micro | 0.001 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | greedy_local | 10 | hit_rate | macro | 0.001 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | hybrid | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | hybrid | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | hybrid_adaptive | 10 | hit_rate | micro | 0.001 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | hybrid_adaptive | 10 | hit_rate | macro | 0.001 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | hybrid_fixed | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | hybrid_fixed | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | local | 10 | hit_rate | micro | 0.001 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | local | 10 | hit_rate | macro | 0.004 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | oracle_hindsight | 10 | hit_rate | micro | 0.001 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | oracle_hindsight | 10 | hit_rate | macro | 0.004 | 12 | 2.000 | 2589.000 | THELOOK-1 |
| thelook | all | policy | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | policy | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | policy_mean | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | policy_mean | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | policy_shrinkage | 10 | hit_rate | micro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | policy_shrinkage | 10 | hit_rate | macro | 0.000 | 12 | 0.000 | 2589.000 | THELOOK-1 |
| thelook | all | similarity_category | 10 | hit_rate | micro | 0.002 | 12 | 4.000 | 2589.000 | THELOOK-1 |
| thelook | all | similarity_category | 10 | hit_rate | macro | 0.002 | 12 | 4.000 | 2589.000 | THELOOK-1 |

First 60 of 288 rows; complete tables remain in the dataset results directory.

## Revision uncertainty

| dataset_id | method | scope | k | origin_id | cluster_robust_se | difference | lower | upper | valid_replicates | replicates | clusters | orders | low_support | minimum_market_clusters | aggregation | family_size | simultaneous_lower | simultaneous_upper | interval_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | behavioral | all | 10 | POOLED | 0.000 | -0.000 | -0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | behavioral | all | 10 | POOLED | 0.000 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | global_no_uk | all | 10 | POOLED | 0.000 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | 0.000 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | global_no_uk | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | greedy_global | all | 10 | POOLED | 0.000 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | 0.000 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | greedy_global | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | greedy_local | all | 10 | POOLED | 0.000 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.001 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | greedy_local | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | hybrid | all | 10 | POOLED | 0.000 | -0.000 | -0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | hybrid | all | 10 | POOLED | 0.000 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | hybrid_adaptive | all | 10 | POOLED | 0.000 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.001 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | hybrid_adaptive | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | hybrid_fixed | all | 10 | POOLED | 0.000 | -0.000 | -0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | hybrid_fixed | all | 10 | POOLED | 0.000 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | local | all | 10 | POOLED | 0.000 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.001 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | local | all | 10 | POOLED | 0.001 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | policy | all | 10 | POOLED | 0.000 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | 0.000 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | policy | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | policy_mean | all | 10 | POOLED | 0.000 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | 0.000 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | policy_mean | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | policy_shrinkage | all | 10 | POOLED | 0.000 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | 0.000 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | policy_shrinkage | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | similarity_category | all | 10 | POOLED | 0.000 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.002 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | similarity_category | all | 10 | POOLED | 0.000 | 0.001 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | similarity_product | all | 10 | POOLED | 0.000 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.001 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | similarity_product | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | transfer | all | 10 | POOLED | 0.000 | -0.000 | -0.001 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro | 120 | -0.001 | 0.001 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| thelook | transfer | all | 10 | POOLED | 0.000 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |

## Policy decisions

| dataset_id | origin_id | country | policy | selected_method | reason | historical_orders | support_band | validation_orders | evidence | fit_cutoff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 197 | 50–199 | 55 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 53, "orders": 55, "shrinkage_weight": 0.5145631067961165, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 53, "orders": 55, "shrinkage_weight": 0.5145631067961165, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Australia | policy_mean | global | No supported paired validation gain exceeds the practical margin | 197 | 50–199 | 55 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 53, "orders": 55, "shrinkage_weight": 0.5145631067961165, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 53, "orders": 55, "shrinkage_weight": 0.5145631067961165, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Belgium | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 103 | 50–199 | 33 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 32, "orders": 33, "shrinkage_weight": 0.3902439024390244, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 32, "orders": 33, "shrinkage_weight": 0.3902439024390244, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Belgium | policy_mean | global | No supported paired validation gain exceeds the practical margin | 103 | 50–199 | 33 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 32, "orders": 33, "shrinkage_weight": 0.3902439024390244, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 32, "orders": 33, "shrinkage_weight": 0.3902439024390244, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Brazil | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 1472 | 1000+ | 357 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 348, "orders": 357, "shrinkage_weight": 0.8743718592964824, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 348, "orders": 357, "shrinkage_weight": 0.8743718592964824, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Brazil | policy_mean | global | No supported paired validation gain exceeds the practical margin | 1472 | 1000+ | 357 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 348, "orders": 357, "shrinkage_weight": 0.8743718592964824, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 348, "orders": 357, "shrinkage_weight": 0.8743718592964824, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | China | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 3394 | 1000+ | 802 | {"local": {"raw_gain": 0.0012468827930174563, "shrunk_gain": 0.0011723084632915318, "standard_error": 0.0012469296926858916, "clusters": 786, "orders": 802, "shrinkage_weight": 0.9401913875598086, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 786, "orders": 802, "shrinkage_weight": 0.9401913875598086, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | China | policy_mean | global | No supported paired validation gain exceeds the practical margin | 3394 | 1000+ | 802 | {"local": {"raw_gain": 0.0012468827930174563, "shrunk_gain": 0.0011723084632915318, "standard_error": 0.0012469296926858916, "clusters": 786, "orders": 802, "shrinkage_weight": 0.9401913875598086, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 786, "orders": 802, "shrinkage_weight": 0.9401913875598086, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Colombia | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 0 | unseen | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2023-01-01 |
| thelook | THELOOK-1 | Colombia | policy_mean | global | No supported paired validation gain exceeds the practical margin | 0 | unseen | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2023-01-01 |
| thelook | THELOOK-1 | France | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 504 | 200–999 | 112 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 110, "orders": 112, "shrinkage_weight": 0.6875, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 110, "orders": 112, "shrinkage_weight": 0.6875, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | France | policy_mean | global | No supported paired validation gain exceeds the practical margin | 504 | 200–999 | 112 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 110, "orders": 112, "shrinkage_weight": 0.6875, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 110, "orders": 112, "shrinkage_weight": 0.6875, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Germany | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 425 | 200–999 | 92 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 92, "orders": 92, "shrinkage_weight": 0.647887323943662, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 92, "orders": 92, "shrinkage_weight": 0.647887323943662, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Germany | policy_mean | global | No supported paired validation gain exceeds the practical margin | 425 | 200–999 | 92 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 92, "orders": 92, "shrinkage_weight": 0.647887323943662, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 92, "orders": 92, "shrinkage_weight": 0.647887323943662, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Japan | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 219 | 200–999 | 58 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 57, "orders": 58, "shrinkage_weight": 0.5327102803738317, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 57, "orders": 58, "shrinkage_weight": 0.5327102803738317, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Japan | policy_mean | global | No supported paired validation gain exceeds the practical margin | 219 | 200–999 | 58 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 57, "orders": 58, "shrinkage_weight": 0.5327102803738317, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 57, "orders": 58, "shrinkage_weight": 0.5327102803738317, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Poland | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 29 | limited (<50) | 5 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}} | 2023-01-01 |
| thelook | THELOOK-1 | Poland | policy_mean | global | No supported paired validation gain exceeds the practical margin | 29 | limited (<50) | 5 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}} | 2023-01-01 |
| thelook | THELOOK-1 | South Korea | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 561 | 200–999 | 95 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 93, "orders": 95, "shrinkage_weight": 0.6503496503496503, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 93, "orders": 95, "shrinkage_weight": 0.6503496503496503, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | South Korea | policy_mean | global | No supported paired validation gain exceeds the practical margin | 561 | 200–999 | 95 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 93, "orders": 95, "shrinkage_weight": 0.6503496503496503, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 93, "orders": 95, "shrinkage_weight": 0.6503496503496503, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Spain | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 404 | 200–999 | 82 | {"local": {"raw_gain": -0.012195121951219513, "shrunk_gain": -0.007540495252280768, "standard_error": 0.012197887485498929, "clusters": 81, "orders": 82, "shrinkage_weight": 0.6183206106870229, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 81, "orders": 82, "shrinkage_weight": 0.6183206106870229, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | Spain | policy_mean | global | No supported paired validation gain exceeds the practical margin | 404 | 200–999 | 82 | {"local": {"raw_gain": -0.012195121951219513, "shrunk_gain": -0.007540495252280768, "standard_error": 0.012197887485498929, "clusters": 81, "orders": 82, "shrinkage_weight": 0.6183206106870229, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 81, "orders": 82, "shrinkage_weight": 0.6183206106870229, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | United Kingdom | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 489 | 200–999 | 100 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 99, "orders": 100, "shrinkage_weight": 0.6644295302013423, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 99, "orders": 100, "shrinkage_weight": 0.6644295302013423, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | United Kingdom | policy_mean | global | No supported paired validation gain exceeds the practical margin | 489 | 200–999 | 100 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 99, "orders": 100, "shrinkage_weight": 0.6644295302013423, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 99, "orders": 100, "shrinkage_weight": 0.6644295302013423, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | United States | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2268 | 1000+ | 515 | {"local": {"raw_gain": 0.001941747572815534, "shrunk_gain": 0.0017680671101307814, "standard_error": 0.001941813850999213, "clusters": 509, "orders": 515, "shrinkage_weight": 0.9105545617173524, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 509, "orders": 515, "shrinkage_weight": 0.9105545617173524, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-1 | United States | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2268 | 1000+ | 515 | {"local": {"raw_gain": 0.001941747572815534, "shrunk_gain": 0.0017680671101307814, "standard_error": 0.001941813850999213, "clusters": 509, "orders": 515, "shrinkage_weight": 0.9105545617173524, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 509, "orders": 515, "shrinkage_weight": 0.9105545617173524, "eligible": true}} | 2023-01-01 |
| thelook | THELOOK-2 | Australia | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 315 | 200–999 | 74 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 73, "orders": 74, "shrinkage_weight": 0.5934959349593496, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 73, "orders": 74, "shrinkage_weight": 0.5934959349593496, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Australia | policy_mean | global | No supported paired validation gain exceeds the practical margin | 315 | 200–999 | 74 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 73, "orders": 74, "shrinkage_weight": 0.5934959349593496, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 73, "orders": 74, "shrinkage_weight": 0.5934959349593496, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Belgium | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 160 | 50–199 | 37 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 36, "orders": 37, "shrinkage_weight": 0.4186046511627907, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 36, "orders": 37, "shrinkage_weight": 0.4186046511627907, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Belgium | policy_mean | global | No supported paired validation gain exceeds the practical margin | 160 | 50–199 | 37 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 36, "orders": 37, "shrinkage_weight": 0.4186046511627907, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 36, "orders": 37, "shrinkage_weight": 0.4186046511627907, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Brazil | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2201 | 1000+ | 444 | {"local": {"raw_gain": 0.0022522522522522522, "shrunk_gain": 0.0020214887018165707, "standard_error": 0.0022523557795450025, "clusters": 438, "orders": 444, "shrinkage_weight": 0.8975409836065574, "eligible": true}, "hybrid": {"raw_gain": 0.0022522522522522522, "shrunk_gain": 0.0020214887018165707, "standard_error": 0.0022523557795450025, "clusters": 438, "orders": 444, "shrinkage_weight": 0.8975409836065574, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Brazil | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2201 | 1000+ | 444 | {"local": {"raw_gain": 0.0022522522522522522, "shrunk_gain": 0.0020214887018165707, "standard_error": 0.0022523557795450025, "clusters": 438, "orders": 444, "shrinkage_weight": 0.8975409836065574, "eligible": true}, "hybrid": {"raw_gain": 0.0022522522522522522, "shrunk_gain": 0.0020214887018165707, "standard_error": 0.0022523557795450025, "clusters": 438, "orders": 444, "shrinkage_weight": 0.8975409836065574, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | China | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 5094 | 1000+ | 1024 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 1010, "orders": 1024, "shrinkage_weight": 0.9528301886792453, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 1010, "orders": 1024, "shrinkage_weight": 0.9528301886792453, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | China | policy_mean | global | No supported paired validation gain exceeds the practical margin | 5094 | 1000+ | 1024 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 1010, "orders": 1024, "shrinkage_weight": 0.9528301886792453, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 1010, "orders": 1024, "shrinkage_weight": 0.9528301886792453, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Colombia | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2023-05-01 |
| thelook | THELOOK-2 | Colombia | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2023-05-01 |
| thelook | THELOOK-2 | France | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 742 | 200–999 | 140 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 139, "orders": 140, "shrinkage_weight": 0.7354497354497355, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 139, "orders": 140, "shrinkage_weight": 0.7354497354497355, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | France | policy_mean | global | No supported paired validation gain exceeds the practical margin | 742 | 200–999 | 140 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 139, "orders": 140, "shrinkage_weight": 0.7354497354497355, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 139, "orders": 140, "shrinkage_weight": 0.7354497354497355, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Germany | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 617 | 200–999 | 114 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 111, "orders": 114, "shrinkage_weight": 0.6894409937888198, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 111, "orders": 114, "shrinkage_weight": 0.6894409937888198, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Germany | policy_mean | global | No supported paired validation gain exceeds the practical margin | 617 | 200–999 | 114 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 111, "orders": 114, "shrinkage_weight": 0.6894409937888198, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 111, "orders": 114, "shrinkage_weight": 0.6894409937888198, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Japan | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 346 | 200–999 | 69 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 68, "orders": 69, "shrinkage_weight": 0.576271186440678, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 68, "orders": 69, "shrinkage_weight": 0.576271186440678, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Japan | policy_mean | global | No supported paired validation gain exceeds the practical margin | 346 | 200–999 | 69 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 68, "orders": 69, "shrinkage_weight": 0.576271186440678, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 68, "orders": 69, "shrinkage_weight": 0.576271186440678, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Poland | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 43 | limited (<50) | 7 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 7, "shrinkage_weight": 0.12280701754385964, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 7, "shrinkage_weight": 0.12280701754385964, "eligible": false}} | 2023-05-01 |
| thelook | THELOOK-2 | Poland | policy_mean | global | No supported paired validation gain exceeds the practical margin | 43 | limited (<50) | 7 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 7, "shrinkage_weight": 0.12280701754385964, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 7, "shrinkage_weight": 0.12280701754385964, "eligible": false}} | 2023-05-01 |
| thelook | THELOOK-2 | South Korea | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 796 | 200–999 | 130 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 128, "orders": 130, "shrinkage_weight": 0.7191011235955056, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 128, "orders": 130, "shrinkage_weight": 0.7191011235955056, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | South Korea | policy_mean | global | No supported paired validation gain exceeds the practical margin | 796 | 200–999 | 130 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 128, "orders": 130, "shrinkage_weight": 0.7191011235955056, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 128, "orders": 130, "shrinkage_weight": 0.7191011235955056, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Spain | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 586 | 200–999 | 102 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 101, "orders": 102, "shrinkage_weight": 0.6688741721854304, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 101, "orders": 102, "shrinkage_weight": 0.6688741721854304, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | Spain | policy_mean | global | No supported paired validation gain exceeds the practical margin | 586 | 200–999 | 102 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 101, "orders": 102, "shrinkage_weight": 0.6688741721854304, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 101, "orders": 102, "shrinkage_weight": 0.6688741721854304, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | United Kingdom | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 701 | 200–999 | 126 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 124, "orders": 126, "shrinkage_weight": 0.7126436781609196, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 124, "orders": 126, "shrinkage_weight": 0.7126436781609196, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | United Kingdom | policy_mean | global | No supported paired validation gain exceeds the practical margin | 701 | 200–999 | 126 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 124, "orders": 126, "shrinkage_weight": 0.7126436781609196, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 124, "orders": 126, "shrinkage_weight": 0.7126436781609196, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | United States | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 3359 | 1000+ | 688 | {"local": {"raw_gain": 0.0014534883720930232, "shrunk_gain": 0.0013537978115928159, "standard_error": 0.0014535300702543286, "clusters": 679, "orders": 688, "shrinkage_weight": 0.9314128943758574, "eligible": true}, "hybrid": {"raw_gain": 0.0014534883720930232, "shrunk_gain": 0.0013537978115928159, "standard_error": 0.0014535300702543286, "clusters": 679, "orders": 688, "shrinkage_weight": 0.9314128943758574, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-2 | United States | policy_mean | global | No supported paired validation gain exceeds the practical margin | 3359 | 1000+ | 688 | {"local": {"raw_gain": 0.0014534883720930232, "shrunk_gain": 0.0013537978115928159, "standard_error": 0.0014535300702543286, "clusters": 679, "orders": 688, "shrinkage_weight": 0.9314128943758574, "eligible": true}, "hybrid": {"raw_gain": 0.0014534883720930232, "shrunk_gain": 0.0013537978115928159, "standard_error": 0.0014535300702543286, "clusters": 679, "orders": 688, "shrinkage_weight": 0.9314128943758574, "eligible": true}} | 2023-05-01 |
| thelook | THELOOK-3 | Australia | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 464 | 200–999 | 71 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 69, "orders": 71, "shrinkage_weight": 0.5798319327731093, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 69, "orders": 71, "shrinkage_weight": 0.5798319327731093, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | Australia | policy_mean | global | No supported paired validation gain exceeds the practical margin | 464 | 200–999 | 71 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 69, "orders": 71, "shrinkage_weight": 0.5798319327731093, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 69, "orders": 71, "shrinkage_weight": 0.5798319327731093, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | Belgium | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 242 | 200–999 | 57 | {"local": {"raw_gain": -0.017543859649122806, "shrunk_gain": -0.009268454154253558, "standard_error": 0.01755215370211492, "clusters": 56, "orders": 57, "shrinkage_weight": 0.5283018867924528, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 56, "orders": 57, "shrinkage_weight": 0.5283018867924528, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | Belgium | policy_mean | global | No supported paired validation gain exceeds the practical margin | 242 | 200–999 | 57 | {"local": {"raw_gain": -0.017543859649122806, "shrunk_gain": -0.009268454154253558, "standard_error": 0.01755215370211492, "clusters": 56, "orders": 57, "shrinkage_weight": 0.5283018867924528, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 56, "orders": 57, "shrinkage_weight": 0.5283018867924528, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | Brazil | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 3099 | 1000+ | 550 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 543, "orders": 550, "shrinkage_weight": 0.9156829679595279, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 543, "orders": 550, "shrinkage_weight": 0.9156829679595279, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | Brazil | policy_mean | global | No supported paired validation gain exceeds the practical margin | 3099 | 1000+ | 550 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 543, "orders": 550, "shrinkage_weight": 0.9156829679595279, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 543, "orders": 550, "shrinkage_weight": 0.9156829679595279, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | China | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 7283 | 1000+ | 1387 | {"local": {"raw_gain": -0.0007209805335255948, "shrunk_gain": -0.0006951943914109454, "standard_error": 0.0007210026853928694, "clusters": 1348, "orders": 1387, "shrinkage_weight": 0.9642346208869814, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 1348, "orders": 1387, "shrinkage_weight": 0.9642346208869814, "eligible": true}} | 2023-09-01 |
| thelook | THELOOK-3 | China | policy_mean | global | No supported paired validation gain exceeds the practical margin | 7283 | 1000+ | 1387 | {"local": {"raw_gain": -0.0007209805335255948, "shrunk_gain": -0.0006951943914109454, "standard_error": 0.0007210026853928694, "clusters": 1348, "orders": 1387, "shrinkage_weight": 0.9642346208869814, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 1348, "orders": 1387, "shrinkage_weight": 0.9642346208869814, "eligible": true}} | 2023-09-01 |

First 60 of 78 rows; complete tables remain in the dataset results directory.

## Policy evidence

| dataset_id | origin_id | country | method | historical_orders | support_band | fit_cutoff | raw_gain | shrunk_gain | standard_error | clusters | orders | shrinkage_weight | eligible |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | local | 197 | 50–199 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 53 | 55 | 0.515 | True |
| thelook | THELOOK-1 | Australia | hybrid | 197 | 50–199 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 53 | 55 | 0.515 | True |
| thelook | THELOOK-1 | Belgium | local | 103 | 50–199 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 32 | 33 | 0.390 | True |
| thelook | THELOOK-1 | Belgium | hybrid | 103 | 50–199 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 32 | 33 | 0.390 | True |
| thelook | THELOOK-1 | Brazil | local | 1472 | 1000+ | 2023-01-01 | 0.000 | 0.000 | 0.000 | 348 | 357 | 0.874 | True |
| thelook | THELOOK-1 | Brazil | hybrid | 1472 | 1000+ | 2023-01-01 | 0.000 | 0.000 | 0.000 | 348 | 357 | 0.874 | True |
| thelook | THELOOK-1 | China | local | 3394 | 1000+ | 2023-01-01 | 0.001 | 0.001 | 0.001 | 786 | 802 | 0.940 | True |
| thelook | THELOOK-1 | China | hybrid | 3394 | 1000+ | 2023-01-01 | 0.000 | 0.000 | 0.000 | 786 | 802 | 0.940 | True |
| thelook | THELOOK-1 | Colombia | local | 0 | unseen | 2023-01-01 | 0.000 | 0.000 | 0.000 | 2 | 2 | 0.038 | False |
| thelook | THELOOK-1 | Colombia | hybrid | 0 | unseen | 2023-01-01 | 0.000 | 0.000 | 0.000 | 2 | 2 | 0.038 | False |
| thelook | THELOOK-1 | France | local | 504 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 110 | 112 | 0.688 | True |
| thelook | THELOOK-1 | France | hybrid | 504 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 110 | 112 | 0.688 | True |
| thelook | THELOOK-1 | Germany | local | 425 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 92 | 92 | 0.648 | True |
| thelook | THELOOK-1 | Germany | hybrid | 425 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 92 | 92 | 0.648 | True |
| thelook | THELOOK-1 | Japan | local | 219 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 57 | 58 | 0.533 | True |
| thelook | THELOOK-1 | Japan | hybrid | 219 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 57 | 58 | 0.533 | True |
| thelook | THELOOK-1 | Poland | local | 29 | limited (<50) | 2023-01-01 | 0.000 | 0.000 | 0.000 | 5 | 5 | 0.091 | False |
| thelook | THELOOK-1 | Poland | hybrid | 29 | limited (<50) | 2023-01-01 | 0.000 | 0.000 | 0.000 | 5 | 5 | 0.091 | False |
| thelook | THELOOK-1 | South Korea | local | 561 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 93 | 95 | 0.650 | True |
| thelook | THELOOK-1 | South Korea | hybrid | 561 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 93 | 95 | 0.650 | True |
| thelook | THELOOK-1 | Spain | local | 404 | 200–999 | 2023-01-01 | -0.012 | -0.008 | 0.012 | 81 | 82 | 0.618 | True |
| thelook | THELOOK-1 | Spain | hybrid | 404 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 81 | 82 | 0.618 | True |
| thelook | THELOOK-1 | United Kingdom | local | 489 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 99 | 100 | 0.664 | True |
| thelook | THELOOK-1 | United Kingdom | hybrid | 489 | 200–999 | 2023-01-01 | 0.000 | 0.000 | 0.000 | 99 | 100 | 0.664 | True |
| thelook | THELOOK-1 | United States | local | 2268 | 1000+ | 2023-01-01 | 0.002 | 0.002 | 0.002 | 509 | 515 | 0.911 | True |
| thelook | THELOOK-1 | United States | hybrid | 2268 | 1000+ | 2023-01-01 | 0.000 | 0.000 | 0.000 | 509 | 515 | 0.911 | True |
| thelook | THELOOK-2 | Australia | local | 315 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 73 | 74 | 0.593 | True |
| thelook | THELOOK-2 | Australia | hybrid | 315 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 73 | 74 | 0.593 | True |
| thelook | THELOOK-2 | Belgium | local | 160 | 50–199 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 36 | 37 | 0.419 | True |
| thelook | THELOOK-2 | Belgium | hybrid | 160 | 50–199 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 36 | 37 | 0.419 | True |
| thelook | THELOOK-2 | Brazil | local | 2201 | 1000+ | 2023-05-01 | 0.002 | 0.002 | 0.002 | 438 | 444 | 0.898 | True |
| thelook | THELOOK-2 | Brazil | hybrid | 2201 | 1000+ | 2023-05-01 | 0.002 | 0.002 | 0.002 | 438 | 444 | 0.898 | True |
| thelook | THELOOK-2 | China | local | 5094 | 1000+ | 2023-05-01 | 0.000 | 0.000 | 0.000 | 1010 | 1024 | 0.953 | True |
| thelook | THELOOK-2 | China | hybrid | 5094 | 1000+ | 2023-05-01 | 0.000 | 0.000 | 0.000 | 1010 | 1024 | 0.953 | True |
| thelook | THELOOK-2 | Colombia | local | 2 | limited (<50) | 2023-05-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| thelook | THELOOK-2 | Colombia | hybrid | 2 | limited (<50) | 2023-05-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| thelook | THELOOK-2 | France | local | 742 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 139 | 140 | 0.735 | True |
| thelook | THELOOK-2 | France | hybrid | 742 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 139 | 140 | 0.735 | True |
| thelook | THELOOK-2 | Germany | local | 617 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 111 | 114 | 0.689 | True |
| thelook | THELOOK-2 | Germany | hybrid | 617 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 111 | 114 | 0.689 | True |
| thelook | THELOOK-2 | Japan | local | 346 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 68 | 69 | 0.576 | True |
| thelook | THELOOK-2 | Japan | hybrid | 346 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 68 | 69 | 0.576 | True |
| thelook | THELOOK-2 | Poland | local | 43 | limited (<50) | 2023-05-01 | 0.000 | 0.000 | 0.000 | 7 | 7 | 0.123 | False |
| thelook | THELOOK-2 | Poland | hybrid | 43 | limited (<50) | 2023-05-01 | 0.000 | 0.000 | 0.000 | 7 | 7 | 0.123 | False |
| thelook | THELOOK-2 | South Korea | local | 796 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 128 | 130 | 0.719 | True |
| thelook | THELOOK-2 | South Korea | hybrid | 796 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 128 | 130 | 0.719 | True |
| thelook | THELOOK-2 | Spain | local | 586 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 101 | 102 | 0.669 | True |
| thelook | THELOOK-2 | Spain | hybrid | 586 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 101 | 102 | 0.669 | True |
| thelook | THELOOK-2 | United Kingdom | local | 701 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 124 | 126 | 0.713 | True |
| thelook | THELOOK-2 | United Kingdom | hybrid | 701 | 200–999 | 2023-05-01 | 0.000 | 0.000 | 0.000 | 124 | 126 | 0.713 | True |
| thelook | THELOOK-2 | United States | local | 3359 | 1000+ | 2023-05-01 | 0.001 | 0.001 | 0.001 | 679 | 688 | 0.931 | True |
| thelook | THELOOK-2 | United States | hybrid | 3359 | 1000+ | 2023-05-01 | 0.001 | 0.001 | 0.001 | 679 | 688 | 0.931 | True |
| thelook | THELOOK-3 | Australia | local | 464 | 200–999 | 2023-09-01 | 0.000 | 0.000 | 0.000 | 69 | 71 | 0.580 | True |
| thelook | THELOOK-3 | Australia | hybrid | 464 | 200–999 | 2023-09-01 | 0.000 | 0.000 | 0.000 | 69 | 71 | 0.580 | True |
| thelook | THELOOK-3 | Belgium | local | 242 | 200–999 | 2023-09-01 | -0.018 | -0.009 | 0.018 | 56 | 57 | 0.528 | True |
| thelook | THELOOK-3 | Belgium | hybrid | 242 | 200–999 | 2023-09-01 | 0.000 | 0.000 | 0.000 | 56 | 57 | 0.528 | True |
| thelook | THELOOK-3 | Brazil | local | 3099 | 1000+ | 2023-09-01 | 0.000 | 0.000 | 0.000 | 543 | 550 | 0.916 | True |
| thelook | THELOOK-3 | Brazil | hybrid | 3099 | 1000+ | 2023-09-01 | 0.000 | 0.000 | 0.000 | 543 | 550 | 0.916 | True |
| thelook | THELOOK-3 | China | local | 7283 | 1000+ | 2023-09-01 | -0.001 | -0.001 | 0.001 | 1348 | 1387 | 0.964 | True |
| thelook | THELOOK-3 | China | hybrid | 7283 | 1000+ | 2023-09-01 | 0.000 | 0.000 | 0.000 | 1348 | 1387 | 0.964 | True |

First 60 of 78 rows; complete tables remain in the dataset results directory.

## Strategy availability

| dataset_id | origin_id | country | method | historical_orders | support_band | test_orders | directly_applicable | fallback | actual_method | reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | global | 197 | 50–199 | 63 | True | False | global |  |
| thelook | THELOOK-1 | Australia | local | 197 | 50–199 | 63 | True | False | local |  |
| thelook | THELOOK-1 | Australia | hybrid | 197 | 50–199 | 63 | True | False | hybrid |  |
| thelook | THELOOK-1 | Australia | behavioral | 197 | 50–199 | 63 | False | True | hybrid | Market lacks behavioral modeling support |
| thelook | THELOOK-1 | Australia | transfer | 197 | 50–199 | 63 | True | False | transfer |  |
| thelook | THELOOK-1 | Australia | similarity_product | 197 | 50–199 | 63 | True | False | similarity_product |  |
| thelook | THELOOK-1 | Australia | similarity_category | 197 | 50–199 | 63 | True | False | similarity_category |  |
| thelook | THELOOK-1 | Australia | greedy_global | 197 | 50–199 | 63 | True | False | greedy_global |  |
| thelook | THELOOK-1 | Australia | greedy_local | 197 | 50–199 | 63 | True | False | greedy_local |  |
| thelook | THELOOK-1 | Belgium | global | 103 | 50–199 | 24 | True | False | global |  |
| thelook | THELOOK-1 | Belgium | local | 103 | 50–199 | 24 | True | False | local |  |
| thelook | THELOOK-1 | Belgium | hybrid | 103 | 50–199 | 24 | True | False | hybrid |  |
| thelook | THELOOK-1 | Belgium | behavioral | 103 | 50–199 | 24 | False | True | hybrid | Market lacks behavioral modeling support |
| thelook | THELOOK-1 | Belgium | transfer | 103 | 50–199 | 24 | True | False | transfer |  |
| thelook | THELOOK-1 | Belgium | similarity_product | 103 | 50–199 | 24 | True | False | similarity_product |  |
| thelook | THELOOK-1 | Belgium | similarity_category | 103 | 50–199 | 24 | True | False | similarity_category |  |
| thelook | THELOOK-1 | Belgium | greedy_global | 103 | 50–199 | 24 | True | False | greedy_global |  |
| thelook | THELOOK-1 | Belgium | greedy_local | 103 | 50–199 | 24 | True | False | greedy_local |  |
| thelook | THELOOK-1 | Brazil | global | 1472 | 1000+ | 372 | True | False | global |  |
| thelook | THELOOK-1 | Brazil | local | 1472 | 1000+ | 372 | True | False | local |  |
| thelook | THELOOK-1 | Brazil | hybrid | 1472 | 1000+ | 372 | True | False | hybrid |  |
| thelook | THELOOK-1 | Brazil | behavioral | 1472 | 1000+ | 372 | True | False | behavioral |  |
| thelook | THELOOK-1 | Brazil | transfer | 1472 | 1000+ | 372 | True | False | transfer |  |
| thelook | THELOOK-1 | Brazil | similarity_product | 1472 | 1000+ | 372 | True | False | similarity_product |  |
| thelook | THELOOK-1 | Brazil | similarity_category | 1472 | 1000+ | 372 | True | False | similarity_category |  |
| thelook | THELOOK-1 | Brazil | greedy_global | 1472 | 1000+ | 372 | True | False | greedy_global |  |
| thelook | THELOOK-1 | Brazil | greedy_local | 1472 | 1000+ | 372 | True | False | greedy_local |  |
| thelook | THELOOK-1 | China | global | 3394 | 1000+ | 898 | True | False | global |  |
| thelook | THELOOK-1 | China | local | 3394 | 1000+ | 898 | True | False | local |  |
| thelook | THELOOK-1 | China | hybrid | 3394 | 1000+ | 898 | True | False | hybrid |  |
| thelook | THELOOK-1 | China | behavioral | 3394 | 1000+ | 898 | True | False | behavioral |  |
| thelook | THELOOK-1 | China | transfer | 3394 | 1000+ | 898 | True | False | transfer |  |
| thelook | THELOOK-1 | China | similarity_product | 3394 | 1000+ | 898 | True | False | similarity_product |  |
| thelook | THELOOK-1 | China | similarity_category | 3394 | 1000+ | 898 | True | False | similarity_category |  |
| thelook | THELOOK-1 | China | greedy_global | 3394 | 1000+ | 898 | True | False | greedy_global |  |
| thelook | THELOOK-1 | China | greedy_local | 3394 | 1000+ | 898 | True | False | greedy_local |  |
| thelook | THELOOK-1 | Colombia | global | 0 | unseen | 0 | True | False | global |  |
| thelook | THELOOK-1 | Colombia | local | 0 | unseen | 0 | False | True | global | Fewer than required historical local orders |
| thelook | THELOOK-1 | Colombia | hybrid | 0 | unseen | 0 | False | True | global | Fewer than required historical local orders |
| thelook | THELOOK-1 | Colombia | behavioral | 0 | unseen | 0 | False | True | global | Market lacks behavioral modeling support |
| thelook | THELOOK-1 | Colombia | transfer | 0 | unseen | 0 | True | False | transfer |  |
| thelook | THELOOK-1 | Colombia | similarity_product | 0 | unseen | 0 | True | False | similarity_product |  |
| thelook | THELOOK-1 | Colombia | similarity_category | 0 | unseen | 0 | True | False | similarity_category |  |
| thelook | THELOOK-1 | Colombia | greedy_global | 0 | unseen | 0 | True | False | greedy_global |  |
| thelook | THELOOK-1 | Colombia | greedy_local | 0 | unseen | 0 | False | True | global | Fewer than required historical local orders |
| thelook | THELOOK-1 | France | global | 504 | 200–999 | 126 | True | False | global |  |
| thelook | THELOOK-1 | France | local | 504 | 200–999 | 126 | True | False | local |  |
| thelook | THELOOK-1 | France | hybrid | 504 | 200–999 | 126 | True | False | hybrid |  |
| thelook | THELOOK-1 | France | behavioral | 504 | 200–999 | 126 | True | False | behavioral |  |
| thelook | THELOOK-1 | France | transfer | 504 | 200–999 | 126 | True | False | transfer |  |
| thelook | THELOOK-1 | France | similarity_product | 504 | 200–999 | 126 | True | False | similarity_product |  |
| thelook | THELOOK-1 | France | similarity_category | 504 | 200–999 | 126 | True | False | similarity_category |  |
| thelook | THELOOK-1 | France | greedy_global | 504 | 200–999 | 126 | True | False | greedy_global |  |
| thelook | THELOOK-1 | France | greedy_local | 504 | 200–999 | 126 | True | False | greedy_local |  |
| thelook | THELOOK-1 | Germany | global | 425 | 200–999 | 100 | True | False | global |  |
| thelook | THELOOK-1 | Germany | local | 425 | 200–999 | 100 | True | False | local |  |
| thelook | THELOOK-1 | Germany | hybrid | 425 | 200–999 | 100 | True | False | hybrid |  |
| thelook | THELOOK-1 | Germany | behavioral | 425 | 200–999 | 100 | True | False | behavioral |  |
| thelook | THELOOK-1 | Germany | transfer | 425 | 200–999 | 100 | True | False | transfer |  |
| thelook | THELOOK-1 | Germany | similarity_product | 425 | 200–999 | 100 | True | False | similarity_product |  |

First 60 of 351 rows; complete tables remain in the dataset results directory.

## Policy regret

| origin_id | country | method | value | oracle_value | regret_pp |
| --- | --- | --- | --- | --- | --- |
| THELOOK-1 | Australia | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Australia | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Australia | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Australia | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Belgium | global | 0.000 | 0.042 | 4.167 |
| THELOOK-1 | Belgium | local | 0.042 | 0.042 | 0.000 |
| THELOOK-1 | Belgium | hybrid | 0.000 | 0.042 | 4.167 |
| THELOOK-1 | Belgium | policy | 0.000 | 0.042 | 4.167 |
| THELOOK-1 | Brazil | global | 0.000 | 0.003 | 0.269 |
| THELOOK-1 | Brazil | local | 0.003 | 0.003 | 0.000 |
| THELOOK-1 | Brazil | hybrid | 0.000 | 0.003 | 0.269 |
| THELOOK-1 | Brazil | policy | 0.000 | 0.003 | 0.269 |
| THELOOK-1 | China | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | China | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | China | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | China | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | France | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | France | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | France | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | France | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Germany | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Germany | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Germany | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Germany | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Japan | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Japan | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Japan | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Japan | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Poland | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Poland | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Poland | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Poland | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | South Korea | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | South Korea | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | South Korea | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | South Korea | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Spain | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Spain | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Spain | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | Spain | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United Kingdom | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United Kingdom | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United Kingdom | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United Kingdom | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United States | global | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United States | local | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United States | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-1 | United States | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Australia | global | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Australia | local | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Australia | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Australia | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Belgium | global | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Belgium | local | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Belgium | hybrid | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Belgium | policy | 0.000 | 0.000 | 0.000 |
| THELOOK-2 | Brazil | global | 0.000 | 0.002 | 0.220 |
| THELOOK-2 | Brazil | local | 0.002 | 0.002 | 0.000 |
| THELOOK-2 | Brazil | hybrid | 0.002 | 0.002 | 0.000 |
| THELOOK-2 | Brazil | policy | 0.000 | 0.002 | 0.220 |

First 60 of 234 rows; complete tables remain in the dataset results directory.

## Method runtime

| dataset_id | origin_id | method | k | seconds | fit_seconds | markets | historical_orders | catalog_size | measurement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | global | 5 | 0.223 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | global | 10 | 0.307 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | global | 20 | 0.424 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | local | 5 | 0.209 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | local | 10 | 0.281 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | local | 20 | 0.360 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | hybrid | 5 | 0.274 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | hybrid | 10 | 0.330 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | hybrid | 20 | 0.405 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | behavioral | 5 | 0.204 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | behavioral | 10 | 0.297 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | behavioral | 20 | 0.406 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | transfer | 5 | 0.256 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | transfer | 10 | 0.328 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | transfer | 20 | 0.443 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | greedy_global | 5 | 0.134 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | greedy_global | 10 | 0.123 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | greedy_global | 20 | 0.123 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | greedy_local | 5 | 8.125 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | greedy_local | 10 | 7.915 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | greedy_local | 20 | 7.910 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | similarity_product | 5 | 0.273 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | similarity_product | 10 | 0.285 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | similarity_product | 20 | 0.372 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | similarity_category | 5 | 3.247 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | similarity_category | 10 | 0.302 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | similarity_category | 20 | 0.403 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | global_no_uk | 5 | 0.231 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | global_no_uk | 10 | 0.352 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-1 | global_no_uk | 20 | 0.419 | 7.814 | 13 | 12373 | 13369 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | global | 5 | 0.287 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | global | 10 | 0.313 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | global | 20 | 0.485 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | local | 5 | 0.251 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | local | 10 | 0.288 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | local | 20 | 0.446 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | hybrid | 5 | 0.263 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | hybrid | 10 | 0.298 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | hybrid | 20 | 0.447 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | behavioral | 5 | 0.259 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | behavioral | 10 | 0.355 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | behavioral | 20 | 0.489 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | transfer | 5 | 0.305 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | transfer | 10 | 0.397 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | transfer | 20 | 0.582 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | greedy_global | 5 | 0.133 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | greedy_global | 10 | 0.133 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | greedy_global | 20 | 0.138 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | greedy_local | 5 | 16.071 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | greedy_local | 10 | 17.245 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | greedy_local | 20 | 17.031 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | similarity_product | 5 | 0.481 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | similarity_product | 10 | 0.497 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | similarity_product | 20 | 0.744 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | similarity_category | 5 | 7.060 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | similarity_category | 10 | 0.465 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | similarity_category | 20 | 0.771 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | global_no_uk | 5 | 0.567 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | global_no_uk | 10 | 0.750 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| thelook | THELOOK-2 | global_no_uk | 20 | 0.700 | 12.011 | 13 | 17917 | 17162 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |

First 60 of 90 rows; complete tables remain in the dataset results directory.

## Cold start

| dataset_id | origin_id | country | k | method | historical_orders | support_band | scenario | catalog_size | metric | value | numerator | denominator | evaluation_order_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | hit_rate | 0.000 | 0.000 | 63.000 | 63 |
| thelook | THELOOK-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | recall | 0.000 | 0.000 | 63.000 | 63 |
| thelook | THELOOK-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | value_coverage | 0.000 | 0.000 | 4736.940 | 63 |
| thelook | THELOOK-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | quantity_coverage | 0.000 | 0.000 | 92.000 | 63 |
| thelook | THELOOK-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | hit_rate | 0.000 | 0.000 | 63.000 | 63 |
| thelook | THELOOK-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | recall | 0.000 | 0.000 | 63.000 | 63 |
| thelook | THELOOK-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | value_coverage | 0.000 | 0.000 | 4736.940 | 63 |
| thelook | THELOOK-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | quantity_coverage | 0.000 | 0.000 | 92.000 | 63 |
| thelook | THELOOK-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | hit_rate | 0.000 | 0.000 | 63.000 | 63 |
| thelook | THELOOK-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | recall | 0.000 | 0.000 | 63.000 | 63 |
| thelook | THELOOK-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | value_coverage | 0.000 | 0.000 | 4736.940 | 63 |
| thelook | THELOOK-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13164 | quantity_coverage | 0.000 | 0.000 | 92.000 | 63 |
| thelook | THELOOK-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | hit_rate | 0.000 | 0.000 | 24.000 | 24 |
| thelook | THELOOK-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | recall | 0.000 | 0.000 | 24.000 | 24 |
| thelook | THELOOK-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | value_coverage | 0.000 | 0.000 | 2940.890 | 24 |
| thelook | THELOOK-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | quantity_coverage | 0.000 | 0.000 | 34.000 | 24 |
| thelook | THELOOK-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | hit_rate | 0.000 | 0.000 | 24.000 | 24 |
| thelook | THELOOK-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | recall | 0.000 | 0.000 | 24.000 | 24 |
| thelook | THELOOK-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | value_coverage | 0.000 | 0.000 | 2940.890 | 24 |
| thelook | THELOOK-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | quantity_coverage | 0.000 | 0.000 | 34.000 | 24 |
| thelook | THELOOK-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | hit_rate | 0.000 | 0.000 | 24.000 | 24 |
| thelook | THELOOK-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | recall | 0.000 | 0.000 | 24.000 | 24 |
| thelook | THELOOK-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | value_coverage | 0.000 | 0.000 | 2940.890 | 24 |
| thelook | THELOOK-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13266 | quantity_coverage | 0.000 | 0.000 | 34.000 | 24 |
| thelook | THELOOK-1 | Brazil | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | hit_rate | 0.000 | 0.000 | 372.000 | 372 |
| thelook | THELOOK-1 | Brazil | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | recall | 0.000 | 0.000 | 372.000 | 372 |
| thelook | THELOOK-1 | Brazil | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | value_coverage | 0.000 | 0.000 | 32311.020 | 372 |
| thelook | THELOOK-1 | Brazil | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | quantity_coverage | 0.000 | 0.000 | 542.000 | 372 |
| thelook | THELOOK-1 | Brazil | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | hit_rate | 0.000 | 0.000 | 372.000 | 372 |
| thelook | THELOOK-1 | Brazil | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | recall | 0.000 | 0.000 | 372.000 | 372 |
| thelook | THELOOK-1 | Brazil | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | value_coverage | 0.000 | 0.000 | 32311.020 | 372 |
| thelook | THELOOK-1 | Brazil | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | quantity_coverage | 0.000 | 0.000 | 542.000 | 372 |
| thelook | THELOOK-1 | Brazil | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | hit_rate | 0.000 | 0.000 | 372.000 | 372 |
| thelook | THELOOK-1 | Brazil | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | recall | 0.000 | 0.000 | 372.000 | 372 |
| thelook | THELOOK-1 | Brazil | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | value_coverage | 0.000 | 0.000 | 32311.020 | 372 |
| thelook | THELOOK-1 | Brazil | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 11895 | quantity_coverage | 0.000 | 0.000 | 542.000 | 372 |
| thelook | THELOOK-1 | China | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | hit_rate | 0.000 | 0.000 | 898.000 | 898 |
| thelook | THELOOK-1 | China | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | recall | 0.000 | 0.000 | 898.000 | 898 |
| thelook | THELOOK-1 | China | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | value_coverage | 0.000 | 0.000 | 79453.690 | 898 |
| thelook | THELOOK-1 | China | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | quantity_coverage | 0.000 | 0.000 | 1304.000 | 898 |
| thelook | THELOOK-1 | China | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | hit_rate | 0.001 | 1.000 | 898.000 | 898 |
| thelook | THELOOK-1 | China | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | recall | 0.001 | 1.000 | 898.000 | 898 |
| thelook | THELOOK-1 | China | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | value_coverage | 0.000 | 31.950 | 79453.690 | 898 |
| thelook | THELOOK-1 | China | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | quantity_coverage | 0.001 | 1.000 | 1304.000 | 898 |
| thelook | THELOOK-1 | China | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | hit_rate | 0.001 | 1.000 | 898.000 | 898 |
| thelook | THELOOK-1 | China | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | recall | 0.001 | 1.000 | 898.000 | 898 |
| thelook | THELOOK-1 | China | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | value_coverage | 0.000 | 31.950 | 79453.690 | 898 |
| thelook | THELOOK-1 | China | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 9692 | quantity_coverage | 0.001 | 1.000 | 1304.000 | 898 |
| thelook | THELOOK-1 | Colombia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | recall | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | recall | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | recall | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| thelook | THELOOK-1 | Colombia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 13367 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |

First 60 of 468 rows; complete tables remain in the dataset results directory.

## Community diagnostics

| k | silhouette | min_size | sizes | valid | selected | stability_ari_mean | stability_ari_min | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 0.027 | 2726 | 3068,2726,2835,2920 | True | True | 0.000 | -0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| 8 | 0.026 | 1258 | 1258,1348,1533,1426,1543,1440,1454,1547 | True | False | undefined | undefined | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| 12 | 0.025 | 816 | 927,1011,1057,914,911,816,1014,1065,967,919,934,1014 | True | False | undefined | undefined | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| 4 | 0.025 | 4007 | 4074,4007,4184,4140 | True | True | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| 8 | 0.024 | 1872 | 1992,2171,2147,1906,2104,1994,2219,1872 | True | False | undefined | undefined | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| 12 | 0.022 | 1291 | 1443,1358,1442,1386,1397,1303,1416,1310,1291,1425,1314,1320 | True | False | undefined | undefined | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| 4 | 0.024 | 5464 | 5656,5750,5699,5464 | True | True | 0.000 | 0.000 | thelook | THELOOK-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 26eeab709dd56a3a1fc936509467f2a0471acf557acf8e3b9d30f95e3b8a3112 | 2023-11-01 00:00:00 | primary |
| 8 | 0.022 | 2594 | 2817,2858,2990,2822,2885,2594,2635,2968 | True | False | undefined | undefined | thelook | THELOOK-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 26eeab709dd56a3a1fc936509467f2a0471acf557acf8e3b9d30f95e3b8a3112 | 2023-11-01 00:00:00 | primary |
| 12 | 0.021 | 1679 | 1679,1756,1960,1740,1990,2023,1742,1900,1866,1926,2098,1889 | True | False | undefined | undefined | thelook | THELOOK-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 26eeab709dd56a3a1fc936509467f2a0471acf557acf8e3b9d30f95e3b8a3112 | 2023-11-01 00:00:00 | primary |

## Association evaluation

| country | method | k | hit_rate | recall | basket_count | total_baskets | excluded_baskets | anchor_count | historically_eligible_anchor_count | all_anchor_count | fallback_rate | global_fallback_rate | local_eligible | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Australia | global_rules | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 24 | 47 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Australia | global_popularity | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 24 | 47 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Australia | local_rules | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 24 | 47 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Australia | local_popularity | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 24 | 47 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Brazil | global_rules | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 125 | 282 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Brazil | global_popularity | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 125 | 282 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Brazil | local_rules | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 125 | 282 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Brazil | local_popularity | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 125 | 282 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| China | global_rules | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 294 | 682 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| China | global_popularity | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 294 | 682 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| China | local_rules | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 294 | 682 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| China | local_popularity | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 294 | 682 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| France | global_rules | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 61 | 127 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| France | global_popularity | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 61 | 127 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| France | local_rules | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 61 | 127 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| France | local_popularity | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 61 | 127 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Germany | global_rules | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 36 | 68 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Germany | global_popularity | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 36 | 68 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Germany | local_rules | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 36 | 68 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Germany | local_popularity | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 36 | 68 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Japan | global_rules | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 38 | 66 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Japan | global_popularity | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 38 | 66 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Japan | local_rules | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 38 | 66 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Japan | local_popularity | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 38 | 66 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| South Korea | global_rules | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 53 | 102 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| South Korea | global_popularity | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 53 | 102 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| South Korea | local_rules | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 53 | 102 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| South Korea | local_popularity | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 53 | 102 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Spain | global_rules | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 43 | 77 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Spain | global_popularity | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 43 | 77 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Spain | local_rules | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 43 | 77 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Spain | local_popularity | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 43 | 77 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United Kingdom | global_rules | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 33 | 76 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United Kingdom | global_popularity | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 33 | 76 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United Kingdom | local_rules | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 33 | 76 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United Kingdom | local_popularity | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 33 | 76 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United States | global_rules | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 226 | 460 | 1.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United States | global_popularity | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 226 | 460 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United States | local_rules | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 226 | 460 | 1.000 | 1.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| United States | local_popularity | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 226 | 460 | 0.000 | 0.000 | True | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| Australia | global_rules | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 45 | 68 | 1.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Australia | global_popularity | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 45 | 68 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Australia | local_rules | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 45 | 68 | 1.000 | 1.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Australia | local_popularity | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 45 | 68 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Brazil | global_rules | 5 | 0.000 | 0.000 | 113 | 454 | 341 | 195 | 195 | 331 | 1.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Brazil | global_popularity | 5 | 0.000 | 0.000 | 113 | 454 | 341 | 195 | 195 | 331 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Brazil | local_rules | 5 | 0.000 | 0.000 | 113 | 454 | 341 | 195 | 195 | 331 | 1.000 | 1.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Brazil | local_popularity | 5 | 0.000 | 0.000 | 113 | 454 | 341 | 195 | 195 | 331 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| China | global_rules | 5 | 0.000 | 0.000 | 313 | 1165 | 852 | 540 | 540 | 908 | 1.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| China | global_popularity | 5 | 0.000 | 0.000 | 313 | 1165 | 852 | 540 | 540 | 908 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| China | local_rules | 5 | 0.000 | 0.000 | 313 | 1165 | 852 | 540 | 540 | 908 | 1.000 | 1.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| China | local_popularity | 5 | 0.000 | 0.000 | 313 | 1165 | 852 | 540 | 540 | 908 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| France | global_rules | 5 | 0.000 | 0.000 | 42 | 168 | 126 | 67 | 67 | 117 | 1.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| France | global_popularity | 5 | 0.000 | 0.000 | 42 | 168 | 126 | 67 | 67 | 117 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| France | local_rules | 5 | 0.000 | 0.000 | 42 | 168 | 126 | 67 | 67 | 117 | 1.000 | 1.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| France | local_popularity | 5 | 0.000 | 0.000 | 42 | 168 | 126 | 67 | 67 | 117 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Germany | global_rules | 5 | 0.000 | 0.000 | 37 | 156 | 119 | 59 | 59 | 96 | 1.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Germany | global_popularity | 5 | 0.000 | 0.000 | 37 | 156 | 119 | 59 | 59 | 96 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Germany | local_rules | 5 | 0.000 | 0.000 | 37 | 156 | 119 | 59 | 59 | 96 | 1.000 | 1.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| Germany | local_popularity | 5 | 0.000 | 0.000 | 37 | 156 | 119 | 59 | 59 | 96 | 0.000 | 0.000 | True | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |

First 60 of 124 rows; complete tables remain in the dataset results directory.

## Association stability

No eligible observations or supported estimates are available.

## Similarity stability

| dataset_id | country | method | earlier_origin | later_origin | neighbor_jaccard | common_donors |
| --- | --- | --- | --- | --- | --- | --- |
| thelook | Australia | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Australia | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Australia | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Australia | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Belgium | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Belgium | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Belgium | similarity_product | THELOOK-1 | THELOOK-2 | 0.500 | 2 |
| thelook | Belgium | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Brazil | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Brazil | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Brazil | similarity_product | THELOOK-1 | THELOOK-2 | 0.500 | 2 |
| thelook | Brazil | similarity_product | THELOOK-2 | THELOOK-3 | 0.500 | 2 |
| thelook | China | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | China | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | China | similarity_product | THELOOK-1 | THELOOK-2 | 0.500 | 2 |
| thelook | China | similarity_product | THELOOK-2 | THELOOK-3 | 0.500 | 2 |
| thelook | Colombia | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Colombia | similarity_category | THELOOK-2 | THELOOK-3 | 0.500 | 2 |
| thelook | Colombia | similarity_product | THELOOK-1 | THELOOK-2 | 0.500 | 1 |
| thelook | Colombia | similarity_product | THELOOK-2 | THELOOK-3 | 0.667 | 2 |
| thelook | France | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | France | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | France | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | France | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Germany | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Germany | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Germany | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Germany | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Japan | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Japan | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Japan | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Japan | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Poland | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Poland | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Poland | similarity_product | THELOOK-1 | THELOOK-2 | 0.500 | 2 |
| thelook | Poland | similarity_product | THELOOK-2 | THELOOK-3 | 0.500 | 2 |
| thelook | South Korea | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | South Korea | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | South Korea | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | South Korea | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Spain | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Spain | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | Spain | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | Spain | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | United Kingdom | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | United Kingdom | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | United Kingdom | similarity_product | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | United Kingdom | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | United States | similarity_category | THELOOK-1 | THELOOK-2 | 1.000 | 3 |
| thelook | United States | similarity_category | THELOOK-2 | THELOOK-3 | 1.000 | 3 |
| thelook | United States | similarity_product | THELOOK-1 | THELOOK-2 | 0.500 | 2 |
| thelook | United States | similarity_product | THELOOK-2 | THELOOK-3 | 1.000 | 3 |

## Personalized evaluation

| protocol | cohort | method | k | customer_recall | hit_rate | customers | orders | fallback_rate | fallback_slots | anonymous_order_share | mean_profile_size | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| repeat | warm | global | 5 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | local | 5 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | collaborative | 5 | 0.000 | 0.000 | 232 | 236 | 1.000 | 1160 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | global | 5 | 0.000 | 0.000 | 2312 | 2353 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | local | 5 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 11560 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | collaborative | 5 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 11560 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | global | 10 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | local | 10 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | collaborative | 10 | 0.000 | 0.000 | 232 | 236 | 1.000 | 2320 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | global | 10 | 0.000 | 0.000 | 2312 | 2353 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | local | 10 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 23120 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | collaborative | 10 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 23120 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | global | 20 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | local | 20 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | collaborative | 20 | 0.000 | 0.000 | 232 | 236 | 1.000 | 4640 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | global | 20 | 0.001 | 0.001 | 2312 | 2353 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | local | 20 | 0.001 | 0.001 | 2312 | 2353 | 1.000 | 46240 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | cold | collaborative | 20 | 0.001 | 0.001 | 2312 | 2353 | 1.000 | 46240 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | global | 5 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | local | 5 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | collaborative | 5 | 0.000 | 0.000 | 232 | 236 | 1.000 | 1160 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | global | 5 | 0.000 | 0.000 | 2312 | 2353 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | local | 5 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 11560 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | collaborative | 5 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 11560 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | global | 10 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | local | 10 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | collaborative | 10 | 0.000 | 0.000 | 232 | 236 | 1.000 | 2320 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | global | 10 | 0.000 | 0.000 | 2312 | 2353 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | local | 10 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 23120 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | collaborative | 10 | 0.000 | 0.000 | 2312 | 2353 | 1.000 | 23120 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | global | 20 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | local | 20 | 0.000 | 0.000 | 232 | 236 | 0.000 | 0 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | warm | collaborative | 20 | 0.000 | 0.000 | 232 | 236 | 1.000 | 4640 | 0.000 | 1.612 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | global | 20 | 0.001 | 0.001 | 2312 | 2353 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | local | 20 | 0.001 | 0.001 | 2312 | 2353 | 1.000 | 46240 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| novel | cold | collaborative | 20 | 0.001 | 0.001 | 2312 | 2353 | 1.000 | 46240 | 0.000 | 0.000 | thelook | THELOOK-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | 2023-03-01 00:00:00 | primary |
| repeat | warm | global | 5 | 0.002 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | local | 5 | 0.001 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | collaborative | 5 | 0.002 | 0.002 | 484 | 499 | 1.000 | 2420 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | global | 5 | 0.000 | 0.000 | 2839 | 2913 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | local | 5 | 0.000 | 0.000 | 2839 | 2913 | 1.000 | 14195 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | collaborative | 5 | 0.000 | 0.000 | 2839 | 2913 | 1.000 | 14195 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | global | 10 | 0.002 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | local | 10 | 0.001 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | collaborative | 10 | 0.002 | 0.002 | 484 | 499 | 1.000 | 4840 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | global | 10 | 0.000 | 0.000 | 2839 | 2913 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | local | 10 | 0.000 | 0.000 | 2839 | 2913 | 1.000 | 28390 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | collaborative | 10 | 0.000 | 0.000 | 2839 | 2913 | 1.000 | 28390 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | global | 20 | 0.002 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | local | 20 | 0.001 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | warm | collaborative | 20 | 0.002 | 0.002 | 484 | 499 | 1.000 | 9680 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | global | 20 | 0.000 | 0.001 | 2839 | 2913 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | local | 20 | 0.000 | 0.001 | 2839 | 2913 | 1.000 | 56780 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| repeat | cold | collaborative | 20 | 0.000 | 0.001 | 2839 | 2913 | 1.000 | 56780 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| novel | warm | global | 5 | 0.002 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| novel | warm | local | 5 | 0.001 | 0.002 | 484 | 499 | 0.000 | 0 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| novel | warm | collaborative | 5 | 0.002 | 0.002 | 484 | 499 | 1.000 | 2420 | 0.000 | 1.643 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| novel | cold | global | 5 | 0.000 | 0.000 | 2839 | 2913 | 0.000 | 0 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| novel | cold | local | 5 | 0.000 | 0.000 | 2839 | 2913 | 1.000 | 14195 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |
| novel | cold | collaborative | 5 | 0.000 | 0.000 | 2839 | 2913 | 1.000 | 14195 | 0.000 | 0.000 | thelook | THELOOK-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | 2023-07-01 00:00:00 | primary |

First 60 of 108 rows; complete tables remain in the dataset results directory.

## Duplicate sensitivity

No eligible observations or supported estimates are available.

## Semantic sensitivity

| dataset_id | origin_id | country | method | k | metric | value | numerator | denominator | definition | source_checksum | historical_orders | fit_cutoff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | global | 10 | hit_rate | 0.006 | 1.000 | 176.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 767 | 2023-03-01 |
| thelook | THELOOK-1 | Australia | local | 10 | hit_rate | 0.000 | 0.000 | 176.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 767 | 2023-03-01 |
| thelook | THELOOK-1 | Australia | hybrid | 10 | hit_rate | 0.006 | 1.000 | 176.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 767 | 2023-03-01 |
| thelook | THELOOK-1 | Belgium | global | 10 | hit_rate | 0.000 | 0.000 | 93.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 401 | 2023-03-01 |
| thelook | THELOOK-1 | Belgium | local | 10 | hit_rate | 0.000 | 0.000 | 93.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 401 | 2023-03-01 |
| thelook | THELOOK-1 | Belgium | hybrid | 10 | hit_rate | 0.000 | 0.000 | 93.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 401 | 2023-03-01 |
| thelook | THELOOK-1 | Brazil | global | 10 | hit_rate | 0.000 | 0.000 | 1075.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 5150 | 2023-03-01 |
| thelook | THELOOK-1 | Brazil | local | 10 | hit_rate | 0.001 | 1.000 | 1075.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 5150 | 2023-03-01 |
| thelook | THELOOK-1 | Brazil | hybrid | 10 | hit_rate | 0.000 | 0.000 | 1075.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 5150 | 2023-03-01 |
| thelook | THELOOK-1 | China | global | 10 | hit_rate | 0.000 | 1.000 | 2592.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 12239 | 2023-03-01 |
| thelook | THELOOK-1 | China | local | 10 | hit_rate | 0.000 | 1.000 | 2592.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 12239 | 2023-03-01 |
| thelook | THELOOK-1 | China | hybrid | 10 | hit_rate | 0.000 | 1.000 | 2592.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 12239 | 2023-03-01 |
| thelook | THELOOK-1 | Colombia | global | 10 | hit_rate | 0.000 | 0.000 | 1.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2 | 2023-03-01 |
| thelook | THELOOK-1 | Colombia | local | 10 | hit_rate | 0.000 | 0.000 | 1.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2 | 2023-03-01 |
| thelook | THELOOK-1 | Colombia | hybrid | 10 | hit_rate | 0.000 | 0.000 | 1.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2 | 2023-03-01 |
| thelook | THELOOK-1 | France | global | 10 | hit_rate | 0.000 | 0.000 | 369.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1743 | 2023-03-01 |
| thelook | THELOOK-1 | France | local | 10 | hit_rate | 0.000 | 0.000 | 369.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1743 | 2023-03-01 |
| thelook | THELOOK-1 | France | hybrid | 10 | hit_rate | 0.000 | 0.000 | 369.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1743 | 2023-03-01 |
| thelook | THELOOK-1 | Germany | global | 10 | hit_rate | 0.000 | 0.000 | 299.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1547 | 2023-03-01 |
| thelook | THELOOK-1 | Germany | local | 10 | hit_rate | 0.003 | 1.000 | 299.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1547 | 2023-03-01 |
| thelook | THELOOK-1 | Germany | hybrid | 10 | hit_rate | 0.000 | 0.000 | 299.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1547 | 2023-03-01 |
| thelook | THELOOK-1 | Japan | global | 10 | hit_rate | 0.000 | 0.000 | 188.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 785 | 2023-03-01 |
| thelook | THELOOK-1 | Japan | local | 10 | hit_rate | 0.000 | 0.000 | 188.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 785 | 2023-03-01 |
| thelook | THELOOK-1 | Japan | hybrid | 10 | hit_rate | 0.000 | 0.000 | 188.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 785 | 2023-03-01 |
| thelook | THELOOK-1 | Poland | global | 10 | hit_rate | 0.000 | 0.000 | 21.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 109 | 2023-03-01 |
| thelook | THELOOK-1 | Poland | local | 10 | hit_rate | 0.000 | 0.000 | 21.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 109 | 2023-03-01 |
| thelook | THELOOK-1 | Poland | hybrid | 10 | hit_rate | 0.000 | 0.000 | 21.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 109 | 2023-03-01 |
| thelook | THELOOK-1 | South Korea | global | 10 | hit_rate | 0.002 | 1.000 | 404.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1854 | 2023-03-01 |
| thelook | THELOOK-1 | South Korea | local | 10 | hit_rate | 0.000 | 0.000 | 404.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1854 | 2023-03-01 |
| thelook | THELOOK-1 | South Korea | hybrid | 10 | hit_rate | 0.002 | 1.000 | 404.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1854 | 2023-03-01 |
| thelook | THELOOK-1 | Spain | global | 10 | hit_rate | 0.000 | 0.000 | 293.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1375 | 2023-03-01 |
| thelook | THELOOK-1 | Spain | local | 10 | hit_rate | 0.000 | 0.000 | 293.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1375 | 2023-03-01 |
| thelook | THELOOK-1 | Spain | hybrid | 10 | hit_rate | 0.000 | 0.000 | 293.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1375 | 2023-03-01 |
| thelook | THELOOK-1 | United Kingdom | global | 10 | hit_rate | 0.000 | 0.000 | 340.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1704 | 2023-03-01 |
| thelook | THELOOK-1 | United Kingdom | local | 10 | hit_rate | 0.000 | 0.000 | 340.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1704 | 2023-03-01 |
| thelook | THELOOK-1 | United Kingdom | hybrid | 10 | hit_rate | 0.000 | 0.000 | 340.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1704 | 2023-03-01 |
| thelook | THELOOK-1 | United States | global | 10 | hit_rate | 0.001 | 1.000 | 1693.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 7957 | 2023-03-01 |
| thelook | THELOOK-1 | United States | local | 10 | hit_rate | 0.000 | 0.000 | 1693.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 7957 | 2023-03-01 |
| thelook | THELOOK-1 | United States | hybrid | 10 | hit_rate | 0.001 | 1.000 | 1693.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 7957 | 2023-03-01 |
| thelook | THELOOK-2 | Australia | global | 10 | hit_rate | 0.000 | 0.000 | 208.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1124 | 2023-07-01 |
| thelook | THELOOK-2 | Australia | local | 10 | hit_rate | 0.000 | 0.000 | 208.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1124 | 2023-07-01 |
| thelook | THELOOK-2 | Australia | hybrid | 10 | hit_rate | 0.000 | 0.000 | 208.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 1124 | 2023-07-01 |
| thelook | THELOOK-2 | Belgium | global | 10 | hit_rate | 0.000 | 0.000 | 127.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 578 | 2023-07-01 |
| thelook | THELOOK-2 | Belgium | local | 10 | hit_rate | 0.000 | 0.000 | 127.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 578 | 2023-07-01 |
| thelook | THELOOK-2 | Belgium | hybrid | 10 | hit_rate | 0.000 | 0.000 | 127.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 578 | 2023-07-01 |
| thelook | THELOOK-2 | Brazil | global | 10 | hit_rate | 0.000 | 0.000 | 1348.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 7496 | 2023-07-01 |
| thelook | THELOOK-2 | Brazil | local | 10 | hit_rate | 0.001 | 2.000 | 1348.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 7496 | 2023-07-01 |
| thelook | THELOOK-2 | Brazil | hybrid | 10 | hit_rate | 0.000 | 0.000 | 1348.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 7496 | 2023-07-01 |
| thelook | THELOOK-2 | China | global | 10 | hit_rate | 0.001 | 3.000 | 3393.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 17726 | 2023-07-01 |
| thelook | THELOOK-2 | China | local | 10 | hit_rate | 0.000 | 1.000 | 3393.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 17726 | 2023-07-01 |
| thelook | THELOOK-2 | China | hybrid | 10 | hit_rate | 0.001 | 3.000 | 3393.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 17726 | 2023-07-01 |
| thelook | THELOOK-2 | Colombia | global | 10 | hit_rate | 0.000 | 0.000 | 4.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 5 | 2023-07-01 |
| thelook | THELOOK-2 | Colombia | local | 10 | hit_rate | 0.000 | 0.000 | 4.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 5 | 2023-07-01 |
| thelook | THELOOK-2 | Colombia | hybrid | 10 | hit_rate | 0.000 | 0.000 | 4.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 5 | 2023-07-01 |
| thelook | THELOOK-2 | France | global | 10 | hit_rate | 0.000 | 0.000 | 436.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2517 | 2023-07-01 |
| thelook | THELOOK-2 | France | local | 10 | hit_rate | 0.000 | 0.000 | 436.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2517 | 2023-07-01 |
| thelook | THELOOK-2 | France | hybrid | 10 | hit_rate | 0.000 | 0.000 | 436.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2517 | 2023-07-01 |
| thelook | THELOOK-2 | Germany | global | 10 | hit_rate | 0.000 | 0.000 | 425.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2190 | 2023-07-01 |
| thelook | THELOOK-2 | Germany | local | 10 | hit_rate | 0.000 | 0.000 | 425.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2190 | 2023-07-01 |
| thelook | THELOOK-2 | Germany | hybrid | 10 | hit_rate | 0.000 | 0.000 | 425.000 | placed_intent_all_statuses | fb3573c5d6187339d47145ee991916a2243e5039b995e0d39a60514395cdbd8b | 2190 | 2023-07-01 |

First 60 of 120 rows; complete tables remain in the dataset results directory.

## History gain summary

| dataset_id | config_id | origin_id | country | n | method | k | metric | mean_gain_pp | std_gain_pp | minimum_gain_pp | maximum_gain_pp | seed_count | defined_seed_count | actual_methods | fallback_seed_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | behavioral | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 10 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | global_no_uk | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global_no_uk | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | greedy_global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | greedy_local | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | hybrid | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | hybrid_adaptive | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | hybrid_fixed | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | local | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_category | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | similarity_product | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_product | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 50 | transfer | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | transfer | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | behavioral | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 10 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | global_no_uk | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global_no_uk | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | greedy_global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | greedy_local | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | hybrid | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | hybrid_adaptive | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | hybrid_fixed | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | local | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_category | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | similarity_product | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_product | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Australia | 100 | transfer | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | transfer | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | behavioral | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 10 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | global_no_uk | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global_no_uk | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | greedy_global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | greedy_local | 10.000 | hit_rate | 1.250 | 2.013 | 0.000 | 4.167 | 10 | 10 | greedy_local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | hybrid | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | hybrid_adaptive | 10.000 | hit_rate | 1.250 | 2.013 | 0.000 | 4.167 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | hybrid_fixed | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | local | 10.000 | hit_rate | 1.667 | 2.152 | 0.000 | 4.167 | 10 | 10 | local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_category | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | similarity_product | 10.000 | hit_rate | 0.417 | 1.318 | 0.000 | 4.167 | 10 | 10 | similarity_product | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 50 | transfer | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | transfer | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | behavioral | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 10 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | global_no_uk | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global_no_uk | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | greedy_global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | greedy_local | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | hybrid | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | hybrid_adaptive | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | hybrid_fixed | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | local | 10.000 | hit_rate | 2.500 | 2.152 | 0.000 | 4.167 | 10 | 10 | local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_category | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | similarity_product | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | similarity_product | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Belgium | 100 | transfer | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | transfer | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | behavioral | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 10 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | global_no_uk | 10.000 | hit_rate | 0.027 | 0.085 | 0.000 | 0.269 | 10 | 10 | global_no_uk | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | greedy_global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | greedy_global | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | greedy_local | 10.000 | hit_rate | 0.054 | 0.113 | 0.000 | 0.269 | 10 | 10 | greedy_local | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | hybrid | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | hybrid_adaptive | 10.000 | hit_rate | 0.054 | 0.113 | 0.000 | 0.269 | 10 | 10 | hybrid | 0 |
| thelook | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | THELOOK-1 | Brazil | 50 | hybrid_fixed | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |

First 60 of 1,690 rows; complete tables remain in the dataset results directory.

## Policy comparisons

| dataset_id | method | comparator | scope | k | difference | lower | upper | valid_replicates | replicates | clusters | orders | low_support | minimum_market_clusters | aggregation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | policy_shrinkage | global | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | policy_shrinkage | global | all | 10 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | policy_shrinkage | global | non_UK | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | policy_shrinkage | global | non_UK | 10 | 0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | policy_shrinkage | policy | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | policy_shrinkage | policy | all | 10 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | policy_shrinkage | policy | non_UK | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | policy_shrinkage | policy | non_UK | 10 | 0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | policy_shrinkage | local | all | 10 | -0.000 | -0.001 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | policy_shrinkage | local | all | 10 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | policy_shrinkage | local | non_UK | 10 | -0.000 | -0.001 | 0.000 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | policy_shrinkage | local | non_UK | 10 | -0.001 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | policy_shrinkage | hybrid | all | 10 | 0.000 | -0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | policy_shrinkage | hybrid | all | 10 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | policy_shrinkage | hybrid | non_UK | 10 | 0.000 | -0.000 | 0.000 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | policy_shrinkage | hybrid | non_UK | 10 | 0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | policy_shrinkage | policy_mean | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | policy_shrinkage | policy_mean | all | 10 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | policy_shrinkage | policy_mean | non_UK | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | policy_shrinkage | policy_mean | non_UK | 10 | 0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |

## Budget availability

| dataset_id | origin_id | country | method | k | historical_orders | support_band | evaluation_order_count | actual_method | actual_k | fallback_count | method_available | fallback_activated | strict_direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | global | 5 | 197 | 50–199 | 63 | global | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | global | 10 | 197 | 50–199 | 63 | global | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | global | 20 | 197 | 50–199 | 63 | global | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | local | 5 | 197 | 50–199 | 63 | local | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | local | 10 | 197 | 50–199 | 63 | local | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | local | 20 | 197 | 50–199 | 63 | local | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | hybrid | 5 | 197 | 50–199 | 63 | hybrid | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | hybrid | 10 | 197 | 50–199 | 63 | hybrid | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | hybrid | 20 | 197 | 50–199 | 63 | hybrid | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | behavioral | 5 | 197 | 50–199 | 63 | hybrid | 5 | 5 | False | True | False |
| thelook | THELOOK-1 | Australia | behavioral | 10 | 197 | 50–199 | 63 | hybrid | 10 | 10 | False | True | False |
| thelook | THELOOK-1 | Australia | behavioral | 20 | 197 | 50–199 | 63 | hybrid | 20 | 20 | False | True | False |
| thelook | THELOOK-1 | Australia | transfer | 5 | 197 | 50–199 | 63 | transfer | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | transfer | 10 | 197 | 50–199 | 63 | transfer | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | transfer | 20 | 197 | 50–199 | 63 | transfer | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | greedy_global | 5 | 197 | 50–199 | 63 | greedy_global | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | greedy_global | 10 | 197 | 50–199 | 63 | greedy_global | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | greedy_global | 20 | 197 | 50–199 | 63 | greedy_global | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | greedy_local | 5 | 197 | 50–199 | 63 | greedy_local | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | greedy_local | 10 | 197 | 50–199 | 63 | greedy_local | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | greedy_local | 20 | 197 | 50–199 | 63 | greedy_local | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | similarity_product | 5 | 197 | 50–199 | 63 | similarity_product | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | similarity_product | 10 | 197 | 50–199 | 63 | similarity_product | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | similarity_product | 20 | 197 | 50–199 | 63 | similarity_product | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | similarity_category | 5 | 197 | 50–199 | 63 | similarity_category | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | similarity_category | 10 | 197 | 50–199 | 63 | similarity_category | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | similarity_category | 20 | 197 | 50–199 | 63 | similarity_category | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | global_no_uk | 5 | 197 | 50–199 | 63 | global_no_uk | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | global_no_uk | 10 | 197 | 50–199 | 63 | global_no_uk | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | global_no_uk | 20 | 197 | 50–199 | 63 | global_no_uk | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | policy | 5 | 197 | 50–199 | 63 | global | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | policy | 10 | 197 | 50–199 | 63 | global | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | policy | 20 | 197 | 50–199 | 63 | global | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Australia | hybrid_fixed | 5 | 197 | 50–199 | 63 | hybrid | 5 | 0 | False | True | False |
| thelook | THELOOK-1 | Australia | hybrid_fixed | 10 | 197 | 50–199 | 63 | hybrid | 10 | 0 | False | True | False |
| thelook | THELOOK-1 | Australia | hybrid_fixed | 20 | 197 | 50–199 | 63 | hybrid | 20 | 0 | False | True | False |
| thelook | THELOOK-1 | Australia | hybrid_adaptive | 5 | 197 | 50–199 | 63 | hybrid | 5 | 0 | False | True | False |
| thelook | THELOOK-1 | Australia | hybrid_adaptive | 10 | 197 | 50–199 | 63 | hybrid | 10 | 0 | False | True | False |
| thelook | THELOOK-1 | Australia | hybrid_adaptive | 20 | 197 | 50–199 | 63 | hybrid | 20 | 0 | False | True | False |
| thelook | THELOOK-1 | Belgium | global | 5 | 103 | 50–199 | 24 | global | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | global | 10 | 103 | 50–199 | 24 | global | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | global | 20 | 103 | 50–199 | 24 | global | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | local | 5 | 103 | 50–199 | 24 | local | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | local | 10 | 103 | 50–199 | 24 | local | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | local | 20 | 103 | 50–199 | 24 | local | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | hybrid | 5 | 103 | 50–199 | 24 | hybrid | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | hybrid | 10 | 103 | 50–199 | 24 | hybrid | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | hybrid | 20 | 103 | 50–199 | 24 | hybrid | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | behavioral | 5 | 103 | 50–199 | 24 | hybrid | 5 | 5 | False | True | False |
| thelook | THELOOK-1 | Belgium | behavioral | 10 | 103 | 50–199 | 24 | hybrid | 10 | 10 | False | True | False |
| thelook | THELOOK-1 | Belgium | behavioral | 20 | 103 | 50–199 | 24 | hybrid | 20 | 20 | False | True | False |
| thelook | THELOOK-1 | Belgium | transfer | 5 | 103 | 50–199 | 24 | transfer | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | transfer | 10 | 103 | 50–199 | 24 | transfer | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | transfer | 20 | 103 | 50–199 | 24 | transfer | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | greedy_global | 5 | 103 | 50–199 | 24 | greedy_global | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | greedy_global | 10 | 103 | 50–199 | 24 | greedy_global | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | greedy_global | 20 | 103 | 50–199 | 24 | greedy_global | 20 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | greedy_local | 5 | 103 | 50–199 | 24 | greedy_local | 5 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | greedy_local | 10 | 103 | 50–199 | 24 | greedy_local | 10 | 0 | True | False | True |
| thelook | THELOOK-1 | Belgium | greedy_local | 20 | 103 | 50–199 | 24 | greedy_local | 20 | 0 | True | False | True |

First 60 of 1,755 rows; complete tables remain in the dataset results directory.

## Availability coverage

| dataset_id | method | k | market_origin_cases | markets | direct_case_share | fallback_case_share | direct_order_share | fallback_order_share | total_target_orders | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | behavioral | 5 | 37 | 13 | 0.811 | 0.189 | 0.985 | 0.015 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | behavioral | 10 | 37 | 13 | 0.811 | 0.189 | 0.985 | 0.015 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | behavioral | 20 | 37 | 13 | 0.811 | 0.189 | 0.985 | 0.015 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | global | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | global | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | global | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | global_no_uk | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | global_no_uk | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | global_no_uk | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | greedy_global | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | greedy_global | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | greedy_global | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | greedy_local | 5 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | greedy_local | 10 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | greedy_local | 20 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid | 5 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid | 10 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid | 20 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid_adaptive | 5 | 37 | 13 | 0.000 | 1.000 | 0.000 | 1.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid_adaptive | 10 | 37 | 13 | 0.000 | 1.000 | 0.000 | 1.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid_adaptive | 20 | 37 | 13 | 0.000 | 1.000 | 0.000 | 1.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid_fixed | 5 | 37 | 13 | 0.000 | 1.000 | 0.000 | 1.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid_fixed | 10 | 37 | 13 | 0.000 | 1.000 | 0.000 | 1.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | hybrid_fixed | 20 | 37 | 13 | 0.000 | 1.000 | 0.000 | 1.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | local | 5 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | local | 10 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | local | 20 | 37 | 13 | 0.919 | 0.081 | 0.998 | 0.002 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy_mean | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy_mean | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy_mean | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy_shrinkage | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy_shrinkage | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | policy_shrinkage | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | similarity_category | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | similarity_category | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | similarity_category | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | similarity_product | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | similarity_product | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | similarity_product | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | transfer | 5 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | transfer | 10 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| thelook | transfer | 20 | 37 | 13 | 1.000 | 0.000 | 1.000 | 0.000 | 11199 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |

## History common curves

| dataset_id | grid_span | n | method | mean_gain_pp | mean_seed_std_pp | negative_seed_share | market_origin_units | defined_units | markets | included_markets | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | 50,100,200 | 50 | hybrid | 0.004 | 0.050 | 0.027 | 30 | 30 | 11 | Australia, Belgium, Brazil, China, France, Germany, Japan, South Korea, Spain, United Kingdom, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200 | 50 | local | 0.029 | 0.102 | 0.047 | 30 | 30 | 11 | Australia, Belgium, Brazil, China, France, Germany, Japan, South Korea, Spain, United Kingdom, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200 | 100 | hybrid | 0.001 | 0.054 | 0.033 | 30 | 30 | 11 | Australia, Belgium, Brazil, China, France, Germany, Japan, South Korea, Spain, United Kingdom, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200 | 100 | local | 0.013 | 0.078 | 0.053 | 30 | 30 | 11 | Australia, Belgium, Brazil, China, France, Germany, Japan, South Korea, Spain, United Kingdom, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200 | 200 | hybrid | 0.021 | 0.064 | 0.027 | 30 | 30 | 11 | Australia, Belgium, Brazil, China, France, Germany, Japan, South Korea, Spain, United Kingdom, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200 | 200 | local | 0.041 | 0.085 | 0.067 | 30 | 30 | 11 | Australia, Belgium, Brazil, China, France, Germany, Japan, South Korea, Spain, United Kingdom, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 50 | hybrid | 0.028 | 0.042 | 0.000 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 50 | local | 0.044 | 0.083 | 0.055 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 100 | hybrid | 0.034 | 0.057 | 0.000 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 100 | local | 0.027 | 0.058 | 0.055 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 200 | hybrid | 0.032 | 0.049 | 0.000 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 200 | local | 0.027 | 0.065 | 0.091 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 500 | hybrid | 0.032 | 0.059 | 0.018 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 500 | local | 0.034 | 0.080 | 0.073 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 1000 | hybrid | 0.024 | 0.048 | 0.045 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| thelook | 50,100,200,500,1000 | 1000 | local | 0.035 | 0.076 | 0.109 | 11 | 11 | 5 | Brazil, China, France, South Korea, United States | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |

## Association operational

| dataset_id | origin_id | country | method | actual_method | k | hit_rate | recall | basket_count | total_baskets | excluded_baskets | anchor_count | historical_orders | local_eligible | fallback_rate | global_rule_fallback_rate | popularity_fill_rate | reason | catalog_id | config_id | fit_cutoff | cohort_id | rules_source_sha256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | global_rules | global_popularity | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 252 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Australia | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 252 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Australia | local_rules | local_popularity | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 252 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Australia | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 15 | 63 | 48 | 24 | 252 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Belgium | global_rules | global_popularity | 5 | 0.000 | 0.000 | 6 | 24 | 18 | 10 | 136 | False | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Belgium | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 6 | 24 | 18 | 10 | 136 | False | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Belgium | local_rules | local_popularity | 5 | 0.083 | 0.042 | 6 | 24 | 18 | 10 | 136 | False | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Belgium | local_popularity | local_popularity | 5 | 0.083 | 0.042 | 6 | 24 | 18 | 10 | 136 | False | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Brazil | global_rules | global_popularity | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 1829 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Brazil | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 1829 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Brazil | local_rules | local_popularity | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 1829 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Brazil | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 82 | 372 | 290 | 125 | 1829 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | China | global_rules | global_popularity | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 4196 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | China | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 4196 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | China | local_rules | local_popularity | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 4196 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | China | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 198 | 898 | 700 | 294 | 4196 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Colombia | global_rules | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 2 | False | undefined | undefined | undefined |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Colombia | global_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 2 | False | undefined | undefined | undefined |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Colombia | local_rules | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 2 | False | undefined | undefined | undefined | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Colombia | local_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 2 | False | undefined | undefined | undefined | Local popularity unsupported; global popularity used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | France | global_rules | global_popularity | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 616 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | France | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 616 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | France | local_rules | local_popularity | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 616 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | France | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 38 | 126 | 88 | 61 | 616 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Germany | global_rules | global_popularity | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 517 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Germany | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 517 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Germany | local_rules | local_popularity | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 517 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Germany | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 23 | 100 | 77 | 36 | 517 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Japan | global_rules | global_popularity | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 277 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Japan | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 277 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Japan | local_rules | local_popularity | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 277 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Japan | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 22 | 69 | 47 | 38 | 277 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Poland | global_rules | global_popularity | 5 | 0.000 | 0.000 | 3 | 9 | 6 | 5 | 34 | False | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Poland | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 3 | 9 | 6 | 5 | 34 | False | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Poland | local_rules | global_popularity | 5 | 0.000 | 0.000 | 3 | 9 | 6 | 5 | 34 | False | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Poland | local_popularity | global_popularity | 5 | 0.000 | 0.000 | 3 | 9 | 6 | 5 | 34 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | South Korea | global_rules | global_popularity | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 656 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | South Korea | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 656 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | South Korea | local_rules | local_popularity | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 656 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | South Korea | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 35 | 140 | 105 | 53 | 656 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Spain | global_rules | global_popularity | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 486 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Spain | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 486 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Spain | local_rules | local_popularity | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 486 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | Spain | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 27 | 100 | 73 | 43 | 486 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United Kingdom | global_rules | global_popularity | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 589 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United Kingdom | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 589 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United Kingdom | local_rules | local_popularity | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 589 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United Kingdom | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 26 | 112 | 86 | 33 | 589 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United States | global_rules | global_popularity | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 2783 | True | 1.000 | 0.000 | 1.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United States | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 2783 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United States | local_rules | local_popularity | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 2783 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-1 | United States | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 145 | 576 | 431 | 226 | 2783 | True | 0.000 | 0.000 | 0.000 |  | 2e9598619b8034ba91576b827a38a5d900658f8fe357a64be7d1ec0771de5320 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-03-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Australia | global_rules | global_popularity | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 389 | True | 1.000 | 0.000 | 1.000 |  | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Australia | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 389 | True | 0.000 | 0.000 | 0.000 |  | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Australia | local_rules | local_popularity | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 389 | True | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Australia | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 23 | 75 | 52 | 45 | 389 | True | 0.000 | 0.000 | 0.000 |  | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Belgium | global_rules | global_popularity | 5 | 0.000 | 0.000 | 8 | 45 | 37 | 11 | 197 | False | 1.000 | 0.000 | 1.000 |  | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Belgium | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 8 | 45 | 37 | 11 | 197 | False | 0.000 | 0.000 | 0.000 |  | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Belgium | local_rules | local_popularity | 5 | 0.000 | 0.000 | 8 | 45 | 37 | 11 | 197 | False | 1.000 | 1.000 | 1.000 | Local rules unsupported or absent; global rules then popularity fills used | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |
| thelook | THELOOK-2 | Belgium | local_popularity | local_popularity | 5 | 0.000 | 0.000 | 8 | 45 | 37 | 11 | 197 | False | 0.000 | 0.000 | 0.000 |  | 556236c748d8a0d718309c986c9b0e6f7b942da2659d55e8f4a5a755f20a7b60 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2023-07-01 | operational_complement_baskets | b51660efd1a8a1d8b72b91064c6758a4332ea2a78fb2cf162b28e9fb68cd38fc |

First 60 of 156 rows; complete tables remain in the dataset results directory.

## Greedy comparisons

| dataset_id | method | comparator | scope | k | difference | lower | upper | valid_replicates | replicates | clusters | orders | low_support | minimum_market_clusters | aggregation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | greedy_global | global | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | greedy_global | global | all | 10 | 0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | greedy_global | global | non_UK | 10 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | greedy_global | global | non_UK | 10 | 0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | greedy_local | local | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | greedy_local | local | all | 10 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | greedy_local | local | non_UK | 10 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | greedy_local | local | non_UK | 10 | -0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | greedy_local | hybrid | all | 10 | 0.000 | 0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | greedy_local | hybrid | all | 10 | 0.001 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | greedy_local | hybrid | non_UK | 10 | 0.000 | 0.000 | 0.001 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | greedy_local | hybrid | non_UK | 10 | 0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |
| thelook | greedy_local | similarity_product | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10516 | 11199 | False | 10516 | micro |
| thelook | greedy_local | similarity_product | all | 10 | -0.000 | undefined | undefined | 953 | 1000 | 10516 | 11199 | True | 3 | macro |
| thelook | greedy_local | similarity_product | non_UK | 10 | 0.000 | -0.000 | 0.001 | 1000 | 1000 | 10059 | 10706 | False | 10059 | micro |
| thelook | greedy_local | similarity_product | non_UK | 10 | -0.000 | undefined | undefined | 946 | 1000 | 10059 | 10706 | True | 3 | macro |

## Assortment diversity

| dataset_id | origin_id | country | method | k | actual_k | category_count | category_entropy | category_hhi | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | Australia | behavioral | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | behavioral | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | behavioral | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | global | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | global | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | global | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | global_no_uk | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | global_no_uk | 10 | 10 | 8 | 2.025 | 0.140 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | global_no_uk | 20 | 20 | 10 | 2.037 | 0.175 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | greedy_global | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | greedy_global | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | greedy_global | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | greedy_local | 5 | 5 | 4 | 1.332 | 0.280 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | greedy_local | 10 | 10 | 9 | 2.164 | 0.120 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | greedy_local | 20 | 20 | 12 | 2.316 | 0.120 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid_adaptive | 5 | 5 | 4 | 1.332 | 0.280 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid_adaptive | 10 | 10 | 9 | 2.164 | 0.120 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid_adaptive | 20 | 20 | 12 | 2.316 | 0.120 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid_fixed | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid_fixed | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | hybrid_fixed | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | local | 5 | 5 | 2 | 0.500 | 0.680 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | local | 10 | 10 | 2 | 0.673 | 0.520 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | local | 20 | 20 | 4 | 0.982 | 0.475 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | policy | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | policy | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | policy | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | similarity_category | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | similarity_category | 10 | 10 | 9 | 2.164 | 0.120 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | similarity_category | 20 | 20 | 13 | 2.484 | 0.090 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | similarity_product | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | similarity_product | 10 | 10 | 9 | 2.164 | 0.120 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | similarity_product | 20 | 20 | 13 | 2.484 | 0.090 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | transfer | 5 | 5 | 4 | 1.332 | 0.280 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | transfer | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Australia | transfer | 20 | 20 | 11 | 2.346 | 0.100 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | behavioral | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | behavioral | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | behavioral | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | global | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | global | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | global | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | global_no_uk | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | global_no_uk | 10 | 10 | 8 | 2.025 | 0.140 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | global_no_uk | 20 | 20 | 10 | 2.037 | 0.175 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | greedy_global | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | greedy_global | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | greedy_global | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | greedy_local | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | greedy_local | 10 | 10 | 10 | 2.303 | 0.100 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | greedy_local | 20 | 20 | 10 | 2.155 | 0.130 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | hybrid | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | hybrid | 10 | 10 | 7 | 1.887 | 0.160 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | hybrid | 20 | 20 | 11 | 2.320 | 0.105 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | hybrid_adaptive | 5 | 5 | 5 | 1.609 | 0.200 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | hybrid_adaptive | 10 | 10 | 10 | 2.303 | 0.100 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |
| thelook | THELOOK-1 | Belgium | hybrid_adaptive | 20 | 20 | 10 | 2.155 | 0.130 | Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim. |

First 60 of 1,521 rows; complete tables remain in the dataset results directory.

## Audit catalog diagnostics

| dataset_id | origin_id | country | k | diagnostic | test_orders | covered_orders | hit_rate | historical_catalog_size | test_catalog_size | warm_product_order_share | historical_catalog_ceiling | uniform_random_expected_hit | mean_distinct_basket | historical_singleton_product_share | historical_top10_product_order_share | historical_max_product_orders | repeat_customer_product_order_share | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | ALL | 10 | hindsight_top_popularity | 2589 | 22 | 0.008 | 13369 | 3578 | 0.473 | 0.568 | 0.001 | 1.469 | 0.721 | 0.003 | 6 | 0.000 | Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound. |
| thelook | THELOOK-1 | ALL | 10 | hindsight_greedy | 2589 | 22 | 0.008 | 13369 | 3578 | 0.473 | 0.568 | 0.001 | 1.469 | 0.721 | 0.003 | 6 | 0.000 | Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound. |
| thelook | THELOOK-2 | ALL | 10 | hindsight_top_popularity | 3412 | 30 | 0.009 | 17162 | 4530 | 0.590 | 0.672 | 0.000 | 1.445 | 0.614 | 0.002 | 6 | 0.000 | Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound. |
| thelook | THELOOK-2 | ALL | 10 | hindsight_greedy | 3412 | 30 | 0.009 | 17162 | 4530 | 0.590 | 0.672 | 0.000 | 1.445 | 0.614 | 0.002 | 6 | 0.000 | Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound. |
| thelook | THELOOK-3 | ALL | 10 | hindsight_top_popularity | 5198 | 32 | 0.006 | 20879 | 6611 | 0.722 | 0.786 | 0.000 | 1.437 | 0.498 | 0.002 | 8 | 0.000 | Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound. |
| thelook | THELOOK-3 | ALL | 10 | hindsight_greedy | 5198 | 32 | 0.006 | 20879 | 6611 | 0.722 | 0.786 | 0.000 | 1.437 | 0.498 | 0.002 | 8 | 0.000 | Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound. |

## Audit category diagnostics

| dataset_id | origin_id | country | history_categories | test_categories | category_total_variation | historical_top3_category_hit | test_orders | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | ALL | 26 | 26 | 0.023 | 0.265 | 2589 | Separate category task with three category slots, not comparable to product hit rate@10. |
| thelook | THELOOK-2 | ALL | 26 | 26 | 0.024 | 0.261 | 3412 | Separate category task with three category slots, not comparable to product hit rate@10. |
| thelook | THELOOK-3 | ALL | 26 | 26 | 0.027 | 0.271 | 5198 | Separate category task with three category slots, not comparable to product hit rate@10. |

## Audit gain concentration

| dataset_id | country | method | k | test_orders | clusters | identified_customers | global_covered_orders | covered_orders | net_additional_covered_orders | gain_pp | top_customer_order_share | top3_customer_order_share | top_customer_net_gain | top3_customer_net_gain | gain_without_top_gain_customer_pp | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | ALL | local | 10 | 11199 | 10516 | 10516 | 5 | 6 | 1 | 0.009 | 0.000 | 0.001 | 1 | 3 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | local | 10 | 10706 | 10059 | 10059 | 5 | 6 | 1 | 0.009 | 0.000 | 0.001 | 1 | 3 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | hybrid | 10 | 11199 | 10516 | 10516 | 5 | 4 | -1 | -0.009 | 0.000 | 0.001 | 1 | 1 | -0.018 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | hybrid | 10 | 10706 | 10059 | 10059 | 5 | 4 | -1 | -0.009 | 0.000 | 0.001 | 1 | 1 | -0.019 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | policy | 10 | 11199 | 10516 | 10516 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | policy | 10 | 10706 | 10059 | 10059 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | policy_shrinkage | 10 | 11199 | 10516 | 10516 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | policy_shrinkage | 10 | 10706 | 10059 | 10059 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | policy_mean | 10 | 11199 | 10516 | 10516 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | policy_mean | 10 | 10706 | 10059 | 10059 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | greedy_global | 10 | 11199 | 10516 | 10516 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | greedy_global | 10 | 10706 | 10059 | 10059 | 5 | 5 | 0 | 0.000 | 0.000 | 0.001 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | greedy_local | 10 | 11199 | 10516 | 10516 | 5 | 9 | 4 | 0.036 | 0.000 | 0.001 | 1 | 3 | 0.027 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | greedy_local | 10 | 10706 | 10059 | 10059 | 5 | 8 | 3 | 0.028 | 0.000 | 0.001 | 1 | 3 | 0.019 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | ALL | similarity_product | 10 | 11199 | 10516 | 10516 | 5 | 7 | 2 | 0.018 | 0.000 | 0.001 | 1 | 3 | 0.009 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| thelook | non_UK | similarity_product | 10 | 10706 | 10059 | 10059 | 5 | 7 | 2 | 0.019 | 0.000 | 0.001 | 1 | 3 | 0.009 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |

## Audit policy contexts

| dataset_id | policy | selected_method | has_test_orders | contexts |
| --- | --- | --- | --- | --- |
| thelook | policy_mean | global | False | 2 |
| thelook | policy_mean | global | True | 37 |
| thelook | policy_shrinkage | global | False | 2 |
| thelook | policy_shrinkage | global | True | 37 |

## Audit bootstrap sensitivity

| dataset_id | method | comparator | aggregation | scope | k | difference | lower | upper | valid_replicates | clusters | minimum_market_clusters | replicates | seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | local | global | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | local | global | micro | all | 10 | 0.000 | -0.000 | 0.001 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | local | global | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | hybrid | global | micro | all | 10 | -0.000 | -0.000 | 0.000 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | hybrid | global | micro | all | 10 | -0.000 | -0.000 | 0.000 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | hybrid | global | micro | all | 10 | -0.000 | -0.000 | 0.000 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | policy_shrinkage | global | micro | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | policy_shrinkage | global | micro | all | 10 | 0.000 | 0.000 | 0.000 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | policy_shrinkage | global | micro | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | policy_shrinkage | local | micro | all | 10 | -0.000 | -0.001 | 0.000 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | policy_shrinkage | local | micro | all | 10 | -0.000 | -0.001 | 0.000 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | policy_shrinkage | local | micro | all | 10 | -0.000 | -0.001 | 0.000 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | greedy_global | global | micro | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | greedy_global | global | micro | all | 10 | 0.000 | 0.000 | 0.000 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | greedy_global | global | micro | all | 10 | 0.000 | 0.000 | 0.000 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | similarity_product | global | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | similarity_product | global | micro | all | 10 | 0.000 | -0.000 | 0.001 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | similarity_product | global | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | similarity_product | local | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | similarity_product | local | micro | all | 10 | 0.000 | -0.000 | 0.001 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | similarity_product | local | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | behavioral | local | micro | all | 10 | -0.000 | -0.001 | 0.000 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | behavioral | local | micro | all | 10 | -0.000 | -0.001 | 0.000 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | behavioral | local | micro | all | 10 | -0.000 | -0.001 | 0.000 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | greedy_local | local | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 42 |
| thelook | greedy_local | local | micro | all | 10 | 0.000 | -0.000 | 0.001 | 5000 | 10516 | 10516 | 5000 | 42 |
| thelook | greedy_local | local | micro | all | 10 | 0.000 | -0.000 | 0.001 | 1000 | 10516 | 10516 | 1000 | 43 |
| thelook | local | global | macro | all | 10 | 0.000 | undefined | undefined | 953 | 10516 | 3 | 1000 | 42 |

## Assortment coverage corrections

| dataset_id | origin_id | cohort_id | method | k | recommended_products | product_coverage | markets | previous_recommended_products | previous_product_coverage | previous_markets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thelook | THELOOK-1 | operational | behavioral | 5 | 14 | 0.001 | 13 | 14 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | global | 5 | 5 | 0.000 | 13 | 5 | 0.000 | 12 |
| thelook | THELOOK-1 | operational | global_no_uk | 5 | 5 | 0.000 | 13 | 5 | 0.000 | 12 |
| thelook | THELOOK-1 | operational | greedy_global | 5 | 5 | 0.000 | 13 | 5 | 0.000 | 12 |
| thelook | THELOOK-1 | operational | greedy_local | 5 | 51 | 0.004 | 13 | 51 | 0.004 | 12 |
| thelook | THELOOK-1 | operational | hybrid | 5 | 5 | 0.000 | 13 | 5 | 0.000 | 12 |
| thelook | THELOOK-1 | operational | hybrid_adaptive | 5 | 51 | 0.004 | 13 | 51 | 0.004 | 12 |
| thelook | THELOOK-1 | operational | hybrid_fixed | 5 | 5 | 0.000 | 13 | 5 | 0.000 | 12 |
| thelook | THELOOK-1 | operational | local | 5 | 57 | 0.004 | 13 | 57 | 0.004 | 12 |
| thelook | THELOOK-1 | operational | policy | 5 | 5 | 0.000 | 13 | 5 | 0.000 | 12 |
| thelook | THELOOK-1 | operational | similarity_category | 5 | 64 | 0.005 | 13 | 59 | 0.004 | 12 |
| thelook | THELOOK-1 | operational | similarity_product | 5 | 63 | 0.005 | 13 | 59 | 0.004 | 12 |
| thelook | THELOOK-1 | operational | transfer | 5 | 31 | 0.002 | 13 | 27 | 0.002 | 12 |
| thelook | THELOOK-1 | operational | behavioral | 10 | 16 | 0.001 | 13 | 16 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | global | 10 | 10 | 0.001 | 13 | 10 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | global_no_uk | 10 | 10 | 0.001 | 13 | 10 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | greedy_global | 10 | 10 | 0.001 | 13 | 10 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | greedy_local | 10 | 103 | 0.008 | 13 | 103 | 0.008 | 12 |
| thelook | THELOOK-1 | operational | hybrid | 10 | 10 | 0.001 | 13 | 10 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | hybrid_adaptive | 10 | 103 | 0.008 | 13 | 103 | 0.008 | 12 |
| thelook | THELOOK-1 | operational | hybrid_fixed | 10 | 10 | 0.001 | 13 | 10 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | local | 10 | 114 | 0.009 | 13 | 114 | 0.009 | 12 |
| thelook | THELOOK-1 | operational | policy | 10 | 10 | 0.001 | 13 | 10 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | similarity_category | 10 | 121 | 0.009 | 13 | 118 | 0.009 | 12 |
| thelook | THELOOK-1 | operational | similarity_product | 10 | 123 | 0.009 | 13 | 118 | 0.009 | 12 |
| thelook | THELOOK-1 | operational | transfer | 10 | 61 | 0.005 | 13 | 54 | 0.004 | 12 |
| thelook | THELOOK-1 | operational | behavioral | 20 | 37 | 0.003 | 13 | 37 | 0.003 | 12 |
| thelook | THELOOK-1 | operational | global | 20 | 20 | 0.001 | 13 | 20 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | global_no_uk | 20 | 20 | 0.001 | 13 | 20 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | greedy_global | 20 | 20 | 0.001 | 13 | 20 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | greedy_local | 20 | 194 | 0.015 | 13 | 194 | 0.015 | 12 |
| thelook | THELOOK-1 | operational | hybrid | 20 | 20 | 0.001 | 13 | 20 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | hybrid_adaptive | 20 | 199 | 0.015 | 13 | 199 | 0.015 | 12 |
| thelook | THELOOK-1 | operational | hybrid_fixed | 20 | 20 | 0.001 | 13 | 20 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | local | 20 | 227 | 0.017 | 13 | 227 | 0.017 | 12 |
| thelook | THELOOK-1 | operational | policy | 20 | 20 | 0.001 | 13 | 20 | 0.001 | 12 |
| thelook | THELOOK-1 | operational | similarity_category | 20 | 232 | 0.017 | 13 | 228 | 0.017 | 12 |
| thelook | THELOOK-1 | operational | similarity_product | 20 | 232 | 0.017 | 13 | 229 | 0.017 | 12 |
| thelook | THELOOK-1 | operational | transfer | 20 | 119 | 0.009 | 13 | 105 | 0.008 | 12 |
