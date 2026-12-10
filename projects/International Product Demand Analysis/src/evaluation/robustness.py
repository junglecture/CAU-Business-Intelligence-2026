"""Predeclared robustness and complete-order local-history restrictions."""
from __future__ import annotations

import copy
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from src.common import ROOT, digest, json_write, save_table, settings
from src.evaluation.experiments import check_frozen, evaluate_market, fit, validation_state
from src.evaluation.split import partition


def volume_filter(history, target, config, kind):
    q = config['robustness']['quantile']
    if kind=='high_volume':
        totals = history.groupby('order_id').quantity.sum()
        threshold = float(totals.quantile(q))
        flagged = set(totals[totals>threshold].index)
        future_totals = target.groupby('order_id').quantity.sum()
        future_ids = set(future_totals[future_totals>threshold].index)
        return history[~history.order_id.isin(flagged)],target[~target.order_id.isin(future_ids)],{
            'threshold':threshold,'historical_flagged_orders':len(flagged),
            'target_flagged_orders':len(future_ids),'tie_rule':'strictly above training quantile'}
    totals = history[history.customer_id.notna()].groupby('customer_id').quantity.sum()
    threshold = float(totals.quantile(q))
    ids = set(totals[totals>threshold].index)
    removed = history[history.customer_id.isin(ids)]
    return history[~history.customer_id.isin(ids)],target[~target.customer_id.isin(ids)],{
        'threshold':threshold,'dominant_customers':len(ids),
        'historical_flagged_orders':removed.order_id.nunique(),
        'target_flagged_orders':target[target.customer_id.isin(ids)].order_id.nunique(),
        'tie_rule':'strictly above training quantile; anonymous retained'}


def restrict_history(history, country, n, seed):
    ids = np.array(sorted(history.loc[history.country==country,'order_id'].unique()),dtype=str)
    if len(ids)<n:
        raise ValueError('Insufficient complete local historical orders')
    selected = np.random.default_rng(seed).choice(ids,n,replace=False)
    return history[(history.country!=country)|history.order_id.isin(selected)].copy()


def scenario(data,origin,config,name,local_cell=None):
    train = partition(data,origin['start'],origin['validation_start'])
    validation = partition(data,origin['validation_start'],origin['test_start'])
    history = partition(data,origin['start'],origin['test_start'])
    target = partition(data,origin['test_start'],origin['end'])
    measure = name.removeprefix('measure_') if name.startswith('measure_') else 'orders'
    customer_weighted = name=='behavior_customer'
    extra = {}
    if name in ('high_volume','dominant_customer'):
        train,validation,training_meta = volume_filter(train,validation,config,name)
        history,target,extra = volume_filter(history,target,config,name)
        extra['training_threshold'] = training_meta['threshold']
    elif name in ('identified_only','identified_history'):
        train,history = train[train.customer_id.notna()],history[history.customer_id.notna()]
        if name=='identified_only':
            validation,target = validation[validation.customer_id.notna()],target[target.customer_id.notna()]
    elif local_cell:
        country,n,seed = local_cell
        train = restrict_history(train,country,n,seed)
        history = restrict_history(history,country,n,seed)
        extra = {'restricted_country':country,'n':n,'seed':seed}
    fit_community = True
    if local_cell:
        # Other markets only contribute global hybrid-validation scores here.
        # Their behavioral choices are never evaluated in a single-market cell.
        # A target ineligible before validation cannot use communities after refit.
        local_orders=train[train.country==local_cell[0]].drop_duplicates('order_id')
        b=config['behavioral']
        fit_community=bool(len(local_orders)>=b['min_orders'] and
            local_orders.customer_id.nunique()>=b['min_customers'] and
            local_orders.customer_id.notna().sum()>=b['min_identified_orders'])
    train_model = fit(train,origin['validation_start'],origin['origin_id'],config,measure=measure,cache=False,fit_community=fit_community)
    state,_,_ = validation_state(train_model,validation,origin,config,customer_weighted)
    model = fit(history,origin['test_start'],origin['origin_id'],config,measure=measure,cache=False,fit_community=fit_community)
    result = evaluate_market(model,target,origin,state,name,
        countries=[local_cell[0]] if local_cell else None,customer_weighted=customer_weighted,details=False)
    e = result['evaluation']
    e['scenario_config_id'] = digest(config)
    e['config_id'] = digest(settings())
    e['status'] = 'completed'
    for k,v in extra.items():
        e[k] = v
    return e


def run_robustness(data,origin_list,dataset='uci'):
    check_frozen(dataset)
    config = settings()
    rows = []
    names = ['high_volume','dominant_customer','measure_customers','measure_quantity','measure_value',
             'behavior_customer','identified_only','identified_history']
    for threshold in config['eligibility_sensitivity']:
        if threshold != config['local_min_orders']:
            names.append(f'eligibility_{threshold}')
    for name in names:
        for origin in origin_list:
            print(f"Robustness {name} {origin['origin_id']}",flush=True)
            cfg = copy.deepcopy(config)
            if name.startswith('eligibility_'):
                cfg['local_min_orders'] = int(name.split('_')[1])
            rows.append(scenario(data,origin,cfg,name))
            save_table(ROOT/'results/private'/dataset/'robustness_checkpoint.parquet',pd.concat(rows,ignore_index=True))
    save_table(ROOT/'results'/dataset/'robustness.parquet',pd.concat(rows,ignore_index=True))


_LOCAL_DATA = None


def _initialize_local(dataset):
    global _LOCAL_DATA
    _LOCAL_DATA = pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')


def _local_task(task):
    origin,country,n,seed = task
    config = settings()
    result = scenario(_LOCAL_DATA,origin,config,'local_history',(country,n,seed))
    return result


def local_run_identity(protocol, config, origin_list):
    """Resolved settings and effective implementation, not an obsolete base hash."""
    irrelevant={'src/evaluation/uncertainty.py','src/evaluation/personalized.py',
        'src/strategy/shrinkage.py','src/analytics/associations.py','src/artifacts.py',
        'src/data/local_thelook.py','src/data/thelook.py','src/data/download.py','src/data/preprocessing.py'}
    sources={name:value for name,value in protocol.get('effective_source_files',protocol['source_files']).items()
             if name not in irrelevant and not name.startswith('config/')}
    # An audited scheduling-only edit can retain an exact earlier numerical key.
    # Any subsequent, unapproved source hash still invalidates the checkpoint.
    for name,compatibility in protocol.get('local_history_source_compatibility',{}).items():
        if sources.get(name)==compatibility['effective_sha256']:
            sources[name]=compatibility['compatible_sha256']
    return digest({'canonical':protocol['source_checksum'], 'config':config,
        'source':sources,
        'origins':origin_list, 'validation':protocol['validation_artifacts'],
        'pipeline_version':2, 'preprocessing':protocol.get('preprocessing_fingerprint')})


def run_local_history(data,origin_list,dataset='uci',workers=None):
    protocol = check_frozen(dataset)
    config = settings()
    out = ROOT/'results/private'/dataset/'history_availability_checkpoint.parquet'
    run_id = local_run_identity(protocol,config,origin_list)
    rows = []
    completed = set()
    if out.exists():
        previous = pd.read_parquet(out)
        previous = previous[previous.run_id==run_id]
        if len(previous):
            rows.append(previous)
            completed = set(zip(previous.origin_id,previous.restricted_country,previous.n,previous.seed))
    tasks = []
    infeasible = []
    for origin in origin_list:
        train = partition(data,origin['start'],origin['validation_start'])
        counts = train.drop_duplicates('order_id').groupby('country').size()
        for country,count in counts.items():
            for n in config['robustness']['local_sizes']:
                for seed in config['robustness']['local_seeds']:
                    key = (origin['origin_id'],country,n,seed)
                    if key in completed:
                        continue
                    if count<n:
                        infeasible.append({'origin_id':origin['origin_id'],'restricted_country':country,
                            'country':country,'n':n,'seed':seed,'status':'infeasible',
                            'reason':f'{count} historical orders < {n}','run_id':run_id,'dataset_id':dataset})
                    else:
                        tasks.append((origin,country,n,seed))
    if infeasible:
        rows.append(pd.DataFrame(infeasible))
    save_table(out,pd.concat(rows,ignore_index=True) if rows else pd.DataFrame())
    print(f'Local-history: {len(tasks)} feasible remaining fits, {len(infeasible)} infeasible cells',flush=True)
    if not tasks:
        save_table(ROOT/'results'/dataset/'history_availability.parquet',pd.concat(rows,ignore_index=True))
        return
    import psutil
    requested_workers=workers or config['robustness']['process_workers']
    available_bytes=psutil.virtual_memory().available
    worker_bytes=(1 if dataset=='thelook' else 2)*1024**3
    actual_workers=min(requested_workers,max(1,int(available_bytes//worker_bytes)))
    json_write(ROOT/'results'/dataset/'local_history_resources.json',{
        'requested_workers':requested_workers,'actual_workers':actual_workers,
        'available_bytes_at_start':available_bytes,'reserved_bytes_per_worker':worker_bytes,
        'feasible_remaining_cells':len(tasks),'infeasible_cells':len(infeasible),
        'sizes':config['robustness']['local_sizes'],'seeds':config['robustness']['local_seeds'],
        'sampling_reduced':False})
    print(f'Local-history using {actual_workers} workers under available-memory budget',flush=True)
    with ProcessPoolExecutor(max_workers=actual_workers,
            initializer=_initialize_local,initargs=(dataset,)) as executor:
        for i,result in enumerate(executor.map(_local_task,tasks),1):
            result['run_id'] = run_id
            rows.append(result)
            if i%5==0 or i==len(tasks):
                save_table(out,pd.concat(rows,ignore_index=True))
                print(f'Local-history completed {i}/{len(tasks)}',flush=True)
    save_table(ROOT/'results'/dataset/'history_availability.parquet',pd.concat(rows,ignore_index=True))
