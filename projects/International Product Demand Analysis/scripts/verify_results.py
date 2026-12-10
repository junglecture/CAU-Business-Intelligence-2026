"""Independent real-basket arithmetic, export checks and deterministic replay."""
from __future__ import annotations

import argparse
import io
import json

import numpy as np
import pandas as pd

from src.artifacts import assortment_csv, load_manifest, read_table
from src.common import ROOT, checksum, json_write, now, origins, settings
from src.evaluation.split import partition
from src.recommendations.models import Hybrid, MarketModel


def verify(dataset='uci'):
    directory = ROOT/'results'/dataset
    manifest = load_manifest(directory,expected_dataset=dataset)
    recs = read_table(directory,'recommendations',manifest)
    evaluation = read_table(directory,'evaluation',manifest)
    selection = read_table(directory,'selection',manifest)
    data = pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    configured = origins(dataset) if dataset=='uci' else manifest['origins']
    origin = configured[0]
    country = 'France' if 'France' in recs.country.values else sorted(recs.country.unique())[0]
    selected = recs[(recs.origin_id==origin['origin_id'])&(recs.country==country)&(recs.method=='policy')].sort_values('rank').head(10)
    selected=selected.assign(requested_k=10,actual_k=len(selected),shortfall=len(selected)<10)
    products = set(selected.product_id)
    future = partition(data,origin['test_start'],origin['end'])
    future = future[future.country==country]
    # Direct basket loop is independent of the vectorized evaluation functions.
    baskets = list(future.groupby('order_id').product_id.agg(set))
    hits = sum(bool(basket & products) for basket in baskets)
    denominator = len(baskets)
    row = evaluation[(evaluation.origin_id==origin['origin_id'])&(evaluation.country==country)&
        (evaluation.method=='policy')&(evaluation.k==10)&(evaluation.metric=='hit_rate')&
        (evaluation.cohort_id=='operational')&(evaluation.experiment_id=='primary')].iloc[0]
    assert row.numerator==hits and row.denominator==denominator
    assert np.isclose(row.value,hits/denominator)
    exported = assortment_csv(selected)
    decoded = pd.read_csv(io.BytesIO(exported),dtype={'product_id':'string'})
    assert decoded.product_id.tolist()==selected.product_id.tolist()
    assert np.allclose(decoded.score,selected.score)
    sample = directory/'verified_assortment.csv'
    sample.write_bytes(exported)
    historical = partition(data,origin['start'],origin['test_start'])
    state = selection[(selection.origin_id==origin['origin_id'])&(selection.country==country)&
                      (selection.experiment_id=='primary')].iloc[0]
    hybrid = Hybrid(state.hybrid_variant,float(state.hybrid_parameter))
    original = recs[(recs.origin_id==origin['origin_id'])&(recs.country==country)&
                    (recs.method=='hybrid')].sort_values('rank')
    replay = MarketModel(historical,origin['test_start'],origin['origin_id'],settings(),fit_community=False)
    repeated = replay.recommend(country,50,'hybrid',hybrid)
    assert repeated.product_id.tolist()==original.product_id.tolist()
    assert np.allclose(repeated.score,original.score,atol=1e-12)
    future_modified = data.copy()
    future_modified.loc[future_modified.order_datetime>=pd.Timestamp(origin['test_start']),'product_id']='FUTURE_MUTATION'
    unchanged = partition(future_modified,origin['start'],origin['test_start'])
    pd.testing.assert_frame_equal(historical,unchanged)
    summary = {'verified_at':now(),'dataset_id':dataset,'origin_id':origin['origin_id'],'country':country,
        'manual_hit_numerator':hits,'manual_order_denominator':denominator,'manual_hit_rate':hits/denominator,
        'stored_hit_rate':row.value,'manual_check':'Direct set intersections over every target basket; no evaluation helper used',
        'export_rows':len(decoded),'export_sha256':checksum(sample),'export_matches_source':True,
        'hybrid_refit_reproduced':True,'future_mutation_preserves_fit_input':True,
        'source_checksum':manifest['source_checksum']}
    json_write(directory/'verification.json',summary)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],default='uci')
    verify(parser.parse_args().dataset)
