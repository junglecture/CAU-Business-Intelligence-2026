"""Replay separate personalized tasks and verify raw TheLook availability times.

Recommendation methods are reused; metric arithmetic is independently written.
No individual customer outputs are published.
"""
import argparse
import json
import time

import numpy as np
import pandas as pd

from src.common import ROOT, checksum, json_write, now, settings
from src.evaluation.experiments import check_frozen, fit


def verify_thelook_source(data):
    folder = ROOT/'data/raw/thelook/local'
    items = pd.read_csv(folder/'order_items.csv', usecols=['id','order_id','product_id','created_at','delivered_at','sale_price'])
    orders = pd.read_csv(folder/'orders.csv', usecols=['order_id','user_id','created_at','delivered_at','num_of_item'])
    users = pd.read_csv(folder/'users.csv', usecols=['id','country','created_at']).rename(columns={'id':'user_id','created_at':'user_created'})
    assert items.id.is_unique and orders.order_id.is_unique
    assert items.groupby('order_id').size().eq(orders.set_index('order_id').num_of_item).all()
    joined = items.merge(orders,on='order_id',suffixes=('_item','_order'),validate='many_to_one').merge(users,on='user_id',validate='many_to_one')
    times = ['created_at_item','created_at_order','delivered_at_item','delivered_at_order','user_created']
    for column in times:
        joined[column] = pd.to_datetime(joined[column],utc=True,format='mixed').dt.tz_localize(None)
    good = joined.delivered_at_item.notna() & joined.delivered_at_order.notna()
    invalid = (~np.isfinite(joined.sale_price) | joined.sale_price.le(0) | joined.country.isna() |
               joined.user_created.gt(joined.created_at_order))
    good_orders = good.groupby(joined.order_id).all() & ~invalid.groupby(joined.order_id).any()
    source = joined[joined.order_id.isin(good_orders[good_orders].index)].copy()
    source['order_datetime'] = source[times[:4]].max(axis=1).groupby(source.order_id).transform('max')
    expected = source.assign(order_id='thelook:'+source.order_id.astype(str),
                             product_id=source.product_id.astype(str),customer_id=source.user_id.astype(str))
    expected['country'] = expected.country.replace({'Brasil':'Brazil','Deutschland':'Germany','Espa\u00f1a':'Spain','Espa\ufffda':'Spain'})
    # Equal products on distinct source item IDs remain separate units.
    expected = expected.groupby(['order_id','product_id','customer_id','country','order_datetime']).agg(
        quantity=('id','size'),value=('sale_price','sum')).sort_index()
    actual = data.groupby(['order_id','product_id','customer_id','country','order_datetime']).agg(
        quantity=('quantity','sum'),value=('transaction_value','sum')).sort_index()
    assert list(expected.index) == list(actual.index)
    np.testing.assert_allclose(expected,actual,rtol=1e-12)
    return {'raw_delivered_lines_reconstructed':len(source),'raw_delivered_orders_reconstructed':source.order_id.nunique(),
            'independent_max_availability_time_matches':True,'final_status_or_returns_used':False}


def run(dataset):
    started = time.perf_counter()
    directory = ROOT/'results'/dataset
    protocol = check_frozen(dataset)
    data = pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    stored = pd.read_parquet(directory/'personalized_evaluation.parquet')
    source = verify_thelook_source(data) if dataset == 'thelook' else {}
    checked = 0
    for period in protocol['origins']:
        print(f'Independent personalized arithmetic: {dataset} {period["origin_id"]}',flush=True)
        history = data[(data.order_datetime >= period['start']) & (data.order_datetime < period['test_start'])]
        target = data[(data.order_datetime >= period['test_start']) & (data.order_datetime < period['end'])]
        model = fit(history,period['test_start'],period['origin_id'],settings())
        # The algorithms are fixed. This audit only recomputes their reported
        # outcomes using direct Python sets, per-customer and per-order weights.
        model.fit_collaborative()
        profiles = {customer:set(group.product_id) for customer,group in history[history.customer_id.notna()].groupby('customer_id')}
        for novel in [False,True]:
            for k in [5,10,20]:
                totals = {}
                for customer, group in target[target.customer_id.notna()].groupby('customer_id'):
                    profile = profiles.get(customer,set())
                    future = group[~group.product_id.isin(profile)] if novel else group
                    if future.empty:
                        continue
                    products = set(future.product_id)
                    baskets = list(future.groupby('order_id').product_id.agg(set))
                    for method in ['global','local','collaborative']:
                        ranking, metadata = model.personalized(customer,k,novel,method)
                        assert set(ranking) <= model.catalog
                        if novel:
                            assert not set(ranking) & profile
                        key = ('warm' if customer in model.ci else 'cold',method)
                        acc = totals.setdefault(key,{'recalls':[],'hits':0,'orders':0,'fallback':[]})
                        acc['recalls'].append(len(set(ranking) & products)/len(products))
                        acc['hits'] += sum(bool(set(ranking) & basket) for basket in baskets)
                        acc['orders'] += len(baskets)
                        acc['fallback'].append(metadata['fallback_count'] > 0 or metadata['actual_method'] != method)
                for (cohort,method), acc in totals.items():
                    row = stored[(stored.origin_id == period['origin_id']) & (stored.protocol == ('novel' if novel else 'repeat')) &
                        (stored.k == k) & (stored.cohort == cohort) & (stored.method == method)].iloc[0]
                    assert row.customers == len(acc['recalls']) and row.orders == acc['orders']
                    assert np.isclose(row.customer_recall,np.mean(acc['recalls']))
                    assert np.isclose(row.hit_rate,acc['hits']/acc['orders'])
                    assert np.isclose(row.fallback_rate,np.mean(acc['fallback']))
                    checked += 1
        del model
    receipt = {'dataset_id':dataset,'command':f'python -m scripts.audit_secondary_tasks --dataset {dataset}',
        'completed_at':now(),'runtime_seconds':time.perf_counter()-started,'status':'passed',
        'personalized_aggregate_rows_checked':checked,'separate_task_denominators_verified':True,**source,
        'implementation_sha256':checksum(ROOT/'scripts/audit_secondary_tasks.py'),
        'canonical_sha256':checksum(ROOT/'data/processed'/f'{dataset}.parquet'),
        'personalized_evaluation_sha256':checksum(directory/'personalized_evaluation.parquet'),
        'fitted_model_sources':{name:checksum(ROOT/name) for name in ['src/recommendations/models.py','src/analytics/demand.py','src/common.py']}}
    json_write(directory/'secondary_task_audit.json',receipt)
    print(json.dumps(receipt,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],required=True)
    run(parser.parse_args().dataset)
