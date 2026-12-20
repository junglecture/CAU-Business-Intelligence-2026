"""Reusable complete-order targets for efficient paired evaluation."""
import numpy as np


class Target:
    def __init__(self, data, catalog):
        self.data = data
        self.catalog = set(catalog)
        pairs = data.groupby(['order_id','product_id'],sort=True).agg(
            quantity=('quantity','sum'),transaction_value=('transaction_value','sum')).reset_index()
        self.orders = data.drop_duplicates('order_id').sort_values('order_id')[
            ['order_id','customer_id','country','order_datetime']].reset_index(drop=True)
        oi = {o:i for i,o in enumerate(self.orders.order_id)}
        self.row = pairs.order_id.map(oi).to_numpy(dtype=int)
        self.product = pairs.product_id.to_numpy(dtype=str)
        self.value = pairs.transaction_value.to_numpy()
        self.quantity = pairs.quantity.to_numpy()
        self.n = len(self.orders)
        self.cache = {}

    def records(self, products, warm_only=False):
        key = (tuple(sorted(products)),warm_only)
        if key in self.cache:
            return self.cache[key].copy()
        selected = np.isin(self.product,list(products))
        outside = ~np.isin(self.product,list(self.catalog))
        keep = ~outside if warm_only else np.ones(len(self.row),dtype=bool)
        def sums(weights):
            return np.bincount(self.row[keep],weights=np.asarray(weights)[keep],minlength=self.n)
        r = self.orders.copy()
        r['hits'] = sums(selected)
        r['items'] = sums(np.ones(len(self.row)))
        r['hit'] = r.hits > 0
        r['recall'] = r.hits / r['items'].replace(0,np.nan)
        r['selected_value'] = sums(self.value*selected)
        r['total_value'] = sums(self.value)
        r['selected_quantity'] = sums(self.quantity*selected)
        r['total_quantity'] = sums(self.quantity)
        r['outside_items'] = sums(outside)
        r['outside_value'] = sums(self.value*outside)
        r['only_outside'] = r.outside_items == r['items']
        r = r[r['items']>0].reset_index(drop=True)
        self.cache[key] = r
        return r.copy()
