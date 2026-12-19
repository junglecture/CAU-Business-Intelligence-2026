"""Separate repeat-purchase and novel-item personalized tasks."""
import numpy as np
import pandas as pd

from src.common import ratio


def evaluate_personalized(model, target):
    model.fit_collaborative()
    identified = target[target.customer_id.notna()]
    rows,examples = [],[]
    methods = ['global','local','collaborative']
    grouped = list(identified.groupby('customer_id',sort=True))
    for novel in (False,True):
        protocol = 'novel' if novel else 'repeat'
        for k in model.config['budgets']:
            details = []
            for customer,data in grouped:
                profile = model.historical_profiles.get(customer,set())
                future = data[~data.product_id.isin(profile)] if novel else data
                if future.empty:
                    continue
                targets = set(future.product_id)
                for method in methods:
                    products,meta = model.personalized(customer,k,novel,method)
                    hit = future.assign(selected=future.product_id.isin(products)).groupby('order_id').selected.max()
                    details.append({'cohort':'warm' if meta['warm'] else 'cold','method':method,
                        'recall':len(set(products)&targets)/len(targets),'hits':int(hit.sum()),
                        'orders':len(hit),'fallback':meta['fallback_count']>0 or meta['actual_method']!=method,
                        'fallback_slots':meta['fallback_count'],'profile_size':meta['profile_size']})
                    if not novel and k==10 and method=='collaborative' and meta['warm'] and len(examples)<100:
                        example = f'Example {len(examples)//max(len(products),1)+1}'
                        for rank,(p,score) in enumerate(zip(products,meta['scores']),1):
                            examples.append({'example_id':example,
                                'product_id':p,'product_name':model.names.get(p,p),'rank':rank,'score':score,
                                'actual_method':meta['actual_method'],'fallback_reason':meta['fallback_reason']})
            d = pd.DataFrame(details)
            for cohort in ('warm','cold'):
                for method in methods:
                    g = d[(d.cohort==cohort)&(d.method==method)] if len(d) else pd.DataFrame()
                    rows.append({'protocol':protocol,'cohort':cohort,'method':method,'k':k,
                        'customer_recall':g.recall.mean() if len(g) else np.nan,
                        'hit_rate':ratio(g.hits.sum(),g.orders.sum()) if len(g) else np.nan,
                        'customers':len(g),'orders':int(g.orders.sum()) if len(g) else 0,
                        'fallback_rate':g.fallback.mean() if len(g) else np.nan,
                        'fallback_slots':int(g.fallback_slots.sum()) if len(g) else 0,
                        'anonymous_order_share':1-ratio(identified.order_id.nunique(),target.order_id.nunique()),
                        'mean_profile_size':g.profile_size.mean() if len(g) else np.nan})
    return pd.DataFrame(rows),pd.DataFrame(examples)
