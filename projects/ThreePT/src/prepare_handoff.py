"""Validate and package validation predictions for local teammate handoff."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / 'outputs'
    data_path = ROOT / 'data/processed/dataset.parquet'
    prediction_path = output / 'validation_experiments.parquet'
    if not prediction_path.exists():
        prediction_path = output / 'validation_model_comparison.parquet'
    data = pd.read_parquet(data_path)
    valid = data.loc[data.split.eq('valid')]
    predictions = pd.read_parquet(prediction_path)
    if not predictions.unique_key.is_unique or set(valid.unique_key) != set(predictions.unique_key):
        raise ValueError('Validation prediction IDs do not match the dataset.')
    metadata = ['case_id', 'created_date', 'complaint_type', 'split', 'long_delay']
    left = valid.set_index('unique_key')[metadata].sort_index()
    right = predictions.set_index('unique_key')[metadata].sort_index()
    pd.testing.assert_frame_equal(left, right)
    model_names = [c[:-6] for c in predictions if c.endswith('_score')]
    scores = predictions[[name + '_score' for name in model_names]]
    if not np.isfinite(scores).all().all() or not scores.ge(0).all().all() or not scores.le(1).all().all():
        raise ValueError('Scores must be finite and in [0, 1].')
    extra = ['unique_key', 'descriptor', 'zip', 'borough', 'channel', 'latitude', 'longitude',
             'recent_same_type_zip', 'recent_same_type_nearby', 'open_same_type_zip']
    enriched = predictions.merge(valid[extra], on='unique_key', validate='one_to_one')
    # Historical baseline uses only 2023 labels; missing locations use type rate.
    train = data.loc[data.split.eq('train')].copy()
    keys = ['complaint_type', 'zip']
    train['zip'] = train['zip'].fillna('MISSING').astype(str)
    enriched['zip'] = enriched['zip'].fillna('MISSING').astype(str)
    rates = train.groupby(keys).long_delay.agg(['sum', 'count']).reset_index()
    type_rates = train.groupby('complaint_type').long_delay.mean()
    rates['historical_delay_score'] = (rates['sum'] + 20 * rates.complaint_type.map(type_rates)) / (rates['count'] + 20)
    enriched = enriched.merge(rates[keys + ['historical_delay_score']], on=keys, how='left', validate='many_to_one')
    enriched['historical_delay_score'] = enriched.historical_delay_score.fillna(enriched.complaint_type.map(type_rates))
    enriched['week_start'] = enriched.created_date.dt.to_period('W-SUN').dt.start_time
    metrics = []
    for group_name, group in [('all', predictions)] + list(predictions.groupby('complaint_type')):
        for model in model_names:
            metrics.append(dict(group=group_name, model=model, rows=len(group),
                positive_rate=float(group.long_delay.mean()),
                average_precision=average_precision_score(group.long_delay, group[model + '_score']),
                roc_auc=roc_auc_score(group.long_delay, group[model + '_score'])))
    table = pd.DataFrame(metrics)
    handoff = output / 'evaluation_handoff'
    handoff.mkdir(exist_ok=True)
    enriched.to_parquet(handoff / 'validation_candidates.parquet', index=False)
    table.to_csv(handoff / 'validation_metrics.csv', index=False)
    shutil.copyfile(ROOT / 'docs/evaluation_handoff.md', handoff / 'README.md')
    manifest = {
        'rows': len(enriched), 'split': 'valid',
        'period': ['2024-01-01', '2024-07-01 (exclusive)'],
        'scope': 'All channels; individual requests; no case deduplication',
        'data_sha256': hashlib.sha256(data_path.read_bytes()).hexdigest(),
        'prediction_sha256': hashlib.sha256(prediction_path.read_bytes()).hexdigest(),
        'candidate_sha256': hashlib.sha256((handoff / 'validation_candidates.parquet').read_bytes()).hexdigest(),
        'checks': ['ID set equals validation dataset', 'metadata and labels match',
                   'scores finite and within [0,1]', 'one-to-one metadata merge'],
        'test_evaluation': 'pending; not included',
    }
    (handoff / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    archive = output / 'evaluation_handoff.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for name in ['validation_candidates.parquet', 'validation_metrics.csv', 'README.md', 'manifest.json']:
            bundle.write(handoff / name, arcname='evaluation_handoff/' + name)
    print(f'PASS: {len(enriched):,} validated rows. Local handoff: {archive}')


if __name__ == '__main__':
    main()
