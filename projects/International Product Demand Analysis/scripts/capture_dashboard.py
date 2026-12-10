"""Capture actual dashboard screenshots using an installed Chromium browser.

Start Streamlit first. Screenshots come from the running application and carry
the selected module/market/origin in capture_metadata.json. No mockup is used.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import urlencode

import requests
import numpy as np
import pandas as pd
from tornado.websocket import websocket_connect

from dashboard.navigation import MODULE_NAMES as MODULES
from src.common import ROOT, checksum, json_write, now


def find_browser(explicit=None):
    candidates = [explicit, shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser'), shutil.which('msedge')]
    if os.name == 'nt':
        for base in [os.environ.get('PROGRAMFILES', ''), os.environ.get('PROGRAMFILES(X86)', ''), os.environ.get('LOCALAPPDATA', '')]:
            candidates.extend([str(Path(base) / 'Google/Chrome/Application/chrome.exe'), str(Path(base) / 'Microsoft/Edge/Application/msedge.exe')])
    return next((path for path in candidates if path and Path(path).is_file()), None)


async def captures(args, browser):
    profile = ROOT / 'results/private/capture-browser-profile'
    profile.mkdir(parents=True, exist_ok=True)
    command = [browser, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--remote-allow-origins=*', f'--remote-debugging-port={args.debug_port}', f'--user-data-dir={profile}', '--window-size=1600,1100', 'about:blank']
    process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    connection = None
    try:
        targets = None
        for _ in range(100):
            try:
                targets = requests.get(f'http://127.0.0.1:{args.debug_port}/json', timeout=2).json()
                if targets:
                    break
            except requests.RequestException:
                await asyncio.sleep(0.1)
        if not targets:
            raise RuntimeError('The Chromium debugging endpoint did not become ready.')
        connection = await websocket_connect(targets[0]['webSocketDebuggerUrl'])
        next_id = 0

        async def cdp(method, params=None):
            nonlocal next_id
            next_id += 1
            request_id = next_id
            await connection.write_message(json.dumps({'id': request_id, 'method': method, 'params': params or {}}))
            while True:
                raw = await connection.read_message()
                if raw is None:
                    raise RuntimeError('The browser disconnected during screenshot capture.')
                message = json.loads(raw)
                if message.get('id') == request_id:
                    if 'error' in message:
                        raise RuntimeError(message['error'])
                    return message.get('result', {})

        await cdp('Page.enable')
        await cdp('Emulation.setDeviceMetricsOverride', {'width': 1600, 'height': 1100, 'deviceScaleFactor': 1, 'mobile': False})
        output = (ROOT/args.output_dir).resolve()
        if ROOT.resolve() not in output.parents:
            raise ValueError('Capture output must remain within the project directory.')
        output.mkdir(parents=True, exist_ok=True)
        modules = [args.module] if args.module else list(MODULES)
        records = []
        for index, module in enumerate(modules, start=1):
            parameters = {'dataset': args.dataset, 'origin': args.origin, 'country': args.country, 'module': module,'strategy':args.strategy}
            if args.anchor:
                parameters['anchor'] = args.anchor
            query = urlencode(parameters)
            url = f'{args.url.rstrip("/")}/?{query}'
            await cdp('Page.navigate', {'url': url})
            start = time.monotonic()
            stable = 0
            while time.monotonic() - start < 90:
                expression = '''(() => {
                    const heading = Array.from(document.querySelectorAll('h2')).some(node => node.innerText.trim() === ''' + json.dumps(module) + ''');
                    const busy = Array.from(document.querySelectorAll('[data-testid="stStatusWidget"]')).some(node => /running|rerunning/i.test(node.innerText));
                    const table = document.querySelector('[data-testid="stDataFrame"]');
                    const placeholder = document.querySelector('[data-testid="stSkeleton"]');
                    const plotReady = ''' + ('!!document.querySelector(".js-plotly-plot .main-svg")' if module == 'Strategy evaluation' else 'true') + ''';
                    return heading && !busy && !!table && !placeholder && plotReady;
                })()'''
                result = await cdp('Runtime.evaluate', {'expression': expression, 'returnByValue': True})
                if result.get('result', {}).get('value'):
                    stable += 1
                    if stable >= 4:
                        break
                else:
                    stable = 0
                await asyncio.sleep(0.5)
            else:
                raise RuntimeError(f'The dashboard did not finish loading {module}.')
            result = await cdp('Runtime.evaluate', {'expression': 'document.body.innerText', 'returnByValue': True})
            visible_text = result.get('result', {}).get('value', '')
            if 'Analytical evidence is unavailable or incompatible' in visible_text:
                raise RuntimeError(f'{module} has incompatible analytical evidence.')
            screenshot = await cdp('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            slug = module.lower().replace(' ', '_')
            path = output / f'{index:02d}_{args.dataset}_{args.origin}_{args.country.replace(" ", "_")}_{slug}.png'
            path.write_bytes(base64.b64decode(screenshot['data']))
            records.append({'file': path.relative_to(ROOT).as_posix(), 'sha256':checksum(path),
                'source_recommendations_sha256':checksum(ROOT/'results'/args.dataset/'recommendations.parquet'),
                'source_revised_recommendations_sha256':checksum(ROOT/'results'/args.dataset/'revision_recommendations.parquet'),
                'strategy':args.strategy,
                'module': module, 'dataset_id': args.dataset, 'origin_id': args.origin, 'country': args.country,
                'anchor': args.anchor, 'url': url, 'captured_at': now()})
            print(f'Captured {module}: {path.name}', flush=True)
            if args.verify_export and module == 'Assortment planner':
                download_dir = ROOT / 'results/private/browser-exports' / str(time.time_ns())
                download_dir.mkdir(parents=True, exist_ok=True)
                await cdp('Browser.setDownloadBehavior', {'behavior': 'allow', 'downloadPath': str(download_dir)})
                await cdp('Runtime.evaluate', {'expression': 'document.querySelector("[data-testid=stDownloadButton] button").click()'})
                downloaded = []
                for _ in range(100):
                    downloaded = list(download_dir.glob('*.csv'))
                    if downloaded:
                        break
                    await asyncio.sleep(0.1)
                if not downloaded:
                    raise RuntimeError('The browser did not download the displayed assortment CSV.')
                actual = pd.read_csv(downloaded[0], dtype={'product_id': str})
                source_path = ROOT / 'results' / args.dataset / ('revision_recommendations.parquet' if args.strategy.startswith('policy_') else 'recommendations.parquet')
                source = pd.read_parquet(source_path)
                source = source[(source['origin_id'] == args.origin) & (source['country'] == args.country) & (source['method'] == args.strategy)].sort_values('rank').head(10)
                if actual['product_id'].tolist() != source['product_id'].astype(str).tolist() or not np.allclose(actual['score'], source['score'], rtol=1e-12, atol=1e-12):
                    raise RuntimeError('The displayed assortment CSV differs from its source artifact.')
                if actual['requested_k'].unique().tolist() != [10] or actual['origin_id'].unique().tolist() != [args.origin]:
                    raise RuntimeError('The displayed assortment CSV has inconsistent context metadata.')
                if actual['actual_k'].unique().tolist()!=[len(actual)]:
                    raise RuntimeError('The displayed assortment CSV has inconsistent actual-list-size metadata.')
                json_write(output / f'export_verification_{args.dataset}_{args.country.replace(" ", "_")}.json', {
                    'verified_at': now(), 'status': 'passed', 'method': args.strategy, 'dataset_id': args.dataset,
                    'origin_id': args.origin, 'country': args.country, 'k': 10, 'rows': len(actual),
                    'download_sha256': checksum(downloaded[0]), 'source_sha256': checksum(source_path),
                    'product_ids': actual['product_id'].tolist(), 'score_comparison': 'Absolute and relative tolerance 1e-12',
                    'verification': 'Actual browser download button CSV checked against the saved historical recommendation artifact.',
                })
                print(f'Verified actual browser CSV export: {len(actual)} products.', flush=True)
        metadata_path = output / 'capture_metadata.json'
        previous = json.loads(metadata_path.read_text(encoding='utf-8')).get('captures', []) if metadata_path.exists() else []
        written = {record['file'] for record in records}
        records = [record for record in previous if record['file'] not in written] + records
        json_write(metadata_path, {'browser': Path(browser).name, 'viewport': {'width': 1600, 'height': 1100}, 'captures': records})
    finally:
        if connection:
            connection.close()
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8501')
    parser.add_argument('--dataset', choices=['uci', 'thelook'], default='uci')
    parser.add_argument('--origin', default='UCI-3')
    parser.add_argument('--country', default='Germany')
    parser.add_argument('--anchor', help='A historical anchor product for the product relationship view.')
    parser.add_argument('--strategy',default='policy_shrinkage',help='Saved assortment method to display and verify.')
    parser.add_argument('--output-dir',default='report/screenshots',help='Project-local capture destination.')
    parser.add_argument('--module', choices=list(MODULES))
    parser.add_argument('--browser', help='Path to an installed Chromium browser.')
    parser.add_argument('--debug-port', type=int, default=9333)
    parser.add_argument('--verify-export', action='store_true', help='Download the displayed planner CSV in Chromium and verify it against the source artifact.')
    args = parser.parse_args()
    if args.verify_export and args.module not in (None, 'Assortment planner'):
        parser.error('--verify-export requires the assortment planner module.')
    browser = find_browser(args.browser)
    if not browser:
        parser.error('Install Chromium/Chrome/Edge or supply --browser. Manual screenshots can be recorded using the demo script.')
    asyncio.run(captures(args, browser))


if __name__ == '__main__':
    main()
