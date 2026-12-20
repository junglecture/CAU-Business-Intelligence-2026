"""Exact ranking-prefix preservation across streamed rule-publication batches."""
import json

import pandas as pd
import pytest

import scripts.build_dashboard_artifacts as publisher
from src.common import checksum


def test_rule_publication_preserves_every_anchor_and_exact_top30(tmp_path,monkeypatch):
    directory=tmp_path/'results/fixture'
    directory.mkdir(parents=True)
    rows=[]
    for origin in ('F-1','F-2'):
        for country in ('X','Y'):
            for i in range(50):
                rows.append({'dataset_id':'fixture','origin_id':origin,'country':country,
                    'antecedent':'A','consequent':f'P{i:02d}','confidence':i/100,
                    'lift':2.,'copurchase_count':10})
    rows.append({'dataset_id':'fixture','origin_id':'F-1','country':'X','antecedent':'B',
                 'consequent':'Z','confidence':.1,'lift':2.,'copurchase_count':10})
    path=directory/'associations.parquet'
    pd.DataFrame(rows).to_parquet(path,index=False)
    original_hash=checksum(path)
    real_reader=publisher.pq.ParquetFile
    class SmallBatches:
        def __init__(self,path):
            self.file=real_reader(path)
            self.metadata=self.file.metadata
        def iter_batches(self,batch_size):
            return self.file.iter_batches(batch_size=7)
    monkeypatch.setattr(publisher,'ROOT',tmp_path)
    monkeypatch.setattr(publisher.pq,'ParquetFile',SmallBatches)
    publisher.compact_associations(directory)
    result=pd.read_parquet(path)
    assert len(result)==121
    for _,group in result[result.antecedent=='A'].groupby(['origin_id','country']):
        assert group.consequent.tolist()==[f'P{i:02d}' for i in range(49,19,-1)]
    assert result[result.antecedent=='B'].consequent.tolist()==['Z']
    private=tmp_path/'results/private/fixture/associations_full.parquet'
    assert checksum(private)==original_hash
    receipt=json.loads((directory/'rule_publication.json').read_text(encoding='utf-8'))
    assert receipt['full_rows']==201 and receipt['published_rows']==121
    assert receipt['anchor_contexts']==5
    assert not receipt['evaluation_changed']
    public_hash=checksum(path)
    publisher.compact_associations(directory)
    assert checksum(path)==public_hash


def test_empty_supported_rule_set_publishes_as_zero_not_missing(tmp_path,monkeypatch):
    directory=tmp_path/'results/fixture'
    directory.mkdir(parents=True)
    columns=['dataset_id','origin_id','country','antecedent','consequent','confidence','lift','copurchase_count']
    pd.DataFrame(columns=columns).to_parquet(directory/'associations.parquet',index=False)
    monkeypatch.setattr(publisher,'ROOT',tmp_path)
    publisher.compact_associations(directory)
    actual=pd.read_parquet(directory/'associations.parquet')
    assert actual.empty and list(actual)==columns
    receipt=json.loads((directory/'rule_publication.json').read_text(encoding='utf-8'))
    assert receipt['full_rows']==receipt['published_rows']==receipt['anchor_contexts']==0


def test_history_curves_keep_market_composition_fixed():
    rows=[]
    for market,sizes in [('X',[50,100,200]),('Y',[50])]:
        for n in sizes:
            for seed in [42,43]:
                rows.append({'dataset_id':'fixture','origin_id':'F-1','country':market,'n':n,
                    'seed':seed,'method':'local','k':10,'metric':'hit_rate','gain_pp':10 if market=='X' else -90})
    curves=publisher.history_common_curves(pd.DataFrame(rows))
    assert curves.n.tolist()==[50,100,200]
    assert curves.mean_gain_pp.eq(10).all()
    assert curves.included_markets.eq('X').all()
    assert curves.market_origin_units.eq(1).all()


def test_fully_infeasible_history_grid_publishes_empty_gain_schemas():
    paired,summary=publisher.history_gain_tables(pd.DataFrame({'status':['infeasible']}))
    assert paired.empty and summary.empty
    curves=publisher.history_common_curves(paired)
    assert curves.empty and 'mean_gain_pp' in curves and 'included_markets' in curves


@pytest.mark.parametrize('failure',['old','failed','missing_receipt','missing_output'])
def test_publication_rejects_incomplete_or_older_experiments(tmp_path,monkeypatch,failure):
    import src.evaluation.experiments as experiments
    directory=tmp_path/'fixture'
    directory.mkdir()
    protocol={'frozen_at':'2020-02-01T00:00:00+00:00'}
    monkeypatch.setattr(experiments,'check_frozen',lambda _:protocol)
    for phase in ['prepare','analysis','validate','test','revision','robustness','local-history']:
        (directory/f'execution_{phase}.json').write_text(json.dumps({'exit_code':0,'completed_at':'2020-03-01T00:00:00+00:00'}))
    for name in ['evaluation','recommendations','selection','robustness','history_availability',
                 'revision_evaluation','revision_summary','revision_recommendations','revision_uncertainty',
                 'policy_decisions','strategy_availability','cold_start']:
        (directory/f'{name}.parquet').write_bytes(b'isolated fixture; schema validation is tested separately')
    assert publisher.validate_completed_pipeline(directory)==protocol
    if failure=='old':
        (directory/'execution_test.json').write_text(json.dumps({'exit_code':0,'completed_at':'2020-01-01T00:00:00+00:00'}))
    elif failure=='failed':
        (directory/'execution_revision.json').write_text(json.dumps({'exit_code':1,'completed_at':'2020-03-01T00:00:00+00:00'}))
    elif failure=='missing_receipt':
        (directory/'execution_local-history.json').unlink()
    else:
        (directory/'revision_uncertainty.parquet').unlink()
    with pytest.raises(ValueError):
        publisher.validate_completed_pipeline(directory)


def history_fixture():
    rows=[]
    for seed,values in [(42,{'global':.25,'local':.75,'hybrid':.5}),
                        (43,{'global':.5,'local':.5,'hybrid':.75})]:
        for method,value in values.items():
            rows.append({'dataset_id':'fixture','config_id':'fixture-config','origin_id':'F-1',
                'country':'X','n':50,'seed':seed,'k':10,'metric':'hit_rate','status':'completed',
                'cohort_id':'operational','method':method,'value':value,'denominator':4})
    return pd.DataFrame(rows)


def test_history_gain_means_and_seed_variability_are_paired():
    frame=history_fixture()
    paired,summary=publisher.history_gain_tables(frame)
    assert paired[paired.method=='local'].gain_pp.tolist()==[50,0]
    local=summary[summary.method=='local'].iloc[0]
    assert local.mean_gain_pp==25
    assert local.std_gain_pp==pytest.approx(35.3553390593)
    assert local.minimum_gain_pp==0 and local.maximum_gain_pp==50
    hybrid=summary[summary.method=='hybrid'].iloc[0]
    assert hybrid.mean_gain_pp==25 and hybrid.std_gain_pp==0
    assert summary.seed_count.eq(2).all() and summary.defined_seed_count.eq(2).all()
    frame.loc[frame.method=='local','denominator']=5
    with pytest.raises(ValueError,match='denominators differ'):
        publisher.history_gain_tables(frame)
    mismatched=history_fixture()
    mismatched.loc[mismatched.method=='local','config_id']='different-config'
    with pytest.raises(ValueError,match='denominators differ'):
        publisher.history_gain_tables(mismatched)


def test_history_gain_is_undefined_without_future_orders():
    frame=history_fixture()
    frame['value']=float('nan')
    frame['denominator']=0
    paired,summary=publisher.history_gain_tables(frame)
    assert paired.gain_pp.isna().all()
    assert summary.mean_gain_pp.isna().all()
    assert summary.defined_seed_count.eq(0).all()
