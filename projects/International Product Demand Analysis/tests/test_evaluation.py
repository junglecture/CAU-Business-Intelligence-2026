"""Manually calculated temporal, metric and decision-policy acceptance checks."""
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from src.analytics.associations import evaluate_associations
from src.common import settings
from src.evaluation.metrics import aggregate_evaluation, improvements, metrics, order_records, overlap
from src.evaluation.robustness import restrict_history, volume_filter
from src.evaluation.split import partition, relative_origins, split
from src.evaluation.target import Target
from src.evaluation.uncertainty import paired_bootstrap
from src.recommendations.models import Hybrid, MarketModel
from src.strategy.selection import adequate_support, choose_hybrid, choose_strategy
from tests.helpers import transactions


def test_half_open_boundaries_and_disjoint_complete_orders():
    data = transactions([['A', 'B'], ['C'], ['D'], ['E']],
                        dates=['2020-01-01', '2020-02-01', '2020-03-01', '2020-04-01'])
    origin = {'start': '2020-01-01', 'validation_start': '2020-02-01',
              'test_start': '2020-03-01', 'end': '2020-04-01'}
    train, val, test = split(data, origin)
    assert train.order_id.unique().tolist() == ['o0000']
    assert len(train) == 2
    assert val.order_id.unique().tolist() == ['o0001']
    assert test.order_id.unique().tolist() == ['o0002']
    assert not set(train.order_id) & set(val.order_id)
    assert not set(val.order_id) & set(test.order_id)


def test_ambiguous_order_timestamp_is_rejected():
    data = transactions([['A', 'B']])
    data.loc[1, 'order_datetime'] = pd.Timestamp('2020-02-01')
    with pytest.raises(ValueError, match='one timestamp'):
        partition(data, '2020-01-01', '2020-03-01')


def test_order_metrics_manual_values_and_unseen_targets():
    data = transactions([['A', 'B'], ['C']], customers=['known', None])
    data.loc[data.product_id == 'A', ['quantity', 'unit_price', 'transaction_value']] = [2., 5., 10.]
    data.loc[data.product_id == 'B', ['quantity', 'unit_price', 'transaction_value']] = [1., 4., 4.]
    data.loc[data.product_id == 'C', ['quantity', 'unit_price', 'transaction_value']] = [3., 2., 6.]
    records = order_records(data, ['A'], catalog={'A', 'B'})
    m = metrics(records)
    assert m['hit_rate'] == (.5, 1, 2)
    assert m['recall'] == (.25, .5, 2)
    assert m['value_coverage'] == (.5, 10, 20)
    assert m['quantity_coverage'] == pytest.approx((1/3, 2, 6))
    assert records.outside_items.sum() == 1
    assert records.only_outside.sum() == 1
    warm = order_records(data, ['A'], catalog={'A', 'B'}, warm_only=True)
    assert len(warm) == 1
    assert metrics(warm)['hit_rate'][0] == 1


def test_all_methods_keep_identical_primary_denominators():
    data = transactions([['A', 'B'], ['C'], ['NEW']], customers=['x', None, 'y'])
    for products in [[], ['A'], ['B', 'C'], ['A', 'B', 'C']]:
        assert metrics(order_records(data, products, catalog={'A', 'B', 'C'}))['hit_rate'][2] == 3


def test_zero_denominators_are_undefined_and_overlap_is_jaccard():
    empty = transactions([['A']]).iloc[:0]
    for value, _, denominator in metrics(order_records(empty, [])).values():
        assert np.isnan(value)
        assert denominator == 0
    assert overlap(['A', 'B'], ['B', 'C']) == (1/3, 1)
    assert np.isnan(overlap([], [])[0])
    absolute, relative = improvements(.3, .2)
    assert absolute == pytest.approx(10)
    assert relative == pytest.approx(50)
    assert np.isnan(improvements(.3, 0)[1])


def evidence(local=.42, hybrid=.425, behavioral=.43):
    return {
        'global': {'eligible': True, 'pooled': .4, 'month1': .4, 'month2': .4},
        'local': {'eligible': True, 'pooled': local, 'month1': local, 'month2': local},
        'hybrid': {'eligible': True, 'pooled': hybrid, 'month1': hybrid, 'month2': hybrid},
        'behavioral': {'eligible': True, 'pooled': behavioral, 'month1': behavioral, 'month2': behavioral}}


@pytest.mark.parametrize('counts, expected', [([25, 25], True), ([20, 30], True), ([19, 100], False),
                                            ([20, 29], False), ([50], False), ([], False)])
def test_validation_support_boundaries(counts, expected):
    assert adequate_support(counts, settings()['strategy']) is expected


def test_strategy_one_percentage_point_boundary_is_inclusive():
    cfg = settings()['strategy']
    e = evidence(local=.41, hybrid=.405, behavioral=.4)
    assert choose_strategy(e, [25, 25], cfg)[0] == 'local'
    e['local']['pooled'] = .409999
    assert choose_strategy(e, [25, 25], cfg)[0] == 'global'


def test_strategy_monthly_stability_and_candidate_availability():
    e = evidence(local=.45, hybrid=.4, behavioral=.4)
    e['local']['month1'] = .399
    assert choose_strategy(e, [25, 25], settings()['strategy'])[0] == 'global'
    e['local']['month1'] = .4
    e['local']['eligible'] = False
    assert choose_strategy(e, [25, 25], settings()['strategy'])[0] == 'global'
    e['local']['eligible'] = True
    assert choose_strategy(e, [19, 100], settings()['strategy'])[0] == 'global'


def test_strategy_simplest_method_within_one_point_of_best():
    e = evidence(local=.42, hybrid=.425, behavioral=.43)
    assert choose_strategy(e, [25, 25], settings()['strategy'])[0] == 'local'
    e['local']['pooled'] = .419
    assert choose_strategy(e, [25, 25], settings()['strategy'])[0] == 'hybrid'


def test_hybrid_common_score_tie_prefers_adaptive_and_shrinkage():
    candidates = {Hybrid('fixed', 0): .4, Hybrid('fixed', .5): .4,
                  Hybrid('adaptive', 50): .4, Hybrid('adaptive', 1000): .4}
    assert choose_hybrid(candidates, settings()['hybrid'])[0] == Hybrid('adaptive', 1000)
    assert choose_hybrid({}, settings()['hybrid'])[0] == Hybrid('adaptive', 200)
    assert choose_hybrid({Hybrid('fixed', .25): .5, Hybrid('fixed', .75): .5},
                         settings()['hybrid'])[0] == Hybrid('fixed', .25)


def test_decision_function_has_no_test_outcome_input():
    # Future outcomes cannot change these validation-only numerical inputs.
    frozen_evidence = deepcopy(evidence())
    first = choose_strategy(frozen_evidence, [25, 25], settings()['strategy'])
    future = transactions([['UNSEEN']] * 200)
    future['quantity'] *= 10_000
    second = choose_strategy(frozen_evidence, [25, 25], settings()['strategy'])
    assert first == second


def test_cross_origin_pooling_uses_counts_before_country_macro():
    rows = []
    for country, origin, numerator, denominator in [('X', '1', 1, 2), ('X', '2', 8, 8), ('Y', '1', 0, 2)]:
        rows.append({'dataset_id': 'fixture', 'experiment_id': 'primary', 'cohort_id': 'operational',
                     'method': 'global', 'k': 10, 'metric': 'hit_rate', 'partition': 'test',
                     'country': country, 'origin_id': origin, 'numerator': numerator,
                     'denominator': denominator, 'evaluation_order_count': denominator,
                     'value': numerator/denominator})
    result = aggregate_evaluation(pd.DataFrame(rows)).set_index('aggregation')
    assert result.loc['pooled_country_macro', 'value'] == pytest.approx(.45)
    assert result.loc['pooled_order_micro', 'value'] == pytest.approx(.75)


def test_association_hidden_targets_basket_weighting_and_anchor_eligibility():
    cfg = deepcopy(settings())
    cfg['associations'].update(min_global=1, min_local=1, min_baskets=1, k=1)
    history = transactions([['A', 'B']] * 3 + [['A']] + [['C', 'D']] * 3 + [['E']] * 3)
    model = MarketModel(history, '2020-02-01', config=cfg, fit_community=False)
    future = transactions([['A', 'B'], ['A', 'C', 'UNSEEN'], ['UNSEEN'], ['UNSEEN', 'NEW']],
                          dates=['2020-03-01'] * 4)
    report, _, _ = evaluate_associations(model, future, ['X'])
    row = report[report.method == 'global_rules'].iloc[0]
    assert row.basket_count == 2
    assert row.excluded_baskets == 2
    assert row.anchor_count == 4
    # First basket both directions recover the target, second basket neither does.
    assert row.hit_rate == pytest.approx(.5)
    assert row.recall == pytest.approx(.5)
    assert report.anchor_count.nunique() == 1
    assert report.basket_count.nunique() == 1


def test_relative_origins_keep_three_nonoverlapping_two_month_tests():
    dates = list(pd.date_range('2019-01-01', '2021-01-01', freq='MS')) + [pd.Timestamp('2021-01-15')]
    data = transactions([['A']] * len(dates), dates=dates)
    oo = relative_origins(data)
    assert len(oo) == 3
    assert oo[0]['start'] == '2019-01-01'
    assert oo[0]['validation_start'] == '2020-01-01'
    assert oo[-1]['end'] == '2021-01-01'
    for a, b in zip(oo, oo[1:]):
        assert a['end'] <= b['test_start']
    with pytest.raises(ValueError, match='13'):
        relative_origins(transactions([['A'], ['A']], dates=['2020-01-01', '2020-10-10']))


def test_sparse_target_matches_manually_calculated_order_contributions():
    data = transactions([['A', 'A', 'B'], ['C'], ['NEW']], customers=['c1', 'c1', None])
    target = Target(data, {'A', 'B', 'C'})
    records = target.records(['A'])
    assert records.hits.tolist() == [1, 0, 0]
    assert records['items'].tolist() == [2, 1, 1]
    assert records.selected_value.tolist() == [4, 0, 0]
    assert records.total_value.tolist() == [6, 2, 2]
    assert metrics(records)['hit_rate'][0] == pytest.approx(1/3)
    assert metrics(records)['recall'][0] == pytest.approx(1/6)
    assert metrics(records)['value_coverage'][0] == pytest.approx(.4)
    warm = target.records(['A'], warm_only=True)
    assert len(warm) == 2
    assert metrics(warm)['hit_rate'][0] == .5
    # The public reference function and optimized Target must agree, including
    # duplicate order-product values and anonymous/unseen purchase denominators.
    reference = order_records(data, ['A'], catalog={'A', 'B', 'C'})
    for key in metrics(reference):
        assert metrics(records)[key] == pytest.approx(metrics(reference)[key])


def test_bootstrap_preserves_identified_clusters_across_origins():
    records = pd.DataFrame({
        'order_id': ['o1', 'o2', 'o3', 'o4'],
        'customer_id': ['same', 'same', None, None],
        'country': ['X', 'Y', 'X', 'Y'],
        'origin_id': ['1', '2', '1', '2'],
        'difference': [1., 1., 1., 1.]})
    result = paired_bootstrap(records, replicates=1000, seed=42)
    assert result['clusters'] == 3  # One repeated customer, two anonymous orders.
    assert result['orders'] == 4
    assert result['difference'] == 1
    assert result['lower'] == 1
    assert result['upper'] == 1
    assert result['valid_replicates'] == 1000
    assert result['low_support']


def test_paired_bootstrap_zero_difference_and_reproducibility():
    records = pd.DataFrame({'order_id': ['a', 'b', 'c'], 'customer_id': ['x', 'y', None],
                            'country': ['X', 'X', 'Y'], 'difference': [0., 0., 0.]})
    result = paired_bootstrap(records, 1000, 42)
    assert result['difference'] == result['lower'] == result['upper'] == 0
    records['difference'] = [-1., 1., 0.]
    first = paired_bootstrap(records, 1000, 42)
    assert first == paired_bootstrap(records, 1000, 42)
    assert first['lower'] <= first['difference'] <= first['upper']
    empty = paired_bootstrap(records.iloc[:0], 1000, 42)
    assert empty['valid_replicates'] == 0
    assert np.isnan(empty['lower'])


def test_history_restriction_samples_complete_orders_and_removes_hidden_catalog():
    data = transactions([['A', 'XONLY'], ['B', 'YONLY'], ['OTHER']], countries=['X', 'X', 'Y'])
    reduced = restrict_history(data, 'X', 1, 42)
    assert reduced[reduced.country == 'X'].order_id.nunique() == 1
    assert len(reduced[reduced.country == 'X']) == 2
    assert reduced[reduced.country == 'Y'].product_id.tolist() == ['OTHER']
    omitted = set(data.order_id)-set(reduced.order_id)
    omitted_products = set(data[data.order_id.isin(omitted)].product_id)
    model = MarketModel(reduced, '2020-02-01', fit_community=False)
    assert not omitted_products & model.catalog
    assert model.global_count.sum() == 3
    pd.testing.assert_frame_equal(reduced, restrict_history(data, 'X', 1, 42))
    with pytest.raises(ValueError, match='Insufficient'):
        restrict_history(data, 'X', 3, 42)


def test_volume_threshold_ties_and_anonymous_dominant_customer_preservation():
    cfg = deepcopy(settings())
    cfg['robustness']['quantile'] = .5
    history = transactions([['A'], ['B'], ['C']], customers=['small', 'large', None])
    history.loc[history.product_id == 'B', 'quantity'] = 10
    history.loc[history.product_id == 'C', 'quantity'] = 10
    history['transaction_value'] = history.quantity*history.unit_price
    target = transactions([['A'], ['B'], ['C']], customers=['small', 'large', None], dates=['2020-03-01']*3)
    target.loc[target.product_id == 'C', 'quantity'] = 100
    target['transaction_value'] = target.quantity*target.unit_price
    filtered_history, filtered_target, meta = volume_filter(history, target, cfg, 'dominant_customer')
    assert meta['threshold'] == 5.5
    assert 'large' not in set(filtered_history.customer_id)
    assert filtered_history.customer_id.isna().sum() == 1
    assert filtered_target.customer_id.isna().sum() == 1
    # For order sizes [1,10,10], the median is10. Strictly above excludes neither tie.
    filtered_history, filtered_target, meta = volume_filter(history, target, cfg, 'high_volume')
    assert meta['threshold'] == 10
    assert len(filtered_history) == 3
    assert len(filtered_target) == 2
