"""Build descriptive demand artifacts from the complete canonical dataset."""
from __future__ import annotations

import argparse
import json
import sys
import time

import pandas as pd

from src.common import ROOT, json_write, now
from src.analytics.demand import write_analysis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', choices=['uci', 'thelook'], default='uci')
    args = parser.parse_args()
    started = time.perf_counter()
    execution = {'command': 'python -m scripts.run_analysis ' + ' '.join(sys.argv[1:]),
                 'started_at_utc': now(), 'dataset_id': args.dataset, 'exit_code': 0}
    try:
        frame = pd.read_parquet(ROOT / 'data/processed' / f'{args.dataset}.parquet')
        result = write_analysis(frame)
        execution['outcome'] = 'generated'
        print(json.dumps(result['global_summary'], indent=2))
    except Exception as exc:
        execution.update({'exit_code': 1, 'outcome': 'failed', 'error_type': type(exc).__name__, 'reason': str(exc)})
        raise
    finally:
        execution.update({'runtime_seconds': time.perf_counter() - started, 'finished_at_utc': now()})
        json_write(ROOT / 'results' / args.dataset / 'execution_analysis.json', execution)


if __name__ == '__main__':
    main()
