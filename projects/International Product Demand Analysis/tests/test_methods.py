"""Independent numerical checks for shared recommendation methods."""
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from src.analytics.associations import complements, mine_rules, rule_index
from src.common import settings
from src.evaluation.metrics import metrics, order_records
from src.evaluation.split import partition
from src.recommendations.models import Hybrid, MarketModel
from tests.helpers import transactions


def fit(data, **kwargs):
    return MarketModel(data, '2020-02-01', fit_community=False, **kwargs)


def test_binary_order_penetration_includes_anonymous_orders():
    data = transactions([['A', 'A', 'B'], ['B'], ['C']],
                        countries=['X', 'X', 'Y'], customers=['c1', None, 'c3'])
    model = fit(data)
    assert model.global_score[model.pi['A']] == pytest.approx(1/3)
    assert model.global_score[model.pi['B']] == pytest.approx(2/3)
    assert model.local('X')[model.pi['A']] == pytest.approx(1/2)
    assert model.local('X')[model.pi['B']] == 1
    assert model.customer_matrix.shape[0] == 2


@pytest.mark.parametrize('weight', [0, .25, .5, .75, 1])
def test_hybrid_fixed_score_exact_formula(weight):
    model = fit(transactions([['A'], ['A'], ['B']], countries=['X', 'X', 'Y']))
    score = model.hybrid('X', Hybrid('fixed', weight))
    assert score[model.pi['A']] == pytest.approx(weight+(1-weight)*2/3)
    assert score[model.pi['B']] == pytest.approx((1-weight)/3)


def test_adaptive_shrinkage_endpoints():
    assert Hybrid('adaptive', 200).weight(0) == 0
    assert Hybrid('adaptive', 200).weight(200) == .5
    assert Hybrid('adaptive', 200).weight(10**9) > .999999


def test_zero_market_history_recovers_global_scores():
    model = fit(transactions([['A'], ['B']]))
    np.testing.assert_array_equal(model.hybrid('unseen', Hybrid()), model.global_score)


def test_rank_ties_use_product_identifier_and_budget_shortfall():
    model = fit(transactions([['B'], ['A']]))
    r = model.recommend('X', 5)
    assert r.product_id.tolist() == ['A', 'B']
    assert r.shortfall.all()
    assert r.actual_k.eq(2).all()
    assert not r.product_id.duplicated().any()


@pytest.mark.parametrize('budget', [0, 51, -1])
def test_invalid_recommendation_budgets_rejected(budget):
    with pytest.raises(ValueError, match='budget'):
        fit(transactions([['A']])).recommend('X', budget)


def test_sparse_local_and_community_fallbacks_are_labeled():
    model = fit(transactions([['A'], ['B']]))
    for method in ['local', 'behavioral', 'hybrid']:
        r = model.recommend('X', 2, method=method)
        assert r.actual_method.eq('global').all()
        assert r.fallback_reason.notna().all()
    assert not model.available('X', 'behavioral')


def test_historical_fit_rejects_future_rows_and_mixed_datasets():
    d = transactions([['A']], dates=['2020-02-01'])
    with pytest.raises(ValueError, match='cutoff'):
        fit(d)
    d = transactions([['A'], ['B']])
    d.loc[d.order_id == 'o0001', 'dataset_id'] = 'other'
    with pytest.raises(ValueError, match='independently'):
        fit(d)


def test_mutating_future_purchases_cannot_change_historical_fit():
    d = transactions([['A'], ['B'], ['FUTURE']],
                     dates=['2020-01-01', '2020-01-15', '2020-03-01'])
    before = fit(partition(d, '2020-01-01', '2020-02-01'))
    d.loc[d.product_id == 'FUTURE', ['product_id', 'country']] = ['UNSEEN', 'New market']
    after = fit(partition(d, '2020-01-01', '2020-02-01'))
    assert before.catalog_id == after.catalog_id
    assert before.eligibility == after.eligibility
    pd.testing.assert_frame_equal(before.recommend('X', 2), after.recommend('X', 2))


def test_greedy_overlap_example_and_marginal_gain():
    # A=orders 0..49; B=0..39 and 50..54; C=55..84; D=85..99.
    baskets = []
    for i in range(100):
        basket = []
        if i < 50:
            basket.append('A')
        if i < 40 or 50 <= i < 55:
            basket.append('B')
        if 55 <= i < 85:
            basket.append('C')
        if i >= 85:
            basket.append('D')
        baskets.append(basket)
    data = transactions(baskets)
    model = fit(data)
    pop = model.recommend('X', 2, 'global')
    greedy = model.recommend('X', 2, 'greedy_global')
    assert pop.product_id.tolist() == ['A', 'B']
    assert greedy.product_id.tolist() == ['A', 'C']
    assert greedy.marginal_gain.tolist() == pytest.approx([.5, .3])
    assert metrics(order_records(data, pop.product_id))['hit_rate'][0] == .55
    assert metrics(order_records(data, greedy.product_id))['hit_rate'][0] == .8


def test_greedy_zero_gains_fill_from_global_and_label():
    model = fit(transactions([['A', 'B', 'C']] * 50))
    r = model.recommend('X', 3, 'greedy_global')
    assert r.product_id.tolist() == ['A', 'B', 'C']
    assert r.marginal_gain.tolist() == [1, 0, 0]
    assert r.fallback.tolist() == [False, True, True]


def test_community_weights_and_identified_coverage_blend():
    model = fit(transactions([['A'], ['A'], ['B'], ['B']], customers=['c1', 'c2', 'c3', None]))
    model.group_penetration = np.array([[1.0, 0.0], [0.0, 1.0]])
    model.community_composition = [
        {'country': 'X', 'community': 0, 'order_weight': 2/3, 'customer_weight': 1/2, 'q': .75},
        {'country': 'X', 'community': 1, 'order_weight': 1/3, 'customer_weight': 1/2, 'q': .75}]
    final, community, q = model.behavioral('X', Hybrid('fixed', 0))
    np.testing.assert_allclose(community, [2/3, 1/3])
    np.testing.assert_allclose(final, [.625, .375])
    assert q == .75
    assert sum(x['order_weight'] for x in model.community_composition) == pytest.approx(1)
    final, _, _ = model.behavioral('X', Hybrid('fixed', 0), customer_weighted=True)
    np.testing.assert_allclose(final, [.5, .5])


def test_cross_market_transfer_supported_neighbors_and_fallback():
    d = transactions([['A']] * 50 + [['A', 'B']] * 50 + [['C']] * 50,
                     countries=['X'] * 50 + ['Y'] * 50 + ['Z'] * 50)
    model = fit(d)
    score, actual, reason = model.transfer('X', Hybrid())
    assert actual == 'transfer'
    assert reason == ''
    np.testing.assert_allclose(score, [1, 1, 0])
    _, actual, reason = model.transfer('Z', Hybrid())
    assert actual == 'hybrid'
    assert 'No supported' in reason


def test_item_cf_minimum_cointeraction_and_personalized_profiles():
    d = transactions([['A', 'B'], ['A', 'B'], ['A', 'B'], ['A', 'C']],
                     customers=['c1', 'c2', 'c3', 'c4'])
    model = fit(d)
    model.fit_collaborative()
    assert model.item_similarity[model.pi['A'], model.pi['B']] == pytest.approx(3/np.sqrt(12))
    assert model.item_similarity[model.pi['A'], model.pi['C']] == 0
    _, warm = model.personalized('c4', 2)
    assert warm['warm']
    assert warm['profile_size'] == 2
    cold_rec, cold = model.personalized('never_seen', 2)
    assert not cold['warm']
    assert cold['actual_method'] == 'global'
    assert cold['fallback_count'] == len(cold_rec)
    novel_rec, _ = model.personalized('c4', 2, novel=True)
    assert not set(novel_rec) & {'A', 'C'}


def test_historical_country_context_uses_latest_known_order():
    d = transactions([['A'], ['B'], ['A']], customers=['c1', 'c1', 'c2'],
                     countries=['X', 'Y', 'Y'], dates=['2020-01-01', '2020-01-20', '2020-01-05'])
    model = fit(d)
    _, meta = model.personalized('c1', 2, method='local')
    assert meta['country'] == 'Y'
    _, cold = model.personalized('new', 2, method='local')
    assert cold['country'] is None
    assert cold['actual_method'] == 'global'


def test_association_support_confidence_lift_are_directional():
    cfg = deepcopy(settings())
    cfg['associations'].update(min_global=1, min_local=1, min_baskets=1)
    # N=10; A=4, B=3, AB=2. A->B confidence=.5 lift=5/3.
    data = transactions([['A', 'B']] * 2 + [['A']] * 2 + [['B']] + [['C']] * 5)
    model = fit(data, config=cfg)
    rules = mine_rules(model)
    a = rules[(rules.antecedent == 'A') & (rules.consequent == 'B')].iloc[0]
    b = rules[(rules.antecedent == 'B') & (rules.consequent == 'A')].iloc[0]
    assert a.support == .2
    assert a.confidence == .5
    assert a.lift == pytest.approx(5/3)
    assert a.copurchase_count == 2
    assert b.confidence == pytest.approx(2/3)
    assert b.lift == pytest.approx(5/3)
    assert rule_index(rules)['A'] == ['B']


def test_popularity_complement_baselines_ignore_association_rules():
    model = fit(transactions([['A']] * 50 + [['B']] * 40 + [['C']] * 10))
    result, _ = complements(model, 'A', 'X', 1, {'A': ['C']}, {'A': ['C']}, 'global_popularity')
    assert result == ['B']
    result, _ = complements(model, 'A', 'X', 1, {'A': ['C']}, {'A': ['C']}, 'local_popularity')
    assert result == ['B']


def test_rule_complements_exclude_anchor_and_fill_unique_products():
    model = fit(transactions([['A', 'B'], ['C']]))
    result, meta = complements(model, 'A', 'X', 5, {'A': ['A', 'C']})
    assert result == ['C', 'B']
    assert meta['fallback_count'] == 1
    assert len(result) == len(set(result))


def test_repeated_fits_are_identical_with_same_config():
    data = transactions([['B'], ['A'], ['C', 'A']])
    pd.testing.assert_frame_equal(fit(data).recommend('X', 3), fit(data).recommend('X', 3))


def test_recency_catalog_keeps_all_historical_order_denominators():
    data = transactions([['OLD'], ['ACTIVE']], dates=['2020-01-01', '2020-04-15'])
    model = MarketModel(data, '2020-05-01', catalog_mode='recency', fit_community=False)
    assert model.catalog == {'ACTIVE'}
    assert model.global_score.tolist() == [.5]
    assert model.local('X').tolist() == [.5]
    assert model.recommend('X', 5).product_id.tolist() == ['ACTIVE']


def test_supported_behavioral_fit_detects_separable_profiles_and_stability():
    cfg = deepcopy(settings())
    cfg['behavioral']['clusters'] = [4]
    baskets = [[f'G{group}A', f'G{group}B', f'G{group}C'] for group in range(4) for _ in range(10)]
    data = transactions(baskets, countries=['X', 'Y'] * 20)
    model = MarketModel(data, '2020-02-01', config=cfg)
    assert model.labels is not None
    assert sorted(np.bincount(model.labels).tolist()) == [10, 10, 10, 10]
    selected = [r for r in model.community_diagnostics if r['selected']]
    assert len(selected) == 1
    assert selected[0]['silhouette'] > .99
    assert selected[0]['stability_ari_mean'] == pytest.approx(1)
    for country in ['X', 'Y']:
        comp = [r for r in model.community_composition if r['country'] == country]
        assert sum(r['order_weight'] for r in comp) == pytest.approx(1)
        assert sum(r['customer_weight'] for r in comp) == pytest.approx(1)
        assert all(r['q'] == 1 for r in comp)


def test_community_fit_with_identical_profiles_uses_explicit_fallback():
    cfg = deepcopy(settings())
    cfg['behavioral']['clusters'] = [4]
    data = transactions([['A', 'B', 'C']] * 40)
    from sklearn.exceptions import ConvergenceWarning
    with pytest.warns((ConvergenceWarning, RuntimeWarning)) as warning_records:
        model = MarketModel(data, '2020-02-01', config=cfg)
    assert any(issubclass(record.category, ConvergenceWarning) for record in warning_records)
    assert model.labels is None
    assert 'No positive-silhouette' in model.community_reason
    assert model.recommend('X', 2, 'behavioral').fallback_reason.notna().all()
