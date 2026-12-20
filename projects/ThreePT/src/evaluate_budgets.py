"""Validation-only sensitivity analysis: top 10, 50 requests and top 10 percent."""
import math
import shutil
import hashlib
import json
import zipfile
import pandas as pd
from train_baseline import ROOT


def rank(frame, field, k):
    return frame.sort_values([field, 'created_date', 'unique_key'],
        ascending=[False, True, True], na_position='last').head(k)


def main():
    output = ROOT / 'outputs'
    data = pd.read_parquet(output / 'evaluation_handoff/validation_candidates.parquet')
    methods = {c[:-6]: c for c in data if c.endswith('_score')}
    methods['recent_volume'] = 'recent_same_type_zip'
    records = []
    scopes = [('all', data)] + [('type:' + str(k), v) for k,v in data.groupby('complaint_type')]
    scopes += [('borough:' + str(k), v) for k,v in data.groupby('borough', dropna=False)]
    for scope, frame in scopes:
        for week, group in frame.groupby('week_start'):
            positives = int(group.long_delay.sum())
            for budget, size in [('top10', 10), ('top50', 50), ('top10pct', math.ceil(len(group)*0.1))]:
                k = min(size, len(group))
                for method, field in methods.items():
                    selected = rank(group, field, k)
                    hits = int(selected.long_delay.sum())
                    records.append(dict(scope=scope, week_start=week, budget=budget, method=method,
                        candidates=len(group), positives=positives, selected=k, hits=hits,
                        precision=hits/k, recall=hits/positives if positives else float('nan'),
                        unique_cases=selected.case_id.nunique()))
    weekly = pd.DataFrame(records)
    summary = weekly.groupby(['scope', 'budget', 'method']).agg(
        weeks=('week_start','size'), weeks_with_positives=('recall','count'),
        mean_precision=('precision','mean'), mean_recall=('recall','mean'),
        selected=('selected','sum'), hits=('hits','sum'), positives=('positives','sum')).reset_index()
    summary['pooled_precision'] = summary.hits/summary.selected
    summary['pooled_recall'] = summary.hits/summary.positives.replace(0,float('nan'))
    weekly.to_csv(output / 'budget_weekly_metrics.csv', index=False)
    summary.to_csv(output / 'budget_summary.csv', index=False)
    # Refresh documentation and checksum every delivery artifact.
    handoff = output / 'evaluation_handoff'
    shutil.copyfile(ROOT / 'docs/evaluation_handoff.md', handoff / 'README.md')
    shutil.copyfile(ROOT / 'docs/model_comparison.md', handoff / 'model_comparison.md')
    files = ['budget_weekly_metrics.csv', 'budget_summary.csv', 'experiment_metrics.csv',
             'experiment_runtime.csv', 'experiment_manifest.json']
    for name in files:
        if (output / name).exists():
            shutil.copyfile(output / name, handoff / name)
    manifest_path = handoff / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    manifest['delivery_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(handoff.iterdir()) if p.is_file() and p.name != 'manifest.json'}
    manifest['budgets'] = ['top10', 'top50', 'top10pct (ceil)']
    manifest['historical_baseline'] = '2023 type/ZIP long_delay rate, prior weight 20, type fallback'
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    # Rebuild archive, including new comparisons, with no models/raw source data.
    with zipfile.ZipFile(output / 'evaluation_handoff.zip', 'w', zipfile.ZIP_DEFLATED) as bundle:
        for p in sorted((output / 'evaluation_handoff').iterdir()):
            if p.is_file():
                bundle.write(p, 'evaluation_handoff/' + p.name)
    print(summary.loc[summary.scope.eq('all')].to_string(index=False))


if __name__ == '__main__':
    main()
