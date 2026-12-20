"""Publish an integrity manifest for precomputed analytical artifacts."""
from __future__ import annotations

import argparse
import json

import pandas as pd
import pyarrow.parquet as pq

from src.artifacts import build_manifest, load_manifest
from src.common import ROOT,checksum,json_write


def validate_completed_pipeline(directory):
    """A new manifest cannot make older experiment receipts current."""
    from src.evaluation.experiments import check_frozen
    protocol=check_frozen(directory.name)
    for phase in ['prepare','analysis','validate','test','revision','robustness','local-history']:
        path=directory/f'execution_{phase}.json'
        if not path.exists():
            raise ValueError(f'Complete the {phase} phase before publishing research artifacts.')
        receipt=json.loads(path.read_text(encoding='utf-8'))
        completed=receipt.get('completed_at',receipt.get('finished_at_utc'))
        stale=(phase in ['test','revision','robustness','local-history'] and completed and
               pd.Timestamp(completed)<pd.Timestamp(protocol['frozen_at']))
        if receipt.get('exit_code')!=0 or not completed or stale:
            raise ValueError(f'{phase} evidence is failed or predates the current frozen experiment.')
    required=['evaluation','recommendations','selection','robustness','history_availability',
              'revision_evaluation','revision_summary','revision_recommendations','revision_uncertainty',
              'policy_decisions','strategy_availability','cold_start']
    for name in required:
        if not (directory/f'{name}.parquet').exists():
            raise ValueError(f'Incomplete analytical artifact set: missing {name}.')
    return protocol


def history_gain_tables(history):
    """Paired percentage-point gains under identical seed/country targets."""
    if not history.status.eq('completed').any():
        base=['dataset_id','config_id','origin_id','country','n','seed','method','k','metric']
        return (pd.DataFrame(columns=base+['gain_pp','value','global_value','denominator','global_denominator']),
                pd.DataFrame(columns=[c for c in base if c!='seed']+['mean_gain_pp','std_gain_pp','seed_count','defined_seed_count']))
    rows=history[(history.status=='completed')&(history.cohort_id=='operational')].copy()
    keys=['dataset_id','origin_id','country','n','seed','k','metric']
    keys += [field for field in ['config_id','catalog_id','fit_cutoff'] if field in rows]
    baseline=rows[rows.method=='global'][keys+['value','denominator']].rename(
        columns={'value':'global_value','denominator':'global_denominator'})
    paired=rows.merge(baseline,on=keys,how='left',validate='many_to_one')
    if not paired.denominator.eq(paired.global_denominator).all():
        raise ValueError('Local-history comparison denominators differ from global')
    paired['gain_pp']=100*(paired.value-paired.global_value)
    paired['actual_method']=paired.get('actual_method',paired.method)
    paired['has_fallback']=paired.get('fallback_count',pd.Series(0,index=paired.index)).fillna(0).gt(0)
    groups=['dataset_id','config_id','origin_id','country','n','method','k','metric']
    summary=paired.groupby(groups,as_index=False).agg(mean_gain_pp=('gain_pp','mean'),
        std_gain_pp=('gain_pp','std'),minimum_gain_pp=('gain_pp','min'),maximum_gain_pp=('gain_pp','max'),
        seed_count=('seed','nunique'),defined_seed_count=('gain_pp','count'),
        actual_methods=('actual_method',lambda values:', '.join(sorted(set(values.dropna().astype(str))))),
        fallback_seed_count=('has_fallback','sum'))
    return paired,summary


def publish_history_gains(directory):
    path=directory/'history_availability.parquet'
    if path.exists():
        paired,summary=history_gain_tables(pd.read_parquet(path))
        paired.to_parquet(directory/'history_gains.parquet',index=False)
        summary.to_parquet(directory/'history_gain_summary.parquet',index=False)
        history_common_curves(paired).to_parquet(directory/'history_common_curves.parquet',index=False)


def history_common_curves(paired):
    """Hold market/origin composition fixed when comparing history sample sizes."""
    data=paired[(paired.k==10)&(paired.metric=='hit_rate')&paired.method.isin(['local','hybrid'])]
    rows=[]
    columns=['dataset_id','grid_span','n','method','mean_gain_pp','mean_seed_std_pp','negative_seed_share',
             'market_origin_units','defined_units','markets','included_markets','interpretation']
    if data.empty:
        return pd.DataFrame(columns=columns)
    for span in [[50,100,200],[50,100,200,500,1000]]:
        units=data.groupby(['origin_id','country']).n.agg(set)
        common={key for key,values in units.items() if set(span).issubset(values)}
        selected=data[[tuple(key) in common for key in data[['origin_id','country']].to_numpy()]]
        selected=selected[selected.n.isin(span)]
        for (dataset,n,method),group in selected.groupby(['dataset_id','n','method']):
            unit=group.groupby(['origin_id','country']).gain_pp.agg(['mean','std'])
            rows.append({'dataset_id':dataset,'grid_span':','.join(map(str,span)),'n':n,'method':method,
                'mean_gain_pp':float(unit['mean'].mean()),'mean_seed_std_pp':float(unit['std'].mean()),
                'negative_seed_share':float(group.loc[group.gain_pp.notna(),'gain_pp'].lt(0).mean()),'market_origin_units':len(unit),
                'defined_units':int(unit['mean'].notna().sum()),
                'markets':group.country.nunique(),'included_markets':', '.join(sorted(group.country.unique())),
                'interpretation':'Equal market-origin units present at every displayed n; seed standard deviation is not a confidence interval.'})
    return pd.DataFrame(rows,columns=columns)


def compact_associations(directory):
    """Keep all mined rules privately; publish exact top-30 anchor prefixes.

    Batch top-30 candidates suffice for an exact global top-30 merge. Mining
    thresholds, evaluation predictions and every eligible anchor are unchanged.
    """
    path=directory/'associations.parquet'
    if not path.exists():
        return
    receipt_path=directory/'rule_publication.json'
    previous=json.loads(receipt_path.read_text(encoding='utf-8')) if receipt_path.exists() else {}
    if previous.get('published_sha256')==checksum(path):
        return
    full=ROOT/'results/private'/directory.name/'associations_full.parquet'
    full.parent.mkdir(parents=True,exist_ok=True)
    if ROOT.resolve() not in path.resolve().parents or ROOT.resolve() not in full.resolve().parents:
        raise ValueError('Rule artifacts must remain within the project')
    path.replace(full)
    contexts=['dataset_id','origin_id','country','antecedent']
    sorting=contexts+['confidence','lift','copurchase_count','consequent']
    ascending=[True]*len(contexts)+[False,False,False,True]
    file=pq.ParquetFile(full)
    candidates=[]
    for batch in file.iter_batches(batch_size=100000):
        frame=batch.to_pandas()
        candidates.append(frame.sort_values(sorting,ascending=ascending).groupby(contexts,sort=False).head(30))
    selected=(pd.concat(candidates,ignore_index=True).sort_values(sorting,ascending=ascending).groupby(contexts,sort=False).head(30)
              if candidates else pd.read_parquet(full))
    selected.to_parquet(path,index=False)
    json_write(receipt_path,{'full_rows':file.metadata.num_rows,'published_rows':len(selected),
        'anchor_contexts':len(selected[contexts].drop_duplicates()),'rules_per_anchor_limit':30,
        'full_sha256':checksum(full),'published_sha256':checksum(path),
        'full_table':'results/private/'+directory.name+'/associations_full.parquet',
        'evaluation_changed':False,'top5_predictions_preserved':True,
        'publication_rule':'Exact confidence/lift/count/product-id top-30 per historical origin, market and anchor; all eligible anchors retained.'})
    print(f'Published {len(selected):,} rules from {file.metadata.num_rows:,} mined rules; full table retained privately.',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', choices=['uci', 'thelook'], default='uci')
    args = parser.parse_args()
    directory = ROOT / 'results' / args.dataset
    validate_completed_pipeline(directory)
    examples=directory/'personalized_examples.parquet'
    if examples.exists():
        frame=pd.read_parquet(examples)
        # Example recommendations do not need a person's historical basket.
        frame.drop(columns=['profile_products','customer_id','order_id'],errors='ignore').to_parquet(examples,index=False)
    compact_associations(directory)
    from scripts.complete_contexts import publish_assortment_coverage
    publish_assortment_coverage(directory)
    publish_history_gains(directory)
    origins_path=directory/'origins.json'
    origin_rows=json.loads(origins_path.read_text(encoding='utf-8')) if origins_path.exists() else None
    manifest = build_manifest(directory,origins=origin_rows)
    load_manifest(directory)
    print(f"Verified {len(manifest['files'])} {args.dataset} artifacts; configuration {manifest['config_id'][:12]}.")


if __name__ == '__main__':
    main()
