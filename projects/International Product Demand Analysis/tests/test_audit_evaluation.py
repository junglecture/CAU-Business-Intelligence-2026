"""Independent checks address duplicate lines, unseen targets and sparse bounds."""
import itertools

import numpy as np
import pandas as pd
import pytest

from scripts.audit_evaluation import (basket_totals, independent_bootstrap,
                                      random_hit_probability, retrospective_products)


def test_independent_line_arithmetic_preserves_units_and_binary_baskets():
    basket = pd.DataFrame({'product_id':['A','A','B','NEW'],
                           'quantity':[2.,3.,1.,4.], 'transaction_value':[4.,6.,7.,8.]})
    result = basket_totals([basket], ['A','A'])
    assert result['hit_rate'] == (1,1)
    assert result['recall'] == (1/3,1)
    assert result['quantity_coverage'] == (5,10)
    assert result['value_coverage'] == (10,25)
    assert basket_totals([], ['A'])['hit_rate'] == (0,0)
    assert basket_totals([basket], [])['recall'] == (0,1)


@pytest.mark.parametrize('n,m,k', [(5,2,2),(5,0,3),(5,5,2),(5,3,5),(3,1,20)])
def test_analytical_random_hit_matches_enumerated_assortments(n,m,k):
    selections = list(itertools.combinations(range(n), min(n,k)))
    expected = sum(bool(set(s) & set(range(m))) for s in selections)/len(selections)
    assert random_hit_probability(n,m,k) == pytest.approx(expected)


def test_hindsight_catalog_ceiling_and_greedy_are_distinct():
    # B wins frequency ties, while greedy uses A to cover the remaining basket.
    baskets = [{'A','B'},{'B','C'},{'C'},{'UNSEEN'}]
    popular, count = retrospective_products(baskets, {'A','B','C'}, 2)
    greedy, covered = retrospective_products(baskets, {'A','B','C'}, 2, True)
    assert popular == ['B','C'] and count == 3
    assert set(greedy) <= {'A','B','C'} and covered <= 3
    assert 'UNSEEN' not in greedy


def test_independent_cluster_resampling_withholds_sparse_market_bounds():
    records = pd.DataFrame({'customer_id':['a','a',None], 'order_id':['1','2','3'],
                            'country':['X','X','Y'],'difference':[1.,1.,-1.]})
    result = independent_bootstrap(records,1000,42,'macro')
    assert result['clusters'] == 2
    assert result['minimum_market_clusters'] == 1
    assert result['valid_replicates'] < 950
    assert np.isnan(result['lower']) and np.isnan(result['upper'])


def test_anonymous_orders_remain_separate_clusters_across_periods():
    records = pd.DataFrame({'customer_id':['same','same',None,None],
                            'order_id':['1','2','3','4'],'country':['X']*4,
                            'difference':[1.,-1.,0.,0.]})
    result = independent_bootstrap(records,1000,42)
    assert result['clusters'] == 3


def test_completed_zero_target_context_updates_assortment_union():
    from scripts.complete_contexts import refresh_assortment_coverage
    coverage = pd.DataFrame([{'origin_id':'O','method':'transfer','k':1,'cohort_id':'operational',
        'recommended_products':1,'product_coverage':.1,'markets':1,'catalog_size':10}])
    ranks = pd.DataFrame([{'origin_id':'O','country':c,'method':'transfer','rank':1,'product_id':p}
                          for c,p in [('existing','A'),('validation_only','B')]])
    evaluation = pd.DataFrame([{'origin_id':'O','country':c,'experiment_id':'primary','cohort_id':'operational'}
                               for c in ['existing','validation_only']])
    revised = refresh_assortment_coverage(coverage,ranks,evaluation).iloc[0]
    assert revised.recommended_products == 2 and revised.product_coverage == .2 and revised.markets == 2
    pd.testing.assert_frame_equal(coverage, pd.DataFrame([{'origin_id':'O','method':'transfer','k':1,
        'cohort_id':'operational','recommended_products':1,'product_coverage':.1,'markets':1,'catalog_size':10}]))
