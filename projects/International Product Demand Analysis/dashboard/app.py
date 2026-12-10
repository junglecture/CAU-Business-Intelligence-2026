"""International Product Demand Analysis: historical merchandising evidence."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st  # noqa: E402 -- Streamlit launches this file as a script.

from dashboard import views  # noqa: E402
from dashboard.navigation import MODULE_NAMES  # noqa: E402
from src.artifacts import ArtifactError, cache_signature, load_manifest, read_json, read_table  # noqa: E402
from src.common import digest, settings  # noqa: E402

MODULES = dict(zip(MODULE_NAMES,[views.executive,views.market_intelligence,views.assortment_planner,
    views.collective,views.relationships,views.evaluation,views.quality],strict=True))


@st.cache_data(show_spinner=False)
def verified_manifest(directory: str, artifact_signature: tuple, expected_config: str):
    return load_manifest(Path(directory), expected_config=expected_config)


@st.cache_data(show_spinner=False)
def cached_table(directory: str, name: str, artifact_checksum: str, manifest: dict):
    return read_table(Path(directory), name, manifest)


class Evidence:
    def __init__(self, directory: Path, manifest: dict):
        self.directory = directory
        self.manifest = manifest

    def table(self, name):
        import pandas as pd
        entry = self.manifest['files'].get(name)
        if not entry:
            frame=pd.DataFrame()
            frame.attrs['availability']='missing_artifact'
            return frame
        return cached_table(str(self.directory), name, entry['sha256'], self.manifest)

    def json(self, name):
        return read_json(self.directory, name, self.manifest)


def main():
    st.set_page_config(page_title='International Product Demand Analysis', page_icon='🌐', layout='wide', initial_sidebar_state='expanded')
    st.markdown('''<style>
        .stApp {background-color:#f8fafc;}
        [data-testid="stSidebar"] {background-color:#edf2f8;}
        h1,h2,h3 {color:#16324f;}
        [data-testid="stMetric"] {background:white;padding:1rem;border-radius:10px;border:1px solid #e1e7ef;}
        .block-container {padding-top:2rem;max-width:1500px;}
        </style>''', unsafe_allow_html=True)
    st.title('International Product Demand Analysis')
    st.caption('Business Intelligence · Chung-Ang University · Historical assortment decision support')
    st.sidebar.header('Decision workspace')
    requested_dataset = st.query_params.get('dataset', 'uci')
    dataset_options = ['uci', 'thelook']
    dataset = st.sidebar.selectbox('Dataset', dataset_options, index=dataset_options.index(requested_dataset) if requested_dataset in dataset_options else 0, format_func=lambda value: 'UCI Online Retail II' if value == 'uci' else 'TheLook eCommerce (synthetic)', key='dataset')
    results_root = Path(os.environ.get('IPDA_RESULTS_DIR', PROJECT_ROOT / 'results'))
    directory = results_root / dataset
    module_options = list(MODULES)
    requested_module = st.query_params.get('module', 'Assortment planner')
    module = st.sidebar.radio('Module', module_options, index=module_options.index(requested_module) if requested_module in MODULES else 2, key='module')
    manifest_path = directory / 'manifest.json'
    if not manifest_path.exists():
        st.warning(f'{"UCI" if dataset == "uci" else "TheLook"} analytical artifacts are unavailable.')
        status = directory / 'access_status.json'
        if status.exists():
            st.json(json.loads(status.read_text(encoding='utf-8')))
        st.info('Prepare the dataset, run chronological analysis, and publish the matching dashboard artifact manifest. Setup commands are in the project README.')
        return
    try:
        manifest = verified_manifest(str(directory), cache_signature(directory), digest(settings()))
        data = Evidence(directory, manifest)
        origin_options = [row['origin_id'] for row in manifest['origins']]
        if not origin_options:
            st.warning('The dataset has no supported chronological evaluation origins.')
            return
        requested_origin = st.query_params.get('origin', origin_options[-1])
        origin = st.sidebar.selectbox('Historical campaign origin', origin_options, index=origin_options.index(requested_origin) if requested_origin in origin_options else len(origin_options) - 1, key='origin')
        rankings = data.table('recommendations')
        market_source = views.subset(rankings, origin_id=origin)
        if market_source.empty:
            market_source = data.table('market_profiles')
        markets = sorted(market_source['country'].dropna().unique()) if 'country' in market_source else []
        markets = [market for market in markets if str(market).upper() not in ('GLOBAL', 'ALL', 'POOLED')]
        if not markets:
            st.warning('No historically observed markets are available for this origin.')
            return
        requested_market = st.query_params.get('country')
        default_market = requested_market if requested_market in markets else ('Germany' if 'Germany' in markets else markets[0])
        country = st.sidebar.selectbox('Target market', markets, index=markets.index(default_market), key='country')
        origin_info = next(row for row in manifest['origins'] if row['origin_id'] == origin)
        st.sidebar.caption(f"History before {origin_info.get('test_start', 'the campaign cutoff')}. Rankings stay fixed throughout the test period.")
        st.sidebar.divider()
        st.sidebar.caption('Order hit rate measures representation of observed baskets. Recommendations do not establish additional sales or inventory availability.')
        MODULES[module](data, origin, country, manifest)
    except (ArtifactError, ValueError, KeyError, OSError) as exc:
        st.error(f'Analytical evidence is unavailable or incompatible: {exc}')
        st.info('Regenerate and publish a consistent artifact set before using this result.')


if __name__ == '__main__':
    main()
