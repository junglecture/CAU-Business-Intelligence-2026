"""Publish global fallbacks for markets seen only in validation, with no targets."""
import argparse
import json

import pandas as pd

from src.common import ROOT,json_write,now,save_table,settings
from src.evaluation.experiments import check_frozen,evaluate_market,fit
from src.evaluation.metrics import aggregate_evaluation
from src.evaluation.split import partition


def refresh_assortment_coverage(coverage, rankings, evaluation):
    """Recalculate catalog unions after completing zero-target market rankings.

    Market membership comes from the matching primary comparison cohort. A newly
    added market can change assortment breadth even though it has no test orders.
    """
    result=coverage.copy()
    for index,row in result.iterrows():
        members=set(evaluation.loc[(evaluation.origin_id==row.origin_id)&
            evaluation.experiment_id.eq('primary')&evaluation.cohort_id.eq(row.cohort_id),'country'])
        selected=rankings[(rankings.origin_id==row.origin_id)&(rankings.method==row.method)&
            rankings.country.isin(members)&rankings['rank'].le(row.k)]
        count=selected.product_id.nunique()
        result.loc[index,'recommended_products']=count
        result.loc[index,'product_coverage']=count/row.catalog_size if row.catalog_size else float('nan')
        result.loc[index,'markets']=selected.country.nunique()
    return result


def publish_assortment_coverage(folder):
    path=folder/'assortment_coverage.parquet'
    if not path.exists():
        return
    previous=pd.read_parquet(path)
    current=refresh_assortment_coverage(previous,pd.read_parquet(folder/'recommendations.parquet'),
                                       pd.read_parquet(folder/'evaluation.parquet'))
    fields=['recommended_products','product_coverage','markets']
    changed=previous[fields].ne(current[fields]).any(axis=1)
    if changed.any():
        correction=current.loc[changed,['dataset_id','origin_id','cohort_id','method','k',*fields]].copy()
        for field in fields:
            correction['previous_'+field]=previous.loc[changed,field]
        save_table(folder/'assortment_coverage_corrections.parquet',correction)
        save_table(path,current)


def complete(dataset):
    protocol=check_frozen(dataset)
    folder=ROOT/'results'/dataset
    data=pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    rankings=pd.read_parquet(folder/'recommendations.parquet')
    evaluation=pd.read_parquet(folder/'evaluation.parquet')
    selections=pd.read_parquet(folder/'selection.parquet')
    validation=pd.read_parquet(folder/'selection_validation.parquet')
    added=[]
    receipt_path=folder/'context_completion.json'
    prior=json.loads(receipt_path.read_text(encoding='utf-8')).get('added_contexts',[]) if receipt_path.exists() else []
    for origin in protocol['origins']:
        history=partition(data,origin['start'],origin['test_start'])
        known=set(history.country)
        existing=set(rankings[rankings.origin_id==origin['origin_id']].country)
        missing=sorted(known-existing)
        if not missing:
            continue
        future=partition(data,origin['test_start'],origin['end'])
        model=fit(history,origin['test_start'],origin['origin_id'],settings())
        reference=validation[(validation.origin_id==origin['origin_id'])&(validation.experiment_id=='primary')].iloc[0]
        for country in missing:
            target=future[future.country==country]
            if len(target):
                raise ValueError('A nonempty test market lacks predictions; rerun the full test phase instead of completing metadata.')
            row=reference.to_dict()
            row.update(country=country,selected_method='global',actual_method='global',
                reason='No initial-training market history; global fallback',validation_orders=0,
                month1_orders=0,month2_orders=0,
                eligibility=json.dumps({'global':True,'local':False,'hybrid':False,'behavioral':False}),
                evidence=json.dumps({m:{'eligible':m=='global','pooled':None,'month1':None,'month2':None}
                                     for m in ['global','local','hybrid','behavioral']}))
            result=evaluate_market(model,target,origin,pd.DataFrame([row]),countries=[country])
            rankings=pd.concat([rankings,result['recommendations']],ignore_index=True)
            evaluation=pd.concat([evaluation,result['evaluation']],ignore_index=True)
            selections=pd.concat([selections,result['selection']],ignore_index=True)
            added.append({'origin_id':origin['origin_id'],'country':country,'target_orders':0,
                          'reason':'Market appears in permitted validation history but has no test orders.'})
    if added:
        groups=['experiment_id','origin_id','cohort_id','method','k','metric']
        evaluation['eligible_market_count']=evaluation.groupby(groups).country.transform('nunique')
        save_table(folder/'recommendations.parquet',rankings)
        save_table(folder/'evaluation.parquet',evaluation)
        save_table(folder/'selection.parquet',selections)
        save_table(folder/'aggregate_evaluation.parquet',aggregate_evaluation(evaluation))
    contexts={(item['origin_id'],item['country']):item for item in prior+added}
    revision=folder/'revision_recommendations.parquet'
    if contexts and revision.exists():
            revised=pd.read_parquet(revision)
            revised_evaluation=pd.read_parquet(folder/'revision_evaluation.parquet')
            for item in contexts.values():
                base=rankings[(rankings.origin_id==item['origin_id'])&(rankings.country==item['country'])&(rankings.method=='global')]
                for method in ['policy_shrinkage','policy_mean']:
                    present=(revised.origin_id.eq(item['origin_id'])&revised.country.eq(item['country'])&revised.method.eq(method))
                    if not present.any():
                        revised=pd.concat([revised,base.assign(method=method)],ignore_index=True)
                    mask=(revised_evaluation.origin_id.eq(item['origin_id'])&revised_evaluation.country.eq(item['country'])&revised_evaluation.method.eq(method))
                    revised_evaluation.loc[mask,'actual_method']='global'
                    revised_evaluation.loc[mask,'actual_k']=revised_evaluation.loc[mask,'k']
            save_table(revision,revised)
            from scripts.run_revision import geographic_scopes,oracle_methods,summarize_market_metrics
            core=revised_evaluation[revised_evaluation.method!='oracle_hindsight'].copy()
            keys=['origin_id','country','method','k','metric']
            zero=evaluation[evaluation.experiment_id.eq('primary')&evaluation.cohort_id.eq('operational')]
            zero=zero[[tuple(pair) in contexts for pair in zero[['origin_id','country']].to_numpy()]].copy()
            zero=zero.merge(core[keys].assign(_present=True),on=keys,how='left',validate='one_to_one')
            zero=zero[zero._present.isna()].drop(columns='_present')
            zero['historical_orders']=0
            zero['support_band']='unseen'
            core=pd.concat([core,zero],ignore_index=True)
            oracle=oracle_methods(core)
            chosen=core.merge(oracle[keys[:3]+['k']],on=keys[:3]+['k'],validate='many_to_one')
            revised_evaluation=pd.concat([core,chosen.assign(method='oracle_hindsight')],ignore_index=True)
            save_table(folder/'revision_evaluation.parquet',revised_evaluation)
            scoped=geographic_scopes(revised_evaluation)
            save_table(folder/'revision_summary.parquet',summarize_market_metrics(scoped))
            save_table(folder/'revision_period_summary.parquet',pd.concat([
                summarize_market_metrics(part).assign(origin_id=oid) for oid,part in scoped.groupby('origin_id')],ignore_index=True))
            upper=oracle[['origin_id','country','k','value']].rename(columns={'value':'oracle_value'})
            regret=revised_evaluation[revised_evaluation.metric.eq('hit_rate')&revised_evaluation.method.isin(
                ['global','local','hybrid','policy','policy_shrinkage','policy_mean'])].merge(upper,on=['origin_id','country','k'],validate='many_to_one')
            regret['regret_pp']=100*(regret.oracle_value-regret.value)
            save_table(folder/'policy_regret.parquet',regret)
            availability_path=folder/'strategy_availability.parquet'
            if availability_path.exists():
                availability=pd.read_parquet(availability_path)
                for index,item in availability.iterrows():
                    if (item.origin_id,item.country) not in contexts:
                        continue
                    ranking=rankings[rankings.origin_id.eq(item.origin_id)&rankings.country.eq(item.country)&rankings.method.eq(item.method)]
                    availability.loc[index,'actual_method']=ranking.actual_method.iloc[0]
                    availability.loc[index,'directly_applicable']=ranking.actual_method.eq(item.method).all()
                    availability.loc[index,'fallback']=ranking.fallback.any()
                    reasons=ranking.fallback_reason.dropna()
                    availability.loc[index,'reason']=str(reasons.iloc[0]) if len(reasons) else ''
                save_table(availability_path,availability)
    publish_assortment_coverage(folder)
    json_write(folder/'context_completion.json',{'dataset_id':dataset,'completed_at':now(),
        'added_contexts':list(contexts.values()),'nonempty_target_denominators_changed':False,
        'definition':'Real historical global rankings for validation-only markets; zero future targets remain undefined, not zero performance.'})
    print(dataset,'completed',len(added),'validation-only market contexts.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],required=True)
    complete(parser.parse_args().dataset)
