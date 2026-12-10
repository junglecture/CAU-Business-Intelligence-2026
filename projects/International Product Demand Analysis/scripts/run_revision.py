"""Execute paired policy, geographic, similarity, cold-start and duplicate audits."""
from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd

from src.common import ROOT, checksum, digest, json_write, now, save_table, settings
from src.evaluation.experiments import check_frozen, fit
from src.evaluation.metrics import metrics
from src.evaluation.split import partition
from src.evaluation.target import Target
from src.evaluation.uncertainty import paired_bootstrap
from src.recommendations.models import Hybrid, sorted_indices
from src.strategy.shrinkage import choose_shrunk, paired_advantage


def support_band(n):
    return 'unseen' if n==0 else ('limited (<50)' if n<50 else ('50–199' if n<200 else ('200–999' if n<1000 else '1000+')))


def availability_flags(evaluation):
    """Applicability follows the requested prefix, including partial fills."""
    policy=evaluation.method.isin(['policy','policy_shrinkage','policy_mean'])
    available=evaluation.actual_method.eq(evaluation.method)|policy
    fallback=evaluation.fallback_count.fillna(0).gt(0)|~available
    direct=available&~fallback&evaluation.actual_k.fillna(evaluation.k).ge(evaluation.k)
    return pd.DataFrame({'method_available':available,'fallback_activated':fallback,
                         'strict_direct':direct},index=evaluation.index)


def summarize_market_metrics(evaluation):
    """Pool each market first, then equal-weight markets; never resample demand."""
    groups = ['dataset_id','scope','method','k','metric']
    output = []
    for keys, frame in evaluation.groupby(groups, dropna=False):
        market = frame.groupby('country',as_index=False).agg(numerator=('numerator','sum'),denominator=('denominator','sum'))
        valid = market[market.denominator>0].copy()
        valid['value'] = valid.numerator/valid.denominator
        for aggregation in ['micro','macro']:
            denominator = float(valid.denominator.sum())
            value = float(valid.numerator.sum()/denominator) if denominator else np.nan
            if aggregation=='macro':
                value = float(valid.value.mean())
            output.append({**dict(zip(groups,keys)),'aggregation':aggregation,'value':value,
                'markets':len(valid),'numerator':float(valid.numerator.sum()),'denominator':denominator})
    return pd.DataFrame(output)


def geographic_scopes(evaluation):
    frames=[]
    for scope, mask in [('all',np.ones(len(evaluation),dtype=bool)),('non_UK',evaluation.country.ne('United Kingdom')),
                         ('UK',evaluation.country.eq('United Kingdom'))]:
        frames.append(evaluation[mask].assign(scope=scope))
    for band,group in evaluation.groupby('support_band'):
        frames.append(group.assign(scope='support: '+band))
    return pd.concat(frames,ignore_index=True)


def oracle_methods(rows):
    """Unattainable best test strategy per market and origin, using hit rate only."""
    hit=rows[(rows.metric=='hit_rate') & rows.method.isin(['global','local','hybrid'])].copy()
    return hit.sort_values(['value','method'],ascending=[False,True]).drop_duplicates(['origin_id','country','k'])


def add_metrics(records, context, destination):
    for metric,(value,num,den) in metrics(records).items():
        destination.append({**context,'metric':metric,'value':value,'numerator':num,'denominator':den,
                            'evaluation_order_count':len(records)})


def revision(dataset):
    from scripts.complete_contexts import complete
    complete(dataset)
    config=settings()
    protocol=check_frozen(dataset)
    periods=protocol['origins']
    out=ROOT/'results'/dataset
    private=ROOT/'results/private'/dataset
    data=pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    states=pd.read_parquet(out/'selection_validation.parquet')
    states=states[states.experiment_id=='primary']
    base=pd.read_parquet(out/'evaluation.parquet')
    base=base[(base.experiment_id=='primary')&(base.cohort_id=='operational')].copy()
    rankings=pd.read_parquet(out/'recommendations.parquet')
    raw_records=pd.read_parquet(private/'records.parquet')
    records=raw_records[raw_records.experiment_id=='primary'].copy()
    del raw_records
    evidence_rows, decisions, extra_metrics, extra_records, extra_rankings = [],[],[],[],[]
    availability, cold, neighbors, runtimes, duplicate_rows = [],[],[],[],[]
    hist_counts={}
    for period in periods:
        started=time.perf_counter()
        oid=period['origin_id']
        print(f'Revision {dataset} {oid}',flush=True)
        train=partition(data,period['start'],period['validation_start'])
        validation=partition(data,period['validation_start'],period['test_start'])
        history=partition(data,period['start'],period['test_start'])
        target=partition(data,period['test_start'],period['end'])
        train_model=fit(train,period['validation_start'],oid,config)
        model=fit(history,period['test_start'],oid,config)
        state=states[states.origin_id==oid].set_index('country')
        countries=sorted(set(model.countries)|set(target.country))
        for country in countries:
            n=train_model.count(country)
            hist_counts[(oid,country)]=n
            band=support_band(n)
            val=Target(validation[validation.country==country],train_model.catalog)
            default=Hybrid(parameter=config['hybrid']['default_tau'])
            h=Hybrid(state.loc[country].hybrid_variant,float(state.loc[country].hybrid_parameter)) if country in state.index else default
            global_validation=val.records(train_model.recommend(country,10,'global').product_id.tolist())
            evidence={}
            for method in ['local','hybrid']:
                ranking=train_model.recommend(country,10,method,h)
                stats=paired_advantage(val.records(ranking.product_id.tolist()),global_validation)
                stats['eligible']=bool(train_model.available(country,method) and len(ranking) and ranking.actual_method.eq(method).all())
                evidence[method]=stats
                evidence_rows.append({'dataset_id':dataset,'origin_id':oid,'country':country,'method':method,
                    'historical_orders':n,'support_band':band,'fit_cutoff':period['validation_start'],**stats})
            for policy,uncertain in [('policy_shrinkage',True),('policy_mean',False)]:
                chosen,reason=choose_shrunk(evidence,uncertainty=uncertain)
                chosen_rows=rankings[(rankings.origin_id==oid)&(rankings.country==country)&(rankings.method==chosen)].copy()
                chosen_rows['method']=policy
                extra_rankings.append(chosen_rows)
                decisions.append({'dataset_id':dataset,'origin_id':oid,'country':country,'policy':policy,
                    'selected_method':chosen,'reason':reason,'historical_orders':n,'support_band':band,
                    'validation_orders':val.n,'evidence':json.dumps(evidence),'fit_cutoff':period['validation_start']})
                for k in config['budgets']:
                    rr=records[(records.origin_id==oid)&(records.country==country)&(records.method==chosen)&(records.k==k)].copy()
                    if len(rr):
                        rr['method']=policy
                        extra_records.append(rr)
                    actual=str(chosen_rows.actual_method.iloc[0]) if len(chosen_rows) else 'unavailable'
                    add_metrics(rr,{'dataset_id':dataset,'origin_id':oid,'country':country,'method':policy,
                        'k':k,'actual_method':actual,'fallback_count':int(chosen_rows.head(k).fallback.sum()) if len(chosen_rows) else 0,
                        'actual_k':min(k,len(chosen_rows)),
                        'support_band':band,'historical_orders':n,'cohort_id':'operational','experiment_id':'primary'},extra_metrics)
            for method in ['similarity_product','similarity_category']:
                _,actual,reason,donors=model.continuous_transfer(country,method=='similarity_category')
                for weight,donor,raw in donors:
                    neighbors.append({'dataset_id':dataset,'origin_id':oid,'country':country,'method':method,
                        'donor':donor,'similarity':raw,'shrunk_weight':weight,'historical_orders':model.count(country),
                        'donor_orders':model.count(donor),'fit_cutoff':period['test_start']})
            for method in ['global','local','hybrid','behavioral','transfer','similarity_product','similarity_category','greedy_global','greedy_local']:
                r=rankings[(rankings.origin_id==oid)&(rankings.country==country)&(rankings.method==method)]
                fallback=bool(len(r) and (r.actual_method.ne(method).any() or r.fallback.any()))
                availability.append({'dataset_id':dataset,'origin_id':oid,'country':country,'method':method,
                    'historical_orders':n,'support_band':band,'test_orders':int(target[target.country==country].order_id.nunique()),
                    'directly_applicable':bool(len(r) and r.actual_method.eq(method).all()),'fallback':fallback,
                    'actual_method':r.actual_method.iloc[0] if len(r) else 'unavailable',
                    'reason':str(r.fallback_reason.dropna().iloc[0]) if len(r) and r.fallback_reason.notna().any() else ''})
            # Fully hidden market history: no local/catalog/neighbor input remains.
            counts=model.global_count-model.local_counts.get(country,0)
            candidate=model.products[counts>0]
            order=sorted_indices(counts[counts>0],candidate)
            no_local_target=Target(target[target.country==country],set(candidate))
            for k in config['budgets']:
                rr=no_local_target.records(candidate[order[:k]].tolist())
                add_metrics(rr,{'dataset_id':dataset,'origin_id':oid,'country':country,'k':k,
                    'method':'global_cold_fallback','historical_orders':0,'support_band':'unseen',
                    'scenario':'all_target_market_history_hidden','catalog_size':len(candidate)},cold)
        # Actual fitting/prediction runtime with the same fit object and all budgets.
        for method in ['global','local','hybrid','greedy_global','greedy_local','behavioral','similarity_product','similarity_category']:
            model.greedy_cache.clear()
            for k in config['budgets']:
                t=time.perf_counter()
                for country in countries:
                    model.recommend(country,k,method)
                runtimes.append({'dataset_id':dataset,'origin_id':oid,'method':method,'k':k,
                    'seconds':time.perf_counter()-t,'markets':len(countries),'historical_orders':len(model.orders),
                    'catalog_size':len(model.products),'measurement':'Prediction loop on fitted historical model; greedy memoization reused across K'})
        if dataset=='uci':
            alternative=pd.read_parquet(ROOT/'data/processed/uci_keep_duplicates.parquet')
            for measure in ['orders','quantity','value']:
                for handling,frame in [('drop_exact',data),('retain_exact',alternative)]:
                    hh=partition(frame,period['start'],period['test_start'])
                    tt=partition(frame,period['test_start'],period['end'])
                    start=time.perf_counter()
                    # Binary/order results retain every basket and all item IDs;
                    # only quantity/value scores and their targets can differ.
                    from src.recommendations.models import MarketModel
                    fitted=MarketModel(hh,period['test_start'],oid,config,fit_community=False,demand_measure=measure)
                    for country in countries:
                        tgt=Target(tt[tt.country==country],fitted.catalog)
                        for method in ['global','local','hybrid']:
                            for k in config['budgets']:
                                rank=fitted.recommend(country,k,method)
                                rr=tgt.records(rank.product_id.tolist())
                                add_metrics(rr,{'dataset_id':dataset,'origin_id':oid,'country':country,'method':method,
                                    'k':k,'handling':handling,'demand_measure':measure,'history_lines':len(hh),
                                    'history_orders':len(fitted.orders),'target_lines':len(tt),
                                    'ranking_hash':digest(rank.product_id.tolist())},duplicate_rows)
                    if measure=='orders' and handling=='retain_exact':
                        original_pairs=history[['order_id','product_id']].drop_duplicates().sort_values(['order_id','product_id']).reset_index(drop=True)
                        alternative_pairs=hh[['order_id','product_id']].drop_duplicates().sort_values(['order_id','product_id']).reset_index(drop=True)
                        assert original_pairs.equals(alternative_pairs), 'Duplicate handling changed binary baskets'
                    print(f'Duplicate audit {oid} {handling} {measure}: {time.perf_counter()-start:.1f}s',flush=True)
        print(f'Revision origin complete: {time.perf_counter()-started:.1f}s',flush=True)
    save_table(out/'policy_evidence.parquet',evidence_rows)
    save_table(out/'policy_decisions.parquet',decisions)
    save_table(out/'revision_recommendations.parquet',pd.concat(extra_rankings,ignore_index=True))
    full=pd.concat([base,pd.DataFrame(extra_metrics)],ignore_index=True)
    full['historical_orders']=[hist_counts.get((r.origin_id,r.country),0) for r in full.itertuples()]
    full['support_band']=full.historical_orders.map(support_band)
    # Oracle choice is made separately for each held-out market/origin/K and
    # reused across its other metrics. This is a diagnostic, never a prediction.
    oracle=oracle_methods(full)
    oracle_keys=oracle[['origin_id','country','k','method']]
    oracle_full=full.merge(oracle_keys,on=['origin_id','country','k','method'],validate='many_to_one')
    oracle_full['method']='oracle_hindsight'
    full=pd.concat([full,oracle_full],ignore_index=True)
    save_table(out/'revision_evaluation.parquet',full)
    scoped=geographic_scopes(full)
    summary=summarize_market_metrics(scoped)
    save_table(out/'revision_summary.parquet',summary)
    period_summaries=[]
    for oid,group in scoped.groupby('origin_id'):
        period_summaries.append(summarize_market_metrics(group).assign(origin_id=oid))
    save_table(out/'revision_period_summary.parquet',pd.concat(period_summaries,ignore_index=True))
    # Opportunity cost on exactly the same market/period/K targets.
    upper=oracle[['origin_id','country','k','value']].rename(columns={'value':'oracle_value'})
    regret=full[(full.metric=='hit_rate') & full.method.isin(['global','local','hybrid','policy','policy_shrinkage','policy_mean'])].merge(upper,on=['origin_id','country','k'],validate='many_to_one')
    regret['regret_pp']=100*(regret.oracle_value-regret.value)
    save_table(out/'policy_regret.parquet',regret)
    availability=pd.DataFrame(availability)
    save_table(out/'strategy_availability.parquet',availability)
    save_table(out/'cold_start.parquet',cold)
    save_table(out/'similarity_neighbors.parquet',neighbors)
    save_table(out/'method_runtime.parquet',runtimes)
    if duplicate_rows:
        save_table(out/'duplicate_sensitivity.parquet',duplicate_rows)
    all_records=pd.concat([records,*extra_records],ignore_index=True)
    save_table(private/'revision_records.parquet',all_records)
    finish_revision(all_records,full,availability,dataset,out,protocol,config)


def finish_revision(all_records,full,availability,dataset,out,protocol,config):
    baseline=all_records[all_records.method=='global'][['origin_id','order_id','k','hit']].rename(columns={'hit':'global_hit'})
    paired=all_records[all_records.method!='global'].merge(baseline,on=['origin_id','order_id','k'],validate='many_to_one')
    paired['difference']=paired.hit.astype(float)-paired.global_hit.astype(float)
    paired=paired[(paired.k==10)|paired.method.isin(['greedy_global','greedy_local','policy_shrinkage'])]
    intervals=[]
    for (method,k),group in paired.groupby(['method','k']):
        for scope, subset in [('all',group),('non_UK',group[group.country!='United Kingdom']),('UK',group[group.country=='United Kingdom'])]:
            if subset.empty:
                continue
            for agg in ['micro','macro']:
                # Influence contributions preserve a customer's covariance across
                # markets and origins for the simultaneous normal approximation.
                d=subset.copy()
                cluster=d.customer_id.astype('string').fillna('')
                d['cluster']=np.where(cluster.ne(''),'customer:'+cluster,'anonymous:'+d.order_id.astype(str))
                if agg=='micro':
                    influence=(d.difference-d.difference.mean())/len(d)
                else:
                    counts=d.groupby('country').difference.transform('size')
                    means=d.groupby('country').difference.transform('mean')
                    influence=(d.difference-means)/(counts*d.country.nunique())
                contributions=influence.groupby(d.cluster).sum()
                nclusters=len(contributions)
                se=np.sqrt(nclusters/(nclusters-1)*np.square(contributions).sum()) if nclusters>1 else np.nan
                intervals.append({'dataset_id':dataset,'method':method,'scope':scope,'k':k,'origin_id':'POOLED',
                    'cluster_robust_se':se,
                    **paired_bootstrap(subset,config['robustness']['bootstrap_replicates'],config['seed'],agg)})
    intervals=pd.DataFrame(intervals)
    from scipy.stats import norm
    critical=norm.ppf(1-.05/(2*len(intervals)))
    intervals['family_size']=len(intervals)
    intervals['simultaneous_lower']=intervals.difference-critical*intervals.cluster_robust_se
    intervals['simultaneous_upper']=intervals.difference+critical*intervals.cluster_robust_se
    intervals.loc[intervals.low_support,['lower','upper','simultaneous_lower','simultaneous_upper']]=np.nan
    intervals['interval_note']='Pointwise paired customer-cluster bootstrap; exploratory family, no isolated significance claims'
    save_table(out/'revision_uncertainty.parquet',intervals)
    # Direct applicability is reported alongside operational fallback, not as a
    # replacement for its common-denominator comparison.
    direct=full.join(availability_flags(full))
    direct=direct[direct.strict_direct].assign(directly_applicable=True)
    save_table(out/'direct_evaluation.parquet',direct)
    json_write(out/'revision_protocol.json',{'dataset_id':dataset,'generated_at':now(),
        'base_protocol_checksum':checksum(out/'protocol.json'),'source_checksum':protocol['source_checksum'],
        'prior_clusters':50,'uncertainty_penalty_standard_errors':1,'practical_margin':.005,'minimum_validation_clusters':10,
        'parameters_selected_from_test':False,'interpretation':'Revised, prespecified sensitivity analysis informed by earlier UCI findings; not untouched independent confirmation.',
        'oracle':'Best global/local/hybrid per test market/origin/K; unattainable hindsight upper bound',
        'duplicate_association_invariance':'Exact duplicate retention leaves binary order-product pairs unchanged; support/confidence/lift invariant when basket universe unchanged.',
        'intervals':'Paired customer clusters across origins; fixed market universe in macro replicates; sparse/undefined bounds withheld; pointwise exploratory intervals.',
        'implementation_sha256':checksum(ROOT/'scripts/run_revision.py'),
        'unseen':'All target markets included operationally. Fully hidden-country history uses only other markets and their catalog.'})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],required=True)
    parser.add_argument('--uncertainty-only',action='store_true',help='Recompute corrected intervals from fingerprinted complete paired records; rankings and targets remain fixed.')
    args=parser.parse_args()
    started=time.perf_counter()
    receipt={'dataset_id':args.dataset,'command':f'python -m scripts.run_revision --dataset {args.dataset}', 'started_at':now(),'implementation_sha256':checksum(ROOT/'scripts/run_revision.py')}
    try:
        if args.uncertainty_only:
            protocol=check_frozen(args.dataset)
            out=ROOT/'results'/args.dataset
            record_path=ROOT/'results/private'/args.dataset/'revision_records.parquet'
            receipt['command']+=' --uncertainty-only'
            receipt['upstream_records_sha256']=checksum(record_path)
            all_records=pd.read_parquet(record_path)
            full=pd.read_parquet(out/'revision_evaluation.parquet')
            availability=pd.read_parquet(out/'strategy_availability.parquet')
            finish_revision(all_records,full,availability,args.dataset,out,protocol,settings())
            from src.evaluation.experiments import build_uncertainty
            build_uncertainty(args.dataset)
        else:
            revision(args.dataset)
        receipt['exit_code']=0
    except Exception as exc:
        receipt.update(exit_code=1,error_type=type(exc).__name__,reason=str(exc))
        raise
    finally:
        receipt.update(completed_at=now(),runtime_seconds=time.perf_counter()-started)
        phase='uncertainty' if args.uncertainty_only else 'revision'
        json_write(ROOT/'results'/args.dataset/f'execution_{phase}.json',receipt)


if __name__=='__main__':
    main()
