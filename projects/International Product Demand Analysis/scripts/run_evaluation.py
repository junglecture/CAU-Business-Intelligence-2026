"""Run validation, freeze its evidence, then execute final experiments."""
import argparse
import json
import time

import pandas as pd

from src.common import ROOT, json_write, now, origins
from src.evaluation.experiments import check_frozen, freeze, run_tests, run_validation
from src.evaluation.robustness import run_local_history, run_robustness
from src.evaluation.split import relative_origins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],default='uci')
    parser.add_argument('--phase',choices=['validate','freeze','test','robustness','local-history','all'],default='all')
    parser.add_argument('--workers',type=int,default=None)
    args = parser.parse_args()
    started = time.perf_counter()
    data = pd.read_parquet(ROOT/'data/processed'/f'{args.dataset}.parquet')
    snapshot_origins = ROOT/'results/thelook/origins.json'
    configured = origins(args.dataset) if args.dataset=='uci' else (
        json.loads(snapshot_origins.read_text(encoding='utf-8')) if snapshot_origins.exists() else relative_origins(data))
    if not configured:
        raise ValueError('Snapshot coverage is insufficient for the comparable chronological protocol')
    phases = ['validate','freeze','test','robustness','local-history'] if args.phase=='all' else [args.phase]
    for phase in phases:
        step = time.perf_counter()
        if phase in ('test','robustness','local-history'):
            protocol=check_frozen(args.dataset)
            if protocol['origins']!=configured:
                raise ValueError('Chronological origins differ from the frozen protocol')
        receipt={
            'command':f'python -m scripts.run_evaluation --dataset {args.dataset} --phase {phase}'+(
                f' --workers {args.workers}' if phase=='local-history' and args.workers else ''),
            'dataset_id':args.dataset,'started_at':now(),'origins':configured}
        try:
            if phase=='validate':
                run_validation(data,configured,args.dataset)
            elif phase=='freeze':
                freeze(args.dataset,configured)
            elif phase=='test':
                run_tests(data,configured,args.dataset)
            elif phase=='robustness':
                run_robustness(data,configured,args.dataset)
            else:
                run_local_history(data,configured,args.dataset,args.workers)
            receipt['exit_code']=0
        except Exception as exc:
            receipt.update(exit_code=1,error_type=type(exc).__name__,reason=str(exc))
            raise
        finally:
            receipt.update(runtime_seconds=time.perf_counter()-step,completed_at=now())
            json_write(ROOT/'results'/args.dataset/f'execution_{phase}.json',receipt)
    print(f'Completed {args.phase}: {time.perf_counter()-started:.1f}s',flush=True)


if __name__=='__main__':
    main()
