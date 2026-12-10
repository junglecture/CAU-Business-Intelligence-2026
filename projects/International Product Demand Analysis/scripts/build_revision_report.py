"""Findings-led reports and slides from the two independently verified studies."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.util import Inches,Pt

from src.artifacts import load_manifest,read_table
from src.common import ROOT,checksum,json_write,now,save_table
from scripts.audit_reporting import (check_audit_dependencies, collective_interpretation, localization_interpretation,
    observed_policy_summary, policy_interpretation, thelook_interpretation, uncertainty_interpretation, write_audit_report)

METHODS=['global','global_no_uk','local','hybrid','policy','policy_shrinkage','policy_mean',
         'behavioral','transfer','similarity_product','similarity_category','greedy_global','greedy_local','oracle_hindsight']
LABELS={'global':'Global popularity','global_no_uk':'Global without UK history','local':'Local (with fallback)',
    'hybrid':'Selected hybrid','policy':'Original policy','policy_shrinkage':'Evidence-aware policy',
    'policy_mean':'Shrunk mean sensitivity','behavioral':'Customer communities','transfer':'Cosine transfer',
    'similarity_product':'Continuous product similarity','similarity_category':'Category similarity',
    'greedy_global':'Global greedy coverage','greedy_local':'Local greedy coverage',
    'oracle_hindsight':'Global/local/hybrid hindsight bound (unattainable)'}


def md(frame,max_rows=40):
    if frame.empty:
        return 'No eligible observations or supported estimates are available.'
    def format_cell(v):
        if isinstance(v,(float,np.floating)):
            return 'undefined' if not np.isfinite(v) else f'{v:.3f}'
        return str(v).replace('|','/').replace('\n',' ')
    lines=['| '+' | '.join(map(str,frame.columns))+' |','| '+' | '.join(['---']*len(frame.columns))+' |']
    lines += ['| '+' | '.join(format_cell(v) for v in row)+' |' for row in frame.head(max_rows).itertuples(index=False,name=None)]
    if len(frame)>max_rows:
        lines.append(f'\nFirst {max_rows} of {len(frame):,} rows; complete tables remain in the dataset results directory.')
    return '\n'.join(lines)


def read_study(dataset):
    directory=ROOT/'results'/dataset
    manifest=load_manifest(directory,expected_dataset=dataset)
    required=['revision_summary','revision_period_summary','revision_uncertainty','policy_decisions',
              'policy_evidence','strategy_availability','policy_regret','method_runtime','cold_start',
              'community_diagnostics','association_evaluation','association_stability','similarity_stability',
              'personalized_evaluation','history_gain_summary','robustness','selection','policy_comparisons',
              'budget_availability','availability_coverage']
    required.append('history_common_curves')
    required.append('association_operational')
    required.append('greedy_comparisons')
    tables={name:read_table(directory,name,manifest) for name in required}
    for name in ['duplicate_sensitivity','semantic_sensitivity','assortment_diversity']:
        tables[name]=read_table(directory,name,manifest)
    quality=json.loads((directory/'data_quality.json').read_text(encoding='utf-8'))
    summary=json.loads((directory/'global_summary.json').read_text(encoding='utf-8'))
    study={'dataset':dataset,'directory':directory,'manifest':manifest,'tables':tables,'quality':quality,'summary':summary}
    check_audit_dependencies(study)
    return study


def value(study,method,scope='all',aggregation='micro',k=10,metric='hit_rate'):
    rows=study['tables']['revision_summary']
    selected=rows[(rows.method==method)&(rows.scope==scope)&(rows.aggregation==aggregation)&(rows.k==k)&(rows.metric==metric)]
    return float(selected.value.iloc[0]) if len(selected) else np.nan


def headline(study):
    summary=study['tables']['revision_summary']
    selected=summary[(summary.k==10)&(summary.metric=='hit_rate')&(summary.scope=='all')]
    output=selected.pivot(index='method',columns='aggregation',values='value').reindex(METHODS)
    output=(100*output).rename(columns={'micro':'Order-weighted %','macro':'Equal-market %'})
    output.index=output.index.map(LABELS)
    return output.reset_index(names='Strategy')


def effect(study,method,scope='all',aggregation='micro'):
    rows=study['tables']['revision_uncertainty']
    selected=rows[(rows.method==method)&(rows.scope==scope)&(rows.aggregation==aggregation)&(rows.k==10)]
    if not len(selected):
        return 'uncertainty unavailable'
    row=selected.iloc[0]
    if not np.isfinite(row.lower) or not np.isfinite(row.upper):
        return f"{100*row.difference:+.2f} percentage points (confidence bounds unavailable)"
    return f"{100*row.difference:+.2f} percentage points (pointwise 95% paired interval {100*row.lower:+.2f} to {100*row.upper:+.2f})"


def policy_effect(study,comparator,aggregation='micro'):
    rows=study['tables']['policy_comparisons']
    row=rows[(rows.comparator==comparator)&(rows.scope=='all')&(rows.aggregation==aggregation)].iloc[0]
    return f"{100*row.difference:+.2f} percentage points (pointwise 95% paired interval {100*row.lower:+.2f} to {100*row.upper:+.2f})"


def greedy_effect(study):
    rows=study['tables']['greedy_comparisons']
    row=rows[(rows.method=='greedy_local')&(rows.comparator=='local')&(rows.scope=='all')&(rows.aggregation=='micro')].iloc[0]
    return f"{100*row.difference:+.2f} percentage points (pointwise 95% paired interval {100*row.lower:+.2f} to {100*row.upper:+.2f})"


def dataset_report(study,output):
    dataset=study['dataset']
    q=study['quality']
    text=f'''# {"UCI Online Retail II" if dataset=="uci" else "TheLook synthetic eCommerce"}: dataset findings

This study evaluates fixed featured products on later baskets. It does not estimate incremental sales. {"TheLook is synthetic, not independent real-commerce replication." if dataset=="thelook" else "The retailer is historical and UK-dominated; national preferences cannot be inferred."}

The canonical population has {q['canonical_lines']:,} item lines, {q['orders']:,} orders, {q['customers']:,} identified customers and {q['products']:,} products. Preprocessing and the exact source are recorded in the dataset quality/provenance files.

## Main outcomes

All operational strategies share target baskets and candidates. Percentages below pool each market across periods before equal-market weighting. Local and collective methods retain disclosed fallbacks.

{md(headline(study))}

The evidence-aware policy's order-weighted difference from global is {effect(study,'policy_shrinkage')}. Global greedy coverage differs by {effect(study,'greedy_global')}; continuous product transfer differs by {effect(study,'similarity_product')}. Read these alongside simultaneous exploratory bounds and period-specific results in the technical appendix.

## Decision interpretation

Local popularity can represent minority-market demand that a volume-weighted global list misses, but its reliability depends on available history. The original policy demands pooled and monthly validation support; the revised policy instead shrinks a paired local advantage and penalizes its uncertainty. A changed policy frequency alone does not establish better decisions. The hindsight bound uses future outcomes and cannot be deployed.

Greedy selection addresses overlap among featured products rather than localization itself. A larger historical marginal gain does not guarantee later improvement. Related-market methods use collective purchasing distributions; customer communities are separate descriptive fits and weak separation does not establish natural segments.

## Audit interpretation

{thelook_interpretation(study) if dataset=='thelook' else localization_interpretation(study)}

{policy_interpretation(study)}

{uncertainty_interpretation(study)}

## Limits

{q.get('purchase_definition',q.get('duplicate_policy','See the dataset quality report.'))}

These outcomes are observational basket representation, not profit, conversion, culture or influence. See the [combined report](../report.md) for TheLook, or `report/report.md` from the project root for UCI, and `technical_appendix.md` for complete comparison tables.
'''
    output.mkdir(parents=True,exist_ok=True)
    (output/'report.md').write_text(text,encoding='utf-8',newline='\n')


def appendix(study,output):
    tables=study['tables']
    names=['revision_period_summary','revision_uncertainty','policy_decisions','policy_evidence',
           'strategy_availability','policy_regret','method_runtime','cold_start','community_diagnostics',
           'association_evaluation','association_stability','similarity_stability','personalized_evaluation',
           'duplicate_sensitivity','semantic_sensitivity','history_gain_summary','policy_comparisons',
           'budget_availability','availability_coverage','history_common_curves','association_operational','greedy_comparisons',
           'assortment_diversity']
    lines=[f"# Technical appendix: {study['dataset']}",'',
        'All tables derive from this dataset only. Undefined values are not zeros. Filters below select representative displays; full artifacts retain all rows.',
        '', 'Source manifest SHA-256: `'+checksum(study['directory']/'manifest.json')+'`.',
        '', 'Paired intervals are pointwise percentile bootstrap bounds. Simultaneous bounds use a Bonferroni normal approximation over the 120 global-baseline method/budget/population/weighting contrasts in revision_uncertainty per dataset. Other contrasts are pointwise exploratory analyses outside this family. Sparse discordant theLook outcomes weaken normal approximations.',
        '', uncertainty_interpretation(study), '', policy_interpretation(study),
        '', 'Requested-budget applicability is in budget_availability. strategy_availability is a legacy stored-ranking diagnostic; its flag does not establish a completely filled, fallback-free requested assortment.',
        '', '[Full research audit and hypothesis assessment](../evaluation_audit.md)' if study['dataset']=='thelook' else '[Full research audit and hypothesis assessment](evaluation_audit.md)']
    for name in names:
        frame=tables[name]
        if name=='revision_period_summary':
            frame=frame[(frame.k==10)&(frame.metric=='hit_rate')&(frame.scope.isin(['all','non_UK','UK']))]
        elif name=='revision_uncertainty':
            frame=frame[(frame.k==10)&(frame.scope=='all')]
        elif name=='policy_regret':
            frame=frame[frame.k==10][['origin_id','country','method','value','oracle_value','regret_pp']]
        elif name in ['history_gain_summary','duplicate_sensitivity','semantic_sensitivity'] and len(frame):
            frame=frame[(frame.k==10)&(frame.metric=='hit_rate')]
        lines.extend(['',f'## {name.replace("_"," ").capitalize()}','',md(frame,60)])
    for name in ['audit_catalog_diagnostics','audit_category_diagnostics','audit_gain_concentration',
                 'audit_policy_contexts','audit_bootstrap_sensitivity','assortment_coverage_corrections']:
        frame=read_table(study['directory'],name,study['manifest'])
        if len(frame):
            if name=='audit_catalog_diagnostics':
                frame=frame[frame.country.eq('ALL')&frame.k.eq(10)]
            elif name=='audit_category_diagnostics':
                frame=frame[frame.country.eq('ALL')]
            elif name=='audit_gain_concentration':
                frame=frame[frame.country.isin(['ALL','non_UK','EIRE'])]
            lines.extend(['',f'## {name.replace("_"," ").capitalize()}','',md(frame,60)])
    (output/'technical_appendix.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


def figures(studies):
    directory=ROOT/'report/figures'
    directory.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(13,5),layout='constrained')
    selected=['global','local','hybrid','policy','policy_shrinkage','greedy_global','greedy_local','similarity_product']
    for ax,study in zip(axes,studies):
        x=np.arange(len(selected))
        ax.bar(x-.18,[100*value(study,m,aggregation='micro') for m in selected],.36,label='Orders')
        ax.bar(x+.18,[100*value(study,m,aggregation='macro') for m in selected],.36,label='Equal markets')
        ax.set_xticks(x,[LABELS[m] for m in selected],rotation=65,ha='right',fontsize=8)
        ax.set_ylabel('Held-out basket hit rate@10 (%)')
        ax.set_title(study['dataset'].upper()+(' (synthetic)' if study['dataset']=='thelook' else ''))
        ax.legend()
    fig.savefig(directory/'revised_comparison.png',dpi=160)
    plt.close(fig)


def combined(studies):
    u,t=studies
    rows=[]
    for study in studies:
        q=study['quality']
        rows.append({'Dataset':study['dataset'],'Lines':q['canonical_lines'],'Orders':q['orders'],
                     'Customers':q['customers'],'Products':q['products'],'Markets':q['countries']})
    differences=[]
    for scope in ['all','non_UK','UK']:
        for aggregation in ['micro','macro']:
            differences.append({'Population':scope,'Weighting':aggregation,
                'Global %':100*value(u,'global',scope,aggregation),
                'Local gain pp':100*(value(u,'local',scope,aggregation)-value(u,'global',scope,aggregation)),
                'Hybrid gain pp':100*(value(u,'hybrid',scope,aggregation)-value(u,'global',scope,aggregation)),
                'Non-UK global gain pp':100*(value(u,'global_no_uk',scope,aggregation)-value(u,'global',scope,aggregation))})
    decisions=[]
    for study in studies:
        original=study['tables']['selection']
        original=original[original.experiment_id=='primary']
        newer=study['tables']['policy_decisions']
        for policy,frame in [('Original policy',original),('Evidence-aware',newer[newer.policy=='policy_shrinkage']),('Shrunk mean',newer[newer.policy=='policy_mean'])]:
            for method,count in frame.selected_method.value_counts().items():
                decisions.append({'Dataset':study['dataset'],'Policy':policy,'Selected strategy':method,'Decisions':count})
    community=[]
    for study in studies:
        frame=study['tables']['community_diagnostics']
        if len(frame) and 'selected' in frame:
            frame=frame[frame.selected.fillna(False)]
            for r in frame.itertuples():
                community.append({'Dataset':study['dataset'],'Origin':r.origin_id,'k':r.k,
                    'Silhouette':r.silhouette,'Mean seed ARI':getattr(r,'stability_ari_mean',np.nan)})
    period=[]
    for study in studies:
        frame=study['tables']['revision_period_summary']
        frame=frame[(frame.k==10)&(frame.metric=='hit_rate')&(frame.scope=='all')&(frame.aggregation=='macro')]
        for oid,g in frame.groupby('origin_id'):
            scores=g.set_index('method').value
            period.append({'Dataset':study['dataset'],'Origin':oid,'Global %':100*scores['global'],
                'Local gain pp':100*(scores['local']-scores['global']),
                'Evidence-aware gain pp':100*(scores['policy_shrinkage']-scores['global']),
                'Global greedy gain pp':100*(scores['greedy_global']-scores['global'])})
    history_rows=[]
    stability=[]
    for study in studies:
        curves=study['tables']['history_common_curves']
        if len(curves):
            comparison=curves[curves.grid_span.eq('50,100,200')].pivot(
                index='n',columns='method',values='mean_seed_std_pp')
            if {'local','hybrid'}<=set(comparison):
                comparison=comparison[['local','hybrid']].dropna()
                if len(comparison):
                    lower=int(comparison.hybrid.lt(comparison.local).sum())
                    stability.append(f"{study['dataset']}: hybrid has lower mean seed standard deviation than local in {lower} of {len(comparison)} shared sizes")
            selected=curves[curves.grid_span.eq('50,100,200')&curves.n.isin([50,200])]
            for r in selected.itertuples():
                history_rows.append({'Dataset':study['dataset'],'Retained orders':int(r.n),'Strategy':r.method,
                    'Mean gain pp':r.mean_gain_pp,'Mean seed SD pp':r.mean_seed_std_pp,
                    'Defined market-origin units':r.defined_units})
    text=f'''# When should international assortments be localized?

International Product Demand Analysis · Business Intelligence, Chung-Ang University · December 2026

## The merchandising problem

A manager has ten featured-product slots for each online market. A global bestseller list is easy to maintain, but a large market may dominate it. Local rankings can reflect different purchasing patterns, while small histories can produce unstable choices. The question is **under what conditions adapting featured assortments to a market outperforms a global strategy**.

Our BI system connects descriptive demand, collective purchasing patterns and chronological evaluation to an explainable assortment planner. It shows the chosen products, earlier evidence and fallback reason, and lets a manager compare global, local and hybrid lists. The objective is representation of observed baskets, not a forecast of additional sales.

## Data and information boundaries

{md(pd.DataFrame(rows))}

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

{md(headline(u))}

The evidence-aware policy differs from global by {effect(u,'policy_shrinkage')}. The original policy differs by {effect(u,'policy')}. Always-local and hybrid results remain essential checks: a more elaborate decision rule is useful only if its choices improve the intended market objective, rather than merely changing selection frequencies.

Relative to the original policy, the revised policy changes order-weighted coverage by {policy_effect(u,'policy')}; relative to always-local it changes coverage by {policy_effect(u,'local')}. These paired contrasts make the cost of conservatism visible rather than treating a positive global-baseline gain as proof that adaptation is best.

### TheLook: synthetic delivered baskets

{md(headline(t))}

The evidence-aware policy differs from global by {effect(t,'policy_shrinkage')}. Continuous product similarity differs by {effect(t,'similarity_product')}. Sparse, largely small baskets and synthetic purchasing generation can limit what collective models learn. These outcomes test the workflow under another structure; they do not confirm or refute real national purchasing preferences.

TheLook's revised policy retains global for every evaluated market-origin decision and provides no improvement over that fixed strategy. Absolute hit counts are very small: a few additional covered baskets can create large relative changes. Interpret absolute effects, support and intervals rather than claiming commercial success from a relative percentage.

![Comparison of order-weighted and equal-market outcomes](figures/revised_comparison.png)

{thelook_interpretation(t).split(chr(10)+chr(10))[0]}

{thelook_interpretation(t).split(chr(10)+chr(10))[-1]}

## Does UK dominance change the conclusion?

{md(pd.DataFrame(differences))}

{localization_interpretation(u)}

Compare the local/hybrid gains across all orders, non-UK orders and equal-market weighting before recommending a universal localization policy. The separate non-UK-trained global baseline tests dominant-market influence without changing the test population. Macro outcomes emphasize smaller markets; they can also be sensitive to sparse markets and therefore belong alongside support groups and uncertainty. No test demand was artificially balanced.

In UCI's 200–999 historical-order band, hybrid hit rate is {100*value(u,'hybrid','support: 200–999'):.2f}% versus global's {100*value(u,'global','support: 200–999'):.2f}%. Below 50 orders, unsupported local methods share the global fallback. The 1000+ band is dominated by the UK, where global demand already closely represents the market. These bands describe different markets and cannot establish a causal minimum number of orders.

## Why do the policies make different choices?

{md(pd.DataFrame(decisions))}

The original policy can fall back even when pooled validation gains are positive because its monthly minimum and stability conditions are not met. The revised policy replaces hard monthly agreement with shrinkage and a paired uncertainty penalty, while still rejecting unsupported local methods. The mean-only comparison separates uncertainty conservatism from shrinkage itself. Neither higher localization frequency nor a lower hindsight gap establishes future commercial value. Market-level evidence, support bands and policy regret are provided in the technical appendices.

{observed_policy_summary(studies)} Revised policy selection at K=10 is reused at K=5 and K=20 and only considers global/local/hybrid. Therefore the experiment does not establish the best budget-specific policy or adaptation over greedy and continuous methods. The revised policy's improvement over the original does not justify its complexity against always-local.

## Are collective relationships useful?

{md(pd.DataFrame(community))}

{collective_interpretation(u)}

Silhouette and seed ARI describe different properties: separation and reproducibility. Weak values do not support claims of natural customer segments. Continuous market similarity avoids imposing discrete clusters, but related markets need not improve the featured list. Its UCI order-weighted difference is {effect(u,'similarity_product')}; TheLook's is {effect(t,'similarity_product')}. Category-level transfer, cosine transfer and global baselines remain visible even when they outperform the newer method.

Association evaluation uses historical rules to hide and recover other items in later baskets. Minimum pair counts and underlying support accompany lift; rare high-lift rules are not commercial proof. Future reproduction and neighbor stability are reported by period. Where the catalog and basket sparsity prevent supported rules, popularity fills and their frequency are recorded rather than creating patterns.

## Does choosing for basket coverage help?

Global greedy selection differs from global popularity by {effect(u,'greedy_global')} in UCI and {effect(t,'greedy_global')} in TheLook. The greedy objective rewards newly covered baskets, so it avoids spending several slots on products bought together by the same orders. This is a distinct assortment objective, not evidence that localization itself works. All configured budgets, recall/quantity/value coverage, product coverage, historical marginal gains, paired intervals and measured prediction costs remain in the result tables. The procedure is a heuristic for historical coverage and does not guarantee an optimal future assortment.

Local greedy selection differs from local popularity by {greedy_effect(u)} in UCI and {greedy_effect(t)} in TheLook. This comparison holds the local context fixed. The full descriptive data have mean distinct basket sizes of {u['summary']['average_basket_size']:.2f} and {t['summary']['average_basket_size']:.2f}, respectively. With little overlap among popular products in TheLook's sparse baskets, global greedy has less opportunity to improve over ranking by frequency. This structural difference helps explain why a coverage objective need not help equally in the two datasets.

## Stability, sparse markets and sensitivity

{md(pd.DataFrame(period))}

UCI's equal-market local gain is positive in {sum(r['Local gain pp']>0 for r in period if r['Dataset']=='uci')} of three periods; its global greedy gain is positive in {sum(r['Global greedy gain pp']>0 for r in period if r['Dataset']=='uci')}. TheLook's local gain is positive in {sum(r['Local gain pp']>0 for r in period if r['Dataset']=='thelook')} of three periods. This supports a more consistent localization pattern within UCI than in the supplied synthetic snapshot, while showing that the greedy result does not repeat in every UCI campaign.

Period-specific gains show whether a pooled result repeats or depends on one campaign. Three periods remain too few to establish long-term stability. All target markets are included operationally; unsupported local/behavioral strategies fall back explicitly. A wholly unseen market has no behavioral representation and uses global evidence. A fully hidden-country sensitivity removes all of its orders and exclusive historical products. Direct applicability is reported separately from fallback performance, without granting restrictive methods an easier target cohort.

The complete local-history grids retain five sizes and ten seeds. Sampling variation is summarized separately from bootstrap uncertainty. Recency catalogs, alternate demand measures, customer identification, support thresholds and dominant-order/customer removal test other assumptions. The duplicate sensitivity retains every identical paid UCI line. Binary basket sets and their association statistics are invariant when the order universe is unchanged; quantity/value weighting can change and is evaluated separately. Repetition alone cannot establish whether a source row was genuine or accidental.

The following controlled-history comparison holds market/origin composition fixed across 50, 100 and 200 orders. Mean seed standard deviation measures sensitivity to the retained historical sample, not a confidence interval. Full five-size common cohorts and the exact included markets appear in the appendix; only markets feasible at every displayed size contribute.

{md(pd.DataFrame(history_rows))}

{'; '.join(stability) if stability else 'No shared-size seed-variation comparison is defined.'}. This addresses H4 as sensitivity to retained history within the fixed cohort, rather than a universal sample-size threshold or a guarantee of better future coverage.

## Implications and limits

{uncertainty_interpretation(u).split(chr(10)+chr(10))[0]}

TheLook's identical observed hit differences can produce [0, 0] intervals. This does not establish future or practical equivalence. Its sparse discordant hits also weaken normal approximations despite a large total customer count. Additional pointwise policy/greedy contrasts are outside the 120-comparison simultaneous family per dataset.

Use a global assortment when local history is absent, method eligibility is not met, or paired validation does not justify a practical change. Consider local or hybrid lists when supported purchasing differences persist and validate better on the market objective. A manager focused on representing distinct baskets should also compare greedy coverage, independently of whether the list is global or localized. Similarity and communities deserve adoption only when they improve later outcomes, not because their visualizations appear convincing.

Pointwise intervals use 1,000 paired customer-cluster bootstrap replicates; customers remain linked across origins, and anonymous orders are singletons. Simultaneous normal-approximation family bounds in the appendix help qualify exploratory comparisons. Low-support intervals, unobserved dependence among anonymous purchases and only three campaigns limit precision. Confidence within these recorded populations is distinct from uncertainty about another retailer. Country/category snapshot histories, exposure, inventory and merchandising interventions are unavailable. Recorded value is neither profit nor incremental revenue.

The answer to the main question is conditional: localization is useful when sufficiently supported historical market differences translate into later basket representation. Global evidence remains a defensible fallback under weak information. The relative gains must be assessed under both actual order volume and equal-market objectives, and adaptation, clustering or transfer must earn their complexity against fixed baselines. The supplied synthetic experiment broadens methodological inspection but cannot establish external commercial validity.

## Evidence and reproducibility

Full tables: [UCI appendix](technical_appendix.md), [TheLook appendix](thelook/technical_appendix.md). The [final research audit](evaluation_audit.md) maps every question/hypothesis to evidence and records corrections and limitations. Methods: [declared revision protocol](revision_methodology.md). Execution and tests: [reproducibility](reproducibility.md). Source fingerprints, exact dates, exclusions, complete grids and independent arithmetic checks remain in `results/<dataset>/`. The README gives complete acquisition, execution and app commands.
'''
    (ROOT/'report/report.md').write_text(text,encoding='utf-8',newline='\n')
    return decisions,period


def slides(studies,decisions,period):
    ppt=Presentation()
    ppt.slide_width=Inches(13.333)
    ppt.slide_height=Inches(7.5)
    def add(title,lines):
        slide=ppt.slides.add_slide(ppt.slide_layouts[1])
        slide.shapes.title.text=title
        frame=slide.placeholders[1].text_frame
        frame.clear()
        for i,line in enumerate(lines):
            p=frame.paragraphs[0] if i==0 else frame.add_paragraph()
            p.text=str(line)
            p.font.size=Pt(22)
        return slide
    add('When should assortments be localized?',[
        'Ten featured slots per market: represent later baskets using earlier evidence.',
        'Compare global, local, hybrid, adaptive and collective purchasing approaches.',
        'UCI historical commerce; TheLook synthetic supplementary experiment.'])
    add('Information before the campaign',[
        'Complete chronological baskets; historical catalogs and validation-only decisions.',
        'TheLook: gross delivered demand at the last observable item/delivery time.',
        'Final status and future returns do not select historical purchases.',
        'No sales-uplift, inventory or cultural-preference claim.'])
    for study in studies:
        add(study['dataset'].upper()+': actual held-out hit rate@10',[
            f"{LABELS[m]}: orders {100*value(study,m):.2f}%; equal markets {100*value(study,m,aggregation='macro'):.2f}%"
            for m in ['global','local','hybrid','policy','policy_shrinkage']])
    add('UK imbalance changes the management question',[
        f"UCI local gain, all orders: {100*(value(studies[0],'local')-value(studies[0],'global')):+.2f} pp",
        f"UCI local gain, non-UK orders: {100*(value(studies[0],'local','non_UK')-value(studies[0],'global','non_UK')):+.2f} pp",
        f"UCI local gain, equal markets: {100*(value(studies[0],'local',aggregation='macro')-value(studies[0],'global',aggregation='macro')):+.2f} pp",
        'The separate global-without-UK baseline preserves actual test demand.'])
    add('Adaptive policy: evidence rather than desired frequency',[
        'Original: minimum validation/month support plus gains in both months.',
        'Revised: paired gain, shrinkage, uncertainty penalty and practical margin.',
        'Compare fixed strategies and hindsight regret; retain negative results.',
        'Selection at K=10 transfers to K=5/20; only global/local/hybrid are actions.',
        'The global/local/hybrid hindsight bound is unattainable; other methods can exceed it.'])
    add('Collective behavior and coverage',[
        'Customer communities: report separation and seed stability honestly.',
        'Continuous donors: normalized product/category demand, historical inputs only.',
        f"UCI global greedy difference: {effect(studies[0],'greedy_global')}",
        f"TheLook global greedy difference: {effect(studies[1],'greedy_global')}"])
    slide=add('Weighting and assortment objectives',[])
    slide.shapes.add_picture(str(ROOT/'report/figures/revised_comparison.png'),Inches(.7),Inches(1.4),width=Inches(11.8))
    add('Sparse markets and uncertainty',[
        'All target markets remain in operational comparisons; label every fallback.',
        'Fully hidden-country and complete ten-seed history grids test support limits.',
        'Paired customer bootstrap; period consistency and practical magnitude.',
        'Full all-market/non-UK macro confidence bounds are unavailable.',
        'Many comparisons are exploratory; synthetic results do not prove generalization.'])
    add('theLook: a sparse synthetic stress test',[
        thelook_interpretation(studies[1]).split('\n\n')[0],
        'Historical-catalog overlap is substantial; product frequencies and repeat purchases are extremely sparse.',
        'Hindsight popularity/greedy are diagnostics; stable categories define a separate task.'])
    add('Manager workflow and conclusion',[
        'Select dataset, market, campaign and slots; inspect recommendation and evidence.',
        'Compare global/local/hybrid; export the exact displayed products.',
        'Localize when supported differences improve later basket representation.',
        'Use global evidence when support or validated advantage is insufficient.'])
    ppt.save(ROOT/'report/results_presentation.pptx')


def cross_dataset(studies):
    """Independent-cluster contrast of within-dataset effects, not replication."""
    from scipy.stats import norm
    rows=[]
    for method in ['local','hybrid','policy_shrinkage','greedy_global','similarity_product']:
        estimates=[]
        for study in studies:
            u=study['tables']['revision_uncertainty']
            row=u[(u.method==method)&(u.scope=='all')&(u.aggregation=='micro')&(u.k==10)].iloc[0]
            estimates.append(row)
        a,b=estimates
        delta=b.difference-a.difference
        se=np.sqrt(a.cluster_robust_se**2+b.cluster_robust_se**2)
        rows.append({'method':method,'uci_gain':a.difference,'thelook_gain':b.difference,
            'thelook_minus_uci_gain':delta,'normal_lower':delta-norm.ppf(.975)*se,
            'normal_upper':delta+norm.ppf(.975)*se,
            'interpretation':'Independent dataset clusters; different gross-demand definitions and synthetic generation, not commercial replication.'})
    save_table(ROOT/'report/cross_dataset_effects.parquet',rows)


def main():
    studies=[read_study(d) for d in ['uci','thelook']]
    for study in studies:
        output=ROOT/'report' if study['dataset']=='uci' else ROOT/'report/thelook'
        dataset_report(study,output)
        appendix(study,output)
    figures(studies)
    decisions,period=combined(studies)
    write_audit_report(studies,md)
    slides(studies,decisions,period)
    cross_dataset(studies)
    json_write(ROOT/'report/revision_materials.json',{'generated_at':now(),
        'datasets':{study['dataset']:{'manifest_sha256':checksum(study['directory']/'manifest.json'),
            'source_checksum':study['manifest']['source_checksum']} for study in studies},
        'report_sha256':checksum(ROOT/'report/report.md'),'slides_sha256':checksum(ROOT/'report/results_presentation.pptx')})
    print('Combined report, dataset appendices, figures, slides and contrasts generated from verified actual results.')


if __name__=='__main__':
    main()
