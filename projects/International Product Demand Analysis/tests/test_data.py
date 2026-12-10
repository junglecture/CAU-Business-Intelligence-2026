"""Independent hand-calculated checks of source cleaning and data contracts."""
from types import SimpleNamespace

import pandas as pd
import pytest

from src.data.preprocessing import UCI_COLUMNS, clean_uci
from src.data.schema import baskets, orders, validate_schema
from src.data import thelook


def raw_rows(rows):
    return pd.DataFrame(rows, columns=UCI_COLUMNS)


def source_fields(table):
    return [SimpleNamespace(name=name, field_type=sorted(types)[0]) for name, types in thelook.EXPECTED_TYPES[table].items()]


def purchase(invoice='1', code='10001', quantity=2, price=3, customer=10, country='UK', date='2010-01-01 10:00'):
    return [invoice, code, '  red   cup ', quantity, date, price, customer, country]


def test_cleaning_anonymous_and_manual_value():
    rows = [purchase(), purchase(), purchase('2', customer=None), purchase('C3', quantity=-2),
            purchase('4', quantity=0), purchase('5', price=0), purchase('6', code='POST'),
            purchase('7', date='not-a-date')]
    frame, quality = clean_uci(raw_rows(rows))
    assert len(frame) == 2
    assert quality['exact_duplicate_lines_removed'] == 1
    assert quality['anonymous_orders'] == 1
    assert frame.transaction_value.sum() == 12
    assert frame.product_name.tolist() == ['RED CUP', 'RED CUP']
    assert frame.customer_id.isna().sum() == 1
    assert quality['cleaning_operations_sequential'][-1]['remaining_lines'] == 2


def test_complete_orders_binary_pairs_and_repeated_prices():
    frame, quality = clean_uci(raw_rows([purchase(), purchase(code='10002', date='2010-01-01 10:05'),
                                        purchase(quantity=3, date='2010-01-01 10:06')]))
    assert frame.order_id.nunique() == 1
    assert frame.order_datetime.nunique() == 1
    assert len(baskets(frame).iloc[0]) == 2
    assert orders(frame).iloc[0].quantity == 7
    assert orders(frame).iloc[0].transaction_value == 21
    assert quality['lines_timestamp_canonicalized'] == 2
    assert quality['repeated_order_product_lines'] == 1


def test_conflicting_invoice_customer_and_country_separate_stably():
    rows = [purchase(customer=10), purchase(customer=11), purchase(customer=None), purchase(customer=10, country='France')]
    frame, quality = clean_uci(raw_rows(rows))
    assert frame.order_id.nunique() == 4
    assert quality['source_invoice_conflicts']['countries'] == 1
    assert quality['source_invoice_conflicts']['customers'] == 1
    assert frame.customer_id.isna().sum() == 1
    validate_schema(frame)


def test_schema_rejects_bad_sources_and_monetary_values():
    frame, _ = clean_uci(raw_rows([purchase(), purchase('2')]))
    with pytest.raises(ValueError, match='Missing canonical'):
        validate_schema(frame.drop(columns='quantity'))
    wrong = frame.copy()
    wrong.loc[0, 'dataset_id'] = 'thelook'
    with pytest.raises(ValueError, match='independent'):
        validate_schema(wrong)
    wrong = frame.copy()
    wrong.loc[0, 'transaction_value'] = 99
    with pytest.raises(ValueError, match='quantity times'):
        validate_schema(wrong)
    wrong = frame.copy()
    wrong.loc[0, 'quantity'] = 0
    with pytest.raises(ValueError, match='positive'):
        validate_schema(wrong)


def test_schema_rejects_order_context_conflicts():
    frame, _ = clean_uci(raw_rows([purchase(), purchase(code='10002')]))
    frame.loc[0, 'country'] = 'Elsewhere'
    with pytest.raises(ValueError, match='one country'):
        validate_schema(frame)


def test_numeric_identifiers_and_merchandise_suffixes():
    frame, _ = clean_uci(raw_rows([purchase(12345.0, '15056BL', customer=123.0)]))
    assert frame.customer_id.iloc[0] == '123'
    assert frame.product_id.iloc[0] == '15056BL'
    assert '12345.0' not in frame.order_id.iloc[0]


def test_nonstandard_merchandise_is_retained_but_admin_and_test_codes_are_not():
    source = raw_rows([purchase('1', 'DCGS0003'), purchase('2', 'PADS'), purchase('3', 'SP1002'),
                       purchase('4', 'POST'), purchase('5', 'TEST001'), purchase('6', 'GIFT_0001_10')])
    frame, quality = clean_uci(source)
    assert set(frame.product_id) == {'DCGS0003', 'PADS', 'SP1002'}
    assert len(quality['retained_nonstandard_merchandise']) == 3
    assert quality['exclusion_counts_overlapping']['non_merchandise_code'] == 3


def test_unchanged_cleaning_reproducibility():
    source = raw_rows([purchase(), purchase('2', customer=None)])
    first, q1 = clean_uci(source)
    second, q2 = clean_uci(source)
    pd.testing.assert_frame_equal(first, second)
    assert q1 == q2


def test_thelook_preserves_distinct_identical_units():
    raw = pd.DataFrame({'source_line_id': [1, 2], 'order_id': ['7', '7'], 'customer_id': ['2', '2'],
                        'product_id': ['3', '3'], 'product_name': ['T-shirt', 'T-shirt'],
                        'country': ['US', 'US'], 'order_datetime': ['2024-01-01T00:00:00Z'] * 2,
                        'quantity': [1., 1.], 'unit_price': [10., 10.]})
    frame, quality = thelook.clean_thelook(raw)
    assert len(frame) == 2
    assert frame.transaction_value.sum() == 20
    assert orders(frame).iloc[0].products == 1
    assert frame.order_id.iloc[0] == 'thelook:7'
    assert quality['synthetic_behavior'] is True
    with pytest.raises(ValueError, match='duplicated'):
        thelook.clean_thelook(pd.concat([raw, raw.iloc[:1]], ignore_index=True))


def test_thelook_schema_is_inspected():
    class Client:
        def get_table(self, name):
            table = name.rsplit('.', 1)[-1]
            return SimpleNamespace(schema=source_fields(table))
    actual = thelook.validate_source_schema(Client())
    assert set(actual) == {'users', 'orders', 'order_items', 'products'}
    class Invalid:
        def get_table(self, _):
            return SimpleNamespace(schema=[])
    with pytest.raises(ValueError, match='schema missing'):
        thelook.validate_source_schema(Invalid())


def test_thelook_cost_guard_never_executes_chargeable_query(tmp_path, monkeypatch):
    monkeypatch.setattr(thelook, 'ROOT', tmp_path)
    (tmp_path / 'src/data').mkdir(parents=True)
    class Client:
        calls = 0
        def get_table(self, name):
            table = name.rsplit('.', 1)[-1]
            return SimpleNamespace(schema=source_fields(table))
        def query(self, _, job_config):
            self.calls += 1
            assert job_config.dry_run is True
            return SimpleNamespace(total_bytes_processed=1024)
    client = Client()
    status = thelook.prepare_thelook('2024-01-01', '2026-01-01', client=client)
    assert status['status'] == 'blocked'
    assert status['error_type'] == 'PermissionError'
    assert status['estimated_bytes_processed'] == 1024
    assert client.calls == 1
    assert not (tmp_path / 'data/processed/thelook.parquet').exists()


@pytest.mark.parametrize('months,expected_status,initial', [(24, 'comparable', 12), (13, 'shortened_initial_training', 1)])
def test_thelook_relative_complete_months(months, expected_status, initial):
    dates = pd.date_range('2023-01-01', periods=months + 1, freq='MS')
    frame = pd.DataFrame({'order_datetime': dates, 'country': 'US', 'order_id': [str(x) for x in range(len(dates))]})
    origins, status = thelook.relative_origins(frame)
    assert status['status'] == expected_status
    assert status['initial_training_months'] == initial
    assert len(origins) == 3
    assert origins[-1]['end'] == str(dates[-1].date())
    assert status['reference_market'] == 'US'


def test_thelook_insufficient_coverage():
    frame = pd.DataFrame({'order_datetime': pd.date_range('2023-01-01', periods=12, freq='MS'), 'country': 'US', 'order_id': range(12)})
    origins, status = thelook.relative_origins(frame)
    assert origins == []
    assert status['status'] == 'insufficient'


def test_thelook_missing_calendar_month_is_disclosed():
    dates = pd.date_range('2023-01-01', periods=25, freq='MS').delete(10)
    frame = pd.DataFrame({'order_datetime': dates, 'country': 'US', 'order_id': range(len(dates))})
    origins, status = thelook.relative_origins(frame)
    assert origins == []
    assert status['missing_months'] == ['2023-11']


def test_thelook_explicit_snapshot_bounds_retain_complete_last_month():
    dates = pd.date_range('2023-01-01', periods=24, freq='MS') + pd.Timedelta(days=2)
    frame = pd.DataFrame({'order_datetime': dates, 'country': 'US', 'order_id': range(len(dates))})
    origins, status = thelook.relative_origins(frame, coverage_start='2023-01-01', coverage_end='2025-01-01')
    assert status['complete_month_count'] == 24
    assert status['initial_training_months'] == 12
    assert origins[-1]['end'] == '2025-01-01'


def test_thelook_rejects_incomplete_extracted_baskets():
    raw = pd.DataFrame({'source_line_id': [1], 'order_id': ['7'], 'customer_id': ['2'],
                        'product_id': ['3'], 'product_name': ['T-shirt'], 'country': ['US'],
                        'order_datetime': ['2024-01-01T00:00:00Z'], 'quantity': [1.],
                        'unit_price': [10.], 'expected_order_items': [2]})
    with pytest.raises(ValueError, match='incomplete orders'):
        thelook.clean_thelook(raw)


def test_missing_source_columns_informative():
    with pytest.raises(ValueError, match='workbook columns missing'):
        clean_uci(pd.DataFrame({'Invoice': ['1']}))
