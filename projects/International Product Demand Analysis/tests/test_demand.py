"""Manually verifiable market totals, penetration, lift and cosine similarity."""
import numpy as np
import pandas as pd
import pytest

from src.analytics.demand import demand_analysis, product_demand
from src.analytics.market_similarity import market_similarity
from src.data.preprocessing import UCI_COLUMNS, clean_uci


def fixture():
    # UK baskets: {A,B}, {A}; France: {B,C}, with its customer anonymous.
    return clean_uci(pd.DataFrame([
        ['1', '10001', 'A', 1, '2010-01-01', 2, 1, 'UK'],
        ['1', '10002', 'B', 2, '2010-01-01', 3, 1, 'UK'],
        ['2', '10001', 'A', 3, '2010-02-01', 2, 1, 'UK'],
        ['3', '10002', 'B', 1, '2010-02-01', 3, None, 'France'],
        ['3', '10003', 'C', 1, '2010-02-01', 4, None, 'France'],
    ], columns=UCI_COLUMNS))[0]


def test_distinct_order_popularity_and_lift():
    table = product_demand(fixture()).set_index(['country', 'product_id'])
    assert table.loc[('UK', '10001'), 'orders'] == 2
    assert table.loc[('UK', '10001'), 'penetration'] == 1
    assert table.loc[('UK', '10001'), 'global_penetration'] == pytest.approx(2 / 3)
    assert table.loc[('UK', '10001'), 'local_demand_lift'] == pytest.approx(1.5)
    assert table.loc[('France', '10003'), 'local_demand_lift'] == 3
    assert table.loc[('France', '10003'), 'customers'] == 0
    assert not table.highlight_lift.any()
    assert np.isnan(table.loc[('France', '10003'), 'rest_of_world_lift'])


def test_market_and_monthly_totals_no_anonymous_loss():
    result = demand_analysis(fixture())
    summary = result['global_summary']
    assert summary['orders'] == 3
    assert summary['customers'] == 1
    assert summary['products'] == 3
    assert summary['transaction_value'] == 21
    assert summary['quantity'] == 8
    assert summary['anonymous_orders'] == 1
    assert summary['customer_coverage'] == pytest.approx(2 / 3)
    profiles = result['market_profiles'].set_index('country')
    assert profiles.loc['UK', 'average_basket_size'] == 1.5
    assert profiles.loc['France', 'average_order_value'] == 7
    assert profiles.loc['France', 'customer_coverage'] == 0
    assert profiles.loc['UK', 'market_order_share'] == pytest.approx(2 / 3)
    assert result['monthly'].orders.sum() == 3
    assert result['monthly'].transaction_value.sum() == 21
    assert result['monthly'].anonymous_orders.sum() == 1


def test_sparse_cosine_is_hand_calculable():
    table = market_similarity(fixture()).set_index(['country', 'other_country'])
    # UK vector (2,1,0), France (0,1,1); cosine = 1/sqrt(10).
    assert table.loc[('UK', 'France'), 'similarity'] == pytest.approx(1 / np.sqrt(10))
    assert table.loc[('France', 'UK'), 'similarity'] == pytest.approx(1 / np.sqrt(10))
    assert table.loc[('UK', 'UK'), 'similarity'] == pytest.approx(1)


def test_aggregate_artifacts_have_no_identifying_keys():
    result = demand_analysis(fixture())
    for value in result.values():
        if isinstance(value, pd.DataFrame):
            assert not {'customer_id', 'order_id'} & set(value)
