"""Sparse order-frequency preference vectors and cosine market similarity."""
from __future__ import annotations

import pandas as pd
import numpy as np
from scipy import sparse
from sklearn.preprocessing import normalize


def preference_matrix(frame: pd.DataFrame):
    countries = pd.Index(sorted(frame.country.unique()), name='country')
    products = pd.Index(sorted(frame.product_id.unique()), name='product_id')
    pairs = frame[['country', 'order_id', 'product_id']].drop_duplicates()
    counts = pairs.groupby(['country', 'product_id'], observed=True).size().reset_index(name='count')
    matrix = sparse.coo_matrix((counts['count'].astype(float),
                               (countries.get_indexer(counts.country), products.get_indexer(counts.product_id))),
                              shape=(len(countries), len(products))).tocsr()
    return countries, products, normalize(matrix, norm='l2', axis=1)


def market_similarity(frame: pd.DataFrame) -> pd.DataFrame:
    columns = ['dataset_id', 'country', 'other_country', 'similarity']
    if frame.empty:
        return pd.DataFrame(columns=columns)
    countries, _, matrix = preference_matrix(frame)
    values = (matrix @ matrix.T).toarray()  # Country-sized result, never order/product dense.
    row, col = np.indices(values.shape)
    return pd.DataFrame({'dataset_id': str(frame.dataset_id.iloc[0]),
                         'country': countries.to_numpy()[row.ravel()],
                         'other_country': countries.to_numpy()[col.ravel()],
                         'similarity': values.ravel()})


def similarity_over_time(frame: pd.DataFrame) -> pd.DataFrame:
    pieces = []
    for period, part in frame.groupby(frame.order_datetime.dt.to_period('Y'), observed=True):
        pieces.append(market_similarity(part).assign(period=str(period)))
    return pd.concat(pieces, ignore_index=True) if pieces else pd.DataFrame()
