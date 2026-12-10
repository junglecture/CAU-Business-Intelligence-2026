"""Directional pair rules from sparse binary complete baskets."""
import numpy as np
import pandas as pd

from src.common import ratio
from src.recommendations.models import sorted_indices

RULE_COLUMNS = ['country','antecedent','consequent','support','confidence','lift',
                'copurchase_count','anchor_count','target_count','basket_count',
                'antecedent_name','consequent_name']


def mine_rules(model, country=None):
    cfg = model.config['associations']
    rows = model.country_rows.get(country,[]) if country else np.arange(len(model.orders))
    if country and len(rows) < cfg['min_baskets']:
        return pd.DataFrame(columns=RULE_COLUMNS)
    x = model.matrix[rows]
    co = (x.T @ x).tocoo()
    counts = np.asarray(x.sum(axis=0)).ravel()
    minimum = cfg['min_local'] if country else cfg['min_global']
    ii,jj,nn = co.row,co.col,co.data
    keep = (ii != jj) & (nn >= minimum)
    ii,jj,nn = ii[keep],jj[keep],nn[keep]
    confidence = nn / counts[ii]
    lift = confidence / (counts[jj]/max(len(rows),1))
    keep = lift > cfg['min_lift']
    result=pd.DataFrame({'country': country or 'GLOBAL',
        'antecedent':model.products[ii[keep]], 'consequent':model.products[jj[keep]],
        'support':nn[keep]/max(len(rows),1), 'confidence':confidence[keep], 'lift':lift[keep],
        'copurchase_count':nn[keep].astype(int), 'anchor_count':counts[ii[keep]].astype(int),
        'target_count':counts[jj[keep]].astype(int),'basket_count':len(rows)})
    result['antecedent_name']=result.antecedent.map(model.names).fillna(result.antecedent)
    result['consequent_name']=result.consequent.map(model.names).fillna(result.consequent)
    return result.reindex(columns=RULE_COLUMNS)


def rule_index(rules):
    if rules.empty:
        return {}
    ranked = rules.sort_values(['antecedent','confidence','lift','copurchase_count','consequent'],
                               ascending=[True,False,False,False,True])
    return {a:g.consequent.tolist() for a,g in ranked.groupby('antecedent',sort=False)}


def complements(model, anchor, country, k, global_index, local_index=None, method='global_rules'):
    source = global_index if method == 'global_rules' else (local_index or {})
    if 'popularity' in method:
        source = {}
    use_global = method == 'local_rules' and not source.get(anchor)
    if use_global:
        source = global_index
    result = [p for p in source.get(anchor,[]) if p != anchor and p in model.catalog][:k]
    n_rules = len(result)
    if method == 'local_popularity':
        result = []
        n_rules = 0
    if method in ('local_rules','local_popularity'):
        if not hasattr(model,'_complement_rankings'):
            model._complement_rankings={}
        if country not in model._complement_rankings:
            model._complement_rankings[country]=sorted_indices(model.local(country),model.products)
        local=model.local(country)
        for i in model._complement_rankings[country]:
            if len(result)>=k:
                break
            p = str(model.products[i])
            if p != anchor and p not in result and local[i] > 0:
                result.append(p)
    for i in model.global_rank:
        if len(result)>=k:
            break
        p = str(model.products[i])
        if p != anchor and p not in result:
            result.append(p)
    return result, {'fallback_count':len(result)-n_rules if 'rules' in method else 0,
                    'global_fallback':use_global}


def evaluate_associations(model,target,countries):
    global_rules = mine_rules(model)
    gi = rule_index(global_rules)
    reports,rules,future = [],[global_rules],[]
    for country in countries:
        local_rules = mine_rules(model,country)
        li = rule_index(local_rules)
        rules.append(local_rules)
        data = target[target.country == country]
        baskets = data.groupby('order_id').product_id.agg(lambda p: set(p))
        eligible_baskets = [(o,b,sorted(b & model.catalog)) for o,b in baskets.items()
                            if len(b) >= 2 and b & model.catalog]
        methods = ['global_rules','global_popularity','local_rules','local_popularity']
        prediction_cache={}
        for method in methods:
            hits,recalls,falls,anchors,global_falls = [],[],0,0,0
            for _,basket,aa in eligible_baskets:
                bh,br = [],[]
                for anchor in aa:
                    key=(method,anchor)
                    if key not in prediction_cache:
                        prediction_cache[key]=complements(model,anchor,country,model.config['associations']['k'],gi,li,method)
                    products,meta = prediction_cache[key]
                    target_items = basket-{anchor}
                    found = len(set(products)&target_items)
                    bh.append(float(found > 0))
                    br.append(found/len(target_items))
                    anchors += 1
                    falls += meta['fallback_count'] > 0
                    global_falls += meta['global_fallback']
                hits.append(np.mean(bh))
                recalls.append(np.mean(br))
            reports.append({'country':country,'method':method,'k':model.config['associations']['k'],
                'hit_rate':float(np.mean(hits)) if hits else np.nan,
                'recall':float(np.mean(recalls)) if recalls else np.nan,
                'basket_count':len(hits),'total_baskets':len(baskets),
                'excluded_baskets':len(baskets)-len(hits),'anchor_count':anchors,
                'historically_eligible_anchor_count':sum(len(b&model.catalog) for b in baskets if len(b)>=2),
                'all_anchor_count':sum(len(b) for b in baskets if len(b)>=2),
                'fallback_rate':ratio(falls,anchors),'global_fallback_rate':ratio(global_falls,anchors),
                'local_eligible':model.count(country)>=model.config['associations']['min_baskets']})
        # Evaluate support for the historical top-five rules; never discover future rules.
        inv = {}
        for o,b in baskets.items():
            for p in b:
                inv.setdefault(p,set()).add(o)
        for scope, rr in [('GLOBAL',global_rules), (country,local_rules)]:
            top = rr.sort_values(['antecedent','confidence','lift','copurchase_count','consequent'],
                ascending=[True,False,False,False,True]).groupby('antecedent').head(5)
            for r in top.itertuples():
                a,b = inv.get(r.antecedent,set()),inv.get(r.consequent,set())
                n = len(a&b)
                conf = ratio(n,len(a))
                future.append({'country':country,'rule_scope':scope,'antecedent':r.antecedent,
                    'consequent':r.consequent,'historical_lift':r.lift,
                    'future_copurchase_count':n,'future_support':ratio(n,len(baskets)),
                    'future_confidence':conf,'future_lift':ratio(conf,ratio(len(b),len(baskets))),
                    'future_baskets':len(baskets)})
    return pd.DataFrame(reports),pd.concat(rules,ignore_index=True),pd.DataFrame(future)
