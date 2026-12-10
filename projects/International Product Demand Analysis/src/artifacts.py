"""Integrity-checked, versioned aggregate artifacts for the BI application.

The dashboard reads these files only. Model fitting and customer-level data do
not belong in the application process.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.common import ROOT, checksum, digest, json_write, now, origins as configured_origins, settings

SCHEMA_VERSION = 1
IDENTITIES = ('dataset_id', 'origin_id', 'catalog_id', 'config_id')


def pipeline_identity():
    return digest({p.relative_to(ROOT).as_posix():checksum(p)
                   for p in sorted((ROOT/'src').rglob('*.py'))})


class ArtifactError(ValueError):
    """An artifact is unavailable, incompatible, or has changed since publication."""


def _safe_file(directory: Path, relative: str) -> Path:
    directory = Path(directory).resolve()
    path = (directory / relative).resolve()
    if path == directory or directory not in path.parents:
        raise ArtifactError('Artifact path must stay within its dataset directory.')
    return path


def _frame_identity(df: pd.DataFrame, manifest: dict, name: str):
    for field in ('dataset_id', 'config_id'):
        if field in df and len(df):
            values = set(df[field].dropna().astype(str))
            expected = str(manifest[field])
            if values and values != {expected}:
                raise ArtifactError(f'{name}: {field} does not match the manifest.')
    if 'origin_id' in df:
        allowed = {str(item['origin_id']) for item in manifest.get('origins', [])}
        values = set(df['origin_id'].dropna().astype(str)) - {'POOLED', 'pooled', 'ALL', 'all'}
        if allowed and not values.issubset(allowed):
            raise ArtifactError(f'{name}: unknown origin_id.')
    if name.removesuffix('.parquet') == 'recommendations' and len(df):
        required = {'dataset_id', 'country', 'method', 'product_id', 'product_name', 'rank', 'score', 'historical_support', 'origin_id', 'fit_cutoff', 'catalog_id', 'requested_k', 'actual_method', 'fallback_reason', 'config_id'}
        if not required.issubset(df):
            raise ArtifactError('The recommendation artifact is missing required evidence columns.')
        context = ['origin_id', 'country', 'method']
        if df.duplicated(context + ['rank']).any() or df.duplicated(context + ['product_id']).any():
            raise ArtifactError('Recommendation rankings contain duplicate ranks or products.')
        if not df['rank'].between(1, 50).all():
            raise ArtifactError('Recommendation ranks must be between 1 and 50.')
        for field in ['catalog_id', 'config_id', 'fit_cutoff']:
            if (df.groupby(context, dropna=False)[field].nunique(dropna=False) != 1).any():
                raise ArtifactError(f'Recommendation contexts contain mixed {field} values.')


def cache_signature(directory: Path) -> tuple:
    """Invalidate application caches whenever a published file changes on disk."""
    directory = Path(directory).resolve()
    path = directory / 'manifest.json'
    try:
        manifest = json.loads(path.read_text(encoding='utf-8'))
        signatures = []
        for name, entry in sorted(manifest.get('files', {}).items()):
            artifact = _safe_file(directory, entry['path'])
            stat = artifact.stat()
            signatures.append((name, stat.st_size, stat.st_mtime_ns))
        return checksum(path), tuple(signatures)
    except (ValueError, OSError, KeyError) as exc:
        raise ArtifactError('The published artifact set is missing or unreadable.') from exc


def build_manifest(
    directory: Path,
    source_checksum: str | None = None,
    origins: list[dict] | None = None,
    fixture: bool = False,
    config_id: str | None = None,
) -> dict:
    """Index public aggregate Parquet/JSON files after a completed pipeline run.

    Files in subdirectories, model caches, and private order records are never
    included. JSON sources are recorded by checksum; tables also record columns,
    dtypes and row counts. Existing manifests are replaced only after validation.
    """
    directory = Path(directory).resolve()
    if not directory.is_dir():
        raise ArtifactError(f'Artifact directory is missing: {directory.name}.')
    dataset = directory.name
    if fixture and dataset in ('uci', 'thelook'):
        raise ArtifactError('Fixtures cannot be published in a real dataset directory.')
    if source_checksum is None:
        canonical = ROOT / 'data' / 'processed' / f'{dataset}.parquet'
        if canonical.exists():
            source_checksum = checksum(canonical)
        else:
            provenance = directory / 'provenance.json'
            info = json.loads(provenance.read_text(encoding='utf-8')) if provenance.exists() else {}
            source_checksum = info.get('canonical_sha256') or info.get('sha256') or info.get('source_checksum')
    if not source_checksum:
        raise ArtifactError('A source snapshot checksum is required to publish artifacts.')
    if origins is None:
        try:
            origins = configured_origins(dataset)
        except KeyError:
            origins = []
    manifest = {
        'schema_version': SCHEMA_VERSION,
        'dataset_id': dataset,
        'config_id': config_id or digest(settings()),
        'source_checksum': source_checksum,
        'fixture': bool(fixture),
        'generated_at': now(),
        'pipeline_version': 2,
        'pipeline_fingerprint': pipeline_identity(),
        'origins': origins,
        'files': {},
    }
    for path in sorted(directory.iterdir()):
        if path.name == 'manifest.json' or path.suffix not in ('.parquet', '.json'):
            continue
        entry = {'path': path.name, 'sha256': checksum(path), 'bytes': path.stat().st_size}
        if path.suffix == '.parquet':
            frame = pd.read_parquet(path)
            _frame_identity(frame, manifest, path.name)
            if any(column in frame.columns for column in ('customer_id', 'order_id')):
                raise ArtifactError(f'{path.name}: customer and order identifiers belong in private artifacts.')
            entry.update(rows=len(frame), columns=list(frame.columns), dtypes={str(c): str(t) for c, t in frame.dtypes.items()})
        manifest['files'][path.stem] = entry
    if not manifest['files']:
        raise ArtifactError('No public analytical artifacts are available.')
    json_write(directory / 'manifest.json', manifest)
    return manifest


def load_manifest(
    directory: Path,
    allow_fixture: bool = False,
    expected_dataset: str | None = None,
    expected_config: str | None = None,
) -> dict:
    """Verify the entire artifact set before making any results visible."""
    directory = Path(directory).resolve()
    path = directory / 'manifest.json'
    if not path.exists():
        raise ArtifactError('Analytical artifacts are not available. Run the documented pipeline and artifact build command.')
    try:
        manifest = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc:
        raise ArtifactError('The artifact manifest is unreadable.') from exc
    required = {'schema_version', 'dataset_id', 'config_id', 'source_checksum', 'fixture', 'origins', 'files'}
    if not required.issubset(manifest) or manifest['schema_version'] != SCHEMA_VERSION:
        raise ArtifactError('Unsupported or incomplete artifact manifest.')
    if manifest['fixture'] and not allow_fixture:
        raise ArtifactError('Fixture results cannot be displayed as research findings.')
    if manifest['dataset_id'] != (expected_dataset or directory.name):
        raise ArtifactError('The dataset directory and manifest do not match.')
    if expected_config and manifest['config_id'] != expected_config:
        raise ArtifactError('Artifacts were generated with a different configuration.')
    if not manifest['source_checksum']:
        raise ArtifactError('The source snapshot checksum is missing.')
    if manifest.get('pipeline_fingerprint') != pipeline_identity():
        raise ArtifactError('Analytical implementation changed; regenerate and publish the current pipeline artifacts.')
    for name, entry in manifest['files'].items():
        artifact = _safe_file(directory, entry['path'])
        if not artifact.is_file():
            raise ArtifactError(f'The {name} artifact is missing.')
        if checksum(artifact) != entry['sha256']:
            raise ArtifactError(f'The {name} artifact changed after publication. Rebuild the matching artifact set.')
        if artifact.suffix == '.parquet':
            frame = pd.read_parquet(artifact)
            if len(frame) != entry.get('rows') or list(frame.columns) != entry.get('columns'):
                raise ArtifactError(f'The {name} artifact schema or row count does not match its manifest.')
            if {str(c): str(t) for c, t in frame.dtypes.items()} != entry.get('dtypes'):
                raise ArtifactError(f'The {name} artifact data types do not match its manifest.')
            _frame_identity(frame, manifest, name)
    return manifest


def read_table(directory: Path, name: str, manifest: dict | None = None) -> pd.DataFrame:
    manifest = manifest or load_manifest(directory)
    entry = manifest['files'].get(name.removesuffix('.parquet'))
    if entry is None:
        return pd.DataFrame()
    path = _safe_file(Path(directory), entry['path'])
    if path.suffix != '.parquet':
        raise ArtifactError(f'{name} is not a table.')
    if checksum(path) != entry['sha256']:
        raise ArtifactError(f'The {name} table changed while the application was open.')
    frame = pd.read_parquet(path)
    _frame_identity(frame, manifest, name)
    return frame


def read_json(directory: Path, name: str, manifest: dict | None = None) -> dict:
    manifest = manifest or load_manifest(directory)
    entry = manifest['files'].get(name.removesuffix('.json'))
    if entry is None:
        return {}
    path = _safe_file(Path(directory), entry['path'])
    if path.suffix != '.json' or checksum(path) != entry['sha256']:
        raise ArtifactError(f'The {name} evidence file is incompatible or has changed.')
    return json.loads(path.read_text(encoding='utf-8'))


def assert_compatible(left: pd.DataFrame, right: pd.DataFrame, fields=IDENTITIES):
    """Require matching identities before joining two nonempty evidence contexts."""
    if left.empty or right.empty:
        return
    for field in fields:
        if field not in left or field not in right:
            raise ArtifactError(f'Cannot join evidence without {field}.')
        if set(left[field].dropna().astype(str)) != set(right[field].dropna().astype(str)):
            raise ArtifactError(f'Cannot join evidence from different {field} values.')


def assortment_csv(frame: pd.DataFrame) -> bytes:
    """Export the exact visible ranking, preserving its analytical metadata."""
    if any(column in frame for column in ('customer_id', 'order_id')):
        raise ArtifactError('Customer and order identifiers cannot be exported.')
    return frame.to_csv(index=False, lineterminator='\n').encode('utf-8-sig')
