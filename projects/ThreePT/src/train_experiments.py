"""Fixed validation experiments. Never fit or score the test split."""
import json
import time
import hashlib
import platform
import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from train_baseline import ROOT, CATEGORICAL, NUMERIC
from train_lightgbm import predict_lightgbm

SOCIAL = ['recent_same_type_zip', 'recent_same_type_nearby', 'open_same_type_zip']


def main():
    output = ROOT / 'outputs'
    path = ROOT / 'data/processed/dataset.parquet'
    data = pd.read_parquet(path)
    train = data.loc[data.split.eq('train')].copy()
    valid = data.loc[data.split.eq('valid')].copy()
    for frame in (train, valid):
        frame[CATEGORICAL] = frame[CATEGORICAL].fillna('MISSING').astype(str)
        frame[NUMERIC] = frame[NUMERIC].astype(float)
    assert train.created_date.max() < valid.created_date.min()
    existing = pd.read_parquet(output / 'validation_model_comparison.parquet')
    pd.testing.assert_frame_equal(existing[['unique_key', 'long_delay']].reset_index(drop=True),
                                  valid[['unique_key', 'long_delay']].reset_index(drop=True))
    logistic = joblib.load(output / 'logistic_pipeline.joblib')
    light = joblib.load(output / 'lightgbm_pipeline.joblib')
    # Reject stale baseline artifacts before comparing against newly fitted models.
    np.testing.assert_allclose(logistic.predict_proba(valid[CATEGORICAL + NUMERIC])[:, 1],
                               existing.logistic_score, rtol=1e-7)
    np.testing.assert_allclose(predict_lightgbm(light, valid[CATEGORICAL + NUMERIC]),
                               existing.lightgbm_score, rtol=1e-7)
    experiments = {
        'decision_tree': DecisionTreeClassifier(max_depth=10, min_samples_leaf=50, random_state=42),
        'random_forest': RandomForestClassifier(n_estimators=120, max_depth=18,
            min_samples_leaf=30, max_features='sqrt', n_jobs=4, random_state=42),
        'lightgbm_without_history': clone(light.named_steps['classifier']),
    }
    timing = []
    for name, classifier in experiments.items():
        prep = clone(logistic.named_steps['preprocess'])
        if name == 'lightgbm_without_history':
            prep.transformers = [(key, transformer, [c for c in columns if c not in SOCIAL])
                                 for key, transformer, columns in prep.transformers]
        model = Pipeline([('preprocess', prep), ('classifier', classifier)])
        print(f'Training {name} on {len(train):,} rows', flush=True)
        start = time.perf_counter()
        model.fit(train[CATEGORICAL + NUMERIC], train.long_delay)
        fit_seconds = time.perf_counter() - start
        start = time.perf_counter()
        predict = predict_lightgbm if name.startswith('lightgbm') else lambda m, x: m.predict_proba(x)[:, 1]
        scores = predict(model, valid[CATEGORICAL + NUMERIC])
        predict_seconds = time.perf_counter() - start
        assert np.isfinite(scores).all() and ((scores >= 0) & (scores <= 1)).all()
        existing[name + '_score'] = scores
        model_path = output / (name + '_pipeline.joblib')
        joblib.dump(model, model_path)
        np.testing.assert_allclose(predict(joblib.load(model_path), valid[CATEGORICAL + NUMERIC].iloc[:100]), scores[:100])
        timing.append(dict(model=name, fit_seconds=fit_seconds, predict_seconds=predict_seconds,
                           model_bytes=model_path.stat().st_size))
    records = []
    for group_name, group in [('all', existing)] + list(existing.groupby('complaint_type')):
        for column in [c for c in existing if c.endswith('_score')]:
            records.append(dict(group=group_name, model=column[:-6], rows=len(group),
                positive_rate=group.long_delay.mean(),
                average_precision=average_precision_score(group.long_delay, group[column]),
                roc_auc=roc_auc_score(group.long_delay, group[column])))
    # Separate artifact preserves the original two-model output.
    existing.to_parquet(output / 'validation_experiments.parquet', index=False)
    pd.DataFrame(records).to_csv(output / 'experiment_metrics.csv', index=False)
    pd.DataFrame(timing).to_csv(output / 'experiment_runtime.csv', index=False)
    manifest = dict(data_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        train_rows=len(train), valid_rows=len(valid), test_used=False, python=platform.python_version(),
        removed_in_ablation=SOCIAL, configs={k: v.get_params() for k,v in experiments.items()},
        note='Fixed settings, no hyperparameter search. Existing model timing unavailable; timings not directly comparable.')
    (output / 'experiment_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(pd.DataFrame(records).to_string(index=False), flush=True)


if __name__ == '__main__':
    main()
