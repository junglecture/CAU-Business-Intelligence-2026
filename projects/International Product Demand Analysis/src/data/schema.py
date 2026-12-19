"""Canonical transaction validation and complete-order views."""
from __future__ import annotations

import numpy as np
import pandas as pd

SCHEMA = {
    'dataset_id': 'string', 'order_id': 'string', 'customer_id': 'string',
    'product_id': 'string', 'product_name': 'string', 'country': 'string',
    'order_datetime': 'datetime64[ns]', 'quantity': 'float64',
    'unit_price': 'float64', 'transaction_value': 'float64', 'currency': 'string',
}


def validate_schema(frame: pd.DataFrame, *, allow_empty: bool = False) -> None:
    """Reject ambiguous orders, invalid values and mixed source populations."""
    missing = set(SCHEMA) - set(frame)
    if missing:
        raise ValueError(f'Missing canonical columns: {sorted(missing)}')
    if frame.empty and not allow_empty:
        raise ValueError('The canonical dataset contains no valid purchases.')
    if frame.dataset_id.nunique() > 1 or frame.currency.nunique() > 1:
        raise ValueError('Datasets and monetary currencies must remain independent.')
    for col, dtype in SCHEMA.items():
        if dtype == 'string' and not pd.api.types.is_string_dtype(frame[col]):
            raise ValueError(f'{col} must contain string identifiers, not numbers.')
    required = [x for x in SCHEMA if x != 'customer_id']
    if frame[required].isna().any().any():
        raise ValueError('Required canonical fields must not be missing.')
    for column in required:
        if SCHEMA[column] == 'string' and frame[column].str.strip().eq('').any():
            raise ValueError(f'{column} must not contain blank values.')
    if not pd.api.types.is_datetime64_any_dtype(frame.order_datetime):
        raise ValueError('order_datetime must be a parsed datetime.')
    values = frame[['quantity', 'unit_price', 'transaction_value']]
    if not np.isfinite(values.to_numpy()).all() or (values <= 0).any().any():
        raise ValueError('Primary purchases require finite positive quantity and price.')
    if not np.allclose(frame.transaction_value, frame.quantity * frame.unit_price):
        raise ValueError('transaction_value must equal quantity times unit_price.')
    integrity = frame.groupby('order_id', observed=True).agg(
        countries=('country', 'nunique'), customers=('customer_id', 'nunique'),
        timestamps=('order_datetime', 'nunique'), datasets=('dataset_id', 'nunique'),
    )
    if (integrity > 1).any().any():
        raise ValueError('An order must map to one country, customer and canonical timestamp.')


def orders(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per complete canonical order; anonymous IDs stay missing."""
    return frame.groupby('order_id', sort=True, observed=True).agg(
        dataset_id=('dataset_id', 'first'), country=('country', 'first'),
        customer_id=('customer_id', 'first'), order_datetime=('order_datetime', 'first'),
        products=('product_id', 'nunique'), quantity=('quantity', 'sum'),
        transaction_value=('transaction_value', 'sum'), lines=('product_id', 'size'),
        currency=('currency', 'first'),
    ).reset_index()


def baskets(frame: pd.DataFrame) -> pd.Series:
    """Binary order-product sets, independent of repeated merchandise lines."""
    return frame.groupby('order_id', sort=True, observed=True).product_id.agg(frozenset)
