"""Deterministic purchase cleaning; statistical eligibility is learned later."""
from __future__ import annotations

from importlib.metadata import version
import platform

import numpy as np
import pandas as pd

from src.common import ROOT, checksum, json_write, save_table, settings
from src.data.download import acquire_uci
from src.data.schema import SCHEMA, orders, validate_schema

UCI_COLUMNS = ['Invoice', 'StockCode', 'Description', 'Quantity', 'InvoiceDate', 'Price', 'Customer ID', 'Country']
ADMIN_CODES = {'ADJUST', 'ADJUST2', 'AMAZONFEE', 'B', 'BANK CHARGES', 'C2', 'C3', 'CRUK',
               'D', 'DOT', 'GIFT', 'M', 'POST', 'S', 'TEST001', 'TEST002'}


def identifier(series: pd.Series) -> pd.Series:
    """Preserve numeric-looking identifiers without a spurious Excel .0 suffix."""
    return series.astype('string').str.strip().str.replace(r'\.0$', '', regex=True).replace('', pd.NA)


def canonicalize(frame: pd.DataFrame) -> pd.DataFrame:
    output = frame[list(SCHEMA)].copy()
    for column, dtype in SCHEMA.items():
        output[column] = output[column].astype(dtype)
    output = output.sort_values(['order_datetime', 'order_id', 'product_id'], kind='stable').reset_index(drop=True)
    validate_schema(output)
    return output


def clean_uci(raw: pd.DataFrame, *, deduplicate=True) -> tuple[pd.DataFrame, dict]:
    """Clean both source sheets together and retain valid anonymous purchases.

    Exact duplicates use the original eight fields, independent of worksheet.
    The stable order key is source invoice + country + recorded customer (or
    anonymous marker). This resolves reused invoice/customer mappings without
    attributing anonymous lines to a known customer. Every key receives its
    earliest source timestamp so complete orders never cross a date split.
    """
    missing = set(UCI_COLUMNS) - set(raw)
    if missing:
        raise ValueError(f'UCI workbook columns missing: {sorted(missing)}')
    source = raw[UCI_COLUMNS].copy()
    quality = {'dataset_id': 'uci', 'raw_lines': len(source), 'source_columns': UCI_COLUMNS}
    duplicate = source.duplicated(keep='first')
    quality['exact_duplicate_lines_detected'] = int(duplicate.sum())
    quality['exact_duplicate_lines_removed'] = int(duplicate.sum()) if deduplicate else 0
    quality['duplicate_policy'] = ('Drop exact duplicate original eight-field rows across and within both sheets, keeping the first occurrence.'
        if deduplicate else 'Retain identical original lines as a sensitivity; their commercial origin is not identifiable.')
    if '_source_sheet' in raw:
        quality['duplicates_by_sheet'] = raw.loc[duplicate, '_source_sheet'].value_counts().to_dict()
        within_sheet = raw.duplicated(['_source_sheet'] + UCI_COLUMNS, keep='first')
        quality['within_sheet_duplicate_lines_detected'] = int(within_sheet.sum())
        quality['cross_sheet_duplicate_lines_detected'] = int((duplicate & ~within_sheet).sum())
        quality['within_sheet_duplicate_lines_removed'] = int(within_sheet.sum()) if deduplicate else 0
        quality['cross_sheet_duplicate_lines_removed'] = int((duplicate & ~within_sheet).sum()) if deduplicate else 0
    source = source.loc[~duplicate].copy() if deduplicate else source.copy()
    source['Invoice'] = identifier(source.Invoice).str.upper()
    source['StockCode'] = identifier(source.StockCode).str.upper()
    source['Customer ID'] = identifier(source['Customer ID'])
    source['Country'] = source.Country.astype('string').str.strip().replace('', pd.NA)
    source['InvoiceDate'] = pd.to_datetime(source.InvoiceDate, errors='coerce')
    source['Quantity'] = pd.to_numeric(source.Quantity, errors='coerce')
    source['Price'] = pd.to_numeric(source.Price, errors='coerce')
    masks = {
        'malformed_required_field': source[['Invoice', 'StockCode', 'Country', 'InvoiceDate', 'Quantity', 'Price']].isna().any(axis=1)
        | ~np.isfinite(source.Quantity) | ~np.isfinite(source.Price),
        'cancellation_invoice': source.Invoice.str.startswith('C', na=False),
        'nonpositive_quantity': source.Quantity.le(0),
        'nonpositive_price': source.Price.le(0),
        'non_merchandise_code': source.StockCode.isin(ADMIN_CODES) | source.StockCode.str.startswith('GIFT_', na=False),
    }
    quality['exclusion_counts_overlapping'] = {name: int(mask.sum()) for name, mask in masks.items()}
    quality['return_related'] = {
        'cancellation_or_negative_quantity_lines': int((masks['cancellation_invoice'] | source.Quantity.lt(0)).sum()),
        'recorded_value': float((source.Quantity * source.Price).loc[masks['cancellation_invoice'] | source.Quantity.lt(0)].sum()),
        'interpretation': 'Returns and cancellation records are reported separately and excluded from positive paid purchases; fulfillment is not observed.',
    }
    code_counts = source.loc[masks['non_merchandise_code']].groupby('StockCode', dropna=False).agg(lines=('Invoice', 'size'), quantity=('Quantity', 'sum'), recorded_value=('Price', 'sum'))
    code_counts['recorded_value'] = source.loc[masks['non_merchandise_code']].assign(value=lambda x: x.Quantity * x.Price).groupby('StockCode', dropna=False).value.sum()
    code_counts['descriptions'] = source.loc[masks['non_merchandise_code']].groupby('StockCode', dropna=False).Description.agg(lambda values: sorted(set(values.dropna().astype(str).str.strip())))
    quality['excluded_non_merchandise_codes'] = code_counts.reset_index().fillna('<missing>').to_dict('records')
    quality['merchandise_policy'] = 'Exclude explicitly identified administrative, postage, discount, fee, gift-voucher, sample and test codes. Retain positive paid nonstandard merchandise, including DCGS products, PADS cushion inserts and SP1002 chalkboard/easel; code format alone does not establish administrative status.'
    remaining = pd.Series(True, index=source.index)
    operations = []
    for name, mask in masks.items():
        removed = remaining & mask
        operations.append({'operation': name, 'removed_lines': int(removed.sum()), 'remaining_lines': int((remaining & ~mask).sum())})
        remaining &= ~mask
    quality['cleaning_operations_sequential'] = operations
    source = source.loc[remaining].copy()
    quality['missing_customer_lines_raw'] = int(raw['Customer ID'].isna().sum())
    quality['valid_anonymous_lines_retained'] = int(source['Customer ID'].isna().sum())
    quality['description_missing_lines'] = int(source.Description.isna().sum())
    source['Description'] = source.Description.astype('string').str.replace(r'\s+', ' ', regex=True).str.strip().str.upper()
    source['Description'] = source.Description.fillna(source.StockCode).replace('', pd.NA).fillna(source.StockCode)
    unusual = source.loc[~source.StockCode.str.fullmatch(r'\d{5}[A-Z]*', na=False)].copy()
    unusual['value'] = unusual.Quantity * unusual.Price
    quality['retained_nonstandard_merchandise'] = unusual.groupby('StockCode', observed=True).agg(
        valid_lines=('Invoice', 'size'), quantity=('Quantity', 'sum'), recorded_value=('value', 'sum'),
        descriptions=('Description', lambda values: sorted(set(values))),
    ).reset_index().to_dict('records')
    quality['products_with_multiple_descriptions'] = int((source.groupby('StockCode').Description.nunique() > 1).sum())
    mappings = source.groupby('Invoice').agg(countries=('Country', 'nunique'), customers=('Customer ID', 'nunique'), timestamps=('InvoiceDate', 'nunique'))
    quality['source_invoice_conflicts'] = {column: int((mappings[column] > 1).sum()) for column in mappings}
    # Length-prefixed segments make keys unambiguous even if a field contains separators.
    source['order_id'] = 'uci:' + source.Invoice.str.len().astype(str) + ':' + source.Invoice + ':' + source.Country.str.len().astype(str) + ':' + source.Country + ':' + source['Customer ID'].fillna('anonymous')
    original_time = source.InvoiceDate.copy()
    source['InvoiceDate'] = source.groupby('order_id').InvoiceDate.transform('min')
    quality['lines_timestamp_canonicalized'] = int((source.InvoiceDate != original_time).sum())
    quality['orders_with_multiple_source_timestamps'] = int((pd.DataFrame({'order_id': source.order_id, 'time': original_time}).groupby('order_id').time.nunique() > 1).sum())
    quality['order_key_policy'] = 'Length-prefixed invoice and country plus recorded customer ID or anonymous marker; earliest timestamp within each complete key. No customer identity is imputed.'
    frame = pd.DataFrame({
        'dataset_id': 'uci', 'order_id': source.order_id, 'customer_id': source['Customer ID'],
        'product_id': source.StockCode, 'product_name': source.Description, 'country': source.Country,
        'order_datetime': source.InvoiceDate, 'quantity': source.Quantity, 'unit_price': source.Price,
        'transaction_value': source.Quantity * source.Price, 'currency': 'GBP',
    })
    frame = canonicalize(frame)
    order_table = orders(frame)
    quality.update({
        'canonical_lines': len(frame), 'orders': len(order_table),
        'identified_orders': int(order_table.customer_id.notna().sum()),
        'anonymous_orders': int(order_table.customer_id.isna().sum()),
        'customers': int(frame.customer_id.nunique()), 'products': int(frame.product_id.nunique()),
        'countries': int(frame.country.nunique()), 'recorded_purchase_value': float(frame.transaction_value.sum()),
        'quantity': float(frame.quantity.sum()), 'first_purchase': str(frame.order_datetime.min()),
        'last_purchase': str(frame.order_datetime.max()),
        'quantity_quantiles': frame.quantity.quantile([0.5, 0.9, 0.99, 0.999, 1]).to_dict(),
        'unit_price_quantiles': frame.unit_price.quantile([0, 0.5, 0.9, 0.99, 0.999, 1]).to_dict(),
        'order_quantity_quantiles': order_table.quantity.quantile([0.5, 0.9, 0.99, 0.999, 1]).to_dict(),
        'repeated_order_product_lines': int(frame.duplicated(['order_id', 'product_id']).sum()),
        'repeated_pair_policy': 'Retain non-identical paid lines for value and quantity; binary baskets and popularity deduplicate order/product pairs.',
        'is_fixture': False,
    })
    return frame, quality


def prepare_uci(expected_sha256: str | None = None, *, excel_engine: str | None = None) -> tuple[pd.DataFrame, dict]:
    # Fail before reading one million Excel lines if the output engine is absent.
    import pyarrow
    engine = excel_engine or settings()['datasets']['uci'].get('excel_engine', 'calamine')
    engine_distribution = {'calamine': 'python-calamine', 'openpyxl': 'openpyxl'}[engine]
    engine_version = version(engine_distribution)
    workbook, provenance = acquire_uci(expected_sha256=expected_sha256)
    print(f'Reading both original UCI worksheets with {engine} {engine_version}.', flush=True)
    sheets = pd.read_excel(workbook, sheet_name=None, engine=engine)
    if len(sheets) != 2:
        raise ValueError(f'Expected both UCI worksheets; found {list(sheets)}')
    for name, sheet in sheets.items():
        missing = set(UCI_COLUMNS) - set(sheet)
        if missing:
            raise ValueError(f'UCI worksheet {name} columns missing: {sorted(missing)}')
    provenance['worksheets'] = {name: {'rows': len(sheet), 'columns': list(sheet.columns),
                                       'first_timestamp': str(pd.to_datetime(sheet.InvoiceDate, errors='coerce').min()),
                                       'last_timestamp': str(pd.to_datetime(sheet.InvoiceDate, errors='coerce').max()),
                                       'dtypes': {k: str(v) for k, v in sheet.dtypes.items()}} for name, sheet in sheets.items()}
    combined = pd.concat([sheet.assign(_source_sheet=name) for name, sheet in sheets.items()], ignore_index=True)
    frame, quality = clean_uci(combined)
    retained, retained_quality = clean_uci(combined, deduplicate=False)
    save_table(ROOT/'data/processed/uci_keep_duplicates.parquet',retained)
    json_write(ROOT/'results/uci/duplicate_quality.json',retained_quality)
    print(f'Validated {len(frame):,} canonical purchase lines; writing Parquet.', flush=True)
    target = ROOT / 'data/processed/uci.parquet'
    save_table(target, frame)
    provenance['canonical_sha256'] = checksum(target)
    provenance['canonical_rows'] = len(frame)
    provenance['preparation_versions'] = {'python': platform.python_version(), 'pandas': pd.__version__,
                                          'numpy': np.__version__, 'pyarrow': pyarrow.__version__,
                                          'excel_engine': engine, 'excel_engine_version': engine_version}
    json_write(ROOT / 'results/uci/provenance.json', provenance)
    json_write(ROOT / 'results/uci/data_quality.json', quality)
    return frame, quality
