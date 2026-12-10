# Final evaluation and research audit

The chronological operational comparisons are computationally consistent with the retained canonical purchases. No critical error invalidating the main hit-rate results was found. This conclusion is based on source/record checks and independent arithmetic, rather than test success alone. The evidence supports conditional localization in this retailer; it does not establish a superior adaptive policy or independent commercial replication.

## Confirmed findings and scope

| Severity | Type | Finding | Correction or implication |
| --- | --- | --- | --- |
| Minor | Confirmed error | TheLook assortment coverage stayed stale after validation-only contexts were completed | Rebuild product unions and market counts at context completion and publication; hit outcomes unchanged |
| Minor | Confirmed presentation error | Dashboard revision uncertainty ignored the selected K | Filter uncertainty by requested budget and display budget-specific applicability |
| Major | Interpretation gap | Generic hindsight labels could suggest a universal ceiling | Use global/local/hybrid hindsight bound; greedy and continuous methods are outside its action set |
| Major | Insufficient interpretation | theLook near-zero results lacked random and test-informed catalog diagnostics | Add analytical random expectation, catalog ceiling, hindsight popularity/greedy and separate category diagnostics |
| Major | Insufficient interpretation | Decision counts included no-target contexts; concentrated gains and missing macro uncertainty were not explicit | Report observed-context counts, customer/market concentration, unavailable bounds and unfavorable sensitivities |
| Limitation | Research constraint | Static country/category snapshots and unobserved exposure, stock and fulfillment in UCI | Disclose limits; no demonstrated temporal status leakage in delivered TheLook reconstruction |
| Limitation | Policy design | K=10 policy reused across K; restricted action set; unshrunk SE deducted from a shrunk gain | Preserve existing comparisons, explain conservatism and reserve new policy work for exploratory follow-up |
| Limitation | External verification | Independent team-member pipeline not found in the permitted project tree | No matched numerical comparison asserted; request original files and exact protocol from method lead |

The audit preserves preprocessing and recommendation algorithms, original validation choices, policy thresholds and held-out rankings. Diagnostics using test products or test customer exclusions are explicitly exploratory. All work is restricted to this project.

## Chronology and measurement

UCI raw timestamp inspection covers all 39,516 retained invoices, including excluded source lines. Eighty-two invoices have several source timestamps, but none crosses any configured boundary. The earliest-timestamp canonical rule therefore does not move a complete order across an experimental partition in these origins. This empirical check is stronger than checking canonical timestamps alone.

TheLook source reconstruction counts distinct item IDs as units, ignores final status/returns, and requires every item and order delivery timestamp. Basket availability is max(order creation, all item creations, all deliveries). Nonphysical synthetic item times are handled conservatively. Country/category snapshot histories remain unknown, a limitation rather than proven leakage. Repeated customers across campaigns match the intended repeat-customer deployment; their bootstrap cluster stays linked across origins.

Initial-training eligibility is frozen before validation. Final fits may update candidate products and support using training plus validation, but cannot create local/behavioral eligibility through test activity. Similarity donors and association eligibility intentionally use the final pre-test historical cutoff. These are distinct method contracts, disclosed as differing availability rather than equivalent support.

Hit rate counts complete baskets with any selected product. Recall averages each basket's distinct-product recall; quantity/value coverage pool recorded units/amounts. Duplicate lines do not inflate binary sets, while separate paid lines contribute units and value. All products outside historical catalogs remain primary targets. Zero-target outcomes remain undefined. Product coverage is the union of selected products divided by the historical catalog, not order recall. Category entropy/HHI describe breadth without claiming utility.

Personalized repeat and novel discovery use identified customers, per-customer recall and per-order hits; novel targets exclude historical products. Association recovery averages eligible anchors within a basket and then weights baskets equally. These tasks have different targets from fixed market assortments and cannot be ranked against the primary hit rate. Support=count(pair)/baskets, confidence=count(pair)/count(anchor), and lift=confidence/penetration(consequent).

## Independent verification

uci: 23,040 hit/recall/quantity/value rows recomputed across all primary periods, markets, saved methods and K=5/10/20; 351 assortment-coverage rows and 150 historical rules checked. Individual saved hit/recall values and cluster identifiers match canonical baskets before uncertainty is recomputed. Oracle maxima, common targets, nonnegative popularity-family regret, all geographic/support summaries and requested-budget applicability also agree. Full aggregate checks are in `results/uci/audit_*.parquet`.

thelook: 7,020 hit/recall/quantity/value rows recomputed across all primary periods, markets, saved methods and K=5/10/20; 351 assortment-coverage rows and 0 historical rules checked. Individual saved hit/recall values and cluster identifiers match canonical baskets before uncertainty is recomputed. Oracle maxima, common targets, nonnegative popularity-family regret, all geographic/support summaries and requested-budget applicability also agree. Full aggregate checks are in `results/thelook/audit_*.parquet`.

## Localization and market dominance

The non-UK local gain represents 108 additional covered orders out of 1,008. Pooled gains are positive in 7 non-UK markets and negative in 3; many other markets share the global fallback. Germany and France contribute 77 of the 108 net additional hits. This is a concentrated retailer-specific pattern, not a uniform national effect. Excluding EIRE leaves a +11.56 percentage-point local gain; excluding the largest gain-contributing customer leaves +10.33 points with predictions fixed.

EIRE has 160 test orders from only 3 identified customers plus anonymous orders. One customer accounts for 67.5% of its orders. Its local gain changes from +6.25 to -9.62 points when its largest gain-contributing customer is excluded. This diagnostic was selected after observing outcomes; it is a concentration warning, not a new fitted model or causal estimate.

Against local popularity, continuous product similarity changes order-weighted hit rate by -0.35 percentage points (exploratory 95% paired interval -0.63 to -0.07); customer communities change it by -1.05 points (-1.53 to -0.59). These fixed-prediction 5,000-replicate contrasts were added after outcome inspection. Improving on global alone does not establish additional value beyond geographic popularity. Equal-market superiority cannot be inferred from the unavailable full-population macro bounds.

The UK order share is computed from canonical orders, not transaction lines. Micro pools numerator/denominator over orders; macro pools each country across origins before equal weighting. Support bands use initial-training counts, so a country can contribute to different bands across origins. Restricting non-UK comparisons to at least 50 initial orders strengthens local/hybrid gains but changes the population; it is not a matched comparison with another implementation.

## Policy assessment

The decision counts include 44 contexts without test orders. Among 84 contexts with observed targets, 79 choose global. Policies are selected at K=10 and reused at K=5 and K=20, so these are budget-transfer sensitivities rather than separately optimized policies. Revised selection considers only global, local and hybrid popularity; it does not test adaptation over greedy or continuous similarity methods. The K=10 validation estimate and hybrid tuning share validation data, which can make selection evidence optimistic.

For m validation customer clusters, w=m/(m+50), raw paired gain g and its cluster-robust standard error s, the evidence-aware score is w*g - s. The penalty uses the **unshrunk** standard error; it is deliberately more conservative than w*(g-s). It is not a standard error or confidence bound for the shrunk estimate. The 50-cluster prior, ten-cluster minimum and 0.5-point margin are operational assumptions, not calibrated significance or financial break-even rules. No thresholds were tuned during this audit.

The decision counts include 2 contexts without test orders. Among 37 contexts with observed targets, 37 choose global. Policies are selected at K=10 and reused at K=5 and K=20, so these are budget-transfer sensitivities rather than separately optimized policies. Revised selection considers only global, local and hybrid popularity; it does not test adaptation over greedy or continuous similarity methods. The K=10 validation estimate and hybrid tuning share validation data, which can make selection evidence optimistic.

For m validation customer clusters, w=m/(m+50), raw paired gain g and its cluster-robust standard error s, the evidence-aware score is w*g - s. The penalty uses the **unshrunk** standard error; it is deliberately more conservative than w*(g-s). It is not a standard error or confidence bound for the shrunk estimate. The 50-cluster prior, ten-cluster minimum and 0.5-point margin are operational assumptions, not calibrated significance or financial break-even rules. No thresholds were tuned during this audit.

The revised policy gains 0.779 percentage points over global in UCI, covering 80 additional observed orders, but covers 80 fewer than local. It improves on the original policy by 25 orders. Conservative selection can explain its behavior without demonstrating that its complexity is worthwhile. Financial costs and a justified business loss function are absent. A broader or budget-specific policy would be a new exploratory experiment; this audit does not tune one on test outcomes. The hindsight choice uses only global/local/hybrid on identical targets for each market/origin/K. It is neither deployable nor a ceiling for other methods.

## Statistical defensibility

All 40 of 40 pooled all-market/non-UK macro bounds are unavailable. The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. Independent 5,000-replicate checks change the selected micro interval endpoints by at most 0.040 percentage points relative to 1,000 replicates; seed 43 gives the same substantive interpretation.

Bonferroni normal bounds use a family of 120 method/budget/population/weighting contrasts per dataset against global. Additional policy, greedy and cross-dataset contrasts remain pointwise exploratory comparisons outside that family. Normal approximations are weak for theLook's few discordant hits, even when total customer support is large. A [0, 0] interval means all observed paired hit differences are zero; it does not prove identical rankings, future equality or practical equivalence. No equivalence margin was specified. Intervals condition on the fitted rankings and omit refitting, selection and temporal-shock uncertainty.

All 40 of 40 pooled all-market/non-UK macro bounds are unavailable. The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. Independent 5,000-replicate checks change the selected micro interval endpoints by at most 0.000 percentage points relative to 1,000 replicates; seed 43 gives the same substantive interpretation.

Bonferroni normal bounds use a family of 120 method/budget/population/weighting contrasts per dataset against global. Additional policy, greedy and cross-dataset contrasts remain pointwise exploratory comparisons outside that family. Normal approximations are weak for theLook's few discordant hits, even when total customer support is large. A [0, 0] interval means all observed paired hit differences are zero; it does not prove identical rankings, future equality or practical equivalence. No equivalence margin was specified. Intervals condition on the fitted rankings and omit refitting, selection and temporal-shock uncertainty.

The paired cluster bootstrap is defensible as conditional uncertainty for recorded customers under exchangeable-cluster assumptions. Unidentified repeat dependence, temporal shocks, sparse discordant outcomes and model-selection uncertainty remain outside it. A confidence interval crossing zero is insufficient evidence, not equivalence. Statistical detectability does not determine commercial value.

## theLook diagnosis

Global popularity covers 5 of 11,199 test orders; local covers 6, hybrid 4, continuous product similarity 7 and local greedy 9. A uniform random ten-product list drawn without replacement from each historical catalog would cover 5.62 orders in expectation (0.050%). Thus near-zero historical-popularity performance is plausible at this scale; these counts provide no convincing evidence of learned product preference.

Historical catalogs grow from 13,369 to 20,879 products. At least one historical product occurs in 56.8%–78.6% of test baskets, so identifier incompatibility or complete product turnover cannot explain the result. Between 49.8% and 72.1% of historical products occur in only one order. Even the most frequent historical product occurs in only 6–8 orders. Repeat customer-product purchasing is almost absent. Raw identifier joins and basket availability times are checked separately against source records.

Hindsight top-ten popularity and hindsight greedy, each restricted to that origin's historical catalog, both cover 84 orders in total (0.750%) using one global list per origin. These are retrospective diagnostics; greedy is not the exact optimum, and the unlimited historical-catalog basket coverage is the actual eligibility ceiling. Category distributions are much more stable, but coverage by three categories is a separate, much coarser task.

The placed-intent sensitivity gives global 0.062% and local 0.040%. The ordering reverses while absolute coverage remains very low. TheLook is best treated as a stress test of sparse synthetic purchasing and a useful secondary analytical environment, not independent commercial validation.

## Unfavorable robustness findings

UCI localization is sensitive to the popularity objective: with distinct-customer popularity, local trails global (42.597% versus 43.269%); with quantity popularity, its advantage is only 0.010 points. The original policy under value popularity falls below global (39.548% versus 41.136%). These are distinct fitted objectives, not errors in the primary distinct-order experiment. Dominant-customer exclusion leaves a smaller pooled local advantage, whereas high-volume filtering preserves a positive one. Tests restricted using future order quantities describe selected target populations and are not deployable filters.

All 39 robustness configurations per dataset and feasible history grids (640 UCI; 1,300 theLook) are verified against canonical initial training counts. Infeasible cells retain reasons. Common-history curves hold market/origin membership fixed; five-size curves are based on a narrower feasible cohort than the three-size display. Seed SD is sample-history variability, not a confidence interval. Global/local greedy and community/neighbor stability are not uniformly positive across campaigns. Three origins do not establish long-term stability.

## Research questions and hypotheses

| Question / hypothesis | Evidence | Assessment | Boundary |
| --- | --- | --- | --- |
| RQ1 / H1 | Market profiles and historical distributions | Supported descriptively in UCI | Retailer/customer mix; no national or cultural inference |
| RQ2 / H2 | Micro/macro, UK/non-UK, no-UK history baseline | Supported in UCI | Equal-market precision unavailable for the full sparse population |
| RQ3 / H3 | Chronological local/global and support groups | Supported in some UCI markets | Gains concentrated; theLook direction changes by period/definition |
| RQ4 / H4 | Common market-origin history cohorts, ten seeds | Partially supported | Hybrid seed variation is lower; accuracy superiority and universal sample thresholds are not established |
| RQ5 / H5 | Communities, cosine and continuous transfer versus local | Not supported for pooled UCI accuracy; theLook inconclusive | Continuous transfer and communities trail local; macro precision unavailable |
| RQ6 / H6 | Historical rules, future reproduction, community stability | Partially supported in UCI | Some historical market differences; theLook has no supported rules and clusters are weak |
| RQ7 / H7 | Three origins, support groups, fixed/adaptive comparisons | Partially supported | Strategy rankings depend on context; no long-term stability or adaptive-policy superiority |
| Greedy objective | Global greedy/global; local greedy/local | Supported for pooled UCI basket coverage | Global greedy macro gain is negative in one origin; little theLook signal |
| Adaptive business value | Original/revised/fixed policies and family regret | Not demonstrated over simple fixed strategies | Revised beats original but loses to local in UCI; no theLook gain |
| Cross-dataset consistency | Separate datasets and placed-intent sensitivity | Not commercial replication | Synthetic near-random item purchasing is a methodological stress test |

The primary question is answered conditionally: supported market differences can improve representation of later baskets, especially outside the dominant market. Actual-volume and equal-market objectives give different magnitudes. Gains concentrate in particular markets/customers; simple local/hybrid and coverage objectives remain essential baselines. Adaptive selection and discrete communities have not earned a general superiority claim.

## Independent implementation and remaining discussion

No separate specification-v3 implementation or attributable matched evaluation was found inside the authorized project directory. The claimed independent numerical agreement is not treated as verified. The method lead should provide original files, cutoffs, candidates and fallback rules before a matched comparison. Agreement would support computational reproducibility on the same UCI records, not independent-data validation. The data lead should discuss EIRE customer concentration and static snapshot metadata; the method lead should confirm the conservative w*g-s policy objective and whether future budget-specific selection merits a separate study.

## Reproducibility and submission assessment

Frozen canonical/configuration/validation/source identities match the current analytical implementation. Presentation and audit scripts do not refit rankings. Existing compatible history checkpoints are retained; no fitting experiment was invalidated by these corrections. The audit scripts, snapshot/timestamp checks, independent secondary-task replay, reports, notebooks, screenshots, manifests and complete project checks provide the current evidence. See [reproducibility](reproducibility.md) for actual completed commands and final test count.

The research is suitable for submission as a qualified observational BI study after these corrections. It should not be submitted with claims of universal localization, validated national preferences, adaptive-policy superiority, practical equivalence or commercial replication. The proposal PDF is historical and remains unchanged. Required academic/AI-use disclosures are retained.
