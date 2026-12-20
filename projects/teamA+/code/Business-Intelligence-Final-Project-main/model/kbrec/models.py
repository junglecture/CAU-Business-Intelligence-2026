"""Popularity / Country-Evidence / Cultural-Neighbor / Social-Signal cold-start
menu recommenders.

All of them score a menu for a first-time guest from country c as

    score(c, m) = log p0(m) + loglift(c, m)

where p0 is overall menu popularity and loglift is how much more (or less)
country c picks menu m than average. They differ only in loglift:

- Popularity:         loglift = 0 (baseline)
- Country-Evidence:   own evidence, shrunk toward 0 (empirical Bayes)
- Cultural-Neighbor:  own evidence, shrunk toward what culturally and
                        behaviourally similar countries show; countries with
                        no evidence borrow from their neighbours entirely
- Social-Signal:      Cultural-Neighbor plus YouTube-comment evidence
"""
import numpy as np
import pandas as pd

from .data import MENUS, aggregate_cells, country_distances


def estimate_tau2(cells, floor=0.05):
    """Method-of-moments between-country variance of true log-lift, pooled over menus."""
    if cells.empty:
        return floor
    return max(float((cells["y"] ** 2).mean() - (cells["se"] ** 2).mean()), floor)


class Recommender:
    name = "base"

    def __init__(self, popularity):
        self.logp = np.log(popularity.reindex(MENUS))

    def fit(self, evidence, features=None):
        return self

    def loglift(self, iso3):
        """Return (Series of log-lifts by menu, Series of evidence labels by menu)."""
        zero = pd.Series(0.0, index=MENUS)
        return zero, pd.Series("popularity", index=MENUS)

    def recommend(self, iso3, k=None):
        lift, src = self.loglift(iso3)
        score = self.logp + lift
        share = np.exp(score) / np.exp(score).sum()
        out = pd.DataFrame({"menu": MENUS, "score": score.values,
                            "exp_share": share.values, "evidence": src.values})
        out = out.sort_values("score", ascending=False, kind="stable").reset_index(drop=True)
        out.insert(0, "rank", np.arange(1, len(out) + 1))
        return out if k is None else out.head(k)

    def ranking(self, iso3):
        return list(self.recommend(iso3)["menu"])


class Popularity(Recommender):
    """Popularity: the same popularity order for everyone."""
    name = "Popularity"


class CountryEvidence(Recommender):
    """Country-Evidence: lift observed for the country itself, shrunk toward 0 by its uncertainty."""
    name = "Country-Evidence"

    def fit(self, evidence, features=None):
        self.cells = aggregate_cells(evidence)
        self.tau2 = estimate_tau2(self.cells)
        return self

    def loglift(self, iso3):
        lift = pd.Series(0.0, index=MENUS)
        src = pd.Series("popularity", index=MENUS)
        for m in MENUS:
            if (iso3, m) in self.cells.index:
                y, se = self.cells.loc[(iso3, m)]
                lift[m] = self.tau2 / (self.tau2 + se ** 2) * y
                src[m] = "observed"
        return lift, src


class CulturalNeighbor(Recommender):
    """Cultural-Neighbor: hierarchical prior centred on similar countries.

    neighbour mean  mu(c, m) = sum_j w_cj * q_j * y_j / (sum_j w_cj * q_j + lambda0)
      j: other countries with evidence for m, w_cj = exp(-d_cj^2 / 2h^2) on the
      scaled feature space, q_j = 1 / (se_j^2 + tau2), lambda0 = pull toward 0
      when no close neighbour has evidence.
    own evidence then shrinks toward mu instead of toward 0.
    """
    name = "Cultural-Neighbor"

    def __init__(self, popularity, bandwidth_scale=0.5, lambda0=2.0, borrow_min=0.5):
        super().__init__(popularity)
        self.bandwidth_scale = bandwidth_scale
        self.lambda0 = lambda0
        self.borrow_min = borrow_min  # below this neighbour weight, call it "popularity"

    def fit(self, evidence, features):
        self.cells = aggregate_cells(evidence)
        self.tau2 = estimate_tau2(self.cells)
        self.X = features
        self.dist = country_distances(features)
        d = self.dist.values
        off = d[np.triu_indices_from(d, k=1)]
        self.h = self.bandwidth_scale * float(np.median(off[np.isfinite(off)]))
        return self

    def neighbor_mean(self, iso3, menu):
        if menu not in self.cells.index.get_level_values("menu"):
            return 0.0, 0.0
        cm = self.cells.xs(menu, level="menu")
        cm = cm[(cm.index != iso3) & cm.index.isin(self.dist.index)]
        if cm.empty or iso3 not in self.dist.index:
            return 0.0, 0.0
        w = np.exp(-self.dist.loc[iso3, cm.index] ** 2 / (2 * self.h ** 2))
        q = 1.0 / (cm["se"] ** 2 + self.tau2)
        wq = w * q
        mu = float((wq * cm["y"]).sum() / (wq.sum() + self.lambda0))
        return mu, float(wq.sum())

    def loglift(self, iso3):
        lift = pd.Series(0.0, index=MENUS)
        src = pd.Series("popularity", index=MENUS)
        for m in MENUS:
            mu, strength = self.neighbor_mean(iso3, m)
            if (iso3, m) in self.cells.index:
                y, se = self.cells.loc[(iso3, m)]
                a, b = 1.0 / se ** 2, 1.0 / self.tau2
                lift[m] = (a * y + b * mu) / (a + b)
                src[m] = "observed"
            elif strength >= self.borrow_min:
                lift[m] = mu
                src[m] = "borrowed"
        return lift, src

    def neighbors(self, iso3, n=3):
        d = self.dist.loc[iso3].drop(iso3)
        return d[np.isfinite(d)].nsmallest(n)


class SocialSignal(CulturalNeighbor):
    """Social-Signal: Cultural-Neighbor with YouTube-comment evidence added.

    The social rows (kbrec.social.build_social_evidence) enter as one more, weak
    evidence source next to the public rows. tau2 is still estimated from the
    public evidence only, so the one difference from Cultural-Neighbor is the
    added evidence. Cells whose only own evidence is social are labelled "social".
    """
    name = "Social-Signal"

    def fit(self, evidence, features, social=None):
        super().fit(evidence, features)
        public_cells = set(self.cells.index)
        if social is not None and len(social):
            cols = ["iso3", "menu", "y", "se"]
            self.cells = aggregate_cells(pd.concat([evidence[cols], social[cols]],
                                                   ignore_index=True))
        self.social_only = set(self.cells.index) - public_cells
        return self

    def loglift(self, iso3):
        lift, src = super().loglift(iso3)
        for m in MENUS:
            if (iso3, m) in self.social_only:
                src[m] = "social"
        return lift, src


def build_models(popularity, evidence, features, social=None, **neighbor_settings):
    """social: evidence rows from YouTube comments, or None to skip Social-Signal.
    neighbor_settings (bandwidth_scale, lambda0, borrow_min) go to the two
    neighbour models; the defaults are the ones used everywhere else."""
    models = {
        "Popularity": Popularity(popularity).fit(evidence),
        "Country-Evidence": CountryEvidence(popularity).fit(evidence),
        "Cultural-Neighbor": CulturalNeighbor(popularity, **neighbor_settings).fit(evidence, features),
    }
    if social is not None:
        models["Social-Signal"] = SocialSignal(popularity, **neighbor_settings).fit(
            evidence, features, social)
    return models
