# Technical appendix: uci

All tables derive from this dataset only. Undefined values are not zeros. Filters below select representative displays; full artifacts retain all rows.

Source manifest SHA-256: `77c1a198eb94244707e91caf44f82c4a6e0017014a95d4c60c5aaba5cfd763a4`.

Paired intervals are pointwise percentile bootstrap bounds. Simultaneous bounds use a Bonferroni normal approximation over the 120 global-baseline method/budget/population/weighting contrasts in revision_uncertainty per dataset. Other contrasts are pointwise exploratory analyses outside this family. Sparse discordant theLook outcomes weaken normal approximations.

All 40 of 40 pooled all-market/non-UK macro bounds are unavailable. The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. Independent 5,000-replicate checks change the selected micro interval endpoints by at most 0.040 percentage points relative to 1,000 replicates; seed 43 gives the same substantive interpretation.

Bonferroni normal bounds use a family of 120 method/budget/population/weighting contrasts per dataset against global. Additional policy, greedy and cross-dataset contrasts remain pointwise exploratory comparisons outside that family. Normal approximations are weak for theLook's few discordant hits, even when total customer support is large. A [0, 0] interval means all observed paired hit differences are zero; it does not prove identical rankings, future equality or practical equivalence. No equivalence margin was specified. Intervals condition on the fitted rankings and omit refitting, selection and temporal-shock uncertainty.

The decision counts include 44 contexts without test orders. Among 84 contexts with observed targets, 79 choose global. Policies are selected at K=10 and reused at K=5 and K=20, so these are budget-transfer sensitivities rather than separately optimized policies. Revised selection considers only global, local and hybrid popularity; it does not test adaptation over greedy or continuous similarity methods. The K=10 validation estimate and hybrid tuning share validation data, which can make selection evidence optimistic.

For m validation customer clusters, w=m/(m+50), raw paired gain g and its cluster-robust standard error s, the evidence-aware score is w*g - s. The penalty uses the **unshrunk** standard error; it is deliberately more conservative than w*(g-s). It is not a standard error or confidence bound for the shrunk estimate. The 50-cluster prior, ten-cluster minimum and 0.5-point margin are operational assumptions, not calibrated significance or financial break-even rules. No thresholds were tuned during this audit.

Requested-budget applicability is in budget_availability. strategy_availability is a legacy stored-ranking diagnostic; its flag does not establish a completely filled, fallback-free requested assortment.

[Full research audit and hypothesis assessment](evaluation_audit.md)

## Revision period summary

| dataset_id | scope | method | k | metric | aggregation | value | markets | numerator | denominator | origin_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UK | behavioral | 10 | hit_rate | micro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | behavioral | 10 | hit_rate | macro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | global | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | global | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | global_no_uk | 10 | hit_rate | micro | 0.278 | 1 | 638.000 | 2292.000 | UCI-1 |
| uci | UK | global_no_uk | 10 | hit_rate | macro | 0.278 | 1 | 638.000 | 2292.000 | UCI-1 |
| uci | UK | greedy_global | 10 | hit_rate | micro | 0.490 | 1 | 1123.000 | 2292.000 | UCI-1 |
| uci | UK | greedy_global | 10 | hit_rate | macro | 0.490 | 1 | 1123.000 | 2292.000 | UCI-1 |
| uci | UK | greedy_local | 10 | hit_rate | micro | 0.472 | 1 | 1082.000 | 2292.000 | UCI-1 |
| uci | UK | greedy_local | 10 | hit_rate | macro | 0.472 | 1 | 1082.000 | 2292.000 | UCI-1 |
| uci | UK | hybrid | 10 | hit_rate | micro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | hybrid | 10 | hit_rate | macro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | hybrid_adaptive | 10 | hit_rate | micro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | hybrid_adaptive | 10 | hit_rate | macro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | hybrid_fixed | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | hybrid_fixed | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | local | 10 | hit_rate | micro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | local | 10 | hit_rate | macro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | oracle_hindsight | 10 | hit_rate | micro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | oracle_hindsight | 10 | hit_rate | macro | 0.481 | 1 | 1103.000 | 2292.000 | UCI-1 |
| uci | UK | policy | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | policy | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | policy_mean | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | policy_mean | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | policy_shrinkage | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | policy_shrinkage | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | similarity_category | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | similarity_category | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | similarity_product | 10 | hit_rate | micro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | similarity_product | 10 | hit_rate | macro | 0.477 | 1 | 1093.000 | 2292.000 | UCI-1 |
| uci | UK | transfer | 10 | hit_rate | micro | 0.389 | 1 | 891.000 | 2292.000 | UCI-1 |
| uci | UK | transfer | 10 | hit_rate | macro | 0.389 | 1 | 891.000 | 2292.000 | UCI-1 |
| uci | all | behavioral | 10 | hit_rate | micro | 0.476 | 26 | 1205.000 | 2533.000 | UCI-1 |
| uci | all | behavioral | 10 | hit_rate | macro | 0.485 | 26 | 1205.000 | 2533.000 | UCI-1 |
| uci | all | global | 10 | hit_rate | micro | 0.473 | 26 | 1198.000 | 2533.000 | UCI-1 |
| uci | all | global | 10 | hit_rate | macro | 0.484 | 26 | 1198.000 | 2533.000 | UCI-1 |
| uci | all | global_no_uk | 10 | hit_rate | micro | 0.302 | 26 | 766.000 | 2533.000 | UCI-1 |
| uci | all | global_no_uk | 10 | hit_rate | macro | 0.481 | 26 | 766.000 | 2533.000 | UCI-1 |
| uci | all | greedy_global | 10 | hit_rate | micro | 0.486 | 26 | 1232.000 | 2533.000 | UCI-1 |
| uci | all | greedy_global | 10 | hit_rate | macro | 0.482 | 26 | 1232.000 | 2533.000 | UCI-1 |
| uci | all | greedy_local | 10 | hit_rate | micro | 0.482 | 26 | 1221.000 | 2533.000 | UCI-1 |
| uci | all | greedy_local | 10 | hit_rate | macro | 0.515 | 26 | 1221.000 | 2533.000 | UCI-1 |
| uci | all | hybrid | 10 | hit_rate | micro | 0.486 | 26 | 1230.000 | 2533.000 | UCI-1 |
| uci | all | hybrid | 10 | hit_rate | macro | 0.505 | 26 | 1230.000 | 2533.000 | UCI-1 |
| uci | all | hybrid_adaptive | 10 | hit_rate | micro | 0.486 | 26 | 1230.000 | 2533.000 | UCI-1 |
| uci | all | hybrid_adaptive | 10 | hit_rate | macro | 0.505 | 26 | 1230.000 | 2533.000 | UCI-1 |
| uci | all | hybrid_fixed | 10 | hit_rate | micro | 0.481 | 26 | 1219.000 | 2533.000 | UCI-1 |
| uci | all | hybrid_fixed | 10 | hit_rate | macro | 0.508 | 26 | 1219.000 | 2533.000 | UCI-1 |
| uci | all | local | 10 | hit_rate | micro | 0.488 | 26 | 1236.000 | 2533.000 | UCI-1 |
| uci | all | local | 10 | hit_rate | macro | 0.524 | 26 | 1236.000 | 2533.000 | UCI-1 |
| uci | all | oracle_hindsight | 10 | hit_rate | micro | 0.490 | 26 | 1241.000 | 2533.000 | UCI-1 |
| uci | all | oracle_hindsight | 10 | hit_rate | macro | 0.533 | 26 | 1241.000 | 2533.000 | UCI-1 |
| uci | all | policy | 10 | hit_rate | micro | 0.475 | 26 | 1204.000 | 2533.000 | UCI-1 |
| uci | all | policy | 10 | hit_rate | macro | 0.489 | 26 | 1204.000 | 2533.000 | UCI-1 |
| uci | all | policy_mean | 10 | hit_rate | micro | 0.481 | 26 | 1219.000 | 2533.000 | UCI-1 |
| uci | all | policy_mean | 10 | hit_rate | macro | 0.501 | 26 | 1219.000 | 2533.000 | UCI-1 |
| uci | all | policy_shrinkage | 10 | hit_rate | micro | 0.481 | 26 | 1219.000 | 2533.000 | UCI-1 |
| uci | all | policy_shrinkage | 10 | hit_rate | macro | 0.501 | 26 | 1219.000 | 2533.000 | UCI-1 |
| uci | all | similarity_category | 10 | hit_rate | micro | 0.473 | 26 | 1198.000 | 2533.000 | UCI-1 |
| uci | all | similarity_category | 10 | hit_rate | macro | 0.484 | 26 | 1198.000 | 2533.000 | UCI-1 |

First 60 of 288 rows; complete tables remain in the dataset results directory.

## Revision uncertainty

| dataset_id | method | scope | k | origin_id | cluster_robust_se | difference | lower | upper | valid_replicates | replicates | clusters | orders | low_support | minimum_market_clusters | aggregation | family_size | simultaneous_lower | simultaneous_upper | interval_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | behavioral | all | 10 | POOLED | 0.002 | 0.005 | 0.001 | 0.009 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | -0.001 | 0.011 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | behavioral | all | 10 | POOLED | 0.003 | 0.011 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | global_no_uk | all | 10 | POOLED | 0.007 | -0.135 | -0.149 | -0.123 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | -0.159 | -0.112 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | global_no_uk | all | 10 | POOLED | 0.021 | 0.021 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | greedy_global | all | 10 | POOLED | 0.003 | 0.030 | 0.024 | 0.036 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.019 | 0.041 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | greedy_global | all | 10 | POOLED | 0.007 | 0.044 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | greedy_local | all | 10 | POOLED | 0.004 | 0.036 | 0.028 | 0.043 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.023 | 0.049 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | greedy_local | all | 10 | POOLED | 0.007 | 0.029 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | hybrid | all | 10 | POOLED | 0.002 | 0.012 | 0.008 | 0.016 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.005 | 0.018 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | hybrid | all | 10 | POOLED | 0.003 | 0.023 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | hybrid_adaptive | all | 10 | POOLED | 0.002 | 0.015 | 0.012 | 0.019 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.008 | 0.022 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | hybrid_adaptive | all | 10 | POOLED | 0.002 | 0.019 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | hybrid_fixed | all | 10 | POOLED | 0.002 | 0.011 | 0.007 | 0.015 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.004 | 0.017 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | hybrid_fixed | all | 10 | POOLED | 0.004 | 0.026 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | local | all | 10 | POOLED | 0.003 | 0.016 | 0.011 | 0.021 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.006 | 0.025 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | local | all | 10 | POOLED | 0.007 | 0.029 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | policy | all | 10 | POOLED | 0.001 | 0.005 | 0.003 | 0.008 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.001 | 0.010 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | policy | all | 10 | POOLED | 0.002 | 0.007 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | policy_mean | all | 10 | POOLED | 0.002 | 0.009 | 0.006 | 0.012 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.003 | 0.015 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | policy_mean | all | 10 | POOLED | 0.003 | 0.015 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | policy_shrinkage | all | 10 | POOLED | 0.001 | 0.008 | 0.005 | 0.011 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.003 | 0.013 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | policy_shrinkage | all | 10 | POOLED | 0.002 | 0.011 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | similarity_category | all | 10 | POOLED | 0.000 | 0.000 | 0.000 | 0.000 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.000 | 0.000 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | similarity_category | all | 10 | POOLED | 0.000 | 0.000 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | similarity_product | all | 10 | POOLED | 0.003 | 0.012 | 0.008 | 0.017 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | 0.003 | 0.021 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | similarity_product | all | 10 | POOLED | 0.020 | 0.047 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | transfer | all | 10 | POOLED | 0.006 | -0.049 | -0.059 | -0.038 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro | 120 | -0.069 | -0.028 | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |
| uci | transfer | all | 10 | POOLED | 0.021 | 0.017 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro | 120 | undefined | undefined | Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims |

## Policy decisions

| dataset_id | origin_id | country | policy | selected_method | reason | historical_orders | support_band | validation_orders | evidence | fit_cutoff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 33 | limited (<50) | 12 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 12, "shrinkage_weight": 0.12280701754385964, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 12, "shrinkage_weight": 0.12280701754385964, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Australia | policy_mean | global | No supported paired validation gain exceeds the practical margin | 33 | limited (<50) | 12 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 12, "shrinkage_weight": 0.12280701754385964, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 12, "shrinkage_weight": 0.12280701754385964, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Austria | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 23 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Austria | policy_mean | global | No supported paired validation gain exceeds the practical margin | 23 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Bahrain | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 7 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Bahrain | policy_mean | global | No supported paired validation gain exceeds the practical margin | 7 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Belgium | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 45 | limited (<50) | 8 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 8, "shrinkage_weight": 0.09090909090909091, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 8, "shrinkage_weight": 0.09090909090909091, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Belgium | policy_mean | global | No supported paired validation gain exceeds the practical margin | 45 | limited (<50) | 8 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 8, "shrinkage_weight": 0.09090909090909091, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 8, "shrinkage_weight": 0.09090909090909091, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Bermuda | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Bermuda | policy_mean | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Brazil | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Brazil | policy_mean | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Canada | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Canada | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Channel Islands | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 29 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Channel Islands | policy_mean | global | No supported paired validation gain exceeds the practical margin | 29 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Cyprus | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 21 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Cyprus | policy_mean | global | No supported paired validation gain exceeds the practical margin | 21 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 2, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Czech Republic | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 0 | unseen | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Czech Republic | policy_mean | global | No supported paired validation gain exceeds the practical margin | 0 | unseen | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Denmark | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 24 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Denmark | policy_mean | global | No supported paired validation gain exceeds the practical margin | 24 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | EIRE | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 299 | 200–999 | 24 | {"local": {"raw_gain": 0.125, "shrunk_gain": 0.011363636363636364, "standard_error": 0.04658474953124562, "clusters": 5, "orders": 24, "shrinkage_weight": 0.09090909090909091, "eligible": true}, "hybrid": {"raw_gain": 0.041666666666666664, "shrunk_gain": 0.003787878787878788, "standard_error": 0.05810139073153303, "clusters": 5, "orders": 24, "shrinkage_weight": 0.09090909090909091, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | EIRE | policy_mean | global | No supported paired validation gain exceeds the practical margin | 299 | 200–999 | 24 | {"local": {"raw_gain": 0.125, "shrunk_gain": 0.011363636363636364, "standard_error": 0.04658474953124562, "clusters": 5, "orders": 24, "shrinkage_weight": 0.09090909090909091, "eligible": true}, "hybrid": {"raw_gain": 0.041666666666666664, "shrunk_gain": 0.003787878787878788, "standard_error": 0.05810139073153303, "clusters": 5, "orders": 24, "shrinkage_weight": 0.09090909090909091, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | Finland | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 14 | limited (<50) | 3 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 3, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 3, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Finland | policy_mean | global | No supported paired validation gain exceeds the practical margin | 14 | limited (<50) | 3 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 3, "shrinkage_weight": 0.038461538461538464, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 2, "orders": 3, "shrinkage_weight": 0.038461538461538464, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | France | policy_shrinkage | hybrid | Shrunk paired validation advantage; one standard error deducted | 216 | 200–999 | 48 | {"local": {"raw_gain": 0.22916666666666666, "shrunk_gain": 0.08943089430894309, "standard_error": 0.08037807974135243, "clusters": 32, "orders": 48, "shrinkage_weight": 0.3902439024390244, "eligible": true}, "hybrid": {"raw_gain": 0.25, "shrunk_gain": 0.0975609756097561, "standard_error": 0.0748355425111562, "clusters": 32, "orders": 48, "shrinkage_weight": 0.3902439024390244, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | France | policy_mean | hybrid | Shrunk paired validation advantage; mean-only sensitivity | 216 | 200–999 | 48 | {"local": {"raw_gain": 0.22916666666666666, "shrunk_gain": 0.08943089430894309, "standard_error": 0.08037807974135243, "clusters": 32, "orders": 48, "shrinkage_weight": 0.3902439024390244, "eligible": true}, "hybrid": {"raw_gain": 0.25, "shrunk_gain": 0.0975609756097561, "standard_error": 0.0748355425111562, "clusters": 32, "orders": 48, "shrinkage_weight": 0.3902439024390244, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | Germany | policy_shrinkage | hybrid | Shrunk paired validation advantage; one standard error deducted | 310 | 200–999 | 60 | {"local": {"raw_gain": 0.16666666666666666, "shrunk_gain": 0.07088122605363983, "standard_error": 0.0814235905459449, "clusters": 37, "orders": 60, "shrinkage_weight": 0.42528735632183906, "eligible": true}, "hybrid": {"raw_gain": 0.2, "shrunk_gain": 0.08505747126436781, "standard_error": 0.0648264539813992, "clusters": 37, "orders": 60, "shrinkage_weight": 0.42528735632183906, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | Germany | policy_mean | hybrid | Shrunk paired validation advantage; mean-only sensitivity | 310 | 200–999 | 60 | {"local": {"raw_gain": 0.16666666666666666, "shrunk_gain": 0.07088122605363983, "standard_error": 0.0814235905459449, "clusters": 37, "orders": 60, "shrinkage_weight": 0.42528735632183906, "eligible": true}, "hybrid": {"raw_gain": 0.2, "shrunk_gain": 0.08505747126436781, "standard_error": 0.0648264539813992, "clusters": 37, "orders": 60, "shrinkage_weight": 0.42528735632183906, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | Greece | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 13 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Greece | policy_mean | global | No supported paired validation gain exceeds the practical margin | 13 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Hong Kong | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Hong Kong | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Iceland | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Iceland | policy_mean | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Israel | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Israel | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Italy | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 24 | limited (<50) | 5 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Italy | policy_mean | global | No supported paired validation gain exceeds the practical margin | 24 | limited (<50) | 5 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 5, "orders": 5, "shrinkage_weight": 0.09090909090909091, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Japan | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 14 | limited (<50) | 3 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 3, "orders": 3, "shrinkage_weight": 0.05660377358490566, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 3, "orders": 3, "shrinkage_weight": 0.05660377358490566, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Japan | policy_mean | global | No supported paired validation gain exceeds the practical margin | 14 | limited (<50) | 3 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 3, "orders": 3, "shrinkage_weight": 0.05660377358490566, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 3, "orders": 3, "shrinkage_weight": 0.05660377358490566, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Korea | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Korea | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Lebanon | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Lebanon | policy_mean | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 1 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 1, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Lithuania | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 4 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 4, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 4, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Lithuania | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 4 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 4, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 4, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Malta | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Malta | policy_mean | global | No supported paired validation gain exceeds the practical margin | 2 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Netherlands | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 123 | 50–199 | 8 | {"local": {"raw_gain": -0.125, "shrunk_gain": -0.007075471698113208, "standard_error": 0.17746588580625855, "clusters": 3, "orders": 8, "shrinkage_weight": 0.05660377358490566, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 3, "orders": 8, "shrinkage_weight": 0.05660377358490566, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | Netherlands | policy_mean | global | No supported paired validation gain exceeds the practical margin | 123 | 50–199 | 8 | {"local": {"raw_gain": -0.125, "shrunk_gain": -0.007075471698113208, "standard_error": 0.17746588580625855, "clusters": 3, "orders": 8, "shrinkage_weight": 0.05660377358490566, "eligible": true}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 3, "orders": 8, "shrinkage_weight": 0.05660377358490566, "eligible": true}} | 2010-12-01 |
| uci | UCI-1 | Nigeria | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Nigeria | policy_mean | global | No supported paired validation gain exceeds the practical margin | 1 | limited (<50) | 0 | {"local": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}, "hybrid": {"raw_gain": NaN, "shrunk_gain": NaN, "standard_error": NaN, "clusters": 0, "orders": 0, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Norway | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 7 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Norway | policy_mean | global | No supported paired validation gain exceeds the practical margin | 7 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Poland | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 9 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Poland | policy_mean | global | No supported paired validation gain exceeds the practical margin | 9 | limited (<50) | 2 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": NaN, "clusters": 1, "orders": 2, "shrinkage_weight": 0.0196078431372549, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Portugal | policy_shrinkage | global | No supported paired validation gain exceeds the practical margin | 35 | limited (<50) | 10 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 10, "shrinkage_weight": 0.12280701754385964, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 10, "shrinkage_weight": 0.12280701754385964, "eligible": false}} | 2010-12-01 |
| uci | UCI-1 | Portugal | policy_mean | global | No supported paired validation gain exceeds the practical margin | 35 | limited (<50) | 10 | {"local": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 10, "shrinkage_weight": 0.12280701754385964, "eligible": false}, "hybrid": {"raw_gain": 0.0, "shrunk_gain": 0.0, "standard_error": 0.0, "clusters": 7, "orders": 10, "shrinkage_weight": 0.12280701754385964, "eligible": false}} | 2010-12-01 |

First 60 of 256 rows; complete tables remain in the dataset results directory.

## Policy evidence

| dataset_id | origin_id | country | method | historical_orders | support_band | fit_cutoff | raw_gain | shrunk_gain | standard_error | clusters | orders | shrinkage_weight | eligible |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | local | 33 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 7 | 12 | 0.123 | False |
| uci | UCI-1 | Australia | hybrid | 33 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 7 | 12 | 0.123 | False |
| uci | UCI-1 | Austria | local | 23 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Austria | hybrid | 23 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Bahrain | local | 7 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Bahrain | hybrid | 7 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Belgium | local | 45 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 5 | 8 | 0.091 | False |
| uci | UCI-1 | Belgium | hybrid | 45 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 5 | 8 | 0.091 | False |
| uci | UCI-1 | Bermuda | local | 1 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Bermuda | hybrid | 1 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Brazil | local | 1 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Brazil | hybrid | 1 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Canada | local | 2 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Canada | hybrid | 2 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Channel Islands | local | 29 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 2 | 2 | 0.038 | False |
| uci | UCI-1 | Channel Islands | hybrid | 29 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 2 | 2 | 0.038 | False |
| uci | UCI-1 | Cyprus | local | 21 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 2 | 2 | 0.038 | False |
| uci | UCI-1 | Cyprus | hybrid | 21 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 2 | 2 | 0.038 | False |
| uci | UCI-1 | Czech Republic | local | 0 | unseen | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Czech Republic | hybrid | 0 | unseen | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Denmark | local | 24 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Denmark | hybrid | 24 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | EIRE | local | 299 | 200–999 | 2010-12-01 | 0.125 | 0.011 | 0.047 | 5 | 24 | 0.091 | True |
| uci | UCI-1 | EIRE | hybrid | 299 | 200–999 | 2010-12-01 | 0.042 | 0.004 | 0.058 | 5 | 24 | 0.091 | True |
| uci | UCI-1 | Finland | local | 14 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 2 | 3 | 0.038 | False |
| uci | UCI-1 | Finland | hybrid | 14 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 2 | 3 | 0.038 | False |
| uci | UCI-1 | France | local | 216 | 200–999 | 2010-12-01 | 0.229 | 0.089 | 0.080 | 32 | 48 | 0.390 | True |
| uci | UCI-1 | France | hybrid | 216 | 200–999 | 2010-12-01 | 0.250 | 0.098 | 0.075 | 32 | 48 | 0.390 | True |
| uci | UCI-1 | Germany | local | 310 | 200–999 | 2010-12-01 | 0.167 | 0.071 | 0.081 | 37 | 60 | 0.425 | True |
| uci | UCI-1 | Germany | hybrid | 310 | 200–999 | 2010-12-01 | 0.200 | 0.085 | 0.065 | 37 | 60 | 0.425 | True |
| uci | UCI-1 | Greece | local | 13 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Greece | hybrid | 13 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Hong Kong | local | 2 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Hong Kong | hybrid | 2 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Iceland | local | 1 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 2 | 0.020 | False |
| uci | UCI-1 | Iceland | hybrid | 1 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 2 | 0.020 | False |
| uci | UCI-1 | Israel | local | 2 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Israel | hybrid | 2 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Italy | local | 24 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 5 | 5 | 0.091 | False |
| uci | UCI-1 | Italy | hybrid | 24 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 5 | 5 | 0.091 | False |
| uci | UCI-1 | Japan | local | 14 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 3 | 3 | 0.057 | False |
| uci | UCI-1 | Japan | hybrid | 14 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 3 | 3 | 0.057 | False |
| uci | UCI-1 | Korea | local | 2 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Korea | hybrid | 2 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Lebanon | local | 1 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Lebanon | hybrid | 1 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 1 | 0.020 | False |
| uci | UCI-1 | Lithuania | local | 2 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 4 | 0.020 | False |
| uci | UCI-1 | Lithuania | hybrid | 2 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 4 | 0.020 | False |
| uci | UCI-1 | Malta | local | 2 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Malta | hybrid | 2 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Netherlands | local | 123 | 50–199 | 2010-12-01 | -0.125 | -0.007 | 0.177 | 3 | 8 | 0.057 | True |
| uci | UCI-1 | Netherlands | hybrid | 123 | 50–199 | 2010-12-01 | 0.000 | 0.000 | 0.000 | 3 | 8 | 0.057 | True |
| uci | UCI-1 | Nigeria | local | 1 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Nigeria | hybrid | 1 | limited (<50) | 2010-12-01 | undefined | undefined | undefined | 0 | 0 | undefined | False |
| uci | UCI-1 | Norway | local | 7 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 2 | 0.020 | False |
| uci | UCI-1 | Norway | hybrid | 7 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 2 | 0.020 | False |
| uci | UCI-1 | Poland | local | 9 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 2 | 0.020 | False |
| uci | UCI-1 | Poland | hybrid | 9 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | undefined | 1 | 2 | 0.020 | False |
| uci | UCI-1 | Portugal | local | 35 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 7 | 10 | 0.123 | False |
| uci | UCI-1 | Portugal | hybrid | 35 | limited (<50) | 2010-12-01 | 0.000 | 0.000 | 0.000 | 7 | 10 | 0.123 | False |

First 60 of 256 rows; complete tables remain in the dataset results directory.

## Strategy availability

| dataset_id | origin_id | country | method | historical_orders | support_band | test_orders | directly_applicable | fallback | actual_method | reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | global | 33 | limited (<50) | 8 | True | False | global |  |
| uci | UCI-1 | Australia | local | 33 | limited (<50) | 8 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Australia | hybrid | 33 | limited (<50) | 8 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Australia | behavioral | 33 | limited (<50) | 8 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Australia | transfer | 33 | limited (<50) | 8 | True | False | transfer |  |
| uci | UCI-1 | Australia | similarity_product | 33 | limited (<50) | 8 | True | False | similarity_product |  |
| uci | UCI-1 | Australia | similarity_category | 33 | limited (<50) | 8 | False | True | global | No verified product category mapping for this dataset |
| uci | UCI-1 | Australia | greedy_global | 33 | limited (<50) | 8 | True | False | greedy_global |  |
| uci | UCI-1 | Australia | greedy_local | 33 | limited (<50) | 8 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Austria | global | 23 | limited (<50) | 4 | True | False | global |  |
| uci | UCI-1 | Austria | local | 23 | limited (<50) | 4 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Austria | hybrid | 23 | limited (<50) | 4 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Austria | behavioral | 23 | limited (<50) | 4 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Austria | transfer | 23 | limited (<50) | 4 | True | False | transfer |  |
| uci | UCI-1 | Austria | similarity_product | 23 | limited (<50) | 4 | True | False | similarity_product |  |
| uci | UCI-1 | Austria | similarity_category | 23 | limited (<50) | 4 | False | True | global | No verified product category mapping for this dataset |
| uci | UCI-1 | Austria | greedy_global | 23 | limited (<50) | 4 | True | False | greedy_global |  |
| uci | UCI-1 | Austria | greedy_local | 23 | limited (<50) | 4 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Bahrain | global | 7 | limited (<50) | 0 | True | False | global |  |
| uci | UCI-1 | Bahrain | local | 7 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Bahrain | hybrid | 7 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Bahrain | behavioral | 7 | limited (<50) | 0 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Bahrain | transfer | 7 | limited (<50) | 0 | True | False | transfer |  |
| uci | UCI-1 | Bahrain | similarity_product | 7 | limited (<50) | 0 | True | False | similarity_product |  |
| uci | UCI-1 | Bahrain | similarity_category | 7 | limited (<50) | 0 | False | True | global | No verified product category mapping for this dataset |
| uci | UCI-1 | Bahrain | greedy_global | 7 | limited (<50) | 0 | True | False | greedy_global |  |
| uci | UCI-1 | Bahrain | greedy_local | 7 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Belgium | global | 45 | limited (<50) | 17 | True | False | global |  |
| uci | UCI-1 | Belgium | local | 45 | limited (<50) | 17 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Belgium | hybrid | 45 | limited (<50) | 17 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Belgium | behavioral | 45 | limited (<50) | 17 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Belgium | transfer | 45 | limited (<50) | 17 | True | False | transfer |  |
| uci | UCI-1 | Belgium | similarity_product | 45 | limited (<50) | 17 | True | False | similarity_product |  |
| uci | UCI-1 | Belgium | similarity_category | 45 | limited (<50) | 17 | False | True | global | No verified product category mapping for this dataset |
| uci | UCI-1 | Belgium | greedy_global | 45 | limited (<50) | 17 | True | False | greedy_global |  |
| uci | UCI-1 | Belgium | greedy_local | 45 | limited (<50) | 17 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Bermuda | global | 1 | limited (<50) | 0 | True | False | global |  |
| uci | UCI-1 | Bermuda | local | 1 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Bermuda | hybrid | 1 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Bermuda | behavioral | 1 | limited (<50) | 0 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Bermuda | transfer | 1 | limited (<50) | 0 | True | False | transfer |  |
| uci | UCI-1 | Bermuda | similarity_product | 1 | limited (<50) | 0 | True | False | similarity_product |  |
| uci | UCI-1 | Bermuda | similarity_category | 1 | limited (<50) | 0 | False | True | global | No verified product category mapping for this dataset |
| uci | UCI-1 | Bermuda | greedy_global | 1 | limited (<50) | 0 | True | False | greedy_global |  |
| uci | UCI-1 | Bermuda | greedy_local | 1 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Brazil | global | 1 | limited (<50) | 0 | True | False | global |  |
| uci | UCI-1 | Brazil | local | 1 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Brazil | hybrid | 1 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Brazil | behavioral | 1 | limited (<50) | 0 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Brazil | transfer | 1 | limited (<50) | 0 | True | False | transfer |  |
| uci | UCI-1 | Brazil | similarity_product | 1 | limited (<50) | 0 | True | False | similarity_product |  |
| uci | UCI-1 | Brazil | similarity_category | 1 | limited (<50) | 0 | False | True | global | No verified product category mapping for this dataset |
| uci | UCI-1 | Brazil | greedy_global | 1 | limited (<50) | 0 | True | False | greedy_global |  |
| uci | UCI-1 | Brazil | greedy_local | 1 | limited (<50) | 0 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Canada | global | 2 | limited (<50) | 1 | True | False | global |  |
| uci | UCI-1 | Canada | local | 2 | limited (<50) | 1 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Canada | hybrid | 2 | limited (<50) | 1 | False | True | global | Fewer than required historical local orders |
| uci | UCI-1 | Canada | behavioral | 2 | limited (<50) | 1 | False | True | global | Market lacks behavioral modeling support |
| uci | UCI-1 | Canada | transfer | 2 | limited (<50) | 1 | True | False | transfer |  |
| uci | UCI-1 | Canada | similarity_product | 2 | limited (<50) | 1 | True | False | similarity_product |  |

First 60 of 1,152 rows; complete tables remain in the dataset results directory.

## Policy regret

| origin_id | country | method | value | oracle_value | regret_pp |
| --- | --- | --- | --- | --- | --- |
| UCI-1 | Australia | global | 0.250 | 0.250 | 0.000 |
| UCI-1 | Australia | local | 0.250 | 0.250 | 0.000 |
| UCI-1 | Australia | hybrid | 0.250 | 0.250 | 0.000 |
| UCI-1 | Australia | policy | 0.250 | 0.250 | 0.000 |
| UCI-1 | Austria | global | 0.500 | 0.500 | 0.000 |
| UCI-1 | Austria | local | 0.500 | 0.500 | 0.000 |
| UCI-1 | Austria | hybrid | 0.500 | 0.500 | 0.000 |
| UCI-1 | Austria | policy | 0.500 | 0.500 | 0.000 |
| UCI-1 | Bahrain | global | undefined | undefined | undefined |
| UCI-1 | Bahrain | local | undefined | undefined | undefined |
| UCI-1 | Bahrain | hybrid | undefined | undefined | undefined |
| UCI-1 | Bahrain | policy | undefined | undefined | undefined |
| UCI-1 | Belgium | global | 0.353 | 0.353 | 0.000 |
| UCI-1 | Belgium | local | 0.353 | 0.353 | 0.000 |
| UCI-1 | Belgium | hybrid | 0.353 | 0.353 | 0.000 |
| UCI-1 | Belgium | policy | 0.353 | 0.353 | 0.000 |
| UCI-1 | Bermuda | global | undefined | undefined | undefined |
| UCI-1 | Bermuda | local | undefined | undefined | undefined |
| UCI-1 | Bermuda | hybrid | undefined | undefined | undefined |
| UCI-1 | Bermuda | policy | undefined | undefined | undefined |
| UCI-1 | Brazil | global | undefined | undefined | undefined |
| UCI-1 | Brazil | local | undefined | undefined | undefined |
| UCI-1 | Brazil | hybrid | undefined | undefined | undefined |
| UCI-1 | Brazil | policy | undefined | undefined | undefined |
| UCI-1 | Canada | global | 1.000 | 1.000 | 0.000 |
| UCI-1 | Canada | local | 1.000 | 1.000 | 0.000 |
| UCI-1 | Canada | hybrid | 1.000 | 1.000 | 0.000 |
| UCI-1 | Canada | policy | 1.000 | 1.000 | 0.000 |
| UCI-1 | Channel Islands | global | 0.750 | 0.750 | 0.000 |
| UCI-1 | Channel Islands | local | 0.750 | 0.750 | 0.000 |
| UCI-1 | Channel Islands | hybrid | 0.750 | 0.750 | 0.000 |
| UCI-1 | Channel Islands | policy | 0.750 | 0.750 | 0.000 |
| UCI-1 | Cyprus | global | 0.800 | 0.800 | 0.000 |
| UCI-1 | Cyprus | local | 0.800 | 0.800 | 0.000 |
| UCI-1 | Cyprus | hybrid | 0.800 | 0.800 | 0.000 |
| UCI-1 | Cyprus | policy | 0.800 | 0.800 | 0.000 |
| UCI-1 | Denmark | global | 0.500 | 0.500 | 0.000 |
| UCI-1 | Denmark | local | 0.500 | 0.500 | 0.000 |
| UCI-1 | Denmark | hybrid | 0.500 | 0.500 | 0.000 |
| UCI-1 | Denmark | policy | 0.500 | 0.500 | 0.000 |
| UCI-1 | EIRE | global | 0.412 | 0.588 | 17.647 |
| UCI-1 | EIRE | local | 0.588 | 0.588 | 0.000 |
| UCI-1 | EIRE | hybrid | 0.412 | 0.588 | 17.647 |
| UCI-1 | EIRE | policy | 0.412 | 0.588 | 17.647 |
| UCI-1 | Finland | global | 0.600 | 0.600 | 0.000 |
| UCI-1 | Finland | local | 0.600 | 0.600 | 0.000 |
| UCI-1 | Finland | hybrid | 0.600 | 0.600 | 0.000 |
| UCI-1 | Finland | policy | 0.600 | 0.600 | 0.000 |
| UCI-1 | France | global | 0.413 | 0.739 | 32.609 |
| UCI-1 | France | local | 0.717 | 0.739 | 2.174 |
| UCI-1 | France | hybrid | 0.739 | 0.739 | 0.000 |
| UCI-1 | France | policy | 0.413 | 0.739 | 32.609 |
| UCI-1 | Germany | global | 0.380 | 0.500 | 12.000 |
| UCI-1 | Germany | local | 0.460 | 0.500 | 4.000 |
| UCI-1 | Germany | hybrid | 0.500 | 0.500 | 0.000 |
| UCI-1 | Germany | policy | 0.500 | 0.500 | 0.000 |
| UCI-1 | Greece | global | 0.000 | 0.000 | 0.000 |
| UCI-1 | Greece | local | 0.000 | 0.000 | 0.000 |
| UCI-1 | Greece | hybrid | 0.000 | 0.000 | 0.000 |
| UCI-1 | Greece | policy | 0.000 | 0.000 | 0.000 |

First 60 of 768 rows; complete tables remain in the dataset results directory.

## Method runtime

| dataset_id | origin_id | method | k | seconds | fit_seconds | markets | historical_orders | catalog_size | measurement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | global | 5 | 1.673 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | global | 10 | 1.442 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | global | 20 | 1.759 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | local | 5 | 1.745 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | local | 10 | 1.760 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | local | 20 | 2.039 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | hybrid | 5 | 2.184 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | hybrid | 10 | 2.359 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | hybrid | 20 | 1.852 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | behavioral | 5 | 1.737 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | behavioral | 10 | 1.623 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | behavioral | 20 | 1.597 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | transfer | 5 | 1.523 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | transfer | 10 | 2.003 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | transfer | 20 | 1.732 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | greedy_global | 5 | 1.471 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | greedy_global | 10 | 1.463 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | greedy_global | 20 | 1.558 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | greedy_local | 5 | 2.902 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | greedy_local | 10 | 2.757 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | greedy_local | 20 | 2.950 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | similarity_product | 5 | 1.663 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | similarity_product | 10 | 1.848 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | similarity_product | 20 | 2.463 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | similarity_category | 5 | 1.894 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | similarity_category | 10 | 2.096 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | similarity_category | 20 | 2.328 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | global_no_uk | 5 | 2.217 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | global_no_uk | 10 | 2.342 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-1 | global_no_uk | 20 | 2.352 | 8.728 | 42 | 22374 | 4098 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | global | 5 | 2.010 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | global | 10 | 2.197 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | global | 20 | 2.374 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | local | 5 | 2.331 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | local | 10 | 2.136 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | local | 20 | 2.220 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | hybrid | 5 | 1.917 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | hybrid | 10 | 2.200 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | hybrid | 20 | 2.295 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | behavioral | 5 | 1.633 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | behavioral | 10 | 1.852 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | behavioral | 20 | 2.028 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | transfer | 5 | 2.059 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | transfer | 10 | 2.603 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | transfer | 20 | 2.508 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | greedy_global | 5 | 1.696 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | greedy_global | 10 | 1.607 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | greedy_global | 20 | 1.576 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | greedy_local | 5 | 3.966 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | greedy_local | 10 | 3.631 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | greedy_local | 20 | 4.458 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | similarity_product | 5 | 2.336 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | similarity_product | 10 | 2.168 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | similarity_product | 20 | 2.191 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | similarity_category | 5 | 1.662 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | similarity_category | 10 | 1.788 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | similarity_category | 20 | 2.187 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | global_no_uk | 5 | 2.577 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | global_no_uk | 10 | 2.612 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |
| uci | UCI-2 | global_no_uk | 20 | 2.651 | 12.367 | 43 | 27810 | 4292 | Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs. |

First 60 of 90 rows; complete tables remain in the dataset results directory.

## Cold start

| dataset_id | origin_id | country | k | method | historical_orders | support_band | scenario | catalog_size | metric | value | numerator | denominator | evaluation_order_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.250 | 2.000 | 8.000 | 8 |
| uci | UCI-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.005 | 0.041 | 8.000 | 8 |
| uci | UCI-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.035 | 1101.600 | 31919.410 | 8 |
| uci | UCI-1 | Australia | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.011 | 216.000 | 19119.000 | 8 |
| uci | UCI-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.250 | 2.000 | 8.000 | 8 |
| uci | UCI-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.005 | 0.041 | 8.000 | 8 |
| uci | UCI-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.035 | 1101.600 | 31919.410 | 8 |
| uci | UCI-1 | Australia | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.011 | 216.000 | 19119.000 | 8 |
| uci | UCI-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.250 | 2.000 | 8.000 | 8 |
| uci | UCI-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.010 | 0.082 | 8.000 | 8 |
| uci | UCI-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.043 | 1359.360 | 31919.410 | 8 |
| uci | UCI-1 | Australia | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.033 | 624.000 | 19119.000 | 8 |
| uci | UCI-1 | Austria | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.250 | 1.000 | 4.000 | 4 |
| uci | UCI-1 | Austria | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.019 | 0.077 | 4.000 | 4 |
| uci | UCI-1 | Austria | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.011 | 19.500 | 1746.480 | 4 |
| uci | UCI-1 | Austria | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.008 | 10.000 | 1312.000 | 4 |
| uci | UCI-1 | Austria | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.500 | 2.000 | 4.000 | 4 |
| uci | UCI-1 | Austria | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.122 | 0.487 | 4.000 | 4 |
| uci | UCI-1 | Austria | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.049 | 85.540 | 1746.480 | 4 |
| uci | UCI-1 | Austria | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.035 | 46.000 | 1312.000 | 4 |
| uci | UCI-1 | Austria | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.500 | 2.000 | 4.000 | 4 |
| uci | UCI-1 | Austria | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.122 | 0.487 | 4.000 | 4 |
| uci | UCI-1 | Austria | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.049 | 85.540 | 1746.480 | 4 |
| uci | UCI-1 | Austria | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.035 | 46.000 | 1312.000 | 4 |
| uci | UCI-1 | Bahrain | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.235 | 4.000 | 17.000 | 17 |
| uci | UCI-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.023 | 0.388 | 17.000 | 17 |
| uci | UCI-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.016 | 77.700 | 4921.050 | 17 |
| uci | UCI-1 | Belgium | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.016 | 46.000 | 2845.000 | 17 |
| uci | UCI-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.353 | 6.000 | 17.000 | 17 |
| uci | UCI-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.038 | 0.642 | 17.000 | 17 |
| uci | UCI-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.029 | 143.700 | 4921.050 | 17 |
| uci | UCI-1 | Belgium | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.030 | 86.000 | 2845.000 | 17 |
| uci | UCI-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | 0.412 | 7.000 | 17.000 | 17 |
| uci | UCI-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | 0.043 | 0.723 | 17.000 | 17 |
| uci | UCI-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | 0.035 | 174.300 | 4921.050 | 17 |
| uci | UCI-1 | Belgium | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | 0.043 | 122.000 | 2845.000 | 17 |
| uci | UCI-1 | Bermuda | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 5 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 10 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | recall | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | value_coverage | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | 20 | global_cold_fallback | 0 | unseen | all_target_market_history_hidden | 4098 | quantity_coverage | undefined | 0.000 | 0.000 | 0 |

First 60 of 1,536 rows; complete tables remain in the dataset results directory.

## Community diagnostics

| k | silhouette | min_size | sizes | valid | selected | stability_ari_mean | stability_ari_min | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 0.038 | 779 | 1185,779,1437,986 | True | False | undefined | undefined | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| 8 | 0.044 | 304 | 766,434,304,408,318,701,851,605 | True | False | undefined | undefined | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| 12 | 0.051 | 214 | 299,229,214,332,363,595,614,557,441,227,242,274 | True | True | 0.532 | 0.424 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| 4 | 0.036 | 973 | 1209,973,1537,1189 | True | False | undefined | undefined | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| 8 | 0.043 | 355 | 467,471,678,812,358,939,355,828 | True | False | undefined | undefined | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| 12 | 0.049 | 172 | 461,804,391,665,566,201,401,312,172,312,303,320 | True | True | 0.597 | 0.490 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| 4 | 0.034 | 969 | 1205,969,1859,1379 | True | False | undefined | undefined | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| 8 | 0.040 | 409 | 573,974,411,810,627,409,711,897 | True | False | undefined | undefined | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| 12 | 0.050 | 310 | 375,638,478,525,366,393,324,371,607,467,558,310 | True | True | 0.423 | 0.400 | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |

## Association evaluation

| country | method | k | hit_rate | recall | basket_count | total_baskets | excluded_baskets | anchor_count | historically_eligible_anchor_count | all_anchor_count | fallback_rate | global_fallback_rate | local_eligible | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EIRE | global_rules | 5 | 0.590 | 0.050 | 32 | 34 | 2 | 939 | 939 | 970 | 0.051 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | global_popularity | 5 | 0.430 | 0.022 | 32 | 34 | 2 | 939 | 939 | 970 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | local_rules | 5 | 0.549 | 0.049 | 32 | 34 | 2 | 939 | 939 | 970 | 0.210 | 0.583 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | local_popularity | 5 | 0.248 | 0.016 | 32 | 34 | 2 | 939 | 939 | 970 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | global_rules | 5 | 0.628 | 0.074 | 43 | 46 | 3 | 889 | 889 | 924 | 0.026 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | global_popularity | 5 | 0.355 | 0.028 | 43 | 46 | 3 | 889 | 889 | 924 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | local_rules | 5 | 0.658 | 0.078 | 43 | 46 | 3 | 889 | 889 | 924 | 0.146 | 0.348 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | local_popularity | 5 | 0.539 | 0.053 | 43 | 46 | 3 | 889 | 889 | 924 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | global_rules | 5 | 0.493 | 0.051 | 47 | 50 | 3 | 781 | 781 | 830 | 0.040 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | global_popularity | 5 | 0.325 | 0.027 | 47 | 50 | 3 | 781 | 781 | 830 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | local_rules | 5 | 0.518 | 0.061 | 47 | 50 | 3 | 781 | 781 | 830 | 0.192 | 0.401 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | local_popularity | 5 | 0.418 | 0.044 | 47 | 50 | 3 | 781 | 781 | 830 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | global_rules | 5 | 0.588 | 0.084 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.037 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | global_popularity | 5 | 0.384 | 0.030 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | local_rules | 5 | 0.587 | 0.085 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.012 | 0.006 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | local_popularity | 5 | 0.384 | 0.030 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.000 | 0.000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | global_rules | 5 | 0.556 | 0.066 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.071 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | global_popularity | 5 | 0.459 | 0.019 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | local_rules | 5 | 0.576 | 0.066 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.236 | 0.504 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | local_popularity | 5 | 0.460 | 0.026 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| France | global_rules | 5 | 0.602 | 0.091 | 52 | 53 | 1 | 897 | 897 | 993 | 0.017 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| France | global_popularity | 5 | 0.257 | 0.015 | 52 | 53 | 1 | 897 | 897 | 993 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| France | local_rules | 5 | 0.658 | 0.089 | 52 | 53 | 1 | 897 | 897 | 993 | 0.129 | 0.358 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| France | local_popularity | 5 | 0.431 | 0.035 | 52 | 53 | 1 | 897 | 897 | 993 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| Germany | global_rules | 5 | 0.603 | 0.093 | 53 | 55 | 2 | 1174 | 1174 | 1351 | 0.020 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| Germany | global_popularity | 5 | 0.380 | 0.022 | 53 | 55 | 2 | 1174 | 1174 | 1351 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| Germany | local_rules | 5 | 0.654 | 0.099 | 53 | 55 | 2 | 1174 | 1174 | 1351 | 0.157 | 0.378 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| Germany | local_popularity | 5 | 0.465 | 0.037 | 53 | 55 | 2 | 1174 | 1174 | 1351 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| United Kingdom | global_rules | 5 | 0.574 | 0.086 | 2439 | 2696 | 257 | 61796 | 61796 | 66203 | 0.053 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| United Kingdom | global_popularity | 5 | 0.356 | 0.026 | 2439 | 2696 | 257 | 61796 | 61796 | 66203 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| United Kingdom | local_rules | 5 | 0.574 | 0.085 | 2439 | 2696 | 257 | 61796 | 61796 | 66203 | 0.019 | 0.010 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| United Kingdom | local_popularity | 5 | 0.356 | 0.026 | 2439 | 2696 | 257 | 61796 | 61796 | 66203 | 0.000 | 0.000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | global_rules | 5 | 0.591 | 0.065 | 68 | 73 | 5 | 1800 | 1800 | 1905 | 0.058 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| EIRE | global_popularity | 5 | 0.488 | 0.029 | 68 | 73 | 5 | 1800 | 1800 | 1905 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| EIRE | local_rules | 5 | 0.586 | 0.064 | 68 | 73 | 5 | 1800 | 1800 | 1905 | 0.214 | 0.482 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| EIRE | local_popularity | 5 | 0.533 | 0.035 | 68 | 73 | 5 | 1800 | 1800 | 1905 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| France | global_rules | 5 | 0.585 | 0.064 | 90 | 97 | 7 | 2224 | 2224 | 2325 | 0.061 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| France | global_popularity | 5 | 0.414 | 0.027 | 90 | 97 | 7 | 2224 | 2224 | 2325 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| France | local_rules | 5 | 0.597 | 0.063 | 90 | 97 | 7 | 2224 | 2224 | 2325 | 0.167 | 0.478 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| France | local_popularity | 5 | 0.442 | 0.038 | 90 | 97 | 7 | 2224 | 2224 | 2325 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| Germany | global_rules | 5 | 0.522 | 0.091 | 115 | 120 | 5 | 2165 | 2165 | 2259 | 0.056 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| Germany | global_popularity | 5 | 0.266 | 0.022 | 115 | 120 | 5 | 2165 | 2165 | 2259 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| Germany | local_rules | 5 | 0.553 | 0.096 | 115 | 120 | 5 | 2165 | 2165 | 2259 | 0.183 | 0.424 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| Germany | local_popularity | 5 | 0.357 | 0.032 | 115 | 120 | 5 | 2165 | 2165 | 2259 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| United Kingdom | global_rules | 5 | 0.554 | 0.074 | 3933 | 4270 | 337 | 120240 | 120240 | 126120 | 0.057 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| United Kingdom | global_popularity | 5 | 0.266 | 0.016 | 3933 | 4270 | 337 | 120240 | 120240 | 126120 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| United Kingdom | local_rules | 5 | 0.559 | 0.075 | 3933 | 4270 | 337 | 120240 | 120240 | 126120 | 0.016 | 0.008 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |
| United Kingdom | local_popularity | 5 | 0.266 | 0.016 | 3933 | 4270 | 337 | 120240 | 120240 | 126120 | 0.000 | 0.000 | True | uci | UCI-3 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dcde844872a08cbaa170a5ea7a0829a8eafe50fd28c20b59e9240403f9c169a4 | 2011-10-01 00:00:00 | primary |

## Association stability

| dataset_id | origin_id | country | rule_scope | tested_rules | rules_with_future_anchor | rules_with_future_copurchase | mean_future_confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | EIRE | EIRE | 1229 | 745 | 279 | 0.246 |
| uci | UCI-1 | EIRE | GLOBAL | 13929 | 2888 | 961 | 0.256 |
| uci | UCI-1 | France | France | 960 | 790 | 505 | 0.369 |
| uci | UCI-1 | France | GLOBAL | 13929 | 2016 | 784 | 0.264 |
| uci | UCI-1 | Germany | GLOBAL | 13929 | 2228 | 634 | 0.209 |
| uci | UCI-1 | Germany | Germany | 1286 | 845 | 432 | 0.315 |
| uci | UCI-1 | United Kingdom | GLOBAL | 13929 | 10976 | 8622 | 0.274 |
| uci | UCI-1 | United Kingdom | United Kingdom | 16475 | 12167 | 9057 | 0.261 |
| uci | UCI-2 | EIRE | EIRE | 1518 | 947 | 430 | 0.274 |
| uci | UCI-2 | EIRE | GLOBAL | 14932 | 3008 | 1045 | 0.252 |
| uci | UCI-2 | France | France | 1167 | 808 | 458 | 0.309 |
| uci | UCI-2 | France | GLOBAL | 14932 | 2077 | 626 | 0.192 |
| uci | UCI-2 | Germany | GLOBAL | 14932 | 2792 | 1055 | 0.259 |
| uci | UCI-2 | Germany | Germany | 1546 | 1083 | 696 | 0.399 |
| uci | UCI-2 | United Kingdom | GLOBAL | 14932 | 11326 | 9237 | 0.295 |
| uci | UCI-2 | United Kingdom | United Kingdom | 17496 | 12546 | 9856 | 0.289 |
| uci | UCI-3 | EIRE | EIRE | 1986 | 1305 | 637 | 0.285 |
| uci | UCI-3 | EIRE | GLOBAL | 16478 | 4169 | 1562 | 0.252 |
| uci | UCI-3 | France | France | 1470 | 1217 | 820 | 0.375 |
| uci | UCI-3 | France | GLOBAL | 16478 | 4410 | 1823 | 0.270 |
| uci | UCI-3 | Germany | GLOBAL | 16478 | 4086 | 1378 | 0.201 |
| uci | UCI-3 | Germany | Germany | 1953 | 1423 | 828 | 0.315 |
| uci | UCI-3 | United Kingdom | GLOBAL | 16478 | 12464 | 10768 | 0.310 |
| uci | UCI-3 | United Kingdom | United Kingdom | 19043 | 13648 | 11488 | 0.305 |

## Similarity stability

| dataset_id | country | method | earlier_origin | later_origin | neighbor_jaccard | common_donors |
| --- | --- | --- | --- | --- | --- | --- |
| uci | Australia | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Australia | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Austria | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Austria | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Bahrain | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Bahrain | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Belgium | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Belgium | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Bermuda | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Bermuda | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Brazil | similarity_product | UCI-1 | UCI-2 | 0.500 | 2 |
| uci | Brazil | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Canada | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Canada | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Channel Islands | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Channel Islands | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Cyprus | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Cyprus | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Czech Republic | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Denmark | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Denmark | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | EIRE | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | EIRE | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | European Community | similarity_product | UCI-2 | UCI-3 | 0.500 | 2 |
| uci | Finland | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Finland | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | France | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | France | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Germany | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Germany | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Greece | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Greece | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Hong Kong | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Hong Kong | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Iceland | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Iceland | similarity_product | UCI-2 | UCI-3 | 0.500 | 2 |
| uci | Israel | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Israel | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Italy | similarity_product | UCI-1 | UCI-2 | 0.500 | 2 |
| uci | Italy | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Japan | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Japan | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Korea | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Korea | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Lebanon | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Lebanon | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Lithuania | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Lithuania | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Malta | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Malta | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Netherlands | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Netherlands | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Nigeria | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Nigeria | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Norway | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Norway | similarity_product | UCI-2 | UCI-3 | 0.500 | 2 |
| uci | Poland | similarity_product | UCI-1 | UCI-2 | 1.000 | 3 |
| uci | Poland | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |
| uci | Portugal | similarity_product | UCI-1 | UCI-2 | 0.500 | 2 |
| uci | Portugal | similarity_product | UCI-2 | UCI-3 | 1.000 | 3 |

First 60 of 83 rows; complete tables remain in the dataset results directory.

## Personalized evaluation

| protocol | cohort | method | k | customer_recall | hit_rate | customers | orders | fallback_rate | fallback_slots | anonymous_order_share | mean_profile_size | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| repeat | warm | global | 5 | 0.031 | 0.360 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | local | 5 | 0.032 | 0.367 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | collaborative | 5 | 0.050 | 0.422 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | global | 5 | 0.030 | 0.323 | 304 | 371 | 0.000 | 0 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | local | 5 | 0.030 | 0.323 | 304 | 371 | 1.000 | 1520 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | collaborative | 5 | 0.030 | 0.323 | 304 | 371 | 1.000 | 1520 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | global | 10 | 0.048 | 0.460 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | local | 10 | 0.051 | 0.483 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | collaborative | 10 | 0.080 | 0.539 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | global | 10 | 0.039 | 0.429 | 304 | 371 | 0.000 | 0 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | local | 10 | 0.039 | 0.429 | 304 | 371 | 1.000 | 3040 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | collaborative | 10 | 0.039 | 0.429 | 304 | 371 | 1.000 | 3040 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | global | 20 | 0.074 | 0.547 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | local | 20 | 0.080 | 0.574 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | collaborative | 20 | 0.128 | 0.641 | 1136 | 1933 | 0.000 | 0 | 0.090 | 112.809 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | global | 20 | 0.057 | 0.542 | 304 | 371 | 0.000 | 0 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | local | 20 | 0.057 | 0.542 | 304 | 371 | 1.000 | 6080 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | collaborative | 20 | 0.057 | 0.542 | 304 | 371 | 1.000 | 6080 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | global | 5 | 0.010 | 0.117 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | local | 5 | 0.012 | 0.126 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | collaborative | 5 | 0.026 | 0.164 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | global | 5 | 0.030 | 0.323 | 304 | 371 | 0.000 | 0 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | local | 5 | 0.030 | 0.323 | 304 | 371 | 1.000 | 1520 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | collaborative | 5 | 0.030 | 0.323 | 304 | 371 | 1.000 | 1520 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | global | 10 | 0.018 | 0.184 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | local | 10 | 0.021 | 0.188 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | collaborative | 10 | 0.044 | 0.259 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | global | 10 | 0.039 | 0.429 | 304 | 371 | 0.000 | 0 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | local | 10 | 0.039 | 0.429 | 304 | 371 | 1.000 | 3040 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | collaborative | 10 | 0.039 | 0.429 | 304 | 371 | 1.000 | 3040 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | global | 20 | 0.034 | 0.264 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | local | 20 | 0.038 | 0.279 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | collaborative | 20 | 0.072 | 0.369 | 1055 | 1644 | 0.000 | 0 | 0.090 | 117.373 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | global | 20 | 0.057 | 0.542 | 304 | 371 | 0.000 | 0 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | local | 20 | 0.057 | 0.542 | 304 | 371 | 1.000 | 6080 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | collaborative | 20 | 0.057 | 0.542 | 304 | 371 | 1.000 | 6080 | 0.090 | 0.000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | global | 5 | 0.027 | 0.329 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | local | 5 | 0.029 | 0.335 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | collaborative | 5 | 0.046 | 0.378 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | global | 5 | 0.015 | 0.278 | 209 | 277 | 0.000 | 0 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | local | 5 | 0.015 | 0.278 | 209 | 277 | 1.000 | 1045 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | collaborative | 5 | 0.015 | 0.278 | 209 | 277 | 1.000 | 1045 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | global | 10 | 0.046 | 0.442 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | local | 10 | 0.050 | 0.461 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | collaborative | 10 | 0.078 | 0.501 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | global | 10 | 0.031 | 0.415 | 209 | 277 | 0.000 | 0 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | local | 10 | 0.031 | 0.415 | 209 | 277 | 1.000 | 2090 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | collaborative | 10 | 0.031 | 0.415 | 209 | 277 | 1.000 | 2090 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | global | 20 | 0.072 | 0.544 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | local | 20 | 0.077 | 0.558 | 1362 | 2434 | 0.001 | 10 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | warm | collaborative | 20 | 0.126 | 0.635 | 1362 | 2434 | 0.000 | 0 | 0.089 | 118.374 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | global | 20 | 0.046 | 0.509 | 209 | 277 | 0.000 | 0 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | local | 20 | 0.046 | 0.509 | 209 | 277 | 1.000 | 4180 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| repeat | cold | collaborative | 20 | 0.046 | 0.509 | 209 | 277 | 1.000 | 4180 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| novel | warm | global | 5 | 0.013 | 0.104 | 1272 | 2082 | 0.000 | 0 | 0.089 | 123.777 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| novel | warm | local | 5 | 0.013 | 0.106 | 1272 | 2082 | 0.002 | 15 | 0.089 | 123.777 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| novel | warm | collaborative | 5 | 0.025 | 0.166 | 1272 | 2082 | 0.000 | 0 | 0.089 | 123.777 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| novel | cold | global | 5 | 0.015 | 0.278 | 209 | 277 | 0.000 | 0 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| novel | cold | local | 5 | 0.015 | 0.278 | 209 | 277 | 1.000 | 1045 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| novel | cold | collaborative | 5 | 0.015 | 0.278 | 209 | 277 | 1.000 | 1045 | 0.089 | 0.000 | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |

First 60 of 108 rows; complete tables remain in the dataset results directory.

## Duplicate sensitivity

| dataset_id | origin_id | country | method | k | handling | demand_measure | history_lines | history_orders | target_lines | ranking_hash | metric | value | numerator | denominator | evaluation_order_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.250 | 2.000 | 8.000 | 8 |
| uci | UCI-1 | Australia | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.250 | 2.000 | 8.000 | 8 |
| uci | UCI-1 | Australia | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.250 | 2.000 | 8.000 | 8 |
| uci | UCI-1 | Austria | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.500 | 2.000 | 4.000 | 4 |
| uci | UCI-1 | Austria | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.500 | 2.000 | 4.000 | 4 |
| uci | UCI-1 | Austria | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.500 | 2.000 | 4.000 | 4 |
| uci | UCI-1 | Bahrain | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bahrain | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Belgium | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.353 | 6.000 | 17.000 | 17 |
| uci | UCI-1 | Belgium | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | 8fed248dd7caf5721ac6b845f3481a05f69b2f5d177baccc2fc27ade1cb22614 | hit_rate | 0.588 | 10.000 | 17.000 | 17 |
| uci | UCI-1 | Belgium | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | 9af6ae1945526f12e4289976663c7907f55018ee6359f5d0687acf7d1a7c1b98 | hit_rate | 0.529 | 9.000 | 17.000 | 17 |
| uci | UCI-1 | Bermuda | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Bermuda | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Brazil | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Brazil | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Brazil | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Canada | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 1.000 | 1.000 | 1.000 | 1 |
| uci | UCI-1 | Canada | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 1.000 | 1.000 | 1.000 | 1 |
| uci | UCI-1 | Canada | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 1.000 | 1.000 | 1.000 | 1 |
| uci | UCI-1 | Channel Islands | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.750 | 3.000 | 4.000 | 4 |
| uci | UCI-1 | Channel Islands | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.750 | 3.000 | 4.000 | 4 |
| uci | UCI-1 | Channel Islands | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.750 | 3.000 | 4.000 | 4 |
| uci | UCI-1 | Cyprus | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.800 | 4.000 | 5.000 | 5 |
| uci | UCI-1 | Cyprus | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.800 | 4.000 | 5.000 | 5 |
| uci | UCI-1 | Cyprus | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.800 | 4.000 | 5.000 | 5 |
| uci | UCI-1 | Czech Republic | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.000 | 0.000 | 1.000 | 1 |
| uci | UCI-1 | Czech Republic | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.000 | 0.000 | 1.000 | 1 |
| uci | UCI-1 | Czech Republic | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.000 | 0.000 | 1.000 | 1 |
| uci | UCI-1 | Denmark | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.500 | 1.000 | 2.000 | 2 |
| uci | UCI-1 | Denmark | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.500 | 1.000 | 2.000 | 2 |
| uci | UCI-1 | Denmark | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.500 | 1.000 | 2.000 | 2 |
| uci | UCI-1 | EIRE | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.412 | 14.000 | 34.000 | 34 |
| uci | UCI-1 | EIRE | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | 1a15a9c3365a8c52133f92ed0b96b932e71fc1a79dbcdbb4b7cf873638ec80ca | hit_rate | 0.588 | 20.000 | 34.000 | 34 |
| uci | UCI-1 | EIRE | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | 32ff0530a1ecb76c5a164bfae9cd595087a2f0939594cf501bb4d350c831ad40 | hit_rate | 0.588 | 20.000 | 34.000 | 34 |
| uci | UCI-1 | Finland | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.600 | 3.000 | 5.000 | 5 |
| uci | UCI-1 | Finland | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.600 | 3.000 | 5.000 | 5 |
| uci | UCI-1 | Finland | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.600 | 3.000 | 5.000 | 5 |
| uci | UCI-1 | France | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.413 | 19.000 | 46.000 | 46 |
| uci | UCI-1 | France | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | a0ec1ebc38a36a323bf5105ef6d93dc460967a940210ca296a258fbf2793fddf | hit_rate | 0.717 | 33.000 | 46.000 | 46 |
| uci | UCI-1 | France | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | a6437fe0d1e14f5eae1f2fd53d592b5ffada2b4d39fbb03077f0e0713f53d064 | hit_rate | 0.717 | 33.000 | 46.000 | 46 |
| uci | UCI-1 | Germany | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.380 | 19.000 | 50.000 | 50 |
| uci | UCI-1 | Germany | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | ce9747a4886fc3045983f33f90d77d9b0e65184bb16ec897a46cd6e0a412dc34 | hit_rate | 0.460 | 23.000 | 50.000 | 50 |
| uci | UCI-1 | Germany | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | 86c6aac1afb546033cb77fb528c5b7f4f3235dfe0bc632836c9a13041b92335b | hit_rate | 0.540 | 27.000 | 50.000 | 50 |
| uci | UCI-1 | Greece | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.000 | 0.000 | 1.000 | 1 |
| uci | UCI-1 | Greece | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.000 | 0.000 | 1.000 | 1 |
| uci | UCI-1 | Greece | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.000 | 0.000 | 1.000 | 1 |
| uci | UCI-1 | Hong Kong | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Hong Kong | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Hong Kong | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Iceland | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Iceland | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Iceland | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | undefined | 0.000 | 0.000 | 0 |
| uci | UCI-1 | Israel | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 1.000 | 1.000 | 1.000 | 1 |
| uci | UCI-1 | Israel | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 1.000 | 1.000 | 1.000 | 1 |
| uci | UCI-1 | Israel | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 1.000 | 1.000 | 1.000 | 1 |
| uci | UCI-1 | Italy | global | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.750 | 3.000 | 4.000 | 4 |
| uci | UCI-1 | Italy | local | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.750 | 3.000 | 4.000 | 4 |
| uci | UCI-1 | Italy | hybrid | 10 | drop_exact | orders | 555545 | 22374 | 62042 | cdf351681f6310c5996f2e9b43f2c8c252c321fadfeff344e1d47c0056243d05 | hit_rate | 0.750 | 3.000 | 4.000 | 4 |

First 60 of 2,304 rows; complete tables remain in the dataset results directory.

## Semantic sensitivity

No eligible observations or supported estimates are available.

## History gain summary

| dataset_id | config_id | origin_id | country | n | method | k | metric | mean_gain_pp | std_gain_pp | minimum_gain_pp | maximum_gain_pp | seed_count | defined_seed_count | actual_methods | fallback_seed_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | behavioral | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | global_no_uk | 10.000 | hit_rate | -8.235 | 1.860 | -8.824 | -2.941 | 10 | 10 | global_no_uk | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | greedy_global | 10.000 | hit_rate | 5.882 | 0.000 | 5.882 | 5.882 | 10 | 10 | greedy_global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | greedy_local | 10.000 | hit_rate | 10.588 | 7.492 | -2.941 | 20.588 | 10 | 10 | greedy_local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | hybrid | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | hybrid_adaptive | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | hybrid_fixed | 10.000 | hit_rate | 9.118 | 5.270 | 2.941 | 17.647 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | local | 10.000 | hit_rate | 6.765 | 8.439 | -5.882 | 20.588 | 10 | 10 | local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | similarity_product | 10.000 | hit_rate | 3.235 | 4.892 | -5.882 | 8.824 | 10 | 10 | similarity_product | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 50 | transfer | 10.000 | hit_rate | 5.588 | 0.930 | 2.941 | 5.882 | 10 | 10 | transfer | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | behavioral | 10.000 | hit_rate | 0.588 | 1.860 | 0.000 | 5.882 | 10 | 10 | hybrid | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | global_no_uk | 10.000 | hit_rate | -2.941 | 0.000 | -2.941 | -2.941 | 10 | 10 | global_no_uk | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | greedy_global | 10.000 | hit_rate | 5.882 | 0.000 | 5.882 | 5.882 | 10 | 10 | greedy_global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | greedy_local | 10.000 | hit_rate | 8.824 | 4.803 | 0.000 | 14.706 | 10 | 10 | greedy_local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | hybrid | 10.000 | hit_rate | 0.588 | 1.860 | 0.000 | 5.882 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | hybrid_adaptive | 10.000 | hit_rate | 0.588 | 1.860 | 0.000 | 5.882 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | hybrid_fixed | 10.000 | hit_rate | 6.765 | 4.813 | 0.000 | 14.706 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | local | 10.000 | hit_rate | 6.765 | 8.439 | -5.882 | 17.647 | 10 | 10 | local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | similarity_product | 10.000 | hit_rate | 7.059 | 5.580 | -2.941 | 14.706 | 10 | 10 | similarity_product | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 100 | transfer | 10.000 | hit_rate | 5.882 | 0.000 | 5.882 | 5.882 | 10 | 10 | transfer | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | behavioral | 10.000 | hit_rate | 0.588 | 1.860 | 0.000 | 5.882 | 10 | 10 | hybrid | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | global_no_uk | 10.000 | hit_rate | -2.941 | 0.000 | -2.941 | -2.941 | 10 | 10 | global_no_uk | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | greedy_global | 10.000 | hit_rate | 5.882 | 0.000 | 5.882 | 5.882 | 10 | 10 | greedy_global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | greedy_local | 10.000 | hit_rate | 15.000 | 3.237 | 8.824 | 20.588 | 10 | 10 | greedy_local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | hybrid | 10.000 | hit_rate | 0.588 | 1.860 | 0.000 | 5.882 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | hybrid_adaptive | 10.000 | hit_rate | 0.588 | 1.860 | 0.000 | 5.882 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | hybrid_fixed | 10.000 | hit_rate | 2.941 | 4.159 | 0.000 | 11.765 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | local | 10.000 | hit_rate | 13.235 | 4.439 | 5.882 | 20.588 | 10 | 10 | local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | similarity_product | 10.000 | hit_rate | 9.706 | 1.985 | 5.882 | 11.765 | 10 | 10 | similarity_product | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | EIRE | 200 | transfer | 10.000 | hit_rate | 5.882 | 0.000 | 5.882 | 5.882 | 10 | 10 | transfer | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | behavioral | 10.000 | hit_rate | 11.739 | 5.632 | 2.174 | 15.217 | 10 | 10 | hybrid | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | global_no_uk | 10.000 | hit_rate | 23.913 | 2.050 | 21.739 | 28.261 | 10 | 10 | global_no_uk | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | greedy_global | 10.000 | hit_rate | 4.348 | 0.000 | 4.348 | 4.348 | 10 | 10 | greedy_global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | greedy_local | 10.000 | hit_rate | 23.261 | 5.330 | 15.217 | 30.435 | 10 | 10 | greedy_local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | hybrid | 10.000 | hit_rate | 11.739 | 5.632 | 2.174 | 15.217 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | hybrid_adaptive | 10.000 | hit_rate | 11.739 | 5.632 | 2.174 | 15.217 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | hybrid_fixed | 10.000 | hit_rate | 26.957 | 4.829 | 19.565 | 34.783 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | local | 10.000 | hit_rate | 31.739 | 3.108 | 26.087 | 36.957 | 10 | 10 | local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | policy | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | similarity_category | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | similarity_product | 10.000 | hit_rate | 25.870 | 2.392 | 23.913 | 30.435 | 10 | 10 | similarity_product | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 50 | transfer | 10.000 | hit_rate | 26.087 | 0.000 | 26.087 | 26.087 | 10 | 10 | transfer | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | behavioral | 10.000 | hit_rate | 17.174 | 1.903 | 15.217 | 21.739 | 10 | 10 | hybrid | 10 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | global | 10.000 | hit_rate | 0.000 | 0.000 | 0.000 | 0.000 | 10 | 10 | global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | global_no_uk | 10.000 | hit_rate | 26.087 | 2.050 | 23.913 | 28.261 | 10 | 10 | global_no_uk | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | greedy_global | 10.000 | hit_rate | 4.348 | 0.000 | 4.348 | 4.348 | 10 | 10 | greedy_global | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | greedy_local | 10.000 | hit_rate | 31.304 | 4.372 | 21.739 | 36.957 | 10 | 10 | greedy_local | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | hybrid | 10.000 | hit_rate | 17.174 | 1.903 | 15.217 | 21.739 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | hybrid_adaptive | 10.000 | hit_rate | 17.174 | 1.903 | 15.217 | 21.739 | 10 | 10 | hybrid | 0 |
| uci | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | UCI-1 | France | 100 | hybrid_fixed | 10.000 | hit_rate | 30.000 | 4.443 | 23.913 | 34.783 | 10 | 10 | hybrid | 0 |

First 60 of 832 rows; complete tables remain in the dataset results directory.

## Policy comparisons

| dataset_id | method | comparator | scope | k | difference | lower | upper | valid_replicates | replicates | clusters | orders | low_support | minimum_market_clusters | aggregation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | policy_shrinkage | global | all | 10 | 0.008 | 0.005 | 0.011 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | policy_shrinkage | global | all | 10 | 0.011 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | policy_shrinkage | global | non_UK | 10 | 0.079 | 0.053 | 0.115 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | policy_shrinkage | global | non_UK | 10 | 0.011 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | policy_shrinkage | policy | all | 10 | 0.002 | 0.001 | 0.004 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | policy_shrinkage | policy | all | 10 | 0.004 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | policy_shrinkage | policy | non_UK | 10 | 0.025 | 0.011 | 0.041 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | policy_shrinkage | policy | non_UK | 10 | 0.004 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | policy_shrinkage | local | all | 10 | -0.008 | -0.012 | -0.004 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | policy_shrinkage | local | all | 10 | -0.018 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | policy_shrinkage | local | non_UK | 10 | -0.028 | -0.061 | 0.008 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | policy_shrinkage | local | non_UK | 10 | -0.018 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | policy_shrinkage | hybrid | all | 10 | -0.004 | -0.006 | -0.002 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | policy_shrinkage | hybrid | all | 10 | -0.012 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | policy_shrinkage | hybrid | non_UK | 10 | -0.030 | -0.045 | -0.016 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | policy_shrinkage | hybrid | non_UK | 10 | -0.012 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | policy_shrinkage | policy_mean | all | 10 | -0.001 | -0.002 | 0.000 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | policy_shrinkage | policy_mean | all | 10 | -0.004 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | policy_shrinkage | policy_mean | non_UK | 10 | -0.009 | -0.023 | 0.006 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | policy_shrinkage | policy_mean | non_UK | 10 | -0.004 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |

## Budget availability

| dataset_id | origin_id | country | method | k | historical_orders | support_band | evaluation_order_count | actual_method | actual_k | fallback_count | method_available | fallback_activated | strict_direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | global | 5 | 33 | limited (<50) | 8 | global | 5 | 0 | True | False | True |
| uci | UCI-1 | Australia | global | 10 | 33 | limited (<50) | 8 | global | 10 | 0 | True | False | True |
| uci | UCI-1 | Australia | global | 20 | 33 | limited (<50) | 8 | global | 20 | 0 | True | False | True |
| uci | UCI-1 | Australia | local | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | local | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | local | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Australia | hybrid | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | hybrid | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | hybrid | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Australia | behavioral | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | behavioral | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | behavioral | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Australia | transfer | 5 | 33 | limited (<50) | 8 | transfer | 5 | 0 | True | False | True |
| uci | UCI-1 | Australia | transfer | 10 | 33 | limited (<50) | 8 | transfer | 10 | 0 | True | False | True |
| uci | UCI-1 | Australia | transfer | 20 | 33 | limited (<50) | 8 | transfer | 20 | 0 | True | False | True |
| uci | UCI-1 | Australia | greedy_global | 5 | 33 | limited (<50) | 8 | greedy_global | 5 | 0 | True | False | True |
| uci | UCI-1 | Australia | greedy_global | 10 | 33 | limited (<50) | 8 | greedy_global | 10 | 0 | True | False | True |
| uci | UCI-1 | Australia | greedy_global | 20 | 33 | limited (<50) | 8 | greedy_global | 20 | 0 | True | False | True |
| uci | UCI-1 | Australia | greedy_local | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | greedy_local | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | greedy_local | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Australia | similarity_product | 5 | 33 | limited (<50) | 8 | similarity_product | 5 | 0 | True | False | True |
| uci | UCI-1 | Australia | similarity_product | 10 | 33 | limited (<50) | 8 | similarity_product | 10 | 0 | True | False | True |
| uci | UCI-1 | Australia | similarity_product | 20 | 33 | limited (<50) | 8 | similarity_product | 20 | 0 | True | False | True |
| uci | UCI-1 | Australia | similarity_category | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | similarity_category | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | similarity_category | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Australia | global_no_uk | 5 | 33 | limited (<50) | 8 | global_no_uk | 5 | 0 | True | False | True |
| uci | UCI-1 | Australia | global_no_uk | 10 | 33 | limited (<50) | 8 | global_no_uk | 10 | 0 | True | False | True |
| uci | UCI-1 | Australia | global_no_uk | 20 | 33 | limited (<50) | 8 | global_no_uk | 20 | 0 | True | False | True |
| uci | UCI-1 | Australia | policy | 5 | 33 | limited (<50) | 8 | global | 5 | 0 | True | False | True |
| uci | UCI-1 | Australia | policy | 10 | 33 | limited (<50) | 8 | global | 10 | 0 | True | False | True |
| uci | UCI-1 | Australia | policy | 20 | 33 | limited (<50) | 8 | global | 20 | 0 | True | False | True |
| uci | UCI-1 | Australia | hybrid_fixed | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | hybrid_fixed | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | hybrid_fixed | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Australia | hybrid_adaptive | 5 | 33 | limited (<50) | 8 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Australia | hybrid_adaptive | 10 | 33 | limited (<50) | 8 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Australia | hybrid_adaptive | 20 | 33 | limited (<50) | 8 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Austria | global | 5 | 23 | limited (<50) | 4 | global | 5 | 0 | True | False | True |
| uci | UCI-1 | Austria | global | 10 | 23 | limited (<50) | 4 | global | 10 | 0 | True | False | True |
| uci | UCI-1 | Austria | global | 20 | 23 | limited (<50) | 4 | global | 20 | 0 | True | False | True |
| uci | UCI-1 | Austria | local | 5 | 23 | limited (<50) | 4 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Austria | local | 10 | 23 | limited (<50) | 4 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Austria | local | 20 | 23 | limited (<50) | 4 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Austria | hybrid | 5 | 23 | limited (<50) | 4 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Austria | hybrid | 10 | 23 | limited (<50) | 4 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Austria | hybrid | 20 | 23 | limited (<50) | 4 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Austria | behavioral | 5 | 23 | limited (<50) | 4 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Austria | behavioral | 10 | 23 | limited (<50) | 4 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Austria | behavioral | 20 | 23 | limited (<50) | 4 | global | 20 | 20 | False | True | False |
| uci | UCI-1 | Austria | transfer | 5 | 23 | limited (<50) | 4 | transfer | 5 | 0 | True | False | True |
| uci | UCI-1 | Austria | transfer | 10 | 23 | limited (<50) | 4 | transfer | 10 | 0 | True | False | True |
| uci | UCI-1 | Austria | transfer | 20 | 23 | limited (<50) | 4 | transfer | 20 | 0 | True | False | True |
| uci | UCI-1 | Austria | greedy_global | 5 | 23 | limited (<50) | 4 | greedy_global | 5 | 0 | True | False | True |
| uci | UCI-1 | Austria | greedy_global | 10 | 23 | limited (<50) | 4 | greedy_global | 10 | 0 | True | False | True |
| uci | UCI-1 | Austria | greedy_global | 20 | 23 | limited (<50) | 4 | greedy_global | 20 | 0 | True | False | True |
| uci | UCI-1 | Austria | greedy_local | 5 | 23 | limited (<50) | 4 | global | 5 | 5 | False | True | False |
| uci | UCI-1 | Austria | greedy_local | 10 | 23 | limited (<50) | 4 | global | 10 | 10 | False | True | False |
| uci | UCI-1 | Austria | greedy_local | 20 | 23 | limited (<50) | 4 | global | 20 | 20 | False | True | False |

First 60 of 5,760 rows; complete tables remain in the dataset results directory.

## Availability coverage

| dataset_id | method | k | market_origin_cases | markets | direct_case_share | fallback_case_share | direct_order_share | fallback_order_share | total_target_orders | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | behavioral | 5 | 84 | 34 | 0.107 | 0.893 | 0.943 | 0.057 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | behavioral | 10 | 84 | 34 | 0.107 | 0.893 | 0.943 | 0.057 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | behavioral | 20 | 84 | 34 | 0.107 | 0.893 | 0.943 | 0.057 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | global | 5 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | global | 10 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | global | 20 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | global_no_uk | 5 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | global_no_uk | 10 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | global_no_uk | 20 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | greedy_global | 5 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | greedy_global | 10 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | greedy_global | 20 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | greedy_local | 5 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | greedy_local | 10 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | greedy_local | 20 | 84 | 34 | 0.274 | 0.726 | 0.974 | 0.026 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid | 5 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid | 10 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid | 20 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid_adaptive | 5 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid_adaptive | 10 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid_adaptive | 20 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid_fixed | 5 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid_fixed | 10 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | hybrid_fixed | 20 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | local | 5 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | local | 10 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | local | 20 | 84 | 34 | 0.333 | 0.667 | 0.979 | 0.021 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy | 5 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy | 10 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy | 20 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy_mean | 5 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy_mean | 10 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy_mean | 20 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy_shrinkage | 5 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy_shrinkage | 10 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | policy_shrinkage | 20 | 84 | 34 | 1.000 | 0.000 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | similarity_category | 5 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | similarity_category | 10 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | similarity_category | 20 | 84 | 34 | 0.000 | 1.000 | 0.000 | 1.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | similarity_product | 5 | 84 | 34 | 0.976 | 0.024 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | similarity_product | 10 | 84 | 34 | 0.976 | 0.024 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | similarity_product | 20 | 84 | 34 | 0.976 | 0.024 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | transfer | 5 | 84 | 34 | 0.976 | 0.024 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | transfer | 10 | 84 | 34 | 0.976 | 0.024 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |
| uci | transfer | 20 | 84 | 34 | 0.976 | 0.024 | 1.000 | 0.000 | 10266 | Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method. |

## History common curves

| dataset_id | grid_span | n | method | mean_gain_pp | mean_seed_std_pp | negative_seed_share | market_origin_units | defined_units | markets | included_markets | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | 50,100,200 | 50 | hybrid | 10.104 | 3.064 | 0.067 | 12 | 12 | 4 | EIRE, France, Germany, United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200 | 50 | local | 11.440 | 4.741 | 0.125 | 12 | 12 | 4 | EIRE, France, Germany, United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200 | 100 | hybrid | 11.973 | 2.806 | 0.108 | 12 | 12 | 4 | EIRE, France, Germany, United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200 | 100 | local | 12.777 | 4.201 | 0.100 | 12 | 12 | 4 | EIRE, France, Germany, United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200 | 200 | hybrid | 13.136 | 2.434 | 0.117 | 12 | 12 | 4 | EIRE, France, Germany, United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200 | 200 | local | 14.643 | 2.916 | 0.042 | 12 | 12 | 4 | EIRE, France, Germany, United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 50 | hybrid | 12.221 | 3.219 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 50 | local | 10.651 | 4.181 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 100 | hybrid | 14.042 | 2.713 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 100 | local | 13.158 | 2.784 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 200 | hybrid | 13.591 | 2.092 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 200 | local | 14.055 | 1.750 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 500 | hybrid | 7.948 | 3.230 | 0.033 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 500 | local | 9.335 | 3.016 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 1000 | hybrid | 3.669 | 1.842 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |
| uci | 50,100,200,500,1000 | 1000 | local | 4.886 | 2.220 | 0.000 | 3 | 3 | 1 | United Kingdom | Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval. |

## Association operational

| dataset_id | origin_id | country | method | actual_method | k | hit_rate | recall | basket_count | total_baskets | excluded_baskets | anchor_count | historical_orders | local_eligible | fallback_rate | global_rule_fallback_rate | popularity_fill_rate | reason | catalog_id | config_id | fit_cutoff | cohort_id | rules_source_sha256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | UCI-1 | Australia | global_rules | global_rules | 5 | 0.512 | 0.047 | 8 | 8 | 0 | 188 | 45 | False | 0.027 | 0.000 | 0.027 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Australia | global_popularity | global_popularity | 5 | 0.248 | 0.005 | 8 | 8 | 0 | 188 | 45 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Australia | local_rules | global_rules | 5 | 0.512 | 0.047 | 8 | 8 | 0 | 188 | 45 | False | 1.000 | 1.000 | 0.027 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Australia | local_popularity | global_popularity | 5 | 0.248 | 0.005 | 8 | 8 | 0 | 188 | 45 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Austria | global_rules | global_rules | 5 | 0.535 | 0.113 | 4 | 4 | 0 | 35 | 24 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Austria | global_popularity | global_popularity | 5 | 0.231 | 0.019 | 4 | 4 | 0 | 35 | 24 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Austria | local_rules | global_rules | 5 | 0.535 | 0.113 | 4 | 4 | 0 | 35 | 24 | False | 1.000 | 1.000 | 0.000 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Austria | local_popularity | global_popularity | 5 | 0.231 | 0.019 | 4 | 4 | 0 | 35 | 24 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bahrain | global_rules | global_rules | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 8 | False | undefined | undefined | undefined |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bahrain | global_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 8 | False | undefined | undefined | undefined |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bahrain | local_rules | global_rules | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 8 | False | undefined | undefined | undefined | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bahrain | local_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 8 | False | undefined | undefined | undefined | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Belgium | global_rules | global_rules | 5 | 0.547 | 0.089 | 17 | 17 | 0 | 254 | 53 | False | 0.028 | 0.000 | 0.028 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Belgium | global_popularity | global_popularity | 5 | 0.218 | 0.023 | 17 | 17 | 0 | 254 | 53 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Belgium | local_rules | global_rules | 5 | 0.547 | 0.089 | 17 | 17 | 0 | 254 | 53 | False | 1.000 | 1.000 | 0.028 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Belgium | local_popularity | local_popularity | 5 | 0.408 | 0.052 | 17 | 17 | 0 | 254 | 53 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bermuda | global_rules | global_rules | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bermuda | global_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bermuda | local_rules | global_rules | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Bermuda | local_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Brazil | global_rules | global_rules | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Brazil | global_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Brazil | local_rules | global_rules | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Brazil | local_popularity | global_popularity | 5 | undefined | undefined | 0 | 0 | 0 | 0 | 1 | False | undefined | undefined | undefined | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Canada | global_rules | global_rules | 5 | 0.400 | 0.044 | 1 | 1 | 0 | 10 | 2 | False | 0.100 | 0.000 | 0.100 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Canada | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 1 | 1 | 0 | 10 | 2 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Canada | local_rules | global_rules | 5 | 0.400 | 0.044 | 1 | 1 | 0 | 10 | 2 | False | 1.000 | 1.000 | 0.100 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Canada | local_popularity | global_popularity | 5 | 0.000 | 0.000 | 1 | 1 | 0 | 10 | 2 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Channel Islands | global_rules | global_rules | 5 | 0.925 | 0.084 | 4 | 4 | 0 | 188 | 31 | False | 0.032 | 0.000 | 0.032 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Channel Islands | global_popularity | global_popularity | 5 | 0.750 | 0.028 | 4 | 4 | 0 | 188 | 31 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Channel Islands | local_rules | global_rules | 5 | 0.925 | 0.084 | 4 | 4 | 0 | 188 | 31 | False | 1.000 | 1.000 | 0.032 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Channel Islands | local_popularity | global_popularity | 5 | 0.750 | 0.028 | 4 | 4 | 0 | 188 | 31 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Cyprus | global_rules | global_rules | 5 | 0.754 | 0.051 | 5 | 5 | 0 | 201 | 23 | False | 0.075 | 0.000 | 0.075 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Cyprus | global_popularity | global_popularity | 5 | 0.586 | 0.051 | 5 | 5 | 0 | 201 | 23 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Cyprus | local_rules | global_rules | 5 | 0.754 | 0.051 | 5 | 5 | 0 | 201 | 23 | False | 1.000 | 1.000 | 0.075 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Cyprus | local_popularity | global_popularity | 5 | 0.586 | 0.051 | 5 | 5 | 0 | 201 | 23 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Czech Republic | global_rules | global_rules | 5 | 0.000 | 0.000 | 1 | 1 | 0 | 15 | 0 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Czech Republic | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 1 | 1 | 0 | 15 | 0 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Czech Republic | local_rules | global_rules | 5 | 0.000 | 0.000 | 1 | 1 | 0 | 15 | 0 | False | 1.000 | 1.000 | 0.000 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Czech Republic | local_popularity | global_popularity | 5 | 0.000 | 0.000 | 1 | 1 | 0 | 15 | 0 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Denmark | global_rules | global_rules | 5 | 0.770 | 0.064 | 2 | 2 | 0 | 35 | 25 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Denmark | global_popularity | global_popularity | 5 | 0.000 | 0.000 | 2 | 2 | 0 | 35 | 25 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Denmark | local_rules | global_rules | 5 | 0.770 | 0.064 | 2 | 2 | 0 | 35 | 25 | False | 1.000 | 1.000 | 0.000 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Denmark | local_popularity | global_popularity | 5 | 0.000 | 0.000 | 2 | 2 | 0 | 35 | 25 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | EIRE | global_rules | global_rules | 5 | 0.590 | 0.050 | 32 | 34 | 2 | 939 | 323 | True | 0.051 | 0.000 | 0.051 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | EIRE | global_popularity | global_popularity | 5 | 0.430 | 0.022 | 32 | 34 | 2 | 939 | 323 | True | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | EIRE | local_rules | local_rules | 5 | 0.549 | 0.049 | 32 | 34 | 2 | 939 | 323 | True | 0.741 | 0.583 | 0.210 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | EIRE | local_popularity | local_popularity | 5 | 0.248 | 0.016 | 32 | 34 | 2 | 939 | 323 | True | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Finland | global_rules | global_rules | 5 | 0.902 | 0.134 | 4 | 5 | 1 | 211 | 17 | False | 0.104 | 0.000 | 0.104 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Finland | global_popularity | global_popularity | 5 | 0.725 | 0.031 | 4 | 5 | 1 | 211 | 17 | False | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Finland | local_rules | global_rules | 5 | 0.902 | 0.134 | 4 | 5 | 1 | 211 | 17 | False | 1.000 | 1.000 | 0.104 | Local rules unsupported or absent; global rules then popularity fills used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Finland | local_popularity | global_popularity | 5 | 0.725 | 0.031 | 4 | 5 | 1 | 211 | 17 | False | 1.000 | 0.000 | 0.000 | Local popularity unsupported; global popularity used | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | France | global_rules | global_rules | 5 | 0.628 | 0.074 | 43 | 46 | 3 | 889 | 264 | True | 0.026 | 0.000 | 0.026 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | France | global_popularity | global_popularity | 5 | 0.355 | 0.028 | 43 | 46 | 3 | 889 | 264 | True | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | France | local_rules | local_rules | 5 | 0.658 | 0.078 | 43 | 46 | 3 | 889 | 264 | True | 0.468 | 0.348 | 0.146 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | France | local_popularity | local_popularity | 5 | 0.539 | 0.053 | 43 | 46 | 3 | 889 | 264 | True | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Germany | global_rules | global_rules | 5 | 0.493 | 0.051 | 47 | 50 | 3 | 781 | 370 | True | 0.040 | 0.000 | 0.040 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Germany | global_popularity | global_popularity | 5 | 0.325 | 0.027 | 47 | 50 | 3 | 781 | 370 | True | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Germany | local_rules | local_rules | 5 | 0.518 | 0.061 | 47 | 50 | 3 | 781 | 370 | True | 0.553 | 0.401 | 0.192 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |
| uci | UCI-1 | Germany | local_popularity | local_popularity | 5 | 0.418 | 0.044 | 47 | 50 | 3 | 781 | 370 | True | 0.000 | 0.000 | 0.000 |  | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 2011-02-01 | operational_complement_baskets | f2f6fe6b771ac017cc5512e03aa8c8daea18a97db9e8b881803dacad48c87316 |

First 60 of 512 rows; complete tables remain in the dataset results directory.

## Greedy comparisons

| dataset_id | method | comparator | scope | k | difference | lower | upper | valid_replicates | replicates | clusters | orders | low_support | minimum_market_clusters | aggregation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | greedy_global | global | all | 10 | 0.030 | 0.024 | 0.036 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | greedy_global | global | all | 10 | 0.044 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | greedy_global | global | non_UK | 10 | 0.032 | 0.014 | 0.048 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | greedy_global | global | non_UK | 10 | 0.045 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | greedy_local | local | all | 10 | 0.020 | 0.013 | 0.026 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | greedy_local | local | all | 10 | 0.000 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | greedy_local | local | non_UK | 10 | 0.011 | -0.009 | 0.033 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | greedy_local | local | non_UK | 10 | -0.000 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | greedy_local | hybrid | all | 10 | 0.024 | 0.017 | 0.031 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | greedy_local | hybrid | all | 10 | 0.006 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | greedy_local | hybrid | non_UK | 10 | 0.009 | -0.018 | 0.035 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | greedy_local | hybrid | non_UK | 10 | 0.005 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |
| uci | greedy_local | similarity_product | all | 10 | 0.023 | 0.017 | 0.030 | 1000 | 1000 | 4146 | 10266 | False | 4146 | micro |
| uci | greedy_local | similarity_product | all | 10 | -0.017 | undefined | undefined | 21 | 1000 | 4146 | 10266 | True | 1 | macro |
| uci | greedy_local | similarity_product | non_UK | 10 | -0.005 | -0.032 | 0.022 | 1000 | 1000 | 355 | 1008 | False | 355 | micro |
| uci | greedy_local | similarity_product | non_UK | 10 | -0.019 | undefined | undefined | 14 | 1000 | 355 | 1008 | True | 1 | macro |

## Assortment diversity

No eligible observations or supported estimates are available.

## Audit gain concentration

| dataset_id | country | method | k | test_orders | clusters | identified_customers | global_covered_orders | covered_orders | net_additional_covered_orders | gain_pp | top_customer_order_share | top3_customer_order_share | top_customer_net_gain | top3_customer_net_gain | gain_without_top_gain_customer_pp | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | ALL | local | 10 | 10266 | 4146 | 3440 | 4252 | 4412 | 160 | 1.559 | 0.011 | 0.027 | 15 | 31 | 1.427 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | local | 10 | 1008 | 355 | 327 | 427 | 535 | 108 | 10.714 | 0.107 | 0.181 | 15 | 31 | 10.333 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | local | 10 | 160 | 18 | 3 | 85 | 95 | 10 | 6.250 | 0.675 | 0.906 | 15 | 15 | -9.615 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | hybrid | 10 | 10266 | 4146 | 3440 | 4252 | 4372 | 120 | 1.169 | 0.011 | 0.027 | 7 | 18 | 1.102 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | hybrid | 10 | 1008 | 355 | 327 | 427 | 537 | 110 | 10.913 | 0.107 | 0.181 | 7 | 18 | 10.341 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | hybrid | 10 | 160 | 18 | 3 | 85 | 86 | 1 | 0.625 | 0.675 | 0.906 | 4 | 4 | -5.769 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | policy | 10 | 10266 | 4146 | 3440 | 4252 | 4307 | 55 | 0.536 | 0.011 | 0.027 | 7 | 16 | 0.468 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | policy | 10 | 1008 | 355 | 327 | 427 | 482 | 55 | 5.456 | 0.107 | 0.181 | 7 | 16 | 4.819 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | policy | 10 | 160 | 18 | 3 | 85 | 85 | 0 | 0.000 | 0.675 | 0.906 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | policy_shrinkage | 10 | 10266 | 4146 | 3440 | 4252 | 4332 | 80 | 0.779 | 0.011 | 0.027 | 7 | 16 | 0.712 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | policy_shrinkage | 10 | 1008 | 355 | 327 | 427 | 507 | 80 | 7.937 | 0.107 | 0.181 | 7 | 16 | 7.329 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | policy_shrinkage | 10 | 160 | 18 | 3 | 85 | 85 | 0 | 0.000 | 0.675 | 0.906 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | policy_mean | 10 | 10266 | 4146 | 3440 | 4252 | 4341 | 89 | 0.867 | 0.011 | 0.027 | 7 | 19 | 0.800 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | policy_mean | 10 | 1008 | 355 | 327 | 427 | 516 | 89 | 8.829 | 0.107 | 0.181 | 7 | 19 | 8.233 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | policy_mean | 10 | 160 | 18 | 3 | 85 | 85 | 0 | 0.000 | 0.675 | 0.906 | 0 | 0 | 0.000 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | greedy_global | 10 | 10266 | 4146 | 3440 | 4252 | 4558 | 306 | 2.981 | 0.011 | 0.027 | 12 | 24 | 2.893 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | greedy_global | 10 | 1008 | 355 | 327 | 427 | 459 | 32 | 3.175 | 0.107 | 0.181 | 4 | 8 | 3.111 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | greedy_global | 10 | 160 | 18 | 3 | 85 | 87 | 2 | 1.250 | 0.675 | 0.906 | 4 | 5 | -3.846 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | greedy_local | 10 | 10266 | 4146 | 3440 | 4252 | 4617 | 365 | 3.555 | 0.011 | 0.027 | 15 | 33 | 3.446 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | greedy_local | 10 | 1008 | 355 | 327 | 427 | 546 | 119 | 11.806 | 0.107 | 0.181 | 15 | 30 | 11.556 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | greedy_local | 10 | 160 | 18 | 3 | 85 | 95 | 10 | 6.250 | 0.675 | 0.906 | 15 | 16 | -9.615 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | ALL | similarity_product | 10 | 10266 | 4146 | 3440 | 4252 | 4376 | 124 | 1.208 | 0.011 | 0.027 | 14 | 29 | 1.083 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | non_UK | similarity_product | 10 | 1008 | 355 | 327 | 427 | 551 | 124 | 12.302 | 0.107 | 0.181 | 14 | 29 | 12.222 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |
| uci | EIRE | similarity_product | 10 | 160 | 18 | 3 | 85 | 95 | 10 | 6.250 | 0.675 | 0.906 | 14 | 15 | -7.692 | Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule. |

## Audit policy contexts

| dataset_id | policy | selected_method | has_test_orders | contexts |
| --- | --- | --- | --- | --- |
| uci | policy_mean | global | False | 44 |
| uci | policy_mean | global | True | 76 |
| uci | policy_mean | hybrid | True | 4 |
| uci | policy_mean | local | True | 4 |
| uci | policy_shrinkage | global | False | 44 |
| uci | policy_shrinkage | global | True | 79 |
| uci | policy_shrinkage | hybrid | True | 5 |

## Audit bootstrap sensitivity

| dataset_id | method | comparator | aggregation | scope | k | difference | lower | upper | valid_replicates | clusters | minimum_market_clusters | replicates | seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uci | local | global | micro | all | 10 | 0.016 | 0.011 | 0.021 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | local | global | micro | all | 10 | 0.016 | 0.011 | 0.021 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | local | global | micro | all | 10 | 0.016 | 0.010 | 0.021 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | hybrid | global | micro | all | 10 | 0.012 | 0.008 | 0.016 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | hybrid | global | micro | all | 10 | 0.012 | 0.008 | 0.015 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | hybrid | global | micro | all | 10 | 0.012 | 0.008 | 0.015 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | policy_shrinkage | global | micro | all | 10 | 0.008 | 0.005 | 0.011 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | policy_shrinkage | global | micro | all | 10 | 0.008 | 0.005 | 0.011 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | policy_shrinkage | global | micro | all | 10 | 0.008 | 0.005 | 0.011 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | policy_shrinkage | local | micro | all | 10 | -0.008 | -0.012 | -0.004 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | policy_shrinkage | local | micro | all | 10 | -0.008 | -0.012 | -0.004 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | policy_shrinkage | local | micro | all | 10 | -0.008 | -0.013 | -0.004 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | greedy_global | global | micro | all | 10 | 0.030 | 0.024 | 0.036 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | greedy_global | global | micro | all | 10 | 0.030 | 0.024 | 0.036 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | greedy_global | global | micro | all | 10 | 0.030 | 0.023 | 0.036 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | similarity_product | global | micro | all | 10 | 0.012 | 0.008 | 0.017 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | similarity_product | global | micro | all | 10 | 0.012 | 0.007 | 0.017 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | similarity_product | global | micro | all | 10 | 0.012 | 0.007 | 0.017 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | similarity_product | local | micro | all | 10 | -0.004 | -0.006 | -0.001 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | similarity_product | local | micro | all | 10 | -0.004 | -0.006 | -0.001 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | similarity_product | local | micro | all | 10 | -0.004 | -0.006 | -0.001 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | behavioral | local | micro | all | 10 | -0.011 | -0.016 | -0.006 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | behavioral | local | micro | all | 10 | -0.011 | -0.015 | -0.006 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | behavioral | local | micro | all | 10 | -0.011 | -0.015 | -0.006 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | greedy_local | local | micro | all | 10 | 0.020 | 0.013 | 0.026 | 1000 | 4146 | 4146 | 1000 | 42 |
| uci | greedy_local | local | micro | all | 10 | 0.020 | 0.014 | 0.026 | 5000 | 4146 | 4146 | 5000 | 42 |
| uci | greedy_local | local | micro | all | 10 | 0.020 | 0.014 | 0.026 | 1000 | 4146 | 4146 | 1000 | 43 |
| uci | local | global | macro | all | 10 | 0.029 | undefined | undefined | 21 | 4146 | 1 | 1000 | 42 |
