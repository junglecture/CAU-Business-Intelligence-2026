"""Support-aware policies for paired market-level validation advantages.

The 50-cluster zero-advantage prior, one-standard-error penalty and 0.5 percentage
point practical margin are specified before revised test execution. They are
interpretable sensitivity policies, not test-optimized replacements.
"""
import numpy as np


def paired_advantage(records, baseline, prior_clusters=50):
    paired = records[['order_id','customer_id','hit']].merge(
        baseline[['order_id','hit']], on='order_id', suffixes=('','_global'), validate='one_to_one')
    if paired.empty:
        return {'raw_gain':np.nan,'shrunk_gain':np.nan,'standard_error':np.nan,'clusters':0,'orders':0}
    cluster = paired.customer_id.astype('string').fillna('')
    paired['cluster'] = np.where(cluster.ne(''),'customer:'+cluster,'anonymous:'+paired.order_id.astype(str))
    paired['delta'] = paired.hit.astype(float)-paired.hit_global.astype(float)
    grouped = paired.groupby('cluster').delta.agg(['sum','size'])
    n, m = len(paired), len(grouped)
    gain = float(paired.delta.mean())
    se = float(np.sqrt(m/(m-1)*np.square(grouped['sum']-gain*grouped['size']).sum())/n) if m>1 else np.nan
    weight = m/(m+prior_clusters)
    return {'raw_gain':gain,'shrunk_gain':weight*gain,'standard_error':se,
            'clusters':m,'orders':n,'shrinkage_weight':weight}


def choose_shrunk(evidence, *, uncertainty=True, margin=.005, min_clusters=10):
    """Choose per-market basket coverage; no transaction-weighted global tuning."""
    eligible = []
    for method in ['local','hybrid']:
        e = evidence.get(method,{})
        if not e.get('eligible') or e.get('clusters',0)<min_clusters:
            continue
        penalty = e['standard_error'] if uncertainty else 0.
        score = e['shrunk_gain']-penalty
        if np.isfinite(score) and score>margin:
            eligible.append((score,method))
    if not eligible:
        return 'global','No supported paired validation gain exceeds the practical margin'
    best=max(v for v,_ in eligible)
    for method in ['local','hybrid']:
        if any(m==method and value>=best-margin for value,m in eligible):
            return method,'Shrunk paired validation advantage; '+('one standard error deducted' if uncertainty else 'mean-only sensitivity')
    raise AssertionError('No policy candidate')
