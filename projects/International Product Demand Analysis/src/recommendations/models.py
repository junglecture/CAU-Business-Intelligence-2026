"""Sparse historical models with one ranking and fallback contract.

Every fit receives an explicit exclusive cutoff. Orders without catalog items
remain in penetration denominators, including the 90-day catalog experiment.
"""
from __future__ import annotations

import heapq
from dataclasses import dataclass
from functools import cached_property

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits

from src.common import ROOT, digest, settings
from src.analytics.demand import product_names


@dataclass(frozen=True)
class Hybrid:
    variant: str = 'adaptive'
    parameter: float = 200

    @property
    def name(self):
        return f'{self.variant}_{self.parameter:g}'

    def weight(self, n):
        if self.variant == 'fixed':
            return self.parameter
        return n / (n + self.parameter) if n else 0.0


def hybrid_candidates(config):
    return [Hybrid('fixed', w) for w in config['hybrid']['weights']] + [
        Hybrid('adaptive', t) for t in config['hybrid']['taus']]


def sorted_indices(scores, products):
    return np.lexsort((np.asarray(products, dtype=str), -np.asarray(scores)))


class MarketModel:
    def __init__(self, history: pd.DataFrame, cutoff, origin_id='fixture',
                 config=None, catalog_mode='all', fit_community=True, demand_measure='orders'):
        self.config = config or settings()
        self.config_id = digest(self.config)
        self.cutoff = pd.Timestamp(cutoff)
        if not history.empty and (history.order_datetime >= self.cutoff).any():
            raise ValueError('Fit history contains transactions at or after cutoff')
        if history.dataset_id.nunique() > 1:
            raise ValueError('Datasets must be fitted independently')
        self.history = history.copy()
        self.dataset_id = str(history.dataset_id.iloc[0]) if len(history) else 'empty'
        self.origin_id = origin_id
        active = history
        if catalog_mode == 'recency':
            active = history[history.order_datetime >= self.cutoff - pd.Timedelta(
                days=self.config['robustness']['recency_days'])]
        self.products = np.array(sorted(active.product_id.astype(str).unique()), dtype=str)
        self.catalog = set(self.products)
        self.catalog_id = digest([self.dataset_id, str(self.cutoff), catalog_mode,
                                  self.products.tolist()])
        self.pi = {p: i for i, p in enumerate(self.products)}
        self.orders = history[['order_id','customer_id','country','order_datetime']].drop_duplicates('order_id').set_index('order_id')
        self.oi = {o: i for i, o in enumerate(self.orders.index)}
        pairs = history[['order_id', 'product_id']].drop_duplicates()
        pairs = pairs[pairs.product_id.isin(self.catalog)]
        self.matrix = sparse.csr_matrix((np.ones(len(pairs), dtype=np.float64),
            (pairs.order_id.map(self.oi), pairs.product_id.map(self.pi))),
            shape=(len(self.orders), len(self.products)))
        self.global_count = np.asarray(self.matrix.sum(axis=0)).ravel()
        self.global_score = self.global_count / max(len(self.orders), 1)
        self.global_rank = sorted_indices(self.global_score, self.products)
        self.countries = sorted(history.country.unique())
        self.country_rows = {c: np.flatnonzero(self.orders.country.to_numpy() == c)
                             for c in self.countries}
        self.local_counts = {c: np.asarray(self.matrix[r].sum(axis=0)).ravel()
                             for c, r in self.country_rows.items()}
        self.demand_measure = demand_measure
        self.alternative_local = {}
        if demand_measure != 'orders':
            def demand_scores(d):
                if demand_measure == 'customers':
                    numer = d.groupby('product_id').customer_id.nunique()
                    denom = d.customer_id.nunique()
                elif demand_measure in ('quantity','value'):
                    col = 'quantity' if demand_measure == 'quantity' else 'transaction_value'
                    numer = d.groupby('product_id')[col].sum()
                    denom = d[col].sum()
                else:
                    raise ValueError(f'Unknown demand measure: {demand_measure}')
                return numer.reindex(self.products,fill_value=0).to_numpy(dtype=float)/max(denom,1)
            self.global_score = demand_scores(history)
            self.global_rank = sorted_indices(self.global_score,self.products)
            self.alternative_local = {c:demand_scores(history[history.country==c]) for c in self.countries}
        self.names = product_names(history).to_dict()
        self.values = history.groupby('product_id').transaction_value.sum().to_dict()
        self.eligibility = {}
        for c, rows in self.country_rows.items():
            orders = self.orders.iloc[rows]
            nc, ni = orders.customer_id.nunique(), orders.customer_id.notna().sum()
            b = self.config['behavioral']
            self.eligibility[c] = {'global': True,
                'local': len(rows) >= self.config['local_min_orders'],
                'hybrid': len(rows) >= self.config['local_min_orders'],
                'behavioral': len(rows) >= b['min_orders'] and nc >= b['min_customers']
                    and ni >= b['min_identified_orders']}
        identified = history[history.customer_id.notna()]
        self.customers = np.array(sorted(identified.customer_id.unique()), dtype=str)
        self.ci = {c: i for i, c in enumerate(self.customers)}
        cp = identified[['customer_id', 'product_id']].drop_duplicates()
        cp = cp[cp.product_id.isin(self.catalog)]
        self.customer_matrix = sparse.csr_matrix((np.ones(len(cp)),
            (cp.customer_id.map(self.ci), cp.product_id.map(self.pi))),
            shape=(len(self.customers), len(self.products)))
        self.personal_scores = {}
        self.personal_order_cache = {}
        self.greedy_cache = {}
        self.transfer_cache = {}
        self.community_reason = 'Community fitting not requested'
        self.community_diagnostics = []
        self.community_products = []
        self.community_composition = []
        self.group_penetration = None
        self.labels = None
        self.item_similarity = None
        if fit_community:
            self.fit_communities()

    def count(self, country):
        return len(self.country_rows.get(country, []))

    @cached_property
    def historical_profiles(self):
        profiles={c:set() for c in self.customers}
        identified=self.history[self.history.customer_id.notna()]
        for customer,product in zip(identified.customer_id.to_numpy(),identified.product_id.to_numpy()):
            profiles[customer].add(product)
        return profiles

    @cached_property
    def customer_countries(self):
        recent=self.orders[self.orders.customer_id.notna()].reset_index().sort_values(
            ['order_datetime','country','order_id']).drop_duplicates('customer_id',keep='last')
        return recent.set_index('customer_id').country.to_dict()

    def local(self, country):
        if self.demand_measure != 'orders':
            return self.alternative_local.get(country,np.zeros(len(self.products)))
        return self.local_counts.get(country, np.zeros(len(self.products))) / max(self.count(country), 1)

    def hybrid(self, country, h: Hybrid):
        w = h.weight(self.count(country))
        return w * self.local(country) + (1 - w) * self.global_score

    @cached_property
    def category_map(self):
        path = ROOT/'data/processed'/f'{self.dataset_id}_categories.parquet'
        return pd.read_parquet(path).set_index('product_id').category.to_dict() if path.exists() else {}

    def continuous_transfer(self, country, category=False):
        """Equal-donor Hellinger similarity; support shrinkage limits sparse noise."""
        key = (country,category)
        if key in self.transfer_cache:
            return self.transfer_cache[key]
        if not self.count(country):
            return self.global_score, 'global', 'Unseen market: no historical similarity representation', []
        if category and not self.category_map:
            return self.global_score, 'global', 'No verified product category mapping for this dataset', []
        def representation(c):
            values = self.local_counts[c].astype(float)
            if category:
                groups = pd.Series(values).groupby([self.category_map.get(p,'Unclassified') for p in self.products]).sum()
                values = groups.to_numpy()
            values = np.sqrt(values/max(values.sum(),1))
            return values
        query = representation(country)
        candidates = []
        for donor in self.countries:
            if donor == country or self.count(donor) < self.config['transfer']['min_orders']:
                continue
            similarity = float(np.dot(query, representation(donor)))
            reliability = self.count(donor)/(self.count(donor)+50)
            if similarity > 0:
                candidates.append((similarity*reliability, donor, similarity))
        candidates.sort(key=lambda row:(-row[0],row[1]))
        selected = candidates[:self.config['transfer']['neighbors']]
        if not selected:
            return self.global_score, 'global', 'No supported positive-similarity historical donor', []
        scores = sum(weight*self.local(donor) for weight,donor,_ in selected)/sum(row[0] for row in selected)
        weight = self.count(country)/(self.count(country)+200)
        scores = weight*self.local(country)+(1-weight)*scores
        result = scores, 'similarity_category' if category else 'similarity_product', '', selected
        self.transfer_cache[key] = result
        return result

    def available(self, country, method, frozen=None):
        e = (frozen if frozen is not None else self.eligibility).get(country, {})
        if method == 'behavioral':
            return bool(e.get(method, False) and self.labels is not None)
        return bool(e.get(method, method == 'global'))

    def fit_communities(self):
        cfg = self.config['behavioral']
        x = self.customer_matrix
        dim = min(cfg['components'], min(x.shape) - 1)
        if dim < 1 or x.shape[0] < 2 * cfg['min_cluster_size'] or not x.nnz:
            self.community_reason = 'Insufficient identified customer-product interactions'
            return
        def projection(seed):
            z = TruncatedSVD(n_components=dim, random_state=seed).fit_transform(normalize(x))
            return normalize(z)
        with threadpool_limits(limits=self.config['workers']):
            z = projection(self.config['seed'])
            candidates = []
            for k in cfg['clusters']:
                if k >= len(z):
                    continue
                labels = KMeans(k, random_state=self.config['seed'], n_init=cfg['n_init']).fit_predict(z)
                sizes = np.bincount(labels, minlength=k)
                feasible = bool(sizes.min() >= cfg['min_cluster_size'])
                score = float('nan')
                if feasible:
                    try:
                        score = float(silhouette_score(z, labels,
                            sample_size=min(len(z), cfg['silhouette_sample']), random_state=self.config['seed']))
                    except ValueError:
                        feasible = False
                valid = feasible and np.isfinite(score) and score > 0
                self.community_diagnostics.append({'k': k, 'silhouette': score,
                    'min_size': int(sizes.min()), 'sizes': ','.join(map(str, sizes)),
                    'valid': bool(valid), 'selected': False})
                if valid:
                    candidates.append((score, -k, labels))
            if not candidates:
                self.community_reason = 'No positive-silhouette model with all groups sufficiently supported'
                return
            score, negk, labels = max(candidates, key=lambda v: (v[0], v[1]))
            k = -negk
            self.labels = labels
            seed_labels = [labels]
            for seed in cfg['seeds'][1:]:
                zz = projection(seed)
                seed_labels.append(KMeans(k, random_state=seed, n_init=cfg['n_init']).fit_predict(zz))
            ari = [adjusted_rand_score(seed_labels[a], seed_labels[b])
                   for a in range(len(seed_labels)) for b in range(a + 1, len(seed_labels))]
            for d in self.community_diagnostics:
                if d['k'] == k:
                    d.update(selected=True, stability_ari_mean=float(np.mean(ari)),
                             stability_ari_min=float(np.min(ari)))
            self.community_reason = ''
        order_groups = self.orders.customer_id.map(dict(zip(self.customers, labels)))
        self.group_penetration = np.zeros((k, len(self.products)))
        for g in range(k):
            rows = np.flatnonzero(order_groups.to_numpy() == g)
            self.group_penetration[g] = np.asarray(self.matrix[rows].sum(axis=0)).ravel() / max(len(rows), 1)
            for i in sorted_indices(self.group_penetration[g], self.products)[:20]:
                self.community_products.append({'community': g, 'product_id': self.products[i],
                    'product_name': self.names.get(self.products[i], self.products[i]),
                    'penetration': self.group_penetration[g, i], 'orders': len(rows),
                    'customers': int((labels == g).sum())})
        self.order_groups = order_groups
        for country, rows in self.country_rows.items():
            orders = self.orders.iloc[rows]
            groups = order_groups.iloc[rows]
            q = float(orders.customer_id.notna().mean())
            for g in range(k):
                self.community_composition.append({'country': country, 'community': g,
                    'orders': int((groups == g).sum()), 'identified_orders': int(groups.notna().sum()),
                    'order_weight': float((groups == g).sum() / max(groups.notna().sum(), 1)),
                    'customer_weight': float(orders.loc[groups == g, 'customer_id'].nunique() /
                                             max(orders.customer_id.nunique(), 1)), 'q': q})

    def behavioral(self, country, h, customer_weighted=False):
        comp = [r for r in self.community_composition if r['country'] == country]
        if not comp:
            return self.hybrid(country, h), np.zeros(len(self.products)), 0.0
        key = 'customer_weight' if customer_weighted else 'order_weight'
        weights = np.array([r[key] for r in comp])
        community = weights @ self.group_penetration
        q = comp[0]['q']
        return q * community + (1 - q) * self.hybrid(country, h), community, q

    def transfer(self, country, h):
        if not self.count(country):
            return self.global_score, 'global', 'Unseen market: no historical transfer representation'
        local = self.local(country)
        norm = np.linalg.norm(local)
        neighbors = []
        for other in self.countries:
            vec = self.local(other)
            if other != country and self.count(other) >= self.config['transfer']['min_orders']:
                sim = float(np.dot(local, vec) / max(norm * np.linalg.norm(vec), 1e-300))
                if sim > 0:
                    neighbors.append((sim, other))
        neighbors.sort(key=lambda v: (-v[0], v[1]))
        neighbors = neighbors[:self.config['transfer']['neighbors']]
        if not neighbors:
            return self.hybrid(country, h), 'hybrid', 'No supported positively similar neighboring markets'
        total = sum(v[0] for v in neighbors)
        return sum(sim / total * self.local(c) for sim, c in neighbors), 'transfer', ''

    def greedy(self, country=None, k=50):
        key = (country, k)
        if key in self.greedy_cache:
            return self.greedy_cache[key]
        rows = self.country_rows.get(country, []) if country else np.arange(len(self.orders))
        x = self.matrix[rows].tocsc()
        uncovered = np.ones(len(rows), dtype=bool)
        inv = [x.indices[x.indptr[i]:x.indptr[i+1]] for i in range(x.shape[1])]
        heap = [(-len(o), -self.global_count[i], self.products[i], i) for i, o in enumerate(inv)]
        heapq.heapify(heap)
        selected, gains = [], []
        while heap and len(selected) < min(k, len(self.products)):
            old, glob, prod, i = heapq.heappop(heap)
            gain = int(uncovered[inv[i]].sum())
            if heap and (-gain, glob, prod) > heap[0][:3]:
                heapq.heappush(heap, (-gain, glob, prod, i))
                continue
            if gain == 0:
                break
            selected.append(i)
            gains.append(gain / max(len(rows), 1))
            uncovered[inv[i]] = False
        fill_order=list(sorted_indices(self.local(country),self.products)) if country else []
        fill_order=[i for i in fill_order if self.local(country)[i]>0]+list(self.global_rank)
        for i in fill_order:
            if len(selected) >= min(k, len(self.products)):
                break
            if i not in selected and self.global_count[i] > 0:
                selected.append(int(i))
                gains.append(0.0)
        self.greedy_cache[key] = (selected, gains)
        return selected, gains

    def recommend(self, country, k=10, method='global', hybrid=None, frozen=None,
                  customer_weighted=False):
        if not 1 <= k <= 50:
            raise ValueError('Recommendation budget must be between 1 and 50')
        h = hybrid or Hybrid(parameter=self.config['hybrid']['default_tau'])
        actual, reason = method, ''
        local, glob = self.local(country), self.global_score
        weight=h.weight(self.count(country))
        hybrid_scores=weight*local+(1-weight)*glob
        local_counts=self.local_counts.get(country,np.zeros(len(self.products)))
        community, q = np.zeros(len(self.products)), 0.0
        if method in ('local', 'hybrid', 'greedy_local') and not self.available(
                country, 'local', frozen):
            actual, reason = 'global', 'Fewer than required historical local orders'
        if method == 'behavioral' and not self.available(country, method, frozen):
            actual = 'hybrid' if self.available(country, 'hybrid', frozen) else 'global'
            reason = self.community_reason or 'Market lacks behavioral modeling support'
        scores = glob
        gains = None
        if actual == 'local':
            scores = local
        elif actual == 'hybrid':
            scores = hybrid_scores
        elif actual == 'behavioral':
            scores, community, q = self.behavioral(country, h, customer_weighted)
        elif actual == 'transfer':
            scores, actual, reason = self.transfer(country, h)
        elif actual in ('similarity_product','similarity_category'):
            scores, actual, reason, _ = self.continuous_transfer(country, actual=='similarity_category')
        elif actual == 'global_no_uk':
            non_uk = self.orders.country.to_numpy() != 'United Kingdom'
            if non_uk.any():
                scores = np.asarray(self.matrix[non_uk].sum(axis=0)).ravel()/non_uk.sum()
            else:
                actual, reason = 'global', 'No non-UK historical orders; original global fallback'
        if actual in ('greedy_global', 'greedy_local'):
            idx, gains = self.greedy(country if actual == 'greedy_local' else None, k)
            scores = np.zeros(len(self.products))
            for i, g in zip(idx, gains):
                scores[i] = g
        else:
            positive=np.flatnonzero(scores>0)
            idx=positive[sorted_indices(scores[positive],self.products[positive])[:k]].tolist()
            fill_score = scores if actual=='global_no_uk' else glob
            idx.extend(int(i) for i in self.global_rank
                       if i not in idx and fill_score[i] > 0 and len(idx) < k)
            idx = idx[:k]
        if actual!='global' and len(idx) and not any(scores[i]>0 for i in idx):
            actual, reason = 'global', 'No positive method scores in the historical candidate catalog; global popularity fallback'
        rows = []
        for rank, i in enumerate(idx, 1):
            fill = bool(scores[i] <= 0)
            rows.append({'dataset_id': self.dataset_id, 'origin_id': self.origin_id,
                'country': country, 'method': method, 'product_id': self.products[i],
                'product_name': self.names.get(self.products[i], self.products[i]),
                'rank': rank, 'score': scores[i], 'historical_support': self.global_count[i],
                'local_support': local_counts[i],
                'local_penetration': local[i], 'global_penetration': glob[i],
                'local_lift': local[i] / glob[i] if glob[i] else float('nan'),
                'historical_value': self.values.get(self.products[i], 0),
                'fit_cutoff': str(self.cutoff), 'catalog_id': self.catalog_id,
                'requested_k': k, 'actual_k': len(idx), 'actual_method': actual,
                'fallback_reason': reason or (('Local popularity fill' if actual=='greedy_local' and local[i]>0
                                               else 'Global popularity fill') if fill else None),
                'fallback': bool(reason or fill), 'shortfall': len(idx) < k,
                'marginal_gain': gains[rank-1] if gains is not None else np.nan,
                'community_score': community[i], 'hybrid_score': hybrid_scores[i],
                'q': q, 'hybrid_config': h.name, 'config_id': self.config_id})
        columns = ['dataset_id','origin_id','country','method','product_id','product_name','rank',
            'score','historical_support','local_support','local_penetration','global_penetration',
            'local_lift','historical_value','fit_cutoff','catalog_id','requested_k','actual_k',
            'actual_method','fallback_reason','fallback','shortfall','marginal_gain','community_score',
            'hybrid_score','q','hybrid_config','config_id']
        return pd.DataFrame(rows, columns=columns)

    def fit_collaborative(self):
        x = self.customer_matrix
        co = (x.T @ x).tocsr()
        size = np.asarray(x.sum(axis=0)).ravel()
        indices, data, indptr = [], [], [0]
        cfg = self.config['collaborative']
        for i in range(len(self.products)):
            start, end = co.indptr[i:i+2]
            ii, nn = co.indices[start:end], co.data[start:end]
            mask = (ii != i) & (nn >= cfg['min_cointeraction'])
            ii, nn = ii[mask], nn[mask]
            sim = nn / np.sqrt(size[i] * size[ii])
            order = sorted_indices(sim, self.products[ii])[:cfg['neighbors']]
            indices.extend(ii[order])
            data.extend(sim[order])
            indptr.append(len(indices))
        self.item_similarity = sparse.csr_matrix((data, indices, indptr), shape=co.shape)

    def personalized(self, customer, k=10, novel=False, method='collaborative'):
        if self.item_similarity is None and method == 'collaborative':
            self.fit_collaborative()
        warm = customer in self.ci
        profile = self.customer_matrix[self.ci[customer]].indices if warm else np.array([], dtype=int)
        country = self.customer_countries.get(customer)
        scores = self.global_score.copy()
        actual, reason = method, ''
        if not warm:
            actual, reason = 'global', 'Cold customer: no identified historical purchases'
        elif method == 'local':
            scores = self.local(country)
        elif method == 'collaborative':
            if len(profile):
                if customer not in self.personal_scores:
                    self.personal_scores[customer] = np.asarray(self.item_similarity[profile].sum(axis=0)).ravel() / len(profile)
                scores = self.personal_scores[customer]
            else:
                scores = np.zeros(len(self.products))
                actual, reason = 'global', 'Historical profile has no eligible catalog products'
        allowed = np.ones(len(self.products), dtype=bool)
        if novel:
            allowed[profile] = False
        if not warm or method=='global' or actual=='global':
            order=self.global_rank
        else:
            key=('collaborative',customer) if method=='collaborative' else ('local',country)
            if key not in self.personal_order_cache:
                positive=np.flatnonzero(scores>0)
                self.personal_order_cache[key]=positive[sorted_indices(scores[positive],self.products[positive])]
            order=self.personal_order_cache[key]
        idx=order[allowed[order] & (scores[order]>0)][:k].tolist()
        fills = 0
        for i in self.global_rank:
            if len(idx) >= k:
                break
            if allowed[i] and i not in idx and self.global_score[i] > 0:
                idx.append(int(i))
                fills += 1
        if actual == 'global' and method != 'global':
            fills = len(idx)
        elif method=='collaborative' and fills==len(idx) and idx:
            actual, reason = 'global', 'No supported item neighbors for eligible recommendations; global popularity fallback'
        return [str(self.products[i]) for i in idx], {'warm': warm, 'profile_size': len(profile),
            'country': country, 'actual_method': actual, 'fallback_count': fills,
            'fallback_reason': reason or ('Global popularity fill' if fills else ''),
            'scores': [float(scores[i]) for i in idx]}
