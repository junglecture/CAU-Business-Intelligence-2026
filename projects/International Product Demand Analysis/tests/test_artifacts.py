"""Publication integrity and export correctness on small, isolated fixtures."""
import io
import json

import pandas as pd
import pytest

from src.artifacts import (
    ArtifactError,
    assert_compatible,
    assortment_csv,
    build_manifest,
    cache_signature,
    load_manifest,
    read_json,
    read_table,
)
from src.common import checksum, json_write


@pytest.fixture
def published(tmp_path):
    directory = tmp_path / 'test_fixture'
    directory.mkdir()
    pd.DataFrame({'dataset_id': ['test_fixture'], 'origin_id': ['T-1'], 'config_id': ['test-config'], 'product_id': ['A'], 'score': [0.5]}).to_parquet(directory / 'ranking.parquet', index=False)
    json_write(directory / 'provenance.json', {'source': 'isolated test fixture'})
    build_manifest(directory, source_checksum='test-checksum', origins=[{'origin_id': 'T-1'}], fixture=True, config_id='test-config')
    return directory


def test_manifest_round_trip_and_schema(published):
    manifest = load_manifest(published, allow_fixture=True)
    assert manifest['files']['ranking']['rows'] == 1
    assert manifest['files']['ranking']['columns'] == ['dataset_id', 'origin_id', 'config_id', 'product_id', 'score']
    assert read_table(published, 'ranking', manifest).iloc[0]['score'] == 0.5
    assert read_json(published, 'provenance', manifest)['source'] == 'isolated test fixture'
    assert read_table(published, 'not_available', manifest).empty


def test_fixtures_rejected_in_business_app(published):
    with pytest.raises(ArtifactError, match='Fixture results'):
        load_manifest(published)


def test_fixtures_cannot_publish_as_uci(tmp_path):
    directory = tmp_path / 'uci'
    directory.mkdir()
    with pytest.raises(ArtifactError, match='real dataset directory'):
        build_manifest(directory, source_checksum='x', fixture=True)


@pytest.mark.parametrize('field,value,message', [
    ('schema_version', 999, 'Unsupported'),
    ('dataset_id', 'another_dataset', 'do not match'),
    ('source_checksum', '', 'checksum is missing'),
])
def test_manifest_metadata_rejected(published, field, value, message):
    path = published / 'manifest.json'
    manifest = json.loads(path.read_text())
    manifest[field] = value
    json_write(path, manifest)
    with pytest.raises(ArtifactError, match=message):
        load_manifest(published, allow_fixture=True)


def test_changed_file_rejected(published):
    before = cache_signature(published)
    (published / 'provenance.json').write_text('{"tampered": true}')
    assert cache_signature(published) != before
    with pytest.raises(ArtifactError, match='changed after publication'):
        load_manifest(published, allow_fixture=True)


def test_missing_file_rejected(published):
    (published / 'ranking.parquet').unlink()
    with pytest.raises(ArtifactError, match='artifact is missing'):
        load_manifest(published, allow_fixture=True)


def test_changed_schema_rejected_even_if_hash_updated(published):
    path = published / 'ranking.parquet'
    pd.DataFrame({'different': [1]}).to_parquet(path, index=False)
    manifest_path = published / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    manifest['files']['ranking']['sha256'] = checksum(path)
    json_write(manifest_path, manifest)
    with pytest.raises(ArtifactError, match='schema or row count'):
        load_manifest(published, allow_fixture=True)


def test_wrong_configuration_rejected(published):
    with pytest.raises(ArtifactError, match='different configuration'):
        load_manifest(published, allow_fixture=True, expected_config='unrelated')


def test_path_escape_rejected(published):
    path = published / 'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['files']['ranking']['path'] = '../../outside.parquet'
    json_write(path, manifest)
    with pytest.raises(ArtifactError, match='stay within'):
        load_manifest(published, allow_fixture=True)


@pytest.mark.parametrize('field,value', [('dataset_id', 'thelook'), ('origin_id', 'T-2'), ('catalog_id', 'different-catalog'), ('config_id', 'different-config')])
def test_join_identity_rejected(field, value):
    identity = {'dataset_id': 'uci', 'origin_id': 'T-1', 'catalog_id': 'catalog-1', 'config_id': 'config-1'}
    left = pd.DataFrame([identity])
    right = pd.DataFrame([{**identity, field: value}])
    with pytest.raises(ArtifactError, match=field):
        assert_compatible(left, right)


def test_identifiers_cannot_publish(tmp_path):
    directory = tmp_path / 'test_fixture'
    directory.mkdir()
    pd.DataFrame({'customer_id': ['12345']}).to_parquet(directory / 'customers.parquet', index=False)
    with pytest.raises(ArtifactError, match='private artifacts'):
        build_manifest(directory, source_checksum='fixture', fixture=True)


def test_csv_exact_ranking_unicode_and_metadata():
    frame = pd.DataFrame({'rank': [1, 2], 'product_id': ['A', 'B'], 'product_name': ['선물', 'A, quoted name'], 'score': [0.75, 0.5], 'origin_id': ['T-1', 'T-1']})
    exported = assortment_csv(frame)
    restored = pd.read_csv(io.BytesIO(exported), encoding='utf-8-sig')
    assert restored.to_dict('list') == frame.to_dict('list')
    with pytest.raises(ArtifactError, match='cannot be exported'):
        assortment_csv(pd.DataFrame({'customer_id': ['private']}))
