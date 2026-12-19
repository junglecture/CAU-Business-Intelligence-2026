"""Acquire and prepare either independent source dataset."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

from src.common import ROOT, json_write, now
from src.data.preprocessing import prepare_uci
from src.data.thelook import prepare_thelook
from src.data.local_thelook import prepare_local_thelook


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', choices=['uci', 'thelook'], default='uci')
    parser.add_argument('--expected-sha256')
    parser.add_argument('--local-source', default=os.environ.get('IPDA_THELOOK_SOURCE'), help='TheLook ZIP or CSV directory; no authentication needed. Also IPDA_THELOOK_SOURCE.')
    parser.add_argument('--source-url', help='Optional original Kaggle dataset page for provenance.')
    parser.add_argument('--excel-engine', choices=['calamine', 'openpyxl'], help='Optional original workbook reader override.')
    parser.add_argument('--start', default='2024-12-01')
    parser.add_argument('--end', default='2026-12-01')
    parser.add_argument('--project', help='Authorized Google Cloud query project; never a credential value.')
    parser.add_argument('--max-bytes-billed', type=int, default=0, help='Explicitly authorized scan cap; default refuses all positive scan estimates.')
    args = parser.parse_args()
    started = time.perf_counter()
    safe_args = list(sys.argv[1:])
    if '--local-source' in safe_args:
        safe_args[safe_args.index('--local-source')+1] = '<local-source>'
    execution = {'command': 'python -m scripts.prepare_data ' + ' '.join(safe_args),
                 'started_at_utc': now(), 'dataset_id': args.dataset, 'exit_code': 0}
    try:
        if args.dataset == 'uci':
            _, quality = prepare_uci(args.expected_sha256, excel_engine=args.excel_engine)
            execution['outcome'] = 'prepared'
            print(json.dumps({k: quality[k] for k in ['raw_lines', 'canonical_lines', 'orders', 'anonymous_orders', 'customers', 'products']}, indent=2))
        else:
            status = prepare_local_thelook(args.local_source, source_url=args.source_url,
                expected_sha256=args.expected_sha256) if args.local_source else prepare_thelook(
                args.start, args.end, project=args.project, max_bytes_billed=args.max_bytes_billed)
            execution['outcome'] = status['status']
            print(json.dumps(status, indent=2, default=str))
    except Exception as exc:
        execution.update({'exit_code': 1, 'outcome': 'failed', 'error_type': type(exc).__name__, 'reason': str(exc)})
        raise
    finally:
        execution.update({'runtime_seconds': time.perf_counter() - started, 'finished_at_utc': now()})
        json_write(ROOT / 'results' / args.dataset / 'execution_prepare.json', execution)


if __name__ == '__main__':
    main()
