"""Explicit support, practical improvement, stability and simplicity rules."""
import numpy as np


def adequate_support(counts, config):
    return sum(counts) >= config['min_validation'] and len(counts) == 2 and min(counts) >= config['min_month']


def choose_strategy(evidence, counts, config, threshold=None):
    threshold = config['threshold'] if threshold is None else threshold
    if not adequate_support(counts, config):
        return 'global', 'Insufficient validation evidence'
    global_score = evidence['global']['pooled']
    if not np.isfinite(global_score):
        return 'global','No defined validation result'
    valid = []
    for method in config['complexity'][1:]:
        e = evidence.get(method,{})
        if not e.get('eligible',False):
            continue
        if (e['pooled'] - global_score >= threshold - 1e-12 and
            e['month1'] - evidence['global']['month1'] >= -1e-12 and
            e['month2'] - evidence['global']['month2'] >= -1e-12):
            valid.append(method)
    if not valid:
        return 'global','No eligible alternative meets improvement and monthly stability requirements'
    best = max(evidence[m]['pooled'] for m in valid)
    for method in config['complexity']:
        if method in valid and evidence[method]['pooled'] >= best - config['threshold'] - 1e-12:
            return method,'Supported validation improvement with nonnegative gains in both months; simplicity rule applied'
    raise AssertionError('Unreachable strategy selection')


def choose_hybrid(candidate_scores, config):
    """Scores map Hybrid configurations to common-cohort validation means."""
    from src.recommendations.models import Hybrid
    valid = [(h,s) for h,s in candidate_scores.items() if np.isfinite(s)]
    if not valid:
        return Hybrid('adaptive',config['default_tau']), 'No supported validation markets; default shrinkage'
    best = max(s for _,s in valid)
    tied = [h for h,s in valid if abs(s-best) <= 1e-12]
    tied.sort(key=lambda h: (h.variant != 'adaptive', -h.parameter if h.variant == 'adaptive' else h.parameter))
    return tied[0], ''
