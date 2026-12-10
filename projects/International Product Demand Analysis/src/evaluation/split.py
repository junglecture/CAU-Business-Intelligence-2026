"""Whole-order half-open chronological partitions."""
import pandas as pd


def partition(df, start, end):
    integrity = df.groupby('order_id').order_datetime.nunique()
    if (integrity > 1).any():
        raise ValueError('Canonical orders must have exactly one timestamp')
    return df[(df.order_datetime >= pd.Timestamp(start)) & (df.order_datetime < pd.Timestamp(end))].copy()


def split(df, origin):
    return (partition(df, origin['start'], origin['validation_start']),
            partition(df, origin['validation_start'], origin['test_start']),
            partition(df, origin['test_start'], origin['end']))


def relative_origins(df):
    """Use the dataset adapter's single calendar-coverage definition."""
    from src.data.thelook import relative_origins as thelook_origins
    result, coverage = thelook_origins(df)
    if not result:
        raise ValueError(coverage['reason'])
    return result
