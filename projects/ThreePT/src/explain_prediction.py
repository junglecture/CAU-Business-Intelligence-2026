"""Native TreeSHAP contributions for a single validation request, with raw feature aggregation."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]


@st.cache_resource
def load_model(name, stamp):
    return joblib.load(ROOT / 'outputs' / (name + '_pipeline.joblib'))


@st.cache_data
def load_source(stamp):
    return pd.read_parquet(ROOT / 'data/processed/dataset.parquet')


def explain(name, unique_key):
    path = ROOT / 'outputs' / (name + '_pipeline.joblib')
    model = load_model(name, path.stat().st_mtime_ns)
    data = load_source((ROOT / 'data/processed/dataset.parquet').stat().st_mtime_ns)
    frame = data.loc[data.unique_key.eq(unique_key)].copy()
    if len(frame) != 1 or not frame.split.eq('valid').all():
        raise ValueError('Expected one validation row.')
    prep = model.named_steps['preprocess']
    cat = list(prep.transformers_[0][2])
    num = list(prep.transformers_[1][2])
    frame[cat] = frame[cat].fillna('MISSING').astype(str)
    frame[num] = frame[num].astype(float)
    x = prep.transform(frame)
    booster = model.named_steps['classifier'].booster_
    values = booster.predict(x, pred_contrib=True)
    values = values.toarray() if hasattr(values, 'toarray') else np.asarray(values)
    np.testing.assert_allclose(values.sum(axis=1), booster.predict(x, raw_score=True), atol=1e-6)
    names = prep.get_feature_names_out()
    raw = cat + num
    totals = {}
    for feature, value in zip(names, values[0, :-1]):
        clean = feature.split('__', 1)[-1]
        matches = [c for c in raw if clean == c or clean.startswith(c + '_') or clean == 'missingindicator_' + c]
        key = max(matches, key=len) if matches else clean
        totals[key] = totals.get(key, 0) + value
    labels = {'complaint_type': '민원 유형', 'descriptor': '세부 유형', 'agency': '담당 기관',
        'borough': '자치구', 'zip': '우편번호', 'location_type': '장소 유형', 'channel': '접수 경로',
        'hour': '접수 시각', 'dayofweek': '요일', 'month': '월', 'is_weekend': '주말 여부',
        'latitude': '위도', 'longitude': '경도', 'recent_same_type_zip': '최근 같은 우편번호 신고',
        'recent_same_type_nearby': '최근 주변 신고', 'open_same_type_zip': '접수 당시 미처리 신고'}
    result = pd.DataFrame([{'항목': labels.get(k,k), '값': str(frame.iloc[0][k]) if k in frame else '',
                           '기여도': float(v)} for k,v in totals.items()])
    return result.loc[result['기여도'].abs().sort_values(ascending=False).index].head(8)
