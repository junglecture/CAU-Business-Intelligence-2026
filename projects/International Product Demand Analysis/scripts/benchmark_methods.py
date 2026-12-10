"""Measure current prediction cost and replay saved real-data ranking outputs."""
import argparse
import json
import time

import numpy as np
import pandas as pd

from src.common import ROOT,checksum,json_write,now,save_table,settings
from src.evaluation.experiments import METHODS,check_frozen,fit
from src.evaluation.split import partition
from src.recommendations.models import Hybrid


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],required=True)
    args=parser.parse_args()
    start=time.perf_counter()
    protocol=check_frozen(args.dataset)
    folder=ROOT/'results'/args.dataset
    data=pd.read_parquet(ROOT/'data/processed'/f'{args.dataset}.parquet')
    source=pd.read_parquet(folder/'recommendations.parquet')
    selection=pd.read_parquet(folder/'selection_validation.parquet')
    rows=[]
    replayed=0
    for origin in protocol['origins']:
        print('Benchmark and replay',args.dataset,origin['origin_id'],flush=True)
        history=partition(data,origin['start'],origin['test_start'])
        fitting=time.perf_counter()
        model=fit(history,origin['test_start'],origin['origin_id'],settings(),cache=False)
        fit_seconds=time.perf_counter()-fitting
        state=selection[(selection.origin_id==origin['origin_id'])&(selection.experiment_id=='primary')].set_index('country')
        frozen={c:json.loads(r.eligibility) for c,r in state.iterrows()}
        countries=sorted(source[source.origin_id==origin['origin_id']].country.unique())
        for method in METHODS:
            model.greedy_cache.clear()
            model.transfer_cache.clear()
            for k in settings()['budgets']:
                started=time.perf_counter()
                for country in countries:
                    selected=state.loc[country] if country in state.index else state.iloc[0]
                    h=Hybrid(selected.hybrid_variant,float(selected.hybrid_parameter))
                    ranking=model.recommend(country,k,method,h,frozen)
                    expected=source[(source.origin_id==origin['origin_id'])&(source.country==country)&(source.method==method)].sort_values('rank').head(k)
                    assert ranking.product_id.tolist()==expected.product_id.tolist(),(country,method,k)
                    assert np.allclose(ranking.score,expected.score,rtol=0,atol=1e-12),(country,method,k)
                    replayed+=1
                rows.append({'dataset_id':args.dataset,'origin_id':origin['origin_id'],'method':method,'k':k,
                    'seconds':time.perf_counter()-started,'fit_seconds':fit_seconds,'markets':len(countries),
                    'historical_orders':len(model.orders),'catalog_size':len(model.products),
                    'measurement':'Current fitted-model prediction plus source comparison loop; first budget cold, later budgets may reuse caches; concurrent experimental jobs.'})
    save_table(folder/'method_runtime.parquet',rows)
    json_write(folder/'execution_benchmark.json',{'dataset_id':args.dataset,'exit_code':0,
        'command':f'python -m scripts.benchmark_methods --dataset {args.dataset}',
        'runtime_seconds':time.perf_counter()-start,'completed_at':now(),
        'exact_product_order_replays':replayed,'score_tolerance':1e-12,
        'source_recommendations_sha256':checksum(folder/'recommendations.parquet'),
        'implementation_sha256':checksum(ROOT/'src/recommendations/models.py')})
    print('Replayed',replayed,'saved rankings; current runtime table updated.',flush=True)


if __name__=='__main__':
    main()
