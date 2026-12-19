"""Independent basket arithmetic and retrospective diagnostics; no model tuning.

Reads canonical lines and saved rankings, without importing evaluation metrics,
Target, recommendation models or strategy selectors. Only aggregates are public.
"""
from __future__ import annotations

import argparse
import json
import math
import time

import numpy as np
import pandas as pd

from src.common import ROOT, checksum, json_write, now, save_table


def basket_totals(baskets, products):
    """Direct arithmetic on complete line groups; distinct products for recall."""
    selected = set(products)
    hits = recall = quantity = value = total_quantity = total_value = 0.
    for basket in baskets:
        if isinstance(basket, pd.DataFrame):
            items, lines = set(basket.product_id), basket[['product_id','quantity','transaction_value']].itertuples(index=False, name=None)
        else:
            items, lines = basket
        intersection = selected & items
        hits += bool(intersection)
        recall += len(intersection) / len(items)
        for product, units, amount in lines:
            total_quantity += units
            total_value += amount
            if product in selected:
                quantity += units
                value += amount
    return {'hit_rate': (hits, len(baskets)), 'recall': (recall, len(baskets)),
            'quantity_coverage': (quantity, total_quantity), 'value_coverage': (value, total_value)}


def random_hit_probability(catalog_size, eligible_items, k):
    """Probability a uniform size-K subset intersects m distinct eligible items."""
    k = min(k, catalog_size)
    if catalog_size == 0:
        return 0.
    if not 0 <= eligible_items <= catalog_size or k < 0:
        raise ValueError('Invalid catalog, basket or budget')
    return 1. - math.prod((catalog_size-eligible_items-i)/(catalog_size-i)
                         for i in range(k)) if k <= catalog_size-eligible_items else 1.


def retrospective_products(baskets, catalog, k, greedy=False):
    """Test-informed diagnostic, restricted to the same historical catalog.

    Greedy maximizes each next observed marginal gain; it is not an exact optimum.
    """
    incidence = {}
    for index, basket in enumerate(baskets):
        for product in basket & catalog:
            incidence.setdefault(product, set()).add(index)
    selected, covered = [], set()
    for _ in range(min(k, len(incidence))):
        remaining = [p for p in incidence if p not in selected]
        product = min(remaining, key=lambda p: (-len(incidence[p]-covered) if greedy else -len(incidence[p]), p))
        selected.append(product)
        covered.update(incidence[product])
    return selected, len(covered)


def arithmetic(dataset):
    directory = ROOT/'results'/dataset
    data = pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    protocol = json.loads((directory/'protocol.json').read_text(encoding='utf-8'))
    original = pd.read_parquet(directory/'recommendations.parquet')
    revised = pd.read_parquet(directory/'revision_recommendations.parquet')
    rankings = pd.concat([original, revised], ignore_index=True)
    evaluation = pd.read_parquet(directory/'revision_evaluation.parquet')
    records = pd.read_parquet(ROOT/'results/private'/dataset/'revision_records.parquet')
    canonical_orders = data.drop_duplicates('order_id').set_index('order_id')
    assert records.customer_id.fillna('').eq(records.order_id.map(canonical_orders.customer_id).fillna('')).all()
    assert records.country.eq(records.order_id.map(canonical_orders.country)).all()
    assert records.order_datetime.eq(records.order_id.map(canonical_orders.order_datetime)).all()
    record_groups = {key:g.set_index('order_id') for key,g in records.groupby(['origin_id','country','method','k'])}
    ranking_groups = {key: g.sort_values('rank') for key, g in rankings.groupby(['origin_id','country','method'])}
    rows, diagnostics = [], []
    for period in protocol['origins']:
        oid = period['origin_id']
        history = data[(data.order_datetime >= period['start']) & (data.order_datetime < period['test_start'])]
        target = data[(data.order_datetime >= period['test_start']) & (data.order_datetime < period['end'])]
        assert not set(history.order_id) & set(target.order_id)
        catalog = set(history.product_id)
        print(f'Independent arithmetic: {dataset} {oid}', flush=True)
        for country, group in evaluation[evaluation.origin_id == oid].groupby('country'):
            baskets = [g for _, g in target[target.country == country].groupby('order_id')]
            prepared = [(set(b.product_id), list(b[['product_id','quantity','transaction_value']].itertuples(index=False, name=None))) for b in baskets]
            order_ids = [b.order_id.iloc[0] for b in baskets]
            for method, method_rows in group.groupby('method'):
                if method == 'oracle_hindsight':
                    continue
                ranking = ranking_groups.get((oid, country, method), pd.DataFrame(columns=['product_id']))
                assert set(ranking.product_id) <= catalog
                if len(ranking):
                    assert pd.to_datetime(ranking.fit_cutoff).eq(pd.Timestamp(period['test_start'])).all()
                for k, budget_rows in method_rows.groupby('k'):
                    prefix = ranking.head(k)
                    actual = basket_totals(prepared, prefix.product_id)
                    if baskets:
                        paired_records = record_groups[(oid,country,method,k)]
                        assert set(paired_records.index) == set(order_ids)
                        paired_records = paired_records.loc[order_ids]
                        selected = set(prefix.product_id)
                        np.testing.assert_array_equal(paired_records.hit, [bool(items & selected) for items, _ in prepared])
                        np.testing.assert_allclose(paired_records.recall, [len(items & selected)/len(items) for items, _ in prepared])
                    for row in budget_rows.itertuples():
                        num, den = actual[row.metric]
                        expected = num/den if den else np.nan
                        assert np.isclose(num, row.numerator, atol=1e-7), (dataset, oid, country, method, k, row.metric, num, row.numerator)
                        assert np.isclose(den, row.denominator, atol=1e-7)
                        assert np.isclose(expected, row.value, equal_nan=True)
                        assert row.evaluation_order_count == len(baskets)
                        rows.append({'dataset_id':dataset,'origin_id':oid,'country':country,'method':method,
                            'k':k,'metric':row.metric,'numerator':num,'denominator':den,'value':expected,
                            'stored_value':row.value,'absolute_error':abs(expected-row.value)})
            if baskets:
                product_sets = [set(b.product_id) for b in baskets]
                train = history[history.country == country]
                customers = target[target.country == country].drop_duplicates('order_id').customer_id
                diagnostics.append({'dataset_id':dataset,'origin_id':oid,'country':country,
                    'historical_orders':train.order_id.nunique(),'test_orders':len(baskets),
                    'test_customers':customers.nunique(),'anonymous_orders':int(customers.isna().sum()),
                    'historical_products':len(catalog),'test_products':len(set.union(*product_sets)),
                    'historically_coverable_orders':sum(bool(b & catalog) for b in product_sets),
                    'entirely_unseen_orders':sum(not b & catalog for b in product_sets),
                    'mean_distinct_basket':np.mean([len(b) for b in product_sets])})
    checked = pd.DataFrame(rows)
    save_table(directory/'audit_metric_checks.parquet', checked)
    save_table(directory/'audit_market_support.parquet', diagnostics)
    verify_oracle_and_summary(evaluation, directory)
    verify_availability(evaluation, ranking_groups, directory)
    return data, protocol, rankings, checked


def auxiliary_metrics(dataset, data, protocol, rankings):
    """Union-of-assortment diversity and independently counted historical rules."""
    directory = ROOT/'results'/dataset
    coverage = pd.read_parquet(directory/'assortment_coverage.parquet')
    evaluation = pd.read_parquet(directory/'evaluation.parquet')
    rules = pd.read_parquet(directory/'associations.parquet')
    checks = []
    for period in protocol['origins']:
        oid = period['origin_id']
        history = data[(data.order_datetime >= period['start']) & (data.order_datetime < period['test_start'])]
        catalog = set(history.product_id)
        for row in coverage[coverage.origin_id == oid].itertuples():
            members = set(evaluation[(evaluation.origin_id == oid) & (evaluation.experiment_id == 'primary') &
                                     (evaluation.cohort_id == row.cohort_id)].country)
            chosen = rankings[(rankings.origin_id == oid) & (rankings.method == row.method) &
                              rankings.country.isin(members) & rankings['rank'].le(row.k)]
            assert chosen.product_id.nunique() == row.recommended_products
            assert np.isclose(row.product_coverage, chosen.product_id.nunique()/len(catalog))
        for country, group in rules[rules.origin_id == oid].groupby('country'):
            sample = group.iloc[np.unique(np.linspace(0,len(group)-1,min(10,len(group)),dtype=int))]
            source = history if country == 'GLOBAL' else history[history.country == country]
            baskets = source.groupby('order_id').product_id.agg(set)
            for rule in sample.itertuples():
                a = baskets.map(lambda b:rule.antecedent in b)
                b = baskets.map(lambda b:rule.consequent in b)
                both = int((a & b).sum())
                expected = {'copurchase_count':both,'anchor_count':int(a.sum()),'target_count':int(b.sum()),
                    'basket_count':len(baskets),'support':both/len(baskets),'confidence':both/a.sum(),
                    'lift':(both/a.sum())/(b.sum()/len(baskets))}
                for field, value in expected.items():
                    assert np.isclose(value, getattr(rule,field))
                checks.append({'dataset_id':dataset,'origin_id':oid,'country':country,
                               'support':expected['support'],'confidence':expected['confidence'],
                               'lift':expected['lift'],'copurchase_count':both})
    save_table(directory/'audit_association_checks.parquet', pd.DataFrame(checks, columns=[
        'dataset_id','origin_id','country','support','confidence','lift','copurchase_count']))
    return {'assortment_coverage_rows_checked':len(coverage),'association_rules_checked':len(checks)}


def verify_oracle_and_summary(evaluation, directory):
    keys = ['origin_id','country','k']
    hit = evaluation[evaluation.metric == 'hit_rate']
    family = hit[hit.method.isin(['global','local','hybrid'])]
    assert family.groupby(keys).denominator.nunique().eq(1).all()
    best = family.groupby(keys).value.max()
    oracle = hit[hit.method == 'oracle_hindsight'].set_index(keys).value
    np.testing.assert_allclose(best.sort_index(), oracle.sort_index(), equal_nan=True)
    regret = pd.read_parquet(directory/'policy_regret.parquet')
    np.testing.assert_allclose(regret.regret_pp, 100*(regret.oracle_value-regret.value), equal_nan=True)
    assert regret.regret_pp.dropna().ge(-1e-10).all()
    summary = pd.read_parquet(directory/'revision_summary.parquet')
    for row in summary.itertuples():
        group = evaluation[(evaluation.method == row.method) & (evaluation.k == row.k) & (evaluation.metric == row.metric)]
        if row.scope == 'UK':
            group = group[group.country == 'United Kingdom']
        elif row.scope == 'non_UK':
            group = group[group.country != 'United Kingdom']
        elif row.scope.startswith('support: '):
            group = group[group.support_band == row.scope.removeprefix('support: ')]
        pooled = group.groupby('country')[['numerator','denominator']].sum()
        pooled = pooled[pooled.denominator > 0]
        num, den = pooled.numerator.sum(), pooled.denominator.sum()
        expected = num/den if den else np.nan
        if row.aggregation == 'macro':
            expected = (pooled.numerator/pooled.denominator).mean()
        assert np.isclose(row.value, expected, equal_nan=True)


def verify_availability(evaluation, rankings, directory):
    availability = pd.read_parquet(directory/'budget_availability.parquet')
    for row in availability.itertuples():
        prefix = rankings[(row.origin_id, row.country, row.method)].head(row.k)
        policy = row.method in ['policy','policy_shrinkage','policy_mean']
        available = len(prefix) > 0 and (policy or prefix.actual_method.eq(row.method).all())
        fallback = not available or bool(prefix.fallback.any())
        direct = available and not fallback and len(prefix) == row.k
        assert row.strict_direct == direct, (row.origin_id, row.country, row.method, row.k)
        assert row.fallback_activated == fallback
    # An oracle has no historical direct applicability.
    direct = pd.read_parquet(directory/'direct_evaluation.parquet')
    assert not direct.method.eq('oracle_hindsight').any()


def distribution_diagnostics(data, protocol, dataset):
    rows, categories = [], []
    if dataset == 'thelook':
        category_map = pd.read_parquet(ROOT/'data/processed/thelook_categories.parquet').set_index('product_id').category.to_dict()
    for period in protocol['origins']:
        history = data[(data.order_datetime >= period['start']) & (data.order_datetime < period['test_start'])]
        future = data[(data.order_datetime >= period['test_start']) & (data.order_datetime < period['end'])]
        catalog = set(history.product_id)
        for country, target in [('ALL', future), *list(future.groupby('country'))]:
            sets = list(target.groupby('order_id').product_id.agg(set))
            historical = history if country == 'ALL' else history[history.country == country]
            frequencies = historical[['order_id','product_id']].drop_duplicates().groupby('product_id').size()
            targets = target[['order_id','product_id']].drop_duplicates()
            warm = targets.product_id.isin(catalog)
            profiles = historical[historical.customer_id.notna()].groupby('customer_id').product_id.agg(set).to_dict()
            repeat = sum(p in profiles.get(c, set()) for _, c, p in target[['order_id','customer_id','product_id']].drop_duplicates().itertuples(index=False, name=None))
            for k in [5, 10, 20]:
                for greedy in [False, True]:
                    _, count = retrospective_products(sets, catalog, k, greedy)
                    rows.append({'dataset_id':dataset,'origin_id':period['origin_id'],'country':country,'k':k,
                        'diagnostic':'hindsight_greedy' if greedy else 'hindsight_top_popularity',
                        'test_orders':len(sets),'covered_orders':count,'hit_rate':count/len(sets),
                        'historical_catalog_size':len(catalog),'test_catalog_size':target.product_id.nunique(),
                        'warm_product_order_share':float(warm.mean()),
                        'historical_catalog_ceiling':np.mean([bool(b & catalog) for b in sets]),
                        'uniform_random_expected_hit':np.mean([random_hit_probability(len(catalog), len(b & catalog), k) for b in sets]),
                        'mean_distinct_basket':np.mean([len(b) for b in sets]),
                        'historical_singleton_product_share':float(frequencies.eq(1).mean()),
                        'historical_top10_product_order_share':float(frequencies.nlargest(10).sum()/frequencies.sum()) if frequencies.sum() else np.nan,
                        'historical_max_product_orders':int(frequencies.max()) if len(frequencies) else 0,
                        'repeat_customer_product_order_share':repeat/len(targets),
                        'interpretation':'Retrospective diagnostic on the fixed historical catalog. Greedy is a heuristic, not an exact optimal bound.'})
            if dataset == 'thelook':
                def shares(frame):
                    pairs = frame[['order_id','product_id']].drop_duplicates()
                    return pairs.product_id.map(category_map).value_counts(normalize=True)
                h, t = shares(historical), shares(target)
                union = h.index.union(t.index)
                tv = .5*(h.reindex(union, fill_value=0)-t.reindex(union, fill_value=0)).abs().sum()
                historical_category = set(h.nlargest(3).index)
                category_hits = sum(bool({category_map[p] for p in b} & historical_category) for b in sets)
                categories.append({'dataset_id':dataset,'origin_id':period['origin_id'],'country':country,
                    'history_categories':len(h),'test_categories':len(t),'category_total_variation':tv,
                    'historical_top3_category_hit':category_hits/len(sets),'test_orders':len(sets),
                    'interpretation':'Separate category task with three category slots, not comparable to product hit rate@10.'})
    directory = ROOT/'results'/dataset
    save_table(directory/'audit_catalog_diagnostics.parquet', rows)
    if categories:
        save_table(directory/'audit_category_diagnostics.parquet', categories)


def concentration_and_policy(dataset):
    directory = ROOT/'results'/dataset
    records = pd.read_parquet(ROOT/'results/private'/dataset/'revision_records.parquet')
    records = records[records.k == 10]
    key = ['origin_id','order_id']
    assert not records.duplicated(key+['method']).any()
    baseline = records[records.method == 'global'][key+['hit']].rename(columns={'hit':'global_hit'})
    rows = []
    for method in ['local','hybrid','policy','policy_shrinkage','policy_mean','greedy_global','greedy_local','similarity_product']:
        candidate = records[records.method == method]
        assert set(map(tuple, candidate[key].to_numpy())) == set(map(tuple, baseline[key].to_numpy()))
        paired = candidate.merge(baseline, on=key, validate='one_to_one')
        paired['delta'] = paired.hit.astype(int)-paired.global_hit.astype(int)
        for country, g in [('ALL', paired),('non_UK', paired[paired.country != 'United Kingdom']), *list(paired.groupby('country'))]:
            known = g.customer_id.astype('string').fillna('')
            cluster = np.where(known.ne(''), 'customer:'+known, 'anonymous:'+g.order_id.astype(str))
            activity = pd.Series(cluster).value_counts()
            delta = pd.Series(g.delta.to_numpy()).groupby(cluster).sum().sort_values(ascending=False)
            rows.append({'dataset_id':dataset,'country':country,'method':method,'k':10,
                'test_orders':len(g),'clusters':len(activity),'identified_customers':g.customer_id.nunique(),
                'global_covered_orders':int(g.global_hit.sum()),'covered_orders':int(g.hit.sum()),
                'net_additional_covered_orders':int(g.delta.sum()),'gain_pp':100*g.delta.mean(),
                'top_customer_order_share':float(activity.iloc[0]/len(g)),
                'top3_customer_order_share':float(activity.head(3).sum()/len(g)),
                'top_customer_net_gain':int(delta.iloc[0]),'top3_customer_net_gain':int(delta.head(3).sum()),
                'gain_without_top_gain_customer_pp':float(100*g.delta[np.asarray(cluster) != delta.index[0]].mean()),
                'interpretation':'Fixed-prediction concentration diagnostic; exclusion uses test activity and is not a deployable selection rule.'})
    table = save_table(directory/'audit_gain_concentration.parquet', rows)
    decisions = pd.read_parquet(directory/'policy_decisions.parquet')
    counts = records[records.method == 'global'].groupby(['origin_id','country']).size().rename('test_orders')
    decisions = decisions.join(counts, on=['origin_id','country'])
    decisions['has_test_orders'] = decisions.test_orders.fillna(0).gt(0)
    summary = decisions.groupby(['policy','selected_method','has_test_orders']).size().reset_index(name='contexts')
    summary.insert(0, 'dataset_id', dataset)
    save_table(directory/'audit_policy_contexts.parquet', summary)
    return records, table


def independent_bootstrap(records, replicates, seed, aggregation='micro'):
    """Independent cluster arrays and explicit ratios; fixed market universe."""
    known = records.customer_id.astype('string').fillna('')
    ids = np.where(known.ne(''), 'customer:'+known, 'anonymous:'+records.order_id.astype(str))
    clusters = sorted(set(ids))
    index = {c:i for i,c in enumerate(clusters)}
    countries = sorted(records.country.unique()) if aggregation == 'macro' else ['ALL']
    numerators = np.zeros((len(countries), len(clusters)))
    denominators = np.zeros_like(numerators)
    market_index = {c:i for i,c in enumerate(countries)}
    for c, identity, difference in zip(records.country, ids, records.difference):
        m = market_index[c] if aggregation == 'macro' else 0
        numerators[m,index[identity]] += difference
        denominators[m,index[identity]] += 1
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(replicates):
        weights = rng.multinomial(len(clusters), np.full(len(clusters), 1/len(clusters)))
        counts = (denominators*weights).sum(axis=1)
        if (counts == 0).any():
            continue
        values.append(np.mean((numerators*weights).sum(axis=1)/counts))
    minimum = int((denominators > 0).sum(axis=1).min())
    available = minimum >= 30 and len(values) >= .95*replicates
    bounds = np.quantile(values, [.025,.975]) if available else [np.nan,np.nan]
    return {'lower':bounds[0],'upper':bounds[1],'valid_replicates':len(values),
        'clusters':len(clusters),'minimum_market_clusters':minimum,'replicates':replicates,'seed':seed}


def bootstrap_sensitivity(dataset, records):
    directory = ROOT/'results'/dataset
    keys = ['origin_id','order_id']
    baseline = records[records.method == 'global'][keys+['hit']].rename(columns={'hit':'baseline_hit'})
    rows = []
    for method, comparator in [('local','global'),('hybrid','global'),('policy_shrinkage','global'),
                               ('policy_shrinkage','local'),('greedy_global','global'),('similarity_product','global'),
                               ('similarity_product','local'),('behavioral','local'),('greedy_local','local')]:
        if comparator != 'global':
            base = records[records.method == comparator][keys+['hit']].rename(columns={'hit':'baseline_hit'})
        else:
            base = baseline
        paired = records[records.method == method].merge(base, on=keys, validate='one_to_one')
        paired['difference'] = paired.hit.astype(int)-paired.baseline_hit.astype(int)
        for replicates, seed in [(1000,42),(5000,42),(1000,43)]:
            result = independent_bootstrap(paired, replicates, seed)
            rows.append({'dataset_id':dataset,'method':method,'comparator':comparator,'aggregation':'micro',
                'scope':'all','k':10,'difference':paired.difference.mean(),**result})
    # Independently confirm the corrected missing-market behavior, not just the flag.
    paired = records[records.method == 'local'].merge(baseline, on=keys, validate='one_to_one')
    paired['difference'] = paired.hit.astype(int)-paired.baseline_hit.astype(int)
    result = independent_bootstrap(paired,1000,42,'macro')
    rows.append({'dataset_id':dataset,'method':'local','comparator':'global','aggregation':'macro',
        'scope':'all','k':10,'difference':paired.groupby('country').difference.mean().mean(),**result})
    original = pd.read_parquet(directory/'revision_uncertainty.parquet')
    for row in rows:
        if row['seed'] != 42 or row['replicates'] != 1000 or row['comparator'] != 'global':
            continue
        stored = original[(original.method == row['method']) & (original.k == 10) &
                          (original.scope == 'all') & (original.aggregation == row['aggregation'])].iloc[0]
        for column in ['difference','lower','upper','valid_replicates']:
            assert np.isclose(row[column], stored[column], equal_nan=True), (dataset, row['method'], column)
    save_table(directory/'audit_bootstrap_sensitivity.parquet', rows)


def run(dataset, bootstrap=True):
    started = time.perf_counter()
    directory = ROOT/'results'/dataset
    data, protocol, rankings, checks = arithmetic(dataset)
    auxiliary = auxiliary_metrics(dataset, data, protocol, rankings)
    # UCI hindsight diagnostics are secondary; full diagnostic grid is most useful
    # for the synthetic dataset's otherwise unexplained near-zero product hits.
    if dataset == 'thelook':
        distribution_diagnostics(data, protocol, dataset)
    records, _ = concentration_and_policy(dataset)
    if bootstrap:
        bootstrap_sensitivity(dataset, records)
    dependencies = ['protocol.json','recommendations.parquet','revision_recommendations.parquet',
        'revision_evaluation.parquet','revision_summary.parquet','revision_uncertainty.parquet',
        'budget_availability.parquet','policy_decisions.parquet','policy_regret.parquet']
    receipt = {'dataset_id':dataset,'completed_at':now(),'status':'passed',
        'command':f'python -m scripts.audit_evaluation --dataset {dataset}'+(' --no-bootstrap' if not bootstrap else ''),
        'runtime_seconds':time.perf_counter()-started,'metric_rows_checked':len(checks),
        **auxiliary,
        'all_metric_values_match':True,'catalogs_and_denominators_match':True,
        'oracle_and_regret_match':True,'budget_availability_matches':True,
        'bootstrap_sensitivity_executed':bootstrap,'canonical_sha256':checksum(ROOT/'data/processed'/f'{dataset}.parquet'),
        'implementation_sha256':checksum(ROOT/'scripts/audit_evaluation.py'),
        'input_sha256':{name:checksum(directory/name) for name in dependencies},
        'private_records_sha256':checksum(ROOT/'results/private'/dataset/'revision_records.parquet'),
        'ranking_changes':False,'test_tuning':False}
    json_write(directory/'evaluation_audit.json', receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', choices=['uci','thelook'], required=True)
    parser.add_argument('--no-bootstrap', action='store_true')
    args = parser.parse_args()
    run(args.dataset, not args.no_bootstrap)
