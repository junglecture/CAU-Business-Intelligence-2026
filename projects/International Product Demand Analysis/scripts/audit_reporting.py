"""Interpret verified audit aggregates in the generated research materials."""
import json

import pandas as pd

from src.artifacts import read_table
from src.common import ROOT, checksum


def audit_table(study, name):
    return read_table(study['directory'], name, study['manifest'])


def check_audit_dependencies(study):
    path = study['directory']/'evaluation_audit.json'
    receipt = json.loads(path.read_text(encoding='utf-8'))
    if receipt.get('status') != 'passed' or not receipt.get('bootstrap_sensitivity_executed'):
        raise ValueError('Complete independent arithmetic and bootstrap checks before generating final reports')
    if receipt['implementation_sha256'] != checksum(ROOT/'scripts/audit_evaluation.py'):
        raise ValueError('Independent audit implementation changed; rerun its checks')
    for name, expected in receipt['input_sha256'].items():
        if checksum(study['directory']/name) != expected:
            raise ValueError(f'Audited input changed: {name}')
    return receipt


def localization_interpretation(study):
    frame = audit_table(study,'audit_gain_concentration')
    local = frame[frame.method == 'local'].set_index('country')
    non_uk = local.loc['non_UK']
    markets = local.drop(index=['ALL','non_UK','United Kingdom'])
    top = markets.nlargest(2,'net_additional_covered_orders')
    eire = local.loc['EIRE']
    without = markets.drop(index='EIRE')
    without_gain = 100*without.net_additional_covered_orders.sum()/without.test_orders.sum()
    positive = int(markets.net_additional_covered_orders.gt(0).sum())
    negative = int(markets.net_additional_covered_orders.lt(0).sum())
    return (f"The non-UK local gain represents {int(non_uk.net_additional_covered_orders)} additional covered orders out of "
        f"{int(non_uk.test_orders):,}. Pooled gains are positive in {positive} non-UK markets and negative in {negative}; many other "
        f"markets share the global fallback. {' and '.join(top.index)} contribute {int(top.net_additional_covered_orders.sum())} "
        f"of the {int(non_uk.net_additional_covered_orders)} net additional hits. This is a concentrated retailer-specific pattern, "
        f"not a uniform national effect. Excluding EIRE leaves a {without_gain:+.2f} percentage-point local gain; excluding "
        f"the largest gain-contributing customer leaves {non_uk.gain_without_top_gain_customer_pp:+.2f} points with predictions fixed.\n\n"
        f"EIRE has {int(eire.test_orders)} test orders from only {int(eire.identified_customers)} identified customers plus anonymous "
        f"orders. One customer accounts for {100*eire.top_customer_order_share:.1f}% of its orders. Its local gain changes from "
        f"{eire.gain_pp:+.2f} to {eire.gain_without_top_gain_customer_pp:+.2f} points when its largest gain-contributing customer is "
        "excluded. This diagnostic was selected after observing outcomes; it is a concentration warning, not a new fitted model or causal estimate.")


def policy_interpretation(study):
    counts = audit_table(study,'audit_policy_contexts')
    selected = counts[counts.policy == 'policy_shrinkage']
    observed = selected[selected.has_test_orders]
    global_count = observed.loc[observed.selected_method == 'global','contexts'].sum()
    empty = selected.loc[~selected.has_test_orders,'contexts'].sum()
    return (f"The decision counts include {int(empty)} contexts without test orders. Among {int(observed.contexts.sum())} "
        f"contexts with observed targets, {int(global_count)} choose global. Policies are selected at K=10 and reused at K=5 and "
        "K=20, so these are budget-transfer sensitivities rather than separately optimized policies. Revised selection considers only "
        "global, local and hybrid popularity; it does not test adaptation over greedy or continuous similarity methods. "
        "The K=10 validation estimate and hybrid tuning share validation data, which can make selection evidence optimistic.\n\n"
        "For m validation customer clusters, w=m/(m+50), raw paired gain g and its cluster-robust standard error s, the evidence-aware "
        "score is w*g - s. The penalty uses the **unshrunk** standard error; it is deliberately more conservative than w*(g-s). "
        "It is not a standard error or confidence bound for the shrunk estimate. The 50-cluster prior, ten-cluster minimum and 0.5-point "
        "margin are operational assumptions, not calibrated significance or financial break-even rules. No thresholds were tuned during this audit.")


def collective_interpretation(study):
    contrasts = audit_table(study,'audit_bootstrap_sensitivity')
    contrasts = contrasts[(contrasts.comparator == 'local') & (contrasts.replicates == 5000) & (contrasts.seed == 42)].set_index('method')
    product, community = contrasts.loc['similarity_product'], contrasts.loc['behavioral']
    return (f"Against local popularity, continuous product similarity changes order-weighted hit rate by {100*product.difference:+.2f} "
        f"percentage points (exploratory 95% paired interval {100*product.lower:+.2f} to {100*product.upper:+.2f}); customer communities "
        f"change it by {100*community.difference:+.2f} points ({100*community.lower:+.2f} to {100*community.upper:+.2f}). "
        "These fixed-prediction 5,000-replicate contrasts were added after outcome inspection. Improving on global alone does not establish "
        "additional value beyond geographic popularity. Equal-market superiority cannot be inferred from the unavailable full-population macro bounds.")


def observed_policy_summary(studies):
    sentences = []
    for study in studies:
        counts = audit_table(study,'audit_policy_contexts')
        counts = counts[counts.policy == 'policy_shrinkage']
        observed = counts[counts.has_test_orders]
        selections = ', '.join(f'{int(row.contexts)} {row.selected_method}' for row in observed.itertuples())
        empty = int(counts.loc[~counts.has_test_orders,'contexts'].sum())
        sentences.append(f"{study['dataset']}: {selections} across {int(observed.contexts.sum())} observed contexts, plus {empty} without test orders.")
    return 'The full decision counts include contexts without test orders. '+' '.join(sentences)


def unfavorable_sensitivity(study):
    frame = study['tables']['robustness']
    selected = frame[(frame.k == 10) & (frame.metric == 'hit_rate') & (frame.cohort_id == 'operational')]
    totals = selected.groupby(['experiment_id','method'])[['numerator','denominator']].sum()
    rates = 100*totals.numerator/totals.denominator
    return (f"UCI localization is sensitive to the popularity objective: with distinct-customer popularity, local trails global "
        f"({rates.loc[('measure_customers','local')]:.3f}% versus {rates.loc[('measure_customers','global')]:.3f}%); "
        f"with quantity popularity, its advantage is only {rates.loc[('measure_quantity','local')]-rates.loc[('measure_quantity','global')]:.3f} points. "
        f"The original policy under value popularity falls below global ({rates.loc[('measure_value','policy')]:.3f}% versus "
        f"{rates.loc[('measure_value','global')]:.3f}%). These are distinct fitted objectives, not errors in the primary distinct-order experiment. "
        "Dominant-customer exclusion leaves a smaller pooled local advantage, whereas high-volume filtering preserves a positive one. "
        "Tests restricted using future order quantities describe selected target populations and are not deployable filters.")


def thelook_interpretation(study):
    diagnostics = audit_table(study,'audit_catalog_diagnostics')
    diagnostics = diagnostics[(diagnostics.country == 'ALL') & (diagnostics.k == 10) &
                              (diagnostics.diagnostic == 'hindsight_top_popularity')]
    counts = audit_table(study,'audit_gain_concentration')
    counts = counts[counts.country == 'ALL'].set_index('method')
    n = int(diagnostics.test_orders.sum())
    random_hits = float((diagnostics.test_orders*diagnostics.uniform_random_expected_hit).sum())
    hindsight = int(diagnostics.covered_orders.sum())
    semantic = study['tables']['semantic_sensitivity']
    semantic = semantic[(semantic.k == 10) & (semantic.metric == 'hit_rate')]
    pooled = semantic.groupby('method')[['numerator','denominator']].sum()
    return (f"Global popularity covers {int(counts.loc['local','global_covered_orders'])} of {n:,} test orders; local covers "
        f"{int(counts.loc['local','covered_orders'])}, hybrid {int(counts.loc['hybrid','covered_orders'])}, continuous product similarity "
        f"{int(counts.loc['similarity_product','covered_orders'])} and local greedy {int(counts.loc['greedy_local','covered_orders'])}. "
        f"A uniform random ten-product list drawn without replacement from each historical catalog would cover {random_hits:.2f} "
        f"orders in expectation ({100*random_hits/n:.3f}%). Thus near-zero historical-popularity performance is plausible at this scale; "
        "these counts provide no convincing evidence of learned product preference.\n\n"
        f"Historical catalogs grow from {int(diagnostics.historical_catalog_size.iloc[0]):,} to "
        f"{int(diagnostics.historical_catalog_size.iloc[-1]):,} products. At least one historical product occurs in "
        f"{100*diagnostics.historical_catalog_ceiling.min():.1f}%–{100*diagnostics.historical_catalog_ceiling.max():.1f}% "
        "of test baskets, so identifier incompatibility or complete product turnover cannot explain the result. "
        f"Between {100*diagnostics.historical_singleton_product_share.min():.1f}% and "
        f"{100*diagnostics.historical_singleton_product_share.max():.1f}% of historical products occur in only one order. "
        f"Even the most frequent historical product occurs in only {int(diagnostics.historical_max_product_orders.min())}–"
        f"{int(diagnostics.historical_max_product_orders.max())} orders. Repeat customer-product purchasing is almost absent. "
        "Raw identifier joins and basket availability times are checked separately against source records.\n\n"
        f"Hindsight top-ten popularity and hindsight greedy, each restricted to that origin's historical catalog, both cover "
        f"{hindsight} orders in total ({100*hindsight/n:.3f}%) using one global list per origin. These are retrospective diagnostics; "
        "greedy is not the exact optimum, and the unlimited historical-catalog basket coverage is the actual eligibility ceiling. "
        "Category distributions are much more stable, but coverage by three categories is a separate, much coarser task.\n\n"
        f"The placed-intent sensitivity gives global {100*pooled.loc['global','numerator']/pooled.loc['global','denominator']:.3f}% "
        f"and local {100*pooled.loc['local','numerator']/pooled.loc['local','denominator']:.3f}%. The ordering reverses while absolute "
        "coverage remains very low. TheLook is best treated as a stress test of sparse synthetic purchasing and a useful secondary "
        "analytical environment, not independent commercial validation.")


def uncertainty_interpretation(study):
    intervals = study['tables']['revision_uncertainty']
    macro = intervals[intervals.aggregation.eq('macro') & intervals.scope.isin(['all','non_UK'])]
    sensitivity = audit_table(study,'audit_bootstrap_sensitivity')
    lo = sensitivity[(sensitivity.seed == 42) & (sensitivity.replicates == 1000) & sensitivity.aggregation.eq('micro')]
    hi = sensitivity[(sensitivity.seed == 42) & (sensitivity.replicates == 5000)]
    paired = lo.merge(hi,on=['method','comparator'],suffixes=('_1000','_5000'))
    change = 100*max((paired.lower_1000-paired.lower_5000).abs().max(),(paired.upper_1000-paired.upper_5000).abs().max())
    family = int(intervals.family_size.iloc[0])
    return (f"All {int(macro.lower.isna().sum())} of {len(macro)} pooled all-market/non-UK macro bounds are unavailable. "
        "The fixed-market bootstrap correctly rejects a replicate when any market is absent, and separately withholds bounds "
        "below 30 clusters in any market. Increasing replicates cannot supply missing market support. Macro point estimates remain descriptive. "
        f"Independent 5,000-replicate checks change the selected micro interval endpoints by at most {change:.3f} percentage points "
        "relative to 1,000 replicates; seed 43 gives the same substantive interpretation.\n\n"
        f"Bonferroni normal bounds use a family of {family} method/budget/population/weighting contrasts per dataset against global. "
        "Additional policy, greedy and cross-dataset contrasts remain pointwise exploratory comparisons outside that family. "
        "Normal approximations are weak for theLook's few discordant hits, even when total customer support is large. A [0, 0] interval "
        "means all observed paired hit differences are zero; it does not prove identical rankings, future equality or practical equivalence. "
        "No equivalence margin was specified. Intervals condition on the fitted rankings and omit refitting, selection and temporal-shock uncertainty.")


def write_audit_report(studies, md):
    u, t = studies
    receipts = [check_audit_dependencies(study) for study in studies]
    matrix = pd.DataFrame([
        ['RQ1 / H1','Market profiles and historical distributions','Supported descriptively in UCI','Retailer/customer mix; no national or cultural inference'],
        ['RQ2 / H2','Micro/macro, UK/non-UK, no-UK history baseline','Supported in UCI','Equal-market precision unavailable for the full sparse population'],
        ['RQ3 / H3','Chronological local/global and support groups','Supported in some UCI markets','Gains concentrated; theLook direction changes by period/definition'],
        ['RQ4 / H4','Common market-origin history cohorts, ten seeds','Partially supported','Hybrid seed variation is lower; accuracy superiority and universal sample thresholds are not established'],
        ['RQ5 / H5','Communities, cosine and continuous transfer versus local','Not supported for pooled UCI accuracy; theLook inconclusive','Continuous transfer and communities trail local; macro precision unavailable'],
        ['RQ6 / H6','Historical rules, future reproduction, community stability','Partially supported in UCI','Some historical market differences; theLook has no supported rules and clusters are weak'],
        ['RQ7 / H7','Three origins, support groups, fixed/adaptive comparisons','Partially supported','Strategy rankings depend on context; no long-term stability or adaptive-policy superiority'],
        ['Greedy objective','Global greedy/global; local greedy/local','Supported for pooled UCI basket coverage','Global greedy macro gain is negative in one origin; little theLook signal'],
        ['Adaptive business value','Original/revised/fixed policies and family regret','Not demonstrated over simple fixed strategies','Revised beats original but loses to local in UCI; no theLook gain'],
        ['Cross-dataset consistency','Separate datasets and placed-intent sensitivity','Not commercial replication','Synthetic near-random item purchasing is a methodological stress test']
    ], columns=['Question / hypothesis','Evidence','Assessment','Boundary'])
    findings = pd.DataFrame([
        ['Minor','Confirmed error','TheLook assortment coverage stayed stale after validation-only contexts were completed','Rebuild product unions and market counts at context completion and publication; hit outcomes unchanged'],
        ['Minor','Confirmed presentation error','Dashboard revision uncertainty ignored the selected K','Filter uncertainty by requested budget and display budget-specific applicability'],
        ['Major','Interpretation gap','Generic hindsight labels could suggest a universal ceiling','Use global/local/hybrid hindsight bound; greedy and continuous methods are outside its action set'],
        ['Major','Insufficient interpretation','theLook near-zero results lacked random and test-informed catalog diagnostics','Add analytical random expectation, catalog ceiling, hindsight popularity/greedy and separate category diagnostics'],
        ['Major','Insufficient interpretation','Decision counts included no-target contexts; concentrated gains and missing macro uncertainty were not explicit','Report observed-context counts, customer/market concentration, unavailable bounds and unfavorable sensitivities'],
        ['Limitation','Research constraint','Static country/category snapshots and unobserved exposure, stock and fulfillment in UCI','Disclose limits; no demonstrated temporal status leakage in delivered TheLook reconstruction'],
        ['Limitation','Policy design','K=10 policy reused across K; restricted action set; unshrunk SE deducted from a shrunk gain','Preserve existing comparisons, explain conservatism and reserve new policy work for exploratory follow-up'],
        ['Limitation','External verification','Independent team-member pipeline not found in the permitted project tree','No matched numerical comparison asserted; request original files and exact protocol from method lead']
    ], columns=['Severity','Type','Finding','Correction or implication'])
    lines = ['# Final evaluation and research audit','',
        'The chronological operational comparisons are computationally consistent with the retained canonical purchases. '
        'No critical error invalidating the main hit-rate results was found. This conclusion is based on source/record checks and independent '
        'arithmetic, rather than test success alone. The evidence supports conditional localization in this retailer; it does not establish '
        'a superior adaptive policy or independent commercial replication.','',
        '## Confirmed findings and scope','',md(findings,20),'',
        'The audit preserves preprocessing and recommendation algorithms, original validation choices, policy thresholds and held-out rankings. '
        'Diagnostics using test products or test customer exclusions are explicitly exploratory. All work is restricted to this project.','',
        '## Chronology and measurement','',
        'UCI raw timestamp inspection covers all 39,516 retained invoices, including excluded source lines. Eighty-two invoices have several '
        'source timestamps, but none crosses any configured boundary. The earliest-timestamp canonical rule therefore does not move a complete '
        'order across an experimental partition in these origins. This empirical check is stronger than checking canonical timestamps alone.','',
        'TheLook source reconstruction counts distinct item IDs as units, ignores final status/returns, and requires every item and order delivery '
        'timestamp. Basket availability is max(order creation, all item creations, all deliveries). Nonphysical synthetic item times are handled '
        'conservatively. Country/category snapshot histories remain unknown, a limitation rather than proven leakage. Repeated customers across '
        'campaigns match the intended repeat-customer deployment; their bootstrap cluster stays linked across origins.','',
        'Initial-training eligibility is frozen before validation. Final fits may update candidate products and support using training plus validation, '
        'but cannot create local/behavioral eligibility through test activity. Similarity donors and association eligibility intentionally use the final '
        'pre-test historical cutoff. These are distinct method contracts, disclosed as differing availability rather than equivalent support.','',
        'Hit rate counts complete baskets with any selected product. Recall averages each basket\'s distinct-product recall; quantity/value coverage '
        'pool recorded units/amounts. Duplicate lines do not inflate binary sets, while separate paid lines contribute units and value. All products '
        'outside historical catalogs remain primary targets. Zero-target outcomes remain undefined. Product coverage is the union of selected products '
        'divided by the historical catalog, not order recall. Category entropy/HHI describe breadth without claiming utility.','',
        'Personalized repeat and novel discovery use identified customers, per-customer recall and per-order hits; novel targets exclude historical '
        'products. Association recovery averages eligible anchors within a basket and then weights baskets equally. These tasks have different '
        'targets from fixed market assortments and cannot be ranked against the primary hit rate. Support=count(pair)/baskets, '
        'confidence=count(pair)/count(anchor), and lift=confidence/penetration(consequent).','',
        '## Independent verification','']
    for study, receipt in zip(studies,receipts):
        lines.append(f"{study['dataset']}: {receipt['metric_rows_checked']:,} hit/recall/quantity/value rows recomputed across all primary "
            f"periods, markets, saved methods and K=5/10/20; {receipt['assortment_coverage_rows_checked']} assortment-coverage rows and "
            f"{receipt['association_rules_checked']} historical rules checked. Individual saved hit/recall values and cluster identifiers match "
            "canonical baskets before uncertainty is recomputed. Oracle maxima, common targets, nonnegative popularity-family regret, all geographic/support "
            "summaries and requested-budget applicability also agree. Full aggregate checks are in `results/"+study['dataset']+"/audit_*.parquet`.")
        lines.append('')
    lines += ['## Localization and market dominance','',localization_interpretation(u),'',collective_interpretation(u),'',
        'The UK order share is computed from canonical orders, not transaction lines. Micro pools numerator/denominator over orders; macro pools '
        'each country across origins before equal weighting. Support bands use initial-training counts, so a country can contribute to different '
        'bands across origins. Restricting non-UK comparisons to at least 50 initial orders strengthens local/hybrid gains but changes the population; '
        'it is not a matched comparison with another implementation.','',
        '## Policy assessment','',policy_interpretation(u),'',policy_interpretation(t),'',
        'The revised policy gains 0.779 percentage points over global in UCI, covering 80 additional observed orders, but covers 80 fewer than local. '
        'It improves on the original policy by 25 orders. Conservative selection can explain its behavior without demonstrating that its complexity '
        'is worthwhile. Financial costs and a justified business loss function are absent. A broader or budget-specific policy would be a new '
        'exploratory experiment; this audit does not tune one on test outcomes. The hindsight choice uses only global/local/hybrid on identical '
        'targets for each market/origin/K. It is neither deployable nor a ceiling for other methods.','',
        '## Statistical defensibility','',uncertainty_interpretation(u),'',uncertainty_interpretation(t),'',
        'The paired cluster bootstrap is defensible as conditional uncertainty for recorded customers under exchangeable-cluster assumptions. '
        'Unidentified repeat dependence, temporal shocks, sparse discordant outcomes and model-selection uncertainty remain outside it. A confidence '
        'interval crossing zero is insufficient evidence, not equivalence. Statistical detectability does not determine commercial value.','',
        '## theLook diagnosis','',thelook_interpretation(t),'',
        '## Unfavorable robustness findings','',
        unfavorable_sensitivity(u),'',
        'All 39 robustness configurations per dataset and feasible history grids (640 UCI; 1,300 theLook) are verified against canonical initial '
        'training counts. Infeasible cells retain reasons. Common-history curves hold market/origin membership fixed; five-size curves are based '
        'on a narrower feasible cohort than the three-size display. Seed SD is sample-history variability, not a confidence interval. Global/local '
        'greedy and community/neighbor stability are not uniformly positive across campaigns. Three origins do not establish long-term stability.','',
        '## Research questions and hypotheses','',md(matrix,20),'',
        'The primary question is answered conditionally: supported market differences can improve representation of later baskets, especially outside '
        'the dominant market. Actual-volume and equal-market objectives give different magnitudes. Gains concentrate in particular markets/customers; '
        'simple local/hybrid and coverage objectives remain essential baselines. Adaptive selection and discrete communities have not earned a '
        'general superiority claim.','',
        '## Independent implementation and remaining discussion','',
        'No separate specification-v3 implementation or attributable matched evaluation was found inside the authorized project directory. '
        'The claimed independent numerical agreement is not treated as verified. The method lead should provide original files, cutoffs, candidates '
        'and fallback rules before a matched comparison. Agreement would support computational reproducibility on the same UCI records, '
        'not independent-data validation. The data lead should discuss EIRE customer concentration and static snapshot metadata; the method '
        'lead should confirm the conservative w*g-s policy objective and whether future budget-specific selection merits a separate study.','',
        '## Reproducibility and submission assessment','',
        'Frozen canonical/configuration/validation/source identities match the current analytical implementation. Presentation and audit scripts '
        'do not refit rankings. Existing compatible history checkpoints are retained; no fitting experiment was invalidated by these corrections. '
        'The audit scripts, snapshot/timestamp checks, independent secondary-task replay, reports, notebooks, screenshots, manifests and complete '
        'project checks provide the current evidence. See [reproducibility](reproducibility.md) for actual completed commands and final test count.','',
        'The research is suitable for submission as a qualified observational BI study after these corrections. It should not be submitted with '
        'claims of universal localization, validated national preferences, adaptive-policy superiority, practical equivalence or commercial replication. '
        'The proposal PDF is historical and remains unchanged. Required academic/AI-use disclosures are retained.']
    (ROOT/'report/evaluation_audit.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
