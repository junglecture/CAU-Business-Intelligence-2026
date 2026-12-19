"""Full-market basket-complement evaluation with explicit availability/fallbacks."""
import argparse
import time

import numpy as np
import pandas as pd

from scripts.build_dashboard_artifacts import compact_associations
from src.analytics.associations import complements,rule_index
from src.common import ROOT,checksum,json_write,now,save_table,settings
from src.evaluation.experiments import check_frozen
from src.evaluation.split import partition
from src.recommendations.models import MarketModel


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],required=True)
    args=parser.parse_args()
    start=time.perf_counter()
    protocol=check_frozen(args.dataset)
    folder=ROOT/'results'/args.dataset
    compact_associations(folder)
    source=folder/'associations.parquet'
    rules=pd.read_parquet(source)
    data=pd.read_parquet(ROOT/'data/processed'/f'{args.dataset}.parquet')
    reports=[]
    cfg=settings()
    for origin in protocol['origins']:
        print('Operational complement evaluation',args.dataset,origin['origin_id'],flush=True)
        history=partition(data,origin['start'],origin['test_start'])
        target=partition(data,origin['test_start'],origin['end'])
        model=MarketModel(history,origin['test_start'],origin['origin_id'],cfg,fit_community=False)
        historical=rules[rules.origin_id==origin['origin_id']]
        if len(historical):
            assert historical.catalog_id.eq(model.catalog_id).all()
            assert historical.config_id.eq(model.config_id).all()
        global_index=rule_index(historical[historical.country=='GLOBAL'])
        for country in sorted(set(model.countries)|set(target.country)):
            local_index=rule_index(historical[historical.country==country])
            baskets=target[target.country==country].groupby('order_id').product_id.agg(set)
            eligible=[(basket,sorted(basket&model.catalog)) for basket in baskets if len(basket)>=2 and basket&model.catalog]
            cache={}
            for method in ['global_rules','global_popularity','local_rules','local_popularity']:
                hits,recalls=[],[]
                anchors,falls,global_falls,rule_fills=0,0,0,0
                unsupported=method=='local_popularity' and model.count(country)<cfg['local_min_orders']
                forced_global_rules=method=='local_rules' and model.count(country)<cfg['local_min_orders']
                execution='global_popularity' if unsupported else ('global_rules' if forced_global_rules else method)
                actual=execution
                if actual=='global_rules' and not global_index:
                    actual='global_popularity'
                elif actual=='local_rules' and not local_index:
                    actual='global_rules' if global_index else ('local_popularity' if model.count(country)>=cfg['local_min_orders'] else 'global_popularity')
                for basket,aa in eligible:
                    bh,br=[],[]
                    for anchor in aa:
                        key=(method,anchor)
                        if key not in cache:
                            cache[key]=complements(model,anchor,country,cfg['associations']['k'],global_index,local_index,execution)
                        products,meta=cache[key]
                        truth=basket-{anchor}
                        found=len(truth&set(products))
                        bh.append(float(found>0))
                        br.append(found/len(truth))
                        partial_local=(method=='local_popularity' and not unsupported and any(
                            model.local_counts[country][model.pi[p]]==0 for p in products))
                        anchors+=1
                        falls+=bool(unsupported or forced_global_rules or meta['global_fallback'] or meta['fallback_count'] or partial_local)
                        global_falls+=bool(forced_global_rules or meta['global_fallback'])
                        rule_fills+=bool('rules' in method and meta['fallback_count'])
                    hits.append(float(np.mean(bh)))
                    recalls.append(float(np.mean(br)))
                reports.append({'dataset_id':args.dataset,'origin_id':origin['origin_id'],'country':country,
                    'method':method,'actual_method':actual,'k':cfg['associations']['k'],
                    'hit_rate':float(np.mean(hits)) if hits else np.nan,'recall':float(np.mean(recalls)) if recalls else np.nan,
                    'basket_count':len(eligible),'total_baskets':len(baskets),'excluded_baskets':len(baskets)-len(eligible),
                    'anchor_count':anchors,'historical_orders':model.count(country),
                    'local_eligible':model.count(country)>=cfg['associations']['min_baskets'],
                    'fallback_rate':falls/anchors if anchors else np.nan,
                    'global_rule_fallback_rate':global_falls/anchors if anchors else np.nan,
                    'popularity_fill_rate':rule_fills/anchors if anchors else np.nan,
                    'reason':'Local popularity unsupported; global popularity used' if unsupported else
                             ('Local rules unsupported or absent; global rules then popularity fills used' if method=='local_rules' and not local_index else ''),
                    'catalog_id':model.catalog_id,'config_id':model.config_id,'fit_cutoff':origin['test_start'],
                    'cohort_id':'operational_complement_baskets','rules_source_sha256':checksum(source)})
    save_table(folder/'association_operational.parquet',reports)
    json_write(folder/'execution_association-operational.json',{'dataset_id':args.dataset,'exit_code':0,
        'command':f'python -m scripts.association_fallbacks --dataset {args.dataset}',
        'runtime_seconds':time.perf_counter()-start,'completed_at':now(),
        'rules_source_sha256':checksum(source),'exact_top5_preserved':True,
        'definition':'All target markets; baskets need two distinct items and at least one historical anchor. Unseen hidden targets retained. Anchor metrics averaged within basket.'})
    print('Completed',len(reports),'market/method/origin cases.',flush=True)


if __name__=='__main__':
    main()
