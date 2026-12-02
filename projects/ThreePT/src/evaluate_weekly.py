"""Retrospective ranking of requests received within each Monday-Sunday week.

Oldest-first uses creation time within the weekly cohort, not an open backlog.
Volume baseline uses the prior-seven-day same-type ZIP count at arrival.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    data = pd.read_parquet(ROOT / 'outputs/evaluation_handoff/validation_candidates.parquet')
    methods = {
        'logistic': ('logistic_score', False),
        'lightgbm': ('lightgbm_score', False),
        'recent_volume': ('recent_same_type_zip', False),
        'oldest_first': ('created_date', True),
    }
    results = []
    for scope, frame in [('all', data)] + list(data.groupby('complaint_type')):
        for week, group in frame.groupby('week_start'):
            positives = int(group.long_delay.sum())
            k = min(50, len(group))
            for method, (field, ascending) in methods.items():
                columns = list(dict.fromkeys([field, 'created_date', 'unique_key']))
                directions = [ascending] + [True] * (len(columns) - 1)
                selected = group.sort_values(columns, ascending=directions, na_position='last').head(k)
                hits = int(selected.long_delay.sum())
                results.append(dict(scope=scope, week_start=week, method=method,
                    candidates=len(group), positives=positives, selected=k, hits=hits,
                    precision_at_50=hits/k, recall_at_50=hits/positives if positives else float('nan'),
                    unique_selected_cases=selected.case_id.nunique()))
    weekly = pd.DataFrame(results)
    summary = weekly.groupby(['scope', 'method']).agg(
        weeks=('week_start','size'), weeks_with_positives=('recall_at_50','count'),
        mean_precision_at_50=('precision_at_50','mean'),
        mean_recall_at_50=('recall_at_50','mean'),
        hits=('hits','sum'), selected=('selected','sum'), positives=('positives','sum')).reset_index()
    summary['pooled_precision_at_50'] = summary.hits / summary.selected
    summary['pooled_recall_at_50'] = summary.hits / summary.positives.replace(0,float('nan'))
    weekly.to_csv(ROOT / 'outputs/weekly_validation_metrics.csv', index=False)
    summary.to_csv(ROOT / 'outputs/weekly_validation_summary.csv', index=False)
    print(summary.to_string(index=False))


if __name__ == '__main__':
    main()
