"""Validation, frozen settings, refits and untouched chronological tests."""
from __future__ import annotations

import json
import hashlib
import pickle
import subprocess

import numpy as np
import pandas as pd

from src.analytics.associations import evaluate_associations
from src.common import ROOT, checksum, digest, json_write, now, ratio, save_table, settings
from src.evaluation.metrics import aggregate_evaluation, improvements, metrics, overlap
from src.evaluation.personalized import evaluate_personalized
from src.evaluation.split import partition
from src.evaluation.target import Target
from src.evaluation.uncertainty import paired_bootstrap
from src.recommendations.models import Hybrid, MarketModel, hybrid_candidates
from src.strategy.selection import adequate_support, choose_hybrid, choose_strategy

METHODS = ['global','local','hybrid','behavioral','transfer','greedy_global','greedy_local',
           'similarity_product','similarity_category','global_no_uk']


def source_identity():
    return {p.relative_to(ROOT).as_posix():checksum(p) for folder in ('src','config')
            for p in sorted((ROOT/folder).rglob('*')) if p.suffix in ('.py','.yaml')}


def fit(history, cutoff, origin_id, config, catalog='all', measure='orders', cache=True, fit_community=True):
    if cache:
        row_hash=hashlib.sha256(pd.util.hash_pandas_object(history,index=False).to_numpy().tobytes()).hexdigest()
        dataset=str(history.dataset_id.iloc[0]) if len(history) else 'empty'
        snapshot=ROOT/'data/processed'/f'{dataset}.parquet'
        model_sources = {p:checksum(ROOT/p) for p in ['src/recommendations/models.py','src/analytics/demand.py','src/common.py']}
        categories=ROOT/'data/processed'/f'{dataset}_categories.parquet'
        if categories.exists():
            model_sources['category_mapping']=checksum(categories)
        key = digest([model_sources, str(cutoff),origin_id,config,catalog,measure,row_hash,fit_community,
                      checksum(snapshot) if snapshot.exists() else 'fixture'])
        path = ROOT/'results/cache'/f'{key}.pickle'
        if path.exists():
            with path.open('rb') as f:
                return pickle.load(f)
    model = MarketModel(history,cutoff,origin_id,config,catalog,demand_measure=measure,fit_community=fit_community)
    if cache:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('wb') as f:
            pickle.dump(model,f,pickle.HIGHEST_PROTOCOL)
    return model


def validation_state(model, validation, origin, config, customer_weighted=False):
    start = pd.Timestamp(origin['validation_start'])
    middle = start+pd.DateOffset(months=1)
    all_targets = {c:Target(validation[validation.country==c],model.catalog) for c in model.countries}
    support = {}
    for c,t in all_targets.items():
        dates = t.orders.order_datetime
        support[c] = [int((dates<middle).sum()),int((dates>=middle).sum())]
    cohort = [c for c in model.countries if model.available(c,'local') and adequate_support(support[c],config['strategy'])]
    candidates = hybrid_candidates(config)
    candidate_scores = {}
    candidate_rows = []
    for h in candidates:
        scores = []
        for c in cohort:
            rec = model.recommend(c,10,'hybrid',h)
            r = all_targets[c].records(rec.product_id.tolist())
            scores.append(r.hit.mean())
            candidate_rows.append({'country':c,'hybrid_config':h.name,'hit_rate':r.hit.mean(),
                'evaluation_orders':len(r),'variant':h.variant,'parameter':h.parameter})
        candidate_scores[h] = float(np.mean(scores)) if scores else np.nan
    hybrid,default_reason = choose_hybrid(candidate_scores,config['hybrid'])
    fixed,_ = choose_hybrid({h:s for h,s in candidate_scores.items() if h.variant=='fixed'},config['hybrid'])
    if fixed.variant!='fixed':
        fixed = Hybrid('fixed',0)
    adaptive,_ = choose_hybrid({h:s for h,s in candidate_scores.items() if h.variant=='adaptive'},config['hybrid'])
    selections = []
    validation_rows = []
    for c in model.countries:
        evidence = {}
        for method in config['strategy']['complexity']:
            rec = model.recommend(c,10,method,hybrid,customer_weighted=customer_weighted)
            r = all_targets[c].records(rec.product_id.tolist())
            a,b = r[r.order_datetime<middle],r[r.order_datetime>=middle]
            actual = str(rec.actual_method.iloc[0]) if len(rec) else 'unavailable'
            evidence[method] = {'eligible':bool(model.available(c,method) and actual==method),
                'pooled':float(r.hit.mean()), 'month1':float(a.hit.mean()),'month2':float(b.hit.mean())}
            for metric,(value,num,denom) in metrics(r).items():
                validation_rows.append({'country':c,'method':method,'k':10,'metric':metric,'value':value,
                    'numerator':num,'denominator':denom,'evaluation_order_count':len(r),
                    'partition':'validation','evaluation_period':f"{origin['validation_start']}/{origin['test_start']}",
                    'actual_method':rec.actual_method.iloc[0] if len(rec) else 'unavailable',
                    'fallback_count':int(rec.fallback.sum()) if len(rec) else 0})
        chosen,reason = choose_strategy(evidence,support[c],config['strategy'])
        for method,e in evidence.items():
            e['improvement'] = e['pooled']-evidence['global']['pooled']
        selections.append({'country':c,'selected_method':chosen,'actual_method':chosen,
            'reason':reason,'validation_orders':sum(support[c]),'month1_orders':support[c][0],
            'month2_orders':support[c][1],'threshold':config['strategy']['threshold'],
            'evidence':json.dumps(evidence),'hybrid_config':hybrid.name,'hybrid_default_reason':default_reason,
            'hybrid_variant':hybrid.variant,'hybrid_parameter':hybrid.parameter,
            'fixed_variant':fixed.variant,'fixed_parameter':fixed.parameter,
            'adaptive_variant':adaptive.variant,'adaptive_parameter':adaptive.parameter,
            'eligibility':json.dumps({m:evidence[m]['eligible'] for m in config['strategy']['complexity']})})
    return pd.DataFrame(selections),pd.DataFrame(validation_rows),pd.DataFrame(candidate_rows)


def metadata(model,origin,experiment='primary'):
    return {'dataset_id':model.dataset_id,'origin_id':origin['origin_id'],
        'config_id':model.config_id,'catalog_id':model.catalog_id,'fit_cutoff':str(model.cutoff),
        'experiment_id':experiment}


def attach(df,meta):
    return df.assign(**meta)


def run_validation(data,origin_list,dataset='uci'):
    config = settings()
    out = ROOT/'results'/dataset
    selections,validation,candidates = [],[],[]
    for catalog,experiment in [('all','primary'),('recency','recency')]:
        for origin in origin_list:
            print(f"Validation {experiment} {origin['origin_id']}",flush=True)
            train = partition(data,origin['start'],origin['validation_start'])
            val = partition(data,origin['validation_start'],origin['test_start'])
            model = fit(train,origin['validation_start'],origin['origin_id'],config,catalog)
            s,v,h = validation_state(model,val,origin,config)
            meta = metadata(model,origin,experiment)
            selections.append(attach(s,meta))
            validation.append(attach(v,meta))
            candidates.append(attach(h,meta))
    save_table(out/'selection_validation.parquet',pd.concat(selections,ignore_index=True))
    save_table(out/'validation.parquet',pd.concat(validation,ignore_index=True))
    save_table(out/'hybrid_validation.parquet',pd.concat(candidates,ignore_index=True))


def freeze(dataset,origin_list):
    out = ROOT/'results'/dataset
    required = ['selection_validation.parquet','validation.parquet','hybrid_validation.parquet']
    for name in required:
        if not (out/name).exists():
            raise ValueError('Run validation before freezing the protocol')
    protocol = {'frozen_at':now(),'dataset_id':dataset,'config':settings(),'config_id':digest(settings()),
        'origins':origin_list,'source_checksum':checksum(ROOT/'data/processed'/f'{dataset}.parquet'),
        'source_files':source_identity(),'validation_artifacts':{n:checksum(out/n) for n in required},
        'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'test_results_opened':False,'human_approval':'Not asserted; technical execution authorized by project request',
        'robustness_protocol':'All configured scenarios and local-history cells use the same validation/refit algorithm; settings selected without test outcomes.'}
    provenance=out/'provenance.json'
    if provenance.exists():
        p=json.loads(provenance.read_text(encoding='utf-8'))
        protocol['preprocessing_fingerprint']=digest({key:p.get(key) for key in ['sha256','archive_sha256','file_checksums','preprocessing_id','canonical_sha256','query_sha256']})
    categories=ROOT/'data/processed'/f'{dataset}_categories.parquet'
    if categories.exists():
        protocol['category_mapping_checksum']=checksum(categories)
    json_write(out/'protocol.json',protocol)
    print('Frozen protocol',digest(protocol),flush=True)
    return protocol


def check_frozen(dataset):
    out = ROOT/'results'/dataset
    protocol = json.loads((out/'protocol.json').read_text(encoding='utf-8'))
    if protocol['config_id'] != digest(settings()):
        raise ValueError('Configuration differs from frozen protocol')
    if protocol['source_checksum'] != checksum(ROOT/'data/processed'/f'{dataset}.parquet'):
        raise ValueError('Canonical dataset differs from frozen snapshot')
    if protocol.get('effective_source_files',protocol['source_files']) != source_identity():
        raise ValueError('Analytical source differs from frozen protocol; document corrections and explicitly refreeze before rerunning')
    if 'category_mapping_checksum' in protocol:
        if checksum(ROOT/'data/processed'/f'{dataset}_categories.parquet')!=protocol['category_mapping_checksum']:
            raise ValueError('Historical category mapping differs from frozen inputs')
    if 'preprocessing_fingerprint' in protocol:
        p=json.loads((out/'provenance.json').read_text(encoding='utf-8'))
        fingerprint=digest({key:p.get(key) for key in ['sha256','archive_sha256','file_checksums','preprocessing_id','canonical_sha256','query_sha256']})
        if protocol['preprocessing_fingerprint']!=fingerprint:
            raise ValueError('Raw-source or preprocessing provenance differs from frozen inputs')
    for name,value in protocol['validation_artifacts'].items():
        if checksum(out/name)!=value:
            raise ValueError('Frozen validation evidence has changed')
    return protocol


def evaluate_market(model,target,origin,selections,experiment='primary',countries=None,
                    customer_weighted=False,details=True):
    meta = metadata(model,origin,experiment)
    selections = selections.set_index('country')
    # Every target market enters the operational comparison, even if unseen.
    for c in sorted(set(target.country)-set(selections.index)):
        row = selections.iloc[0].to_dict()
        row.update(selected_method='global',actual_method='global',reason='Unseen historical market; global fallback',
                   validation_orders=0,month1_orders=0,month2_orders=0,
                   evidence=json.dumps({m:{'eligible':m=='global','pooled':np.nan,'month1':np.nan,'month2':np.nan}
                                        for m in model.config['strategy']['complexity']}),
                   eligibility=json.dumps({'global':True,'local':False,'hybrid':False,'behavioral':False}))
        selections.loc[c]=row
    frozen = {c:json.loads(row.eligibility) for c,row in selections.iterrows()}
    countries = countries if countries is not None else selections.index.tolist()
    evaluations,recommendations,records,diagnostics,selection_rows = [],[],[],[],[]
    for country in countries:
        s = selections.loc[country]
        h = Hybrid(s.hybrid_variant,float(s.hybrid_parameter))
        t = Target(target[target.country==country],model.catalog)
        rankings = {m:model.recommend(country,50,m,h,frozen,customer_weighted) for m in METHODS}
        policy = rankings[s.selected_method].copy()
        policy['method'] = 'policy'
        rankings['policy'] = policy
        for label,hconfig in [('hybrid_fixed',Hybrid(s.fixed_variant,float(s.fixed_parameter))),
                              ('hybrid_adaptive',Hybrid(s.adaptive_variant,float(s.adaptive_parameter)))]:
            rankings[label] = model.recommend(country,50,'hybrid',hconfig,frozen)
            rankings[label]['method'] = label
        actual = str(policy.actual_method.iloc[0]) if len(policy) else 'unavailable'
        selection_rows.append({**s.to_dict(),'country':country,'actual_method':actual,
            'training_cutoff':origin['validation_start'],**meta})
        ac = bool(frozen[country].get('local',False) and len(rankings['local']) and
                  rankings['local'].actual_method.eq('local').all())
        ad = bool(ac and frozen[country].get('behavioral',False) and len(rankings['behavioral']) and
                  rankings['behavioral'].actual_method.eq('behavioral').all())
        for method,ranking in rankings.items():
            if details:
                recommendations.append(ranking)
            for k in model.config['budgets']:
                rec = ranking.head(k)
                r = t.records(rec.product_id.tolist())
                baseline = t.records(rankings['global'].head(k).product_id.tolist())
                actual_method = str(rec.actual_method.iloc[0]) if len(rec) else 'unavailable'
                cohorts = ['operational']+(['AC'] if ac and method in ('global','local','hybrid') else [])+(
                    ['AD'] if ad and method in ('global','local','hybrid','behavioral') else [])
                for cohort in cohorts+(['warm_item'] if details else []):
                    rr = t.records(rec.product_id.tolist(),warm_only=True) if cohort=='warm_item' else r
                    for metric,(value,num,denom) in metrics(rr).items():
                        evaluations.append({**meta,'country':country,'method':method,'k':k,'metric':metric,
                            'value':value,'numerator':num,'denominator':denom,'evaluation_order_count':len(rr),
                            'partition':'test','evaluation_period':f"{origin['test_start']}/{origin['end']}",
                            'cohort_id':cohort,'eligible_market_count':len(countries),
                            'actual_method':actual_method,'fallback_count':int(rec.fallback.sum()),
                            'actual_k':len(rec)})
                base_score = baseline.hit.mean()
                pp,rel = improvements(r.hit.mean(),base_score)
                jaccard,overlap_count = overlap(rec.product_id,rankings['global'].head(k).product_id)
                diagnostics.append({**meta,'country':country,'method':method,'k':k,
                    'absolute_improvement_pp':pp,'relative_improvement':rel,'overlap':jaccard,
                    'overlap_count':overlap_count,'orders':len(r),'catalog_size':len(model.catalog),
                    'outside_item_share':ratio(r.outside_items.sum(),r['items'].sum()),
                    'outside_value_share':ratio(r.outside_value.sum(),r.total_value.sum()),
                    'only_outside_orders':int(r.only_outside.sum()),'actual_k':len(rec)})
                if details:
                    records.append(attach(r, {**meta,'method':method,'k':k}))
    evaluation=pd.DataFrame(evaluations)
    if len(evaluation):
        evaluation['eligible_market_count']=evaluation.groupby(['cohort_id','method','k','metric']).country.transform('nunique')
    return { 'evaluation':evaluation,
        'recommendations':pd.concat(recommendations,ignore_index=True) if recommendations else pd.DataFrame(),
        'records':pd.concat(records,ignore_index=True) if records else pd.DataFrame(),
        'ranking_diagnostics':pd.DataFrame(diagnostics),'selection':pd.DataFrame(selection_rows)}


def run_tests(data,origin_list,dataset='uci'):
    protocol = check_frozen(dataset)
    config = settings()
    out = ROOT/'results'/dataset
    selections = pd.read_parquet(out/'selection_validation.parquet')
    outputs = {}
    def add(name,df):
        outputs.setdefault(name,[]).append(df)
    for experiment,catalog in [('primary','all'),('recency','recency')]:
        for origin in origin_list:
            print(f"Final {experiment} {origin['origin_id']}",flush=True)
            history = partition(data,origin['start'],origin['test_start'])
            target = partition(data,origin['test_start'],origin['end'])
            model = fit(history,origin['test_start'],origin['origin_id'],config,catalog)
            state = selections[(selections.origin_id==origin['origin_id'])&(selections.experiment_id==experiment)]
            result = evaluate_market(model,target,origin,state,experiment,details=experiment=='primary')
            for name,df in result.items():
                if len(df):
                    add(name,df)
            meta = metadata(model,origin,experiment)
            new = target[~target.country.isin(state.country)]
            for c in sorted(new.country.unique()):
                t = Target(new[new.country==c],model.catalog)
                rec = model.recommend(c,10,'global')
                for metric,(value,num,den) in metrics(t.records(rec.product_id.tolist())).items():
                    add('new_market_diagnostic',pd.DataFrame([{**meta,'country':c,'method':'global',
                        'metric':metric,'value':value,'numerator':num,'denominator':den,
                        'evaluation_order_count':t.n,'reason':'Market unobserved in training'}]))
            if experiment!='primary':
                continue
            add('market_history',attach(historical_features(model),meta))
            recommendations = result['recommendations']
            coverage = []
            for cohort in ('operational','AC','AD'):
                members=set(result['evaluation'].loc[result['evaluation'].cohort_id==cohort,'country'])
                for k in config['budgets']:
                    for method,g in recommendations[(recommendations['rank']<=k)&recommendations.country.isin(members)].groupby('method'):
                        count = g.product_id.nunique()
                        coverage.append({'method':method,'k':k,'recommended_products':count,
                            'catalog_size':len(model.catalog),'product_coverage':count/max(len(model.catalog),1),
                            'markets':g.country.nunique(),'cohort_id':cohort})
            add('assortment_coverage',attach(pd.DataFrame(coverage),meta))
            add('community_diagnostics',attach(pd.DataFrame(model.community_diagnostics),meta))
            add('community_products',attach(pd.DataFrame(model.community_products),meta))
            add('community_composition',attach(pd.DataFrame(model.community_composition),meta))
            p,examples = evaluate_personalized(model,target)
            add('personalized_evaluation',attach(p,meta))
            add('personalized_examples',attach(examples,meta))
            eligible = [c for c in state.country if model.count(c)>=config['associations']['min_baskets']]
            a,r,f = evaluate_associations(model,target,eligible)
            add('association_evaluation',attach(a,meta))
            add('associations',attach(r,meta))
            add('association_future',attach(f,meta))
            # Threshold sensitivities reuse frozen validation evidence and final rankings.
            for threshold in config['strategy']['sensitivity']:
                changed = state.copy()
                for i,s in changed.iterrows():
                    chosen,reason = choose_strategy(json.loads(s.evidence),[s.month1_orders,s.month2_orders],
                                                   config['strategy'],threshold)
                    changed.loc[i,'selected_method'] = chosen
                    changed.loc[i,'reason'] = reason
                sens = evaluate_market(model,target,origin,changed,f'threshold_{threshold:g}',details=False)
                add('threshold_sensitivity',sens['evaluation'][sens['evaluation'].method=='policy'])
    for name,frames in outputs.items():
        table = pd.concat(frames,ignore_index=True)
        destination = ROOT/'results/private'/dataset if name=='records' else out
        save_table(destination/f'{name}.parquet',table)
    evaluation = pd.read_parquet(out/'evaluation.parquet')
    save_table(out/'aggregate_evaluation.parquet',aggregate_evaluation(evaluation))
    build_uncertainty(dataset)
    protocol['test_results_opened'] = True
    protocol['completed_at'] = now()
    json_write(out/'protocol.json',protocol)


def build_uncertainty(dataset):
    config = settings()
    records = pd.read_parquet(ROOT/'results/private'/dataset/'records.parquet')
    records = records[(records.k==10)&(records.experiment_id=='primary')]
    global_r = records[records.method=='global'][['origin_id','order_id','hit']].rename(columns={'hit':'global_hit'})
    paired = records[records.method.isin(['local','hybrid','behavioral','policy','transfer','greedy_global','greedy_local',
        'similarity_product','similarity_category','global_no_uk'])].merge(
        global_r,on=['origin_id','order_id'],validate='many_to_one')
    paired['difference'] = paired.hit.astype(float)-paired.global_hit.astype(float)
    rows = []
    for (origin,country,method),g in paired.groupby(['origin_id','country','method']):
        rows.append({'dataset_id':dataset,'origin_id':origin,'country':country,'method':method,
            **paired_bootstrap(g,config['robustness']['bootstrap_replicates'],config['seed'])})
    for method,g in paired.groupby('method'):
        for aggregation in ('micro','macro'):
            rows.append({'dataset_id':dataset,'origin_id':'POOLED','country':'ALL','method':method,
                **paired_bootstrap(g,config['robustness']['bootstrap_replicates'],config['seed'],aggregation)})
    table=pd.DataFrame(rows)
    table.loc[table.low_support,['lower','upper']]=np.nan
    save_table(ROOT/'results'/dataset/'uncertainty.parquet',table)


def historical_features(model):
    """Market diagnostics available before the historical campaign begins."""
    rows = []
    reference = model.config['datasets'].get(model.dataset_id,{}).get('reference')
    provenance_path=ROOT/'results'/model.dataset_id/'provenance.json'
    if reference is None and provenance_path.exists():
        provenance=json.loads(provenance_path.read_text(encoding='utf-8'))
        reference=provenance.get('coverage',{}).get('reference_market')
    if model.dataset_id=='thelook' and reference not in model.countries:
        raise ValueError('TheLook requires its fixed initial-training reference market from snapshot provenance')
    if reference not in model.countries:
        reference = max(model.countries,key=lambda c:model.count(c)) if model.countries else None
    latest = model.history[model.history.order_datetime>=model.cutoff-pd.Timedelta(days=90)]
    earlier = model.history[(model.history.order_datetime>=model.cutoff-pd.Timedelta(days=180)) &
                            (model.history.order_datetime<model.cutoff-pd.Timedelta(days=90))]
    for country,indices in model.country_rows.items():
        orders = model.orders.iloc[indices]
        counts = model.local_counts[country]
        p = counts / max(counts.sum(),1)
        identified = orders[orders.customer_id.notna()]
        customers = identified.customer_id.value_counts()
        similarities = []
        vec = model.local(country)
        reference_similarity = np.nan
        for other in model.countries:
            v = model.local(other)
            sim = np.dot(vec,v)/max(np.linalg.norm(vec)*np.linalg.norm(v),1e-300)
            if other!=country:
                similarities.append(sim)
            if other==reference:
                reference_similarity = sim
        rankings = []
        for period in (earlier,latest):
            frequencies = period[period.country==country].groupby('product_id').order_id.nunique()
            frequencies = frequencies.rename('frequency').reset_index().sort_values(
                ['frequency','product_id'],ascending=[False,True])
            rankings.append(frequencies.head(10).product_id.tolist())
        stability,_ = overlap(*rankings)
        local_top = model.products[np.lexsort((model.products,-counts))[:10]]
        global_top = model.products[model.global_rank[:10]]
        ranking_overlap,_ = overlap(local_top,global_top)
        rows.append({'country':country,'historical_orders':len(orders),
            'identified_order_share':len(identified)/max(len(orders),1),
            'customers':len(customers),'repeat_order_share':ratio((customers-1).clip(lower=0).sum(),len(identified)),
            'product_concentration_hhi':float(np.sum(p*p)),
            'largest_customer_order_share':float(customers.max()/max(len(orders),1)) if len(customers) else np.nan,
            'local_global_overlap':ranking_overlap,'top10_stability':stability,
            'reference_similarity':reference_similarity,
            'max_neighbor_similarity':max(similarities) if similarities else np.nan})
    return pd.DataFrame(rows)
