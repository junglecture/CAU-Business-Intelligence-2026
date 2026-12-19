"""Offline TheLook ingestion with explicit delivery-time information availability."""
from __future__ import annotations

import shutil
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from src.common import ROOT, checksum, digest, json_write, now, save_table
from src.data.preprocessing import canonicalize, identifier
from src.data.thelook import relative_origins

TABLES = {
    'orders': {'order_id', 'user_id', 'created_at', 'delivered_at', 'status', 'num_of_item'},
    'order_items': {'id', 'order_id', 'user_id', 'product_id', 'created_at', 'delivered_at', 'sale_price', 'status'},
    'products': {'id', 'name', 'category'}, 'users': {'id', 'country', 'created_at'},
    'inventory_items': {'id', 'product_id'}, 'distribution_centers': {'id', 'name'},
    'events': {'id', 'user_id', 'created_at', 'event_type'},
}
REQUIRED = {'orders', 'order_items', 'products', 'users'}


def locate_tables(source: Path, destination: Path) -> tuple[dict, dict]:
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if not source.exists():
        raise ValueError('Local TheLook source does not exist; supply --local-source ZIP or CSV directory.')
    archive = {}
    if source.is_file():
        if source.suffix.lower() != '.zip':
            raise ValueError('Local source must be a ZIP archive or a directory of CSV files.')
        archive = {'archive_sha256': checksum(source), 'archive_bytes': source.stat().st_size}
        with ZipFile(source) as zip_file:
            members = [f for f in zip_file.infolist() if not f.is_dir()]
            if sum(f.file_size for f in members) > 2 * 1024**3:
                raise ValueError('Archive exceeds the 2 GiB uncompressed safety limit.')
            names = set()
            for member in members:
                rel = Path(member.filename.replace('\\', '/'))
                if rel.is_absolute() or '..' in rel.parts or ':' in member.filename:
                    raise ValueError('Unsafe path in local archive.')
                if rel.suffix.lower() != '.csv' or rel.stem.lower() not in TABLES:
                    continue
                name = rel.stem.lower()
                if name in names:
                    raise ValueError(f'Ambiguous duplicate table in archive: {name}')
                names.add(name)
                destination.mkdir(parents=True, exist_ok=True)
                target = destination / f'{name}.csv'
                with zip_file.open(member) as src, target.open('wb') as out:
                    shutil.copyfileobj(src, out)
        paths = {name: destination/f'{name}.csv' for name in names}
    elif source.is_dir():
        paths = {}
        for path in sorted(source.rglob('*.csv')):
            if path.stem.lower() in TABLES:
                if path.stem.lower() in paths:
                    raise ValueError(f'Ambiguous CSV table: {path.stem}')
                paths[path.stem.lower()] = path
    else:
        raise ValueError('Local source must be a ZIP archive or CSV directory.')
    missing = REQUIRED - paths.keys()
    if missing:
        raise ValueError(f'Missing required local TheLook CSV tables: {sorted(missing)}')
    return paths, archive


def read_and_audit(paths):
    frames, audit = {}, {}
    known_users = set(pd.read_csv(paths['users'], usecols=['id']).id)
    for name, path in sorted(paths.items()):
        chunks = pd.read_csv(path, chunksize=100000, low_memory=False)
        count, duplicates, ids, missing, dtypes, dates = 0, 0, set(), {}, {}, {}
        parts = []
        orphan_users = 0
        key = 'order_id' if name == 'orders' else 'id'
        for chunk in chunks:
            absent = TABLES[name] - set(chunk)
            if absent:
                raise ValueError(f'{name}.csv missing columns: {sorted(absent)}')
            if key not in chunk or chunk[key].isna().any():
                raise ValueError(f'{name}: missing primary identifier')
            batch = chunk[key].tolist()
            duplicates += len(batch) - len(set(batch)) + len(set(batch) & ids)
            ids.update(batch)
            if name == 'events':
                orphan_users += int((chunk.user_id.notna() & ~chunk.user_id.isin(known_users)).sum())
            count += len(chunk)
            for c in chunk:
                missing[c] = missing.get(c, 0) + int(chunk[c].isna().sum())
                dtypes.setdefault(c, set()).add(str(chunk[c].dtype))
                if c.endswith('_at'):
                    t = pd.to_datetime(chunk[c], utc=True, format='mixed', errors='coerce')
                    if (chunk[c].notna() & t.isna()).any():
                        raise ValueError(f'{name}.{c}: invalid timestamp')
                    if t.notna().any():
                        lo, hi = dates.get(c, (t.min(), t.max()))
                        dates[c] = (min(lo, t.min()), max(hi, t.max()))
            if name != 'events':
                parts.append(chunk)
        if not count or duplicates:
            raise ValueError(f'{name}: empty table or duplicate primary IDs ({duplicates})')
        audit[name] = {'rows': count, 'unique_ids': len(ids), 'duplicate_ids': duplicates,
                       'columns': sorted(missing), 'missing': missing,
                       'dtypes': {k: sorted(v) for k, v in dtypes.items()},
                       'date_ranges': {k: list(map(str, v)) for k, v in dates.items()},
                       'sha256': checksum(path), 'bytes': path.stat().st_size}
        if parts:
            frames[name] = pd.concat(parts, ignore_index=True)
            audit[name]['exact_duplicate_rows'] = int(frames[name].duplicated().sum())
        if name == 'events':
            # Events are inspected but no browsing or identifying fields enter models.
            audit[name]['usage'] = 'Validation only; no event, IP, session or personal attributes used.'
            audit[name]['unknown_nonnull_user_ids'] = orphan_users
    return frames, audit


def standardize_local(tables, *, return_placed=False):
    """Gross delivered baskets, observed at last delivery, including later returns.

    Final status never selects historical purchases. Complete and later-returned
    baskets both enter when all deliveries are observed. Returns are not used as
    historical predictors. This is not net revenue or an order-placement forecast.
    """
    o, i, u, p = (tables[x].copy() for x in ['orders', 'order_items', 'users', 'products'])
    for name, frame, key in [('orders', o, 'order_id'), ('order_items', i, 'id'), ('users', u, 'id'), ('products', p, 'id')]:
        if frame[key].isna().any() or frame[key].duplicated().any():
            raise ValueError(f'{name}: nonunique or missing primary key')
    relationships = {}
    def relation(child, col, parent, key, label):
        bad = int((child[col].isna() | ~child[col].isin(parent[key])).sum())
        relationships[label] = bad
        if bad:
            raise ValueError(f'Broken foreign key {label}: {bad} rows')
    relation(o, 'user_id', u, 'id', 'orders.users')
    relation(i, 'order_id', o, 'order_id', 'items.orders')
    relation(i, 'product_id', p, 'id', 'items.products')
    relation(i, 'user_id', u, 'id', 'items.users')
    if 'inventory_items' in tables and 'inventory_item_id' in i:
        inv = tables['inventory_items']
        relation(i, 'inventory_item_id', inv, 'id', 'items.inventory')
        relation(inv, 'product_id', p, 'id', 'inventory.products')
        inventory_products = i.merge(inv[['id','product_id']], left_on='inventory_item_id', right_on='id', suffixes=('','_inventory'), validate='many_to_one')
        if not inventory_products.product_id.eq(inventory_products.product_id_inventory).all():
            raise ValueError('Order-item and inventory products disagree.')
    if 'distribution_centers' in tables and 'distribution_center_id' in p:
        relation(p, 'distribution_center_id', tables['distribution_centers'], 'id', 'products.distribution_centers')
    counts = i.groupby('order_id').size().reindex(o.order_id, fill_value=0).to_numpy()
    if not np.array_equal(counts, pd.to_numeric(o.num_of_item).to_numpy()):
        raise ValueError('Order item counts do not match orders.num_of_item; incomplete extract.')
    joined = i.merge(o[['order_id', 'user_id', 'created_at', 'delivered_at']], on='order_id', suffixes=('', '_order'), validate='many_to_one')
    if not joined.user_id.eq(joined.user_id_order).all():
        raise ValueError('Order and item customers disagree.')
    joined = joined.merge(u[['id', 'country', 'created_at']].rename(columns={'id':'user_id', 'created_at':'user_created'}), on='user_id', validate='many_to_one')
    joined = joined.merge(p[['id', 'name', 'category']].rename(columns={'id':'product_id'}), on='product_id', validate='many_to_one')
    for c in ['created_at', 'created_at_order', 'delivered_at', 'delivered_at_order', 'user_created']:
        joined[c] = pd.to_datetime(joined[c], utc=True, format='mixed', errors='raise').dt.tz_localize(None)
    prices = pd.to_numeric(joined.sale_price, errors='coerce')
    bad = ~np.isfinite(prices) | prices.le(0) | joined.country.isna() | joined.user_created.gt(joined.created_at_order)
    invalid_orders = set(joined.loc[bad, 'order_id'])
    valid = joined[~joined.order_id.isin(invalid_orders)].copy()
    # Alias corrections are fixed vocabulary mappings, not learned statistics.
    valid.country = valid.country.replace({'Brasil':'Brazil', 'Deutschland':'Germany', 'España':'Spain', 'Espa�a':'Spain'})
    valid['placed_time'] = valid[['created_at', 'created_at_order']].max(axis=1)
    valid['placed_time'] = valid.groupby('order_id').placed_time.transform('max')
    delivered = valid.delivered_at.notna() & valid.delivered_at_order.notna()
    complete_ids = delivered.groupby(valid.order_id).all()
    good_ids = set(complete_ids[complete_ids].index)
    valid['observed_time'] = valid[['placed_time', 'delivered_at', 'delivered_at_order']].max(axis=1)
    valid['observed_time'] = valid.groupby('order_id').observed_time.transform('max')
    def build(rows, time_column):
        frame = pd.DataFrame({'dataset_id':'thelook', 'order_id':'thelook:'+identifier(rows.order_id),
            'customer_id':identifier(rows.user_id), 'product_id':identifier(rows.product_id),
            'product_name':rows['name'].astype('string').fillna(identifier(rows.product_id)),
            'country':rows.country.astype('string'), 'order_datetime':rows[time_column],
            'quantity':1., 'unit_price':pd.to_numeric(rows.sale_price),
            'transaction_value':pd.to_numeric(rows.sale_price), 'currency':'USD'})
        return canonicalize(frame)
    delivered_rows = valid[valid.order_id.isin(good_ids)]
    frame = build(delivered_rows, 'observed_time')
    quality = {'dataset_id':'thelook', 'source_lines':len(i), 'source_orders':len(o),
        'canonical_lines':len(frame), 'orders':int(frame.order_id.nunique()),
        'customers':int(frame.customer_id.nunique()), 'products':int(frame.product_id.nunique()),
        'countries':int(frame.country.nunique()), 'anonymous_orders':0,
        'first_purchase':str(frame.order_datetime.min()), 'last_purchase':str(frame.order_datetime.max()),
        'recorded_purchase_value':float(frame.transaction_value.sum()), 'quantity':float(frame.quantity.sum()),
        'invalid_orders_excluded':len(invalid_orders), 'not_fully_delivered_orders':int((~complete_ids).sum()),
        'status_counts_orders':o.status.value_counts().to_dict(), 'status_counts_items':i.status.value_counts().to_dict(),
        'included_final_statuses':delivered_rows.status.value_counts().to_dict(),
        'foreign_key_violations':relationships, 'synthetic_behavior':True, 'is_fixture':False,
        'purchase_definition':'Gross fully delivered baskets at max(order creation, item creation, all delivery timestamps); includes subsequent returns. Final status and future returns do not filter purchases.',
        'currency_semantics':'USD convention inherited from TheLook; CSV has no currency column. Sale price per item, quantity one. No FX or net revenue claim.',
        'customer_country_semantics':'Recorded users.country; snapshot lacks address history, so historical residence cannot be independently verified. No demographics, addresses, names or browsing features used.',
        'duplicate_policy':'Distinct item IDs represent units, even for equal merchandise lines; all retained. Duplicate primary IDs rejected.',
        'availability':'No inventory, final status, return timestamps or future user attributes enter fitted scores. Categories are static recorded labels, used only in historical-item representations.',
        'item_created_after_order':int(joined.created_at.gt(joined.created_at_order).sum()),
        'delivery_before_item_created':int((joined.delivered_at.notna() & joined.delivered_at.lt(joined.created_at)).sum())}
    categories = p[['id', 'category']].rename(columns={'id':'product_id'})
    categories['product_id'] = identifier(categories.product_id)
    return (frame, quality, categories, build(valid, 'placed_time')) if return_placed else (frame, quality, categories)


def prepare_local_thelook(source, *, source_url=None, expected_sha256=None):
    source = Path(source)
    paths, archive = locate_tables(source, ROOT/'data/raw/thelook/local')
    if expected_sha256 and archive.get('archive_sha256') != expected_sha256:
        raise ValueError('Local archive SHA-256 differs from --expected-sha256.')
    frames, audit = read_and_audit(paths)
    frame, quality, categories, placed = standardize_local(frames, return_placed=True)
    out = ROOT/'results/thelook'
    target = ROOT/'data/processed/thelook.parquet'
    save_table(target, frame)
    save_table(ROOT/'data/processed/thelook_placed.parquet', placed)
    save_table(ROOT/'data/processed/thelook_categories.parquet', categories)
    origin_rows, coverage = relative_origins(frame)
    provenance = {'dataset_id':'thelook', 'status':'available', 'acquisition':'local_csv_or_zip',
        'source_description':'User-supplied Kaggle export of synthetic TheLook; exact publisher/version unverified unless source URL supplied.',
        'source_url':source_url, 'snapshot_date':'Not recorded in archive; observed timestamps are not an extraction date.',
        'synthetic_behavior':True, 'is_fixture':False, 'prepared_at':now(), **archive,
        'file_checksums':{k:v['sha256'] for k,v in audit.items()}, 'canonical_sha256':checksum(target),
        'canonical_rows':len(frame), 'origins':origin_rows, 'coverage':coverage,
        'preprocessing_id':digest([checksum(Path(__file__)), quality['purchase_definition']]),
        'queries_executed':0, 'credentials_required':False}
    json_write(out/'local_validation.json', audit)
    json_write(out/'data_quality.json', quality)
    json_write(out/'provenance.json', provenance)
    json_write(out/'origins.json', origin_rows)
    json_write(out/'access_status.json', {**provenance, 'results_available':False,
        'note':'Local canonical snapshot prepared; evaluation results require subsequent pipeline execution.'})
    return provenance
