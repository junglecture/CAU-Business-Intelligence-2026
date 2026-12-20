"""Small canonical purchase fixtures with independently specified baskets."""
import pandas as pd


def transactions(baskets, countries=None, customers=None, dates=None):
    rows = []
    for i, products in enumerate(baskets):
        for product in products:
            rows.append({
                'dataset_id': 'fixture', 'order_id': f'o{i:04d}',
                'customer_id': (customers[i] if customers is not None else f'c{i:04d}'),
                'product_id': product, 'product_name': f'Product {product}',
                'country': countries[i] if countries is not None else 'X',
                'order_datetime': pd.Timestamp(dates[i] if dates is not None else '2020-01-01'),
                'quantity': 1.0, 'unit_price': 2.0, 'transaction_value': 2.0,
                'currency': 'GBP'})
    return pd.DataFrame(rows)
