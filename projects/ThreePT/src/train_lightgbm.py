"""Train a fixed LightGBM baseline and compare validation scores by request ID."""
import json

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.base import clone
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline

from train_baseline import ROOT, CATEGORICAL, NUMERIC


def predict_lightgbm(model, frame):
    """Use the saved transformer and native predictor for sparse model inputs.

    LightGBM 4.6 creates feature names for sparse matrices; sklearn 1.6 then
    warns about the same unnamed matrix on predict_proba. Native prediction
    accepts the sparse output directly, with its original column order intact.
    """
    transformed = model.named_steps['preprocess'].transform(frame)
    booster = model.named_steps['classifier'].booster_
    if transformed.shape[1] != booster.num_feature():
        raise ValueError('Transformed feature count does not match the model.')
    return booster.predict(transformed)


def main():
    output = ROOT / 'outputs'
    baseline_path = output / 'logistic_pipeline.joblib'
    if not baseline_path.exists():
        raise FileNotFoundError('Run train_baseline.py first to create the baseline model.')
    data = pd.read_parquet(ROOT / 'data/processed/dataset.parquet')
    train = data.loc[data['split'].eq('train')].copy()
    valid = data.loc[data['split'].eq('valid')].copy()
    for frame in (train, valid):
        frame[CATEGORICAL] = frame[CATEGORICAL].fillna('MISSING').astype(str)
        frame[NUMERIC] = frame[NUMERIC].astype(float)
    features = CATEGORICAL + NUMERIC
    baseline = joblib.load(baseline_path)
    # Clone removes fitted state. Both models use identical input representation.
    model = Pipeline([
        ('preprocess', clone(baseline.named_steps['preprocess'])),
        ('classifier', LGBMClassifier(
            n_estimators=300, learning_rate=0.05, num_leaves=31,
            min_child_samples=100, reg_lambda=1.0, random_state=42,
            n_jobs=4, verbosity=-1, deterministic=True, force_col_wise=True,
        )),
    ])
    print(f'Training LightGBM: {len(train):,} rows; validation: {len(valid):,}', flush=True)
    model.fit(train[features], train.long_delay)
    result = valid[['unique_key', 'case_id', 'created_date', 'complaint_type',
                    'split', 'long_delay']].copy()
    result['logistic_score'] = baseline.predict_proba(valid[features])[:, 1]
    result['lightgbm_score'] = predict_lightgbm(model, valid[features])
    assert result.unique_key.is_unique
    assert len(result) == len(valid)
    assert np.isfinite(result[['logistic_score', 'lightgbm_score']]).all().all()
    assert result[['logistic_score', 'lightgbm_score']].ge(0).all().all()
    assert result[['logistic_score', 'lightgbm_score']].le(1).all().all()
    metrics = []
    for group_name, group in [('all', result)] + list(result.groupby('complaint_type')):
        for name in ['logistic', 'lightgbm']:
            scores = group[name + '_score']
            metrics.append(dict(
                group=group_name, model=name, rows=len(group),
                positive_rate=float(group.long_delay.mean()),
                average_precision=float(average_precision_score(group.long_delay, scores)),
                roc_auc=float(roc_auc_score(group.long_delay, scores)),
            ))
    joblib.dump(model, output / 'lightgbm_pipeline.joblib')
    # Confirm the persisted model reproduces predictions used in evaluation.
    reloaded = joblib.load(output / 'lightgbm_pipeline.joblib')
    np.testing.assert_allclose(predict_lightgbm(reloaded, valid[features].iloc[:100]),
                               result.lightgbm_score.iloc[:100])
    result.to_parquet(output / 'validation_model_comparison.parquet', index=False)
    table = pd.DataFrame(metrics)
    table.to_csv(output / 'validation_model_metrics.csv', index=False)
    (output / 'lightgbm_config.json').write_text(
        json.dumps(model.named_steps['classifier'].get_params(), indent=2), encoding='utf-8')
    print(table.to_string(index=False), flush=True)
    print('Saved LightGBM model and aligned validation scores. Test evaluation is pending.', flush=True)


if __name__ == '__main__':
    main()
