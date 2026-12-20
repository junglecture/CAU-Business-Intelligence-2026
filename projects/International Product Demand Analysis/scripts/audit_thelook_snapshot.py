"""Aggregate semantic checks on the supplied local snapshot without personal data."""
import time

import numpy as np
import pandas as pd

from src.common import ROOT,checksum,json_write,now


def main():
    started=time.perf_counter()
    folder=ROOT/'data/raw/thelook/local'
    orders=pd.read_csv(folder/'orders.csv',usecols=['order_id','status','created_at','shipped_at','delivered_at','returned_at'])
    items=pd.read_csv(folder/'order_items.csv',usecols=['id','order_id','product_id','inventory_item_id','status',
        'created_at','shipped_at','delivered_at','returned_at','sale_price'])
    products=pd.read_csv(folder/'products.csv',usecols=['id','category','name','distribution_center_id'])
    inventory=pd.read_csv(folder/'inventory_items.csv',usecols=['id','product_id','product_distribution_center_id'])
    centers=pd.read_csv(folder/'distribution_centers.csv',usecols=['id'])
    merged=items.merge(orders,on='order_id',suffixes=('','_order'),validate='many_to_one')
    checks={'order_item_status_disagreements':int(merged.status.ne(merged.status_order).sum())}
    for field in ['created_at','shipped_at','delivered_at','returned_at']:
        merged[field]=pd.to_datetime(merged[field],utc=True,format='mixed')
        merged[field+'_order']=pd.to_datetime(merged[field+'_order'],utc=True,format='mixed')
    for field in ['shipped_at','delivered_at','returned_at']:
        a,b=merged[field],merged[field+'_order']
        checks[field+'_order_item_disagreements']=int((~(a.eq(b)|(a.isna()&b.isna()))).sum())
    checks['item_creation_after_order_creation']=int(merged.created_at.gt(merged.created_at_order).sum())
    checks['item_creation_after_delivery']=int(merged.created_at.gt(merged.delivered_at).sum())
    checks['return_before_delivery']=int(merged.returned_at.lt(merged.delivered_at).sum())
    checks['delivery_before_shipment']=int(merged.delivered_at.lt(merged.shipped_at).sum())
    joined=inventory.merge(products[['id','distribution_center_id']],left_on='product_id',right_on='id',validate='many_to_one')
    checks['inventory_distribution_center_unknown']=int((~inventory.product_distribution_center_id.isin(centers.id)).sum())
    checks['inventory_product_distribution_center_disagreement']=int(joined.product_distribution_center_id.ne(joined.distribution_center_id).sum())
    prices=pd.to_numeric(items.sale_price,errors='coerce')
    checks['nonfinite_or_nonpositive_item_prices']=int((~np.isfinite(prices)|prices.le(0)).sum())
    checks['repeated_order_product_price_units']=int(items.duplicated(['order_id','product_id','sale_price']).sum())
    result={'dataset_id':'thelook','audited_at':now(),'checks':checks,
        'category_count':int(products.category.nunique()),'missing_category_labels':int(products.category.isna().sum()),
        'missing_product_names':int(products['name'].isna().sum()),
        'sale_price_quantiles':prices.quantile([0,.5,.99,1]).to_dict(),
        'item_status_distribution':items.status.value_counts().to_dict(),
        'source_files':{name:checksum(folder/(name+'.csv')) for name in ['orders','order_items','products','inventory_items','distribution_centers']},
        'interpretation':'Timestamps are synthetic and sometimes nonphysical; maximum basket availability time is conservative. Final status, returns, inventory and personal attributes are not predictors. Distinct item IDs are units, including repeated equal merchandise.'}
    json_write(ROOT/'results/thelook/transaction_semantics.json',result)
    json_write(ROOT/'results/thelook/execution_snapshot-audit.json',{'dataset_id':'thelook','exit_code':0,
        'command':'python -m scripts.audit_thelook_snapshot','runtime_seconds':time.perf_counter()-started,'completed_at':now()})
    print(checks,flush=True)


if __name__=='__main__':
    main()
