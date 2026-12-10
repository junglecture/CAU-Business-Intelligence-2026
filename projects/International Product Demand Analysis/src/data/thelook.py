"""Cost-guarded extraction of a fixed, independent TheLook purchase snapshot."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.common import ROOT, checksum, json_write, now, save_table
from src.data.preprocessing import canonicalize, identifier

SOURCE = 'bigquery-public-data.thelook_ecommerce'
REQUIRED = {
    'users': {'id', 'country'},
    'orders': {'order_id', 'user_id', 'created_at', 'delivered_at', 'status', 'num_of_item'},
    'order_items': {'id', 'order_id', 'user_id', 'product_id', 'sale_price', 'status', 'created_at', 'delivered_at'},
    'products': {'id', 'name', 'category'},
}
EXPECTED_TYPES = {
    'users': {'id': {'INTEGER', 'STRING'}, 'country': {'STRING'}},
    'orders': {'order_id': {'INTEGER', 'STRING'}, 'user_id': {'INTEGER', 'STRING'},
               'created_at': {'TIMESTAMP'}, 'delivered_at': {'TIMESTAMP'}, 'status': {'STRING'}, 'num_of_item': {'INTEGER'}},
    'order_items': {'id': {'INTEGER', 'STRING'}, 'order_id': {'INTEGER', 'STRING'},
                    'user_id': {'INTEGER', 'STRING'}, 'product_id': {'INTEGER', 'STRING'},
                    'sale_price': {'FLOAT', 'FLOAT64', 'NUMERIC', 'BIGNUMERIC'}, 'status': {'STRING'},
                    'created_at': {'TIMESTAMP'}, 'delivered_at': {'TIMESTAMP'}},
    'products': {'id': {'INTEGER', 'STRING'}, 'name': {'STRING'}, 'category': {'STRING'}},
}
QUERY_PATH = Path(__file__).with_name('thelook_snapshot.sql')
QUERY = QUERY_PATH.read_text(encoding='utf-8')


def validate_source_schema(client) -> dict:
    """Inspect actual source schemas before issuing any extraction query."""
    schemas = {}
    for table, required in REQUIRED.items():
        actual = client.get_table(f'{SOURCE}.{table}')
        columns = {field.name: field.field_type for field in actual.schema}
        missing = required - set(columns)
        if missing:
            raise ValueError(f'TheLook {table} schema missing {sorted(missing)}')
        for column, allowed in EXPECTED_TYPES[table].items():
            if columns[column] not in allowed:
                raise ValueError(f'TheLook {table}.{column} has unsupported type {columns[column]}; expected {sorted(allowed)}.')
        schemas[table] = columns
    return schemas


def clean_thelook(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Each distinct order-item ID is one unit; do not deduplicate equal sales."""
    required = {'source_line_id', 'order_id', 'customer_id', 'product_id', 'product_name', 'country', 'order_datetime', 'quantity', 'unit_price'}
    if required - set(raw):
        raise ValueError(f'TheLook extraction missing: {sorted(required - set(raw))}')
    if raw.source_line_id.duplicated().any():
        raise ValueError('TheLook extraction joins duplicated a source order-item ID.')
    if 'expected_order_items' in raw:
        expected = raw.groupby('order_id', observed=True).expected_order_items.agg(['min', 'max'])
        actual = raw.groupby('order_id', observed=True).source_line_id.nunique()
        if (expected['min'] != expected['max']).any() or not actual.eq(expected['max']).all():
            raise ValueError('TheLook extraction contains incomplete orders or inconsistent expected item counts.')
    output = raw.copy()
    for column in ['order_id', 'customer_id', 'product_id']:
        output[column] = identifier(output[column])
    output['order_id'] = 'thelook:' + output.order_id
    output['product_name'] = output.product_name.astype('string').str.replace(r'\s+', ' ', regex=True).str.strip().replace('', pd.NA).fillna(output.product_id)
    output['country'] = output.country.astype('string').str.strip()
    output['order_datetime'] = pd.to_datetime(output.order_datetime, utc=True).dt.tz_convert('UTC').dt.tz_localize(None)
    output['dataset_id'] = 'thelook'
    output['currency'] = 'USD'
    output['transaction_value'] = output.quantity * output.unit_price
    frame = canonicalize(output)
    quality = {
        'dataset_id': 'thelook', 'source_lines': len(raw), 'canonical_lines': len(frame),
        'orders': int(frame.order_id.nunique()), 'customers': int(frame.customer_id.nunique()),
        'first_purchase': str(frame.order_datetime.min()), 'last_purchase': str(frame.order_datetime.max()),
        'positive_complete_purchase_definition': 'Gross fully delivered baskets, dated when every item and delivery is observable; later returns retained, final status not used for selection.',
        'duplicate_policy': 'Source item IDs must be unique; equal canonical merchandise lines are genuine separate item units and are retained.',
        'time_convention': 'UTC, stored timezone-naive after explicit UTC conversion.',
        'synthetic_behavior': True, 'is_fixture': False,
    }
    return frame, quality


def relative_origins(frame: pd.DataFrame, *, coverage_start: str | None = None,
                     coverage_end: str | None = None) -> tuple[list[dict], dict]:
    """Freeze three origins from the latest complete 24-month source coverage.

    Explicit extraction bounds establish complete calendar coverage even when
    no purchase occurred on the first/last day. Without those bounds, an observed
    final calendar month is conservatively incomplete and the initial month is
    complete only if observations start on its first calendar day.
    Missing calendar months are reported and prevent claims of a comparable run.
    """
    if frame.empty:
        return [], {'status': 'insufficient', 'reason': 'No completed purchases.'}
    first = frame.order_datetime.min()
    first_month = first.to_period('M').to_timestamp()
    if coverage_start is not None:
        requested_start = pd.Timestamp(coverage_start)
        first_complete = requested_start.to_period('M').to_timestamp()
        if requested_start > first_complete:
            first_complete += pd.DateOffset(months=1)
        first_month = max(first_month, first_complete)
    elif first.normalize() > first_month:
        first_month += pd.DateOffset(months=1)
    end = frame.order_datetime.max().to_period('M').to_timestamp()
    if coverage_end is not None:
        end = min(pd.Timestamp(coverage_end).to_period('M').to_timestamp(), end + pd.DateOffset(months=1))
    months = pd.date_range(first_month, end, freq='MS', inclusive='left')
    observed = set(frame.order_datetime.dt.to_period('M').astype(str))
    missing = [str(x.to_period('M')) for x in months if str(x.to_period('M')) not in observed]
    if len(months) < 13 or missing:
        return [], {'status': 'insufficient', 'complete_month_count': len(months), 'missing_months': missing,
                    'reason': 'Full comparable protocol requires at least 13 consecutive complete calendar months.'}
    start = max(first_month, end - pd.DateOffset(months=24))
    validation_first = end - pd.DateOffset(months=12)
    result = []
    for i in range(3):
        validation = validation_first + pd.DateOffset(months=4 * i)
        test = validation + pd.DateOffset(months=2)
        result.append({'origin_id': f'THELOOK-{i + 1}', 'start': str(start.date()),
                       'validation_start': str(validation.date()), 'test_start': str(test.date()),
                       'end': str((test + pd.DateOffset(months=2)).date())})
    training = frame.loc[frame.order_datetime.lt(validation_first)]
    market_counts = training.groupby('country').order_id.nunique().sort_values(ascending=False, kind='stable')
    reference = sorted(market_counts[market_counts == market_counts.max()].index)[0]
    return result, {'status': 'comparable' if len(months) >= 24 else 'shortened_initial_training',
                    'complete_month_count': len(months), 'reference_market': reference,
                    'initial_training_months': (validation_first.year - start.year) * 12 + validation_first.month - start.month,
                    'missing_months': missing}


def prepare_thelook(start: str, end: str, *, project: str | None = None,
                    max_bytes_billed: int = 0, client=None) -> dict:
    """Verify schema, dry-run, then extract only inside an explicit byte cap.

    The default zero-byte cap cannot authorize chargeable scanning. Authentication
    and permission failures are written as unavailable data, never fixture results.
    """
    folder = ROOT / 'results/thelook'
    folder.mkdir(parents=True, exist_ok=True)
    query_path = QUERY_PATH
    status = {'dataset_id': 'thelook', 'attempted_at_utc': now(), 'source_tables': [f'{SOURCE}.{x}' for x in REQUIRED],
              'included_start': start, 'included_end_exclusive': end, 'query_file': 'src/data/thelook_snapshot.sql',
              'maximum_bytes_billed': max_bytes_billed, 'synthetic_behavior': True, 'is_fixture': False}
    try:
        from google.cloud import bigquery
        if pd.Timestamp(start) >= pd.Timestamp(end):
            raise ValueError('TheLook extraction requires start < end.')
        if max_bytes_billed < 0:
            raise ValueError('Authorized scan cap must be nonnegative.')
        latest_complete_end = pd.Timestamp.now(tz='UTC').tz_localize(None).to_period('M').to_timestamp()
        if pd.Timestamp(end) > latest_complete_end:
            raise ValueError('TheLook comparable snapshot must exclude the current incomplete month and future months.')
        client = client or bigquery.Client(project=project)
        status['actual_schemas'] = validate_source_schema(client)
        parameters = [bigquery.ScalarQueryParameter('start', 'TIMESTAMP', start),
                      bigquery.ScalarQueryParameter('end', 'TIMESTAMP', end)]
        dry_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False, query_parameters=parameters)
        dry = client.query(QUERY, job_config=dry_config)
        estimate = int(dry.total_bytes_processed or 0)
        status['estimated_bytes_processed'] = estimate
        status['indicative_scan_cost_usd_at_assumed_rate'] = estimate / 2**40 * 6.25
        status['cost_estimate_note'] = 'Illustrative planning rate 6.25 USD/TiB; verify regional pricing and free-tier entitlement before authorizing a positive scan cap. This is not a price quote.'
        if estimate > max_bytes_billed:
            raise PermissionError(f'Dry-run estimates {estimate} scanned bytes, exceeding authorized limit {max_bytes_billed}. No extraction query was executed.')
        job_config = bigquery.QueryJobConfig(query_parameters=parameters, maximum_bytes_billed=max_bytes_billed)
        job = client.query(QUERY, job_config=job_config)
        raw = job.result().to_dataframe(create_bqstorage_client=False)
        frame, quality = clean_thelook(raw)
        target = ROOT / 'data/processed/thelook.parquet'
        save_table(target, frame)
        if 'category' in raw:
            save_table(ROOT/'data/processed/thelook_categories.parquet', raw[['product_id','category']].drop_duplicates('product_id'))
        origin_rows, coverage = relative_origins(frame, coverage_start=start, coverage_end=end)
        snapshot = ROOT / 'data/raw/thelook/snapshot.parquet'
        save_table(snapshot, raw)
        status.update({'status': 'available', 'extraction_date_utc': now(), 'record_count': len(frame),
                       'order_count': int(frame.order_id.nunique()), 'canonical_sha256': checksum(target),
                       'snapshot_sha256': checksum(snapshot), 'coverage': coverage, 'origins': origin_rows,
                       'query_sha256': checksum(query_path), 'actual_bytes_processed': int(job.total_bytes_processed or 0)})
        json_write(folder / 'data_quality.json', quality)
        json_write(folder / 'provenance.json', status)
        json_write(folder / 'origins.json', origin_rows)
    except Exception as exc:
        status.update({'status': 'blocked', 'error_type': type(exc).__name__, 'reason': str(exc),
                       'results_available': False})
    json_write(folder / 'access_status.json', status)
    return status
