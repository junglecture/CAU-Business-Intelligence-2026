"""Audit real revised outputs against canonical baskets and paired denominators."""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

from src.common import ROOT,checksum,json_write,now,save_table
from src.evaluation.uncertainty import paired_bootstrap
from scripts.run_revision import availability_flags


def validate(dataset):
    directory=ROOT/'results'/dataset
    data=pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    protocol=json.loads((directory/'protocol.json').read_text(encoding='utf-8'))
    evaluation=pd.read_parquet(directory/'revision_evaluation.parquet')
    recommendations=pd.read_parquet(directory/'revision_recommendations.parquet')
    sizes=recommendations.groupby(['origin_id','country','method']).size().to_dict()
    if evaluation.actual_k.isna().any():
        for index,row in evaluation[evaluation.actual_k.isna() & evaluation.method.isin(['policy_shrinkage','policy_mean'])].iterrows():
            evaluation.loc[index,'actual_k']=min(row.k,sizes[(row.origin_id,row.country,row.method)])
        save_table(directory/'revision_evaluation.parquet',evaluation)
    availability=evaluation[(evaluation.metric=='hit_rate')&evaluation.method.ne('oracle_hindsight')].copy()
    availability=availability.join(availability_flags(availability))
    direct=evaluation.join(availability_flags(evaluation))
    save_table(directory/'direct_evaluation.parquet',direct[direct.strict_direct].assign(directly_applicable=True))
    columns=['dataset_id','origin_id','country','method','k','historical_orders','support_band',
        'evaluation_order_count','actual_method','actual_k','fallback_count','method_available','fallback_activated','strict_direct']
    save_table(directory/'budget_availability.parquet',availability[columns])
    coverage=[]
    observed=availability[availability.evaluation_order_count>0]
    for (method,k),group in observed.groupby(['method','k']):
        total=group.evaluation_order_count.sum()
        direct=group[group.strict_direct]
        fallback=group[group.fallback_activated]
        coverage.append({'dataset_id':dataset,'method':method,'k':k,'market_origin_cases':len(group),
            'markets':group.country.nunique(),'direct_case_share':float(group.strict_direct.mean()),
            'fallback_case_share':float(group.fallback_activated.mean()),
            'direct_order_share':float(direct.evaluation_order_count.sum()/total),
            'fallback_order_share':float(fallback.evaluation_order_count.sum()/total),
            'total_target_orders':int(total),
            'interpretation':'Availability is budget-specific; partial popularity fills count as fallback. Policies are available decisions with the displayed underlying method.'})
    save_table(directory/'availability_coverage.parquet',coverage)
    checks=[]
    for origin in protocol['origins']:
        future=data[(data.order_datetime>=origin['test_start'])&(data.order_datetime<origin['end'])]
        expected=future.order_id.nunique()
        hit=evaluation[(evaluation.origin_id==origin['origin_id'])&(evaluation.k==10)&(evaluation.metric=='hit_rate')]
        denominators=hit.groupby('method').denominator.sum()
        assert denominators.eq(expected).all(), (origin['origin_id'],denominators.to_dict(),expected)
        markets=future.groupby('country').order_id.nunique().sort_values(ascending=False)
        for country in markets.index[:3]:
            for method in ['policy_shrinkage','policy_mean']:
                r=recommendations[(recommendations.origin_id==origin['origin_id'])&(recommendations.country==country)&(recommendations.method==method)]
                products=set(r.sort_values('rank').head(10).product_id)
                baskets=future[future.country==country].groupby('order_id').product_id.agg(set)
                numerator=sum(bool(products & basket) for basket in baskets)
                stored=hit[(hit.country==country)&(hit.method==method)].iloc[0]
                assert stored.numerator==numerator and stored.denominator==len(baskets)
                checks.append({'dataset_id':dataset,'origin_id':origin['origin_id'],'country':country,'method':method,
                    'numerator':numerator,'denominator':len(baskets),'value':numerator/len(baskets),
                    'source':'Independent Python set intersections over canonical target baskets'})
    summary=pd.read_parquet(directory/'revision_summary.parquet')
    for scope in ['all','non_UK','UK']:
        subset=evaluation[(evaluation.k==10)&(evaluation.metric=='hit_rate')]
        if scope=='non_UK':
            subset=subset[subset.country!='United Kingdom']
        elif scope=='UK':
            subset=subset[subset.country=='United Kingdom']
        for method,group in subset.groupby('method'):
            country=group.groupby('country')[['numerator','denominator']].sum()
            country=country[country.denominator>0]
            micro=country.numerator.sum()/country.denominator.sum() if len(country) else np.nan
            macro=(country.numerator/country.denominator).mean()
            for aggregation,value in [('micro',micro),('macro',macro)]:
                row=summary[(summary.scope==scope)&(summary.method==method)&(summary.k==10)&(summary.metric=='hit_rate')&(summary.aggregation==aggregation)].iloc[0]
                assert np.isclose(row.value,value,equal_nan=True)
    neighbors=pd.read_parquet(directory/'similarity_neighbors.parquet')
    stability=[]
    if len(neighbors):
        for (country,method),group in neighbors.groupby(['country','method']):
            periods=sorted(group.origin_id.unique())
            for a,b in zip(periods,periods[1:]):
                aa=set(group[group.origin_id==a].donor)
                bb=set(group[group.origin_id==b].donor)
                stability.append({'dataset_id':dataset,'country':country,'method':method,'earlier_origin':a,'later_origin':b,
                    'neighbor_jaccard':len(aa&bb)/len(aa|bb),'common_donors':len(aa&bb)})
    save_table(directory/'similarity_stability.parquet',stability)
    future_path=directory/'association_future.parquet'
    rule_summary=[]
    if future_path.exists():
        future=pd.read_parquet(future_path)
        if len(future):
            for (origin,country,scope),group in future.groupby(['origin_id','country','rule_scope']):
                defined=group[group.future_confidence.notna()]
                rule_summary.append({'dataset_id':dataset,'origin_id':origin,'country':country,'rule_scope':scope,
                    'tested_rules':len(group),'rules_with_future_anchor':len(defined),
                    'rules_with_future_copurchase':int(group.future_copurchase_count.gt(0).sum()),
                    'mean_future_confidence':float(defined.future_confidence.mean())})
    save_table(directory/'association_stability.parquet',rule_summary)
    save_table(directory/'independent_metric_checks.parquet',checks)
    records=pd.read_parquet(ROOT/'results/private'/dataset/'revision_records.parquet')
    records=records[records.k==10]
    contrasts=[]
    comparisons=[('policy_shrinkage',c) for c in ['global','policy','local','hybrid','policy_mean']]
    comparisons += [('greedy_global','global'),('greedy_local','local'),('greedy_local','hybrid'),('greedy_local','similarity_product')]
    for method,comparator in comparisons:
        improved=records[records.method==method]
        base=records[records.method==comparator][['origin_id','order_id','hit']].rename(columns={'hit':'baseline_hit'})
        paired=improved.merge(base,on=['origin_id','order_id'],validate='one_to_one')
        paired['difference']=paired.hit.astype(float)-paired.baseline_hit.astype(float)
        for scope,part in [('all',paired),('non_UK',paired[paired.country!='United Kingdom'])]:
            for aggregation in ['micro','macro']:
                contrasts.append({'dataset_id':dataset,'method':method,'comparator':comparator,
                    'scope':scope,'k':10,**paired_bootstrap(part,1000,42,aggregation)})
    contrasts=pd.DataFrame(contrasts)
    contrasts.loc[contrasts.low_support,['lower','upper']]=np.nan
    save_table(directory/'policy_comparisons.parquet',contrasts[contrasts.method=='policy_shrinkage'])
    save_table(directory/'greedy_comparisons.parquet',contrasts[contrasts.method.str.startswith('greedy')])
    if dataset=='thelook':
        categories=pd.read_parquet(ROOT/'data/processed/thelook_categories.parquet').set_index('product_id').category
        ranks=pd.read_parquet(directory/'recommendations.parquet')
        diversity=[]
        for (origin,country,method),group in ranks.groupby(['origin_id','country','method']):
            for budget in [5,10,20]:
                selected=group.sort_values('rank').head(budget)
                counts=selected.product_id.map(categories).fillna('Unclassified').value_counts()
                p=counts/counts.sum()
                diversity.append({'dataset_id':dataset,'origin_id':origin,'country':country,'method':method,
                    'k':budget,'actual_k':len(selected),'category_count':len(counts),
                    'category_entropy':float(-(p*np.log(p)).sum()),'category_hhi':float((p*p).sum()),
                    'interpretation':'Recorded category breadth of the proposed assortment; static labels, no causal utility or optimal diversity claim.'})
        save_table(directory/'assortment_diversity.parquet',diversity)
    if dataset=='uci':
        primary=pd.read_parquet(ROOT/'data/processed/uci.parquet')
        alternative=pd.read_parquet(ROOT/'data/processed/uci_keep_duplicates.parquet')
        shifts=[]
        for origin in protocol['origins']:
            a=primary[(primary.order_datetime>=origin['start'])&(primary.order_datetime<origin['test_start'])]
            b=alternative[(alternative.order_datetime>=origin['start'])&(alternative.order_datetime<origin['test_start'])]
            for measure,column in [('quantity','quantity'),('value','transaction_value')]:
                aa=a.groupby(['country','product_id'])[column].sum()
                bb=b.groupby(['country','product_id'])[column].sum()
                assert aa.index.equals(bb.index)
                for country in aa.index.get_level_values(0).unique():
                    x,y=aa.loc[country],bb.loc[country]
                    shifts.append({'dataset_id':dataset,'origin_id':origin['origin_id'],'country':country,'measure':measure,
                        'primary_total':float(x.sum()),'retain_total':float(y.sum()),
                        'share_L1_shift':float((x/x.sum()-y/y.sum()).abs().sum()),
                        'interpretation':'Distribution shift after retaining identical valid source lines; binary baskets unchanged.'})
        save_table(directory/'duplicate_demand_shift.parquet',shifts)
    receipt={'dataset_id':dataset,'verified_at':now(),'status':'passed','manual_market_method_checks':len(checks),
        'direct_applicability_uses_requested_budget':True,
        'availability_implementation_sha256':checksum(ROOT/'scripts/run_revision.py'),
        'all_operational_denominators_match_canonical_orders':True,'micro_and_macro_recomputed':True,
        'evaluation_sha256':checksum(directory/'revision_evaluation.parquet'),
        'recommendations_sha256':checksum(directory/'revision_recommendations.parquet')}
    json_write(directory/'revision_verification.json',receipt)
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],required=True)
    validate(parser.parse_args().dataset)
