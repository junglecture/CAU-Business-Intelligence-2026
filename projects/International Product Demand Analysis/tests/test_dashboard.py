"""Business workflow checks, including the integrated real-data application."""
import io

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.app import MODULES
from dashboard.views import complementary_suggestions, historical_assortment, relationship_network
from src.artifacts import assortment_csv, load_manifest, read_table
from src.common import ROOT

APP = ROOT / 'dashboard' / 'app.py'


def real_app():
    assert (ROOT / 'results/uci/manifest.json').exists(), 'Run the real-data pipeline and artifact build command before integrated dashboard tests.'
    return AppTest.from_file(str(APP), default_timeout=60).run()


@pytest.mark.parametrize('module', list(MODULES))
def test_every_real_data_module(module):
    app = real_app()
    app.sidebar.radio(key='module').set_value(module).run()
    assert not app.exception
    assert not app.error
    assert module in [header.value for header in app.header]
    if module != 'Executive overview':
        assert len(app.dataframe) > 0


def test_unsupported_budget_has_explicit_label():
    app = real_app()
    app.sidebar.radio(key='module').set_value('Assortment planner').run()
    app.number_input(key='planner_k').set_value(11).run()
    assert not app.exception
    assert any('has not been evaluated' in warning.value for warning in app.warning)
    assert not any('Retrospective evaluation' in warning.value for warning in app.warning)


def test_revision_uncertainty_follows_requested_budget():
    app=real_app()
    app.sidebar.radio(key='module').set_value('Strategy evaluation').run()
    assert app.selectbox(key='revision_scope').value=='all'
    app.selectbox(key='evaluation_k').set_value(20).run()
    assert not app.exception and not app.error
    tables=[frame.value for frame in app.dataframe if 'cluster_robust_se' in frame.value.columns]
    assert len(tables)==1
    assert not tables[0].empty and tables[0].k.eq(20).all()


def test_origin_and_market_filters():
    app = real_app()
    options = app.sidebar.selectbox(key='origin').options
    assert len(options) == 3
    app.sidebar.selectbox(key='origin').select_index(0).run()
    market_options = app.sidebar.selectbox(key='country').options
    assert len(market_options) > 1
    app.sidebar.selectbox(key='country').select_index(0).run()
    assert not app.exception
    assert not app.error
    assert any('UCI-1' in info.value for info in app.info)


def test_thelook_access_state_is_honest():
    app = real_app()
    app.sidebar.selectbox(key='dataset').set_value('thelook').run()
    assert not app.exception
    if not (ROOT / 'results/thelook/manifest.json').exists():
        assert any('unavailable' in warning.value for warning in app.warning)


@pytest.mark.parametrize('module',list(MODULES))
def test_every_integrated_thelook_module(module):
    assert (ROOT/'results/thelook/manifest.json').exists(), 'Publish the actual local TheLook study before final integration tests.'
    app=AppTest.from_file(str(APP),default_timeout=90)
    app.query_params['dataset']='thelook'
    app.run()
    app.sidebar.radio(key='module').set_value(module).run()
    assert not app.exception and not app.error
    assert module in [header.value for header in app.header]


def test_missing_artifacts_has_clear_state(tmp_path, monkeypatch):
    monkeypatch.setenv('IPDA_RESULTS_DIR', str(tmp_path))
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception
    assert any('unavailable' in warning.value for warning in app.warning)


def test_ranking_prefix_and_budget_validation():
    ranking = pd.DataFrame([
        {'origin_id': 'T-1', 'country': 'Example', 'method': 'global', 'product_id': 'B', 'rank': 2, 'score': 0.4},
        {'origin_id': 'T-1', 'country': 'Example', 'method': 'global', 'product_id': 'A', 'rank': 1, 'score': 0.8},
        {'origin_id': 'T-2', 'country': 'Example', 'method': 'global', 'product_id': 'FUTURE', 'rank': 1, 'score': 1},
    ])
    result = historical_assortment(ranking, 'T-1', 'Example', 'global', 1)
    assert result['product_id'].tolist() == ['A']
    assert result['requested_k'].tolist() == [1]
    assert historical_assortment(ranking, 'T-1', 'Example', 'global', 20)['product_id'].tolist() == ['A', 'B']
    for k in [0, 51]:
        with pytest.raises(ValueError):
            historical_assortment(ranking, 'T-1', 'Example', 'global', k)


def test_exported_prefix_metadata_matches_the_selected_budget():
    ranking=pd.DataFrame([
        {'origin_id':'T-1','country':'Example','method':'global','product_id':'A','rank':1,
         'requested_k':50,'actual_k':2,'shortfall':True},
        {'origin_id':'T-1','country':'Example','method':'global','product_id':'B','rank':2,
         'requested_k':50,'actual_k':2,'shortfall':True}])
    shown=historical_assortment(ranking,'T-1','Example','global',1)
    exported=pd.read_csv(io.BytesIO(assortment_csv(shown)))
    assert exported.product_id.tolist()==['A']
    assert exported.requested_k.tolist()==[1]
    assert exported.actual_k.tolist()==[1]
    assert exported.actual_list_size.tolist()==[1]
    assert not exported.shortfall.any()


def test_network_bounded_to_thirty_products():
    rules = pd.DataFrame({'antecedent': ['A'] * 50, 'consequent': [f'P{i}' for i in range(50)], 'confidence': [0.5] * 50, 'lift': [2.0] * 50, 'copurchase_count': [20] * 50})
    figure = relationship_network(rules, 'A')
    assert len(figure.data[1].x) == 30
    assert figure.data[1].text[0] == 'A'


def test_complementary_anchor_exclusion_and_labeled_fills():
    rules = pd.DataFrame([
        {'country': 'Example', 'antecedent': 'A', 'consequent': 'B', 'confidence': 0.6, 'lift': 2.0, 'copurchase_count': 12},
        {'country': 'GLOBAL', 'antecedent': 'C', 'consequent': 'D', 'confidence': 0.7, 'lift': 1.5, 'copurchase_count': 20},
    ])
    rankings = pd.DataFrame([
        {'method': 'local', 'rank': 1, 'product_id': 'A'},
        {'method': 'local', 'rank': 2, 'product_id': 'B'},
        {'method': 'local', 'rank': 3, 'product_id': 'E'},
        {'method': 'global', 'rank': 1, 'product_id': 'C'},
        {'method': 'global', 'rank': 2, 'product_id': 'D'},
        {'method': 'global', 'rank': 3, 'product_id': 'F'},
    ])
    local = complementary_suggestions(rules, rankings, 'A', 'Example', k=3)
    assert local['product_id'].tolist() == ['B', 'E', 'C']
    assert local['source'].tolist() == ['Local rule', 'Local popularity fill', 'Global popularity fill']
    fallback = complementary_suggestions(rules, rankings, 'C', 'Example', k=2)
    assert fallback['product_id'].tolist() == ['D', 'A']
    assert fallback['source'].tolist() == ['Global rule fallback', 'Local popularity fill']


def test_real_export_matches_source_artifact():
    directory = ROOT / 'results' / 'uci'
    manifest = load_manifest(directory)
    source = read_table(directory, 'recommendations', manifest)
    context = source.iloc[0]
    result = historical_assortment(source, context['origin_id'], context['country'], context['method'], 10)
    restored = pd.read_csv(io.BytesIO(assortment_csv(result)), encoding='utf-8-sig', dtype={'product_id': str})
    expected = source[(source['origin_id'] == context['origin_id']) & (source['country'] == context['country']) & (source['method'] == context['method'])].sort_values('rank').head(10)
    assert restored['product_id'].tolist() == expected['product_id'].tolist()
    assert restored['score'].to_numpy() == pytest.approx(expected['score'].to_numpy())
    assert restored['requested_k'].unique().tolist() == [10]
