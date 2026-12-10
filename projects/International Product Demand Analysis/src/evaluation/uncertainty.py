"""Paired customer-cluster bootstrap, with anonymous orders as singleton clusters."""
import numpy as np

from src.common import ratio


def paired_bootstrap(records, replicates=1000, seed=42, aggregation='micro'):
    if records.empty:
        return {'difference':np.nan,'lower':np.nan,'upper':np.nan,'valid_replicates':0,
                'replicates':replicates,'clusters':0,'orders':0,'low_support':True}
    cluster = records.customer_id.astype('string').fillna('')
    cluster = np.where(cluster != '', 'customer:'+cluster,
                       'anonymous:'+records.order_id.astype(str))
    keys,inv = np.unique(cluster,return_inverse=True)
    rng = np.random.default_rng(seed)
    diff = records['difference'].to_numpy(dtype=float)
    n = len(keys)
    # The same multinomial cluster multiplicities weight both paired methods.
    count = np.bincount(inv,minlength=n)
    delta = np.bincount(inv,weights=diff,minlength=n)
    per_market = []
    minimum_market_clusters=n
    if aggregation == 'macro':
        for country in records.country.unique():
            mask = records.country.to_numpy()==country
            cc=np.bincount(inv[mask],minlength=n)
            minimum_market_clusters=min(minimum_market_clusters,int(np.count_nonzero(cc)))
            per_market.append((np.bincount(inv[mask],weights=diff[mask],minlength=n),cc))
    values = []
    for _ in range(replicates):
        w = rng.multinomial(n,np.full(n,1/n))
        if aggregation == 'micro':
            values.append(ratio(np.sum(w*delta),np.sum(w*count)))
        else:
            per_country = []
            for dd,cc in per_market:
                per_country.append(ratio(np.sum(w*dd),np.sum(w*cc)))
            # The estimand is the same fixed set of markets in every replicate.
            # Dropping an absent sparse market would silently change that set.
            values.append(np.mean(per_country) if np.isfinite(per_country).all() else np.nan)
    valid = np.asarray(values)[np.isfinite(values)]
    point = float(diff.mean()) if aggregation=='micro' else float(records.groupby('country').difference.mean().mean())
    low,high = np.quantile(valid,[.025,.975]) if len(valid)>=.95*replicates else (np.nan,np.nan)
    return {'difference':point,'lower':float(low),'upper':float(high),
            'valid_replicates':len(valid),'replicates':replicates,'clusters':n,
            'orders':len(records),'low_support':n<30 or minimum_market_clusters<30,
            'minimum_market_clusters':minimum_market_clusters,'aggregation':aggregation}
