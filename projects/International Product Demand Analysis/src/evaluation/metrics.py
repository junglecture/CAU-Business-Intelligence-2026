"""Order contributions preserve unseen products and common denominators."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.common import ratio


def order_records(target, products, catalog=None, warm_only=False):
    d = target.copy()
    if warm_only:
        d = d[d.product_id.isin(catalog or set())]
    if d.empty:
        return pd.DataFrame(columns=['order_id','customer_id','country','order_datetime','hit',
            'recall','hits','items','selected_value','total_value','selected_quantity',
            'total_quantity','outside_items','outside_value','only_outside'])
    d['selected'] = d.product_id.isin(set(products))
    d['selected_value'] = d.transaction_value.where(d.selected, 0)
    d['selected_quantity'] = d.quantity.where(d.selected, 0)
    d['selected_product'] = d.product_id.where(d.selected)
    d['outside'] = ~d.product_id.isin(catalog) if catalog is not None else False
    d['outside_product'] = d.product_id.where(d.outside)
    d['outside_value'] = d.transaction_value.where(d.outside, 0)
    r = d.groupby('order_id', sort=True).agg(customer_id=('customer_id','first'),
        country=('country','first'), order_datetime=('order_datetime','first'),
        hit=('selected','max'), hits=('selected_product','nunique'), items=('product_id','nunique'),
        selected_value=('selected_value','sum'), total_value=('transaction_value','sum'),
        selected_quantity=('selected_quantity','sum'), total_quantity=('quantity','sum'),
        outside_items=('outside_product','nunique'), outside_value=('outside_value','sum'))
    r['recall'] = r.hits / r['items']
    r['only_outside'] = r.outside_items == r['items']
    return r.reset_index()


def metrics(records):
    n = len(records)
    return {
        'hit_rate': (ratio(records.hit.sum(),n), float(records.hit.sum()), n),
        'recall': (ratio(records.recall.sum(),n), float(records.recall.sum()), n),
        'value_coverage': (ratio(records.selected_value.sum(),records.total_value.sum()),
            float(records.selected_value.sum()), float(records.total_value.sum())),
        'quantity_coverage': (ratio(records.selected_quantity.sum(),records.total_quantity.sum()),
            float(records.selected_quantity.sum()), float(records.total_quantity.sum()))}


def overlap(a,b):
    a,b = set(a),set(b)
    return ratio(len(a&b),len(a|b)),len(a&b)


def improvements(value, baseline):
    return (value-baseline)*100, ratio(value-baseline,baseline)*100


def aggregate_evaluation(df):
    """Pool each country's numerators first, then macro-average countries."""
    keys = ['dataset_id','experiment_id','cohort_id','method','k','metric']
    selected = df[df.partition == 'test'].copy()
    rows = []
    for key, group in selected.groupby(keys, dropna=False):
        pooled = group.groupby('country')[['numerator','denominator']].sum(min_count=1)
        pooled['value'] = pooled.numerator / pooled.denominator.replace(0,np.nan)
        meta = dict(zip(keys,key))
        rows.append({**meta, 'aggregation':'pooled_country_macro',
            'value':pooled.value.mean(), 'country_count':int(pooled.value.notna().sum()),
            'order_count':int(group.evaluation_order_count.sum()),
            'origin_count':group.origin_id.nunique()})
        rows.append({**meta,'aggregation':'pooled_order_micro',
            'value':ratio(group.numerator.sum(min_count=1),group.denominator.sum(min_count=1)),
            'country_count':group.country.nunique(), 'order_count':int(group.evaluation_order_count.sum()),
            'origin_count':group.origin_id.nunique()})
    return pd.DataFrame(rows)
