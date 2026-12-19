"""Train on 2023 requests and export validation scores. Run from any directory."""
from pathlib import Path
import json
import warnings

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
CATEGORICAL = [
    'complaint_type', 'descriptor', 'agency', 'borough', 'zip',
    'location_type', 'channel', 'hour', 'dayofweek', 'month',
]
NUMERIC = [
    'latitude', 'longitude', 'recent_same_type_zip',
    'recent_same_type_nearby', 'open_same_type_zip', 'is_weekend',
]


def main():
    data = pd.read_parquet(ROOT / 'data/processed/dataset.parquet')
    train = data.loc[data['split'].eq('train')].copy()
    valid = data.loc[data['split'].eq('valid')].copy()
    for frame in (train, valid):
        frame[CATEGORICAL] = frame[CATEGORICAL].fillna('MISSING').astype(str)
        frame[NUMERIC] = frame[NUMERIC].astype(float)
    assert train['created_date'].max() < valid['created_date'].min()
    numeric = Pipeline([
        ('impute', SimpleImputer(strategy='median', add_indicator=True)),
        ('scale', StandardScaler()),
    ])
    preprocess = ColumnTransformer([
        ('categories', OneHotEncoder(handle_unknown='ignore'), CATEGORICAL),
        ('numbers', numeric, NUMERIC),
    ])
    model = Pipeline([
        ('preprocess', preprocess),
        ('classifier', LogisticRegression(solver='lbfgs', max_iter=1000, C=1.0)),
    ])
    print(f'Training {len(train):,} rows; validating {len(valid):,} rows', flush=True)
    with warnings.catch_warnings():
        warnings.simplefilter('error', ConvergenceWarning)
        model.fit(train[CATEGORICAL + NUMERIC], train['long_delay'])
    scores = model.predict_proba(valid[CATEGORICAL + NUMERIC])[:, 1]
    result = valid[['unique_key', 'case_id', 'created_date', 'complaint_type',
                    'split', 'long_delay']].copy()
    result['logistic_score'] = scores
    metrics = {}
    groups = [('all', result)] + list(result.groupby('complaint_type'))
    for name, group in groups:
        metrics[name] = {
            'rows': len(group),
            'positive_rate': float(group.long_delay.mean()),
            'average_precision': float(average_precision_score(group.long_delay, group.logistic_score)),
            'roc_auc': float(roc_auc_score(group.long_delay, group.logistic_score)),
        }
    output = ROOT / 'outputs'
    output.mkdir(exist_ok=True)
    result.to_parquet(output / 'validation_predictions.parquet', index=False)
    joblib.dump(model, output / 'logistic_pipeline.joblib')
    (output / 'validation_metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    assert len(result) == len(valid) and result.logistic_score.between(0, 1).all()
    print(json.dumps(metrics, indent=2), flush=True)
    print('Saved validation predictions, preprocessing/model, and metrics.', flush=True)


if __name__ == '__main__':
    main()
