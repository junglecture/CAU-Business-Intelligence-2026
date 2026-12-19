"""Descriptive market intelligence with distinct-order popularity as primary."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.common import ROOT, json_write, ratio, save_table, settings
from src.data.schema import orders, validate_schema
from src.analytics.market_similarity import market_similarity, similarity_over_time


def product_names(frame: pd.DataFrame) -> pd.Series:
    """Most frequent observed description with lexical tie-breaking at this cutoff."""
    counts = frame.groupby(['product_id', 'product_name'], observed=True).size().reset_index(name='n')
    chosen = counts.sort_values(['product_id', 'n', 'product_name'], ascending=[True, False, True], kind='stable').drop_duplicates('product_id')
    return chosen.set_index('product_id').product_name


def product_demand(frame: pd.DataFrame) -> pd.DataFrame:
    """All observed local products; the >=5 rule only flags highlighted lift."""
    if frame.empty:
        return pd.DataFrame()
    total_orders = frame.order_id.nunique()
    global_counts = frame.groupby('product_id', observed=True).order_id.nunique()
    global_penetration = global_counts / total_orders
    names = product_names(frame)
    pieces = []
    for country, local in frame.groupby('country', observed=True, sort=True):
        result = local.groupby('product_id', observed=True).agg(
            orders=('order_id', 'nunique'), customers=('customer_id', 'nunique'),
            quantity=('quantity', 'sum'), transaction_value=('transaction_value', 'sum'),
            lines=('order_id', 'size'),
        ).reset_index()
        result['dataset_id'] = str(frame.dataset_id.iloc[0])
        result['country'] = country
        result['product_name'] = result.product_id.map(names)
        result['penetration'] = result.orders / local.order_id.nunique()
        result['local_penetration'] = result.penetration
        result['global_orders'] = result.product_id.map(global_counts)
        result['global_penetration'] = result.product_id.map(global_penetration)
        result['local_demand_lift'] = result.penetration / result.global_penetration.replace(0, np.nan)
        result['lift_support_eligible'] = result.orders.ge(5)
        result['highlight_lift'] = result.lift_support_eligible & result.local_demand_lift.gt(1)
        rest_order_count = total_orders - local.order_id.nunique()
        result['rest_of_world_penetration'] = ((result.global_orders - result.orders) / rest_order_count
                                               if rest_order_count else np.nan)
        result['rest_of_world_lift'] = result.penetration / result.rest_of_world_penetration.replace(0, np.nan)
        pieces.append(result)
    return pd.concat(pieces, ignore_index=True)


def concentration(values: pd.Series) -> float:
    total = values.sum()
    return float(((values / total) ** 2).sum()) if total else float('nan')


def market_profiles(frame: pd.DataFrame) -> pd.DataFrame:
    all_orders = orders(frame)
    total_orders = len(all_orders)
    total_value = frame.transaction_value.sum()
    high_volume_threshold = all_orders.quantity.quantile(settings()['robustness']['quantile'])
    identified_units = frame.dropna(subset=['customer_id']).groupby('customer_id', observed=True).quantity.sum()
    dominant_threshold = identified_units.quantile(settings()['robustness']['quantile'])
    dominant_ids = identified_units[identified_units > dominant_threshold].index
    rows = []
    for country, local in frame.groupby('country', sort=True, observed=True):
        order_table = all_orders.loc[all_orders.country.eq(country)]
        identified = order_table.loc[order_table.customer_id.notna()]
        customer_values = local.dropna(subset=['customer_id']).groupby('customer_id', observed=True).transaction_value.sum().sort_values(ascending=False)
        product_orders = local.drop_duplicates(['order_id', 'product_id']).groupby('product_id', observed=True).size()
        customer_order_counts = identified.customer_id.value_counts()
        bulk = order_table.quantity.gt(high_volume_threshold)
        dominant_orders = order_table.customer_id.isin(dominant_ids)
        rows.append({
            'dataset_id': str(frame.dataset_id.iloc[0]), 'country': country,
            'orders': len(order_table), 'identified_orders': len(identified),
            'anonymous_orders': len(order_table) - len(identified),
            'customers': int(local.customer_id.nunique()), 'customer_coverage': ratio(len(identified), len(order_table)),
            'transaction_value': float(local.transaction_value.sum()),
            'recorded_purchase_value': float(local.transaction_value.sum()),
            'quantity': float(local.quantity.sum()), 'products': int(local.product_id.nunique()), 'lines': len(local),
            'average_basket_size': float(order_table.products.mean()),
            'average_order_quantity': float(order_table.quantity.mean()),
            'average_order_value': float(order_table.transaction_value.mean()),
            'market_order_share': ratio(len(order_table), total_orders),
            'market_value_share': ratio(local.transaction_value.sum(), total_value),
            'product_hhi': concentration(product_orders),
            'top10_product_occurrence_share': ratio(product_orders.nlargest(10).sum(), product_orders.sum()),
            'customer_value_hhi': concentration(customer_values),
            'top_customer_value_share': ratio(customer_values.max() if len(customer_values) else 0, customer_values.sum()),
            'top_1pct_customer_value_share': ratio(customer_values.iloc[:max(1, int(np.ceil(len(customer_values) * 0.01)))].sum(), customer_values.sum()),
            'repeat_order_share': ratio(len(identified) - len(customer_order_counts), len(identified)),
            'repeat_customer_order_share': ratio(customer_order_counts[customer_order_counts > 1].sum(), len(identified)),
            'high_volume_threshold': high_volume_threshold, 'high_volume_order_count': int(bulk.sum()),
            'high_volume_order_share': ratio(bulk.sum(), len(order_table)),
            'high_volume_value_share': ratio(order_table.loc[bulk, 'transaction_value'].sum(), order_table.transaction_value.sum()),
            'dominant_customer_threshold': dominant_threshold,
            'dominant_customer_count': int(order_table.loc[dominant_orders, 'customer_id'].nunique()),
            'dominant_order_share': ratio(dominant_orders.sum(), len(order_table)),
            'dominant_value_share': ratio(order_table.loc[dominant_orders, 'transaction_value'].sum(), order_table.transaction_value.sum()),
            'local_eligible_descriptive_full_history': len(order_table) >= settings()['local_min_orders'],
            'currency': str(frame.currency.iloc[0]),
        })
    return pd.DataFrame(rows)


def monthly_demand(frame: pd.DataFrame) -> pd.DataFrame:
    working = frame.assign(month=frame.order_datetime.dt.to_period('M').dt.to_timestamp())
    monthly = working.groupby(['dataset_id', 'country', 'month'], sort=True, observed=True).agg(
        orders=('order_id', 'nunique'), customers=('customer_id', 'nunique'),
        quantity=('quantity', 'sum'), transaction_value=('transaction_value', 'sum'),
        products=('product_id', 'nunique'), lines=('order_id', 'size'),
    ).reset_index()
    identified = working.dropna(subset=['customer_id']).groupby(['country', 'month'], observed=True).order_id.nunique()
    monthly['identified_orders'] = [int(identified.get((r.country, r.month), 0)) for r in monthly.itertuples()]
    monthly['anonymous_orders'] = monthly.orders - monthly.identified_orders
    monthly['partial_final_month'] = monthly.month.eq(frame.order_datetime.max().to_period('M').to_timestamp())
    return monthly


def temporal_changes(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    working = frame.assign(month=frame.order_datetime.dt.to_period('M').astype(str))
    for country, local in working.groupby('country', observed=True, sort=True):
        previous = None
        for month, part in local.groupby('month', observed=True, sort=True):
            counts = part.drop_duplicates(['order_id', 'product_id']).groupby('product_id', observed=True).size()
            if previous is not None:
                prev_month, prev_counts = previous
                union = counts.index.union(prev_counts.index)
                a = counts.reindex(union, fill_value=0).to_numpy(dtype=float)
                b = prev_counts.reindex(union, fill_value=0).to_numpy(dtype=float)
                top = set(counts.sort_values(ascending=False, kind='stable').head(10).index)
                old_top = set(prev_counts.sort_values(ascending=False, kind='stable').head(10).index)
                rows.append({'dataset_id': str(frame.dataset_id.iloc[0]), 'country': country, 'month': month,
                             'previous_observed_month': prev_month,
                             'cosine_to_previous_observed_month': ratio(np.dot(a, b), np.linalg.norm(a) * np.linalg.norm(b)),
                             'top10_jaccard': ratio(len(top & old_top), len(top | old_top))})
            previous = (month, counts)
    return pd.DataFrame(rows)


def demand_analysis(frame: pd.DataFrame) -> dict:
    validate_schema(frame)
    order_table = orders(frame)
    profiles = market_profiles(frame)
    customer_values = frame.dropna(subset=['customer_id']).groupby('customer_id', observed=True).transaction_value.sum()
    global_products = frame.groupby('product_id', observed=True).agg(orders=('order_id', 'nunique'), customers=('customer_id', 'nunique'), quantity=('quantity', 'sum'), transaction_value=('transaction_value', 'sum')).reset_index()
    global_products['penetration'] = global_products.orders / len(order_table)
    global_products['product_name'] = global_products.product_id.map(product_names(frame))
    global_products['dataset_id'] = str(frame.dataset_id.iloc[0])
    summary = {
        'dataset_id': str(frame.dataset_id.iloc[0]), 'currency': str(frame.currency.iloc[0]),
        'orders': len(order_table), 'lines': len(frame), 'customers': int(frame.customer_id.nunique()),
        'products': int(frame.product_id.nunique()), 'markets': int(frame.country.nunique()),
        'transaction_value': float(frame.transaction_value.sum()), 'quantity': float(frame.quantity.sum()),
        'identified_orders': int(order_table.customer_id.notna().sum()),
        'anonymous_orders': int(order_table.customer_id.isna().sum()),
        'customer_coverage': ratio(order_table.customer_id.notna().sum(), len(order_table)),
        'first_purchase': str(frame.order_datetime.min()), 'last_purchase': str(frame.order_datetime.max()),
        'average_basket_size': float(order_table.products.mean()), 'average_order_value': float(order_table.transaction_value.mean()),
        'market_order_hhi': concentration(profiles.orders), 'customer_value_hhi': concentration(customer_values),
        'descriptive_scope': 'Full observed history, including incomplete final month. These statistics do not select historical models.',
        'high_volume_definition': 'Strictly above full descriptive-history 99th percentile, pandas linear quantile. Model sensitivities learn their own pre-cutoff thresholds.',
        'is_fixture': False,
    }
    order_distribution = order_table[['products', 'quantity', 'transaction_value', 'lines']].quantile([0, .25, .5, .75, .9, .95, .99, 1]).rename_axis('quantile').reset_index()
    customer_distribution = customer_values.quantile([0, .25, .5, .75, .9, .95, .99, 1]).rename_axis('quantile').reset_index(name='identified_customer_recorded_value')
    return {'global_summary': summary, 'market_profiles': profiles, 'monthly': monthly_demand(frame),
            'product_demand': product_demand(frame), 'global_product_demand': global_products,
            'market_similarity': market_similarity(frame), 'similarity_over_time': similarity_over_time(frame),
            'temporal_changes': temporal_changes(frame), 'order_distribution': order_distribution,
            'customer_distribution': customer_distribution}


def write_analysis(frame: pd.DataFrame, output: Path | None = None) -> dict:
    output = Path(output or ROOT / 'results' / str(frame.dataset_id.iloc[0]))
    result = demand_analysis(frame)
    for name, value in result.items():
        if isinstance(value, pd.DataFrame):
            save_table(output / f'{name}.parquet', value)
        else:
            json_write(output / f'{name}.json', value)
    return result
