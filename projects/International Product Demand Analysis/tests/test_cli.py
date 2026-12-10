"""Frozen dates cannot be bypassed by changing a snapshot-origin file."""
import sys

import pytest

import scripts.run_evaluation as command
from src.common import json_write
from tests.helpers import transactions


@pytest.mark.parametrize('phase',['test','robustness','local-history'])
def test_changed_snapshot_dates_are_rejected_before_execution(tmp_path,monkeypatch,phase):
    configured=[{'origin_id':'FIXTURE-1','start':'2020-01-01','validation_start':'2020-02-01',
                 'test_start':'2020-04-01','end':'2020-06-01'}]
    frozen=[{**configured[0],'test_start':'2020-04-02'}]
    json_write(tmp_path/'results/thelook/origins.json',configured)
    monkeypatch.setattr(command,'ROOT',tmp_path)
    monkeypatch.setattr(command.pd,'read_parquet',lambda *args,**kwargs:transactions([['A']]))
    monkeypatch.setattr(command,'check_frozen',lambda dataset:{'origins':frozen})
    def forbidden(*args,**kwargs):
        raise AssertionError('An experiment ran after its dates changed')
    for function in ['run_tests','run_robustness','run_local_history']:
        monkeypatch.setattr(command,function,forbidden)
    monkeypatch.setattr(sys,'argv',['run_evaluation','--dataset','thelook','--phase',phase])
    with pytest.raises(ValueError,match='origins differ'):
        command.main()
    assert not (tmp_path/'results/thelook'/f'execution_{phase}.json').exists()
