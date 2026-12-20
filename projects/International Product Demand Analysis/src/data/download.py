"""Download the original two-worksheet UCI archive with recorded checksums."""
from __future__ import annotations

from pathlib import Path
import hashlib
import zipfile

import requests

from src.common import ROOT, checksum, json_write, now, settings


def acquire_uci(raw_dir: Path | None = None, expected_sha256: str | None = None) -> tuple[Path, dict]:
    raw_dir = Path(raw_dir or ROOT / 'data/raw/uci')
    raw_dir.mkdir(parents=True, exist_ok=True)
    archive = raw_dir / 'online_retail_ii.zip'
    source = settings()['datasets']['uci']
    expected_sha256 = expected_sha256 or source.get('sha256')
    if not archive.exists():
        partial = archive.with_suffix('.part')
        with requests.get(source['url'], stream=True, timeout=(30, 300)) as response:
            response.raise_for_status()
            with partial.open('wb') as stream:
                for block in response.iter_content(1024 * 1024):
                    stream.write(block)
        partial.replace(archive)
    actual = checksum(archive)
    if expected_sha256 is not None and actual.lower() != expected_sha256.lower():
        raise ValueError('UCI archive checksum differs from the requested snapshot.')
    with zipfile.ZipFile(archive) as container:
        if container.testzip() is not None:
            raise ValueError('UCI archive failed its CRC integrity check.')
        members = container.namelist()
        workbooks = [x for x in members if x.lower().endswith('.xlsx')]
        if len(workbooks) != 1:
            raise ValueError(f'Expected one original workbook; found {workbooks}')
        workbook = raw_dir / Path(workbooks[0]).name
        archived_workbook = container.read(workbooks[0])
        if not workbook.exists():
            workbook.write_bytes(archived_workbook)
        if checksum(workbook) != hashlib.sha256(archived_workbook).hexdigest():
            raise ValueError('Local workbook differs from the verified original archive member.')
    provenance = {
        'dataset_id': 'uci', 'source': 'https://archive.ics.uci.edu/dataset/502/online+retail+ii',
        'download_url': source['url'], 'retrieved_at_utc': now(),
        'license': source['license'], 'citation': 'Chen, D. (2012). Online Retail II. UCI Machine Learning Repository. DOI: 10.24432/C5CG6D.',
        'license_url': 'https://creativecommons.org/licenses/by/4.0/legalcode',
        'archive_sha256': actual, 'workbook_sha256': checksum(workbook),
        'archive_members': members, 'archive_bytes': archive.stat().st_size,
        'workbook_bytes': workbook.stat().st_size,
        'verification': 'SHA-256 recorded; ZIP CRC and extracted workbook verified against archive. Configured source SHA-256 is enforced when present.',
        'time_convention': 'UCI source timestamps are timezone-naive; retained without invented timezone conversion.',
        'is_fixture': False,
    }
    provenance_path = raw_dir / 'source.json'
    if provenance_path.exists():
        import json
        previous = json.loads(provenance_path.read_text(encoding='utf-8'))
        if previous.get('archive_sha256') != actual:
            raise ValueError('Local UCI source changed from its recorded checksum.')
        provenance['retrieved_at_utc'] = previous['retrieved_at_utc']
    json_write(provenance_path, provenance)
    return workbook, provenance
