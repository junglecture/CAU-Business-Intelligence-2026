"""Generate research materials from verified aggregate artifacts.

Run only after building the artifact manifest. No fixture or missing primary
evaluation can produce a report. Notebook outputs are executed, not fabricated.
"""
from __future__ import annotations

import argparse
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
import numpy as np
import pandas as pd

from src.artifacts import load_manifest, read_table
from src.common import ROOT, checksum, json_write, now
from src.evaluation.metrics import aggregate_evaluation


def safe_read(directory, name, manifest=None):
    if not (directory / f'{name}.parquet').exists():
        return pd.DataFrame()
    return read_table(directory, name, manifest)


def json_read(directory, name):
    path = directory / f'{name}.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


def verified_video(dataset='uci'):
    folder=ROOT/'report' if dataset=='uci' else ROOT/'report'/dataset
    receipt=json_read(folder,'video_receipt')
    path=folder/'demo_walkthrough.mp4'
    if not (path.exists() and receipt.get('dataset_id')==dataset and receipt.get('sha256')==checksum(path)):
        return False
    sources=receipt.get('source_screenshots',[])
    if not sources:
        return False
    rankings=ROOT/'results'/dataset
    original=rankings/'recommendations.parquet'
    revised=rankings/'revision_recommendations.parquet'
    if not original.exists() or not revised.exists():
        return False
    original_sha,revised_sha=checksum(original),checksum(revised)
    for source in sources:
        screenshot=(ROOT/source.get('file','')).resolve()
        if (ROOT.resolve() not in screenshot.parents or not screenshot.is_file() or
            source.get('dataset_id')!=dataset or source.get('sha256')!=checksum(screenshot) or
            source.get('source_recommendations_sha256')!=original_sha or
            source.get('source_revised_recommendations_sha256')!=revised_sha):
            return False
    return True


def verified_notebooks(dataset):
    destination=ROOT/'notebooks' if dataset=='uci' else ROOT/'notebooks'/dataset
    expected=checksum(ROOT/'results'/dataset/'manifest.json')
    paths=list(destination.glob('*.ipynb'))
    if len(paths)!=4:
        return False
    for path in paths:
        notebook=nbformat.read(path,as_version=4)
        cells=[cell for cell in notebook.cells if cell.cell_type=='code']
        if notebook.metadata.get('manifest_sha256')!=expected or not cells:
            return False
        if any(cell.execution_count is None or any(output.output_type=='error' for output in cell.outputs) for cell in cells):
            return False
    return True


def primary_rows(evaluation):
    return evaluation[(evaluation.experiment_id == 'primary') &
                      (evaluation.partition == 'test') & (evaluation.k == 10) &
                      (evaluation.metric == 'hit_rate')].copy()


def primary_summary(evaluation):
    source = evaluation[(evaluation.experiment_id == 'primary') &
                        (evaluation.partition == 'test') & (evaluation.k == 10) &
                        (evaluation.metric == 'hit_rate') &
                        (evaluation.cohort_id.isin(['operational','AC','AD']))]
    return aggregate_evaluation(source)


def result_insights(evaluation, profiles, diagnostics, selection):
    if 'experiment_id' in selection:
        selection = selection[selection.experiment_id == 'primary']
    primary = primary_rows(evaluation)
    operational = primary[primary.cohort_id == 'operational']
    pivot = operational.pivot_table(index=['country', 'origin_id'], columns='method', values='value')
    global_rate = np.nan
    if 'global' in pivot:
        global_rate = float(pivot['global'].mean())
    local = pivot['local']-pivot['global'] if {'local', 'global'} <= set(pivot.columns) else pd.Series(dtype=float)
    details = {
        'country_origin_pairs': len(pivot), 'observed_markets': int(profiles.country.nunique()) if len(profiles) else 0,
        'origin_count': int(primary.origin_id.nunique()), 'global_country_origin_mean': global_rate,
        'positive_local_pairs': int((local > 1e-12).sum()), 'negative_local_pairs': int((local < -1e-12).sum()),
        'defined_local_pairs': int(local.notna().sum()),
        'policy_frequencies': selection.selected_method.value_counts().to_dict() if len(selection) else {},
    }
    if len(local.dropna()):
        details['largest_local_gain'] = {'country': str(local.idxmax()[0]), 'origin_id': str(local.idxmax()[1]),
                                       'gain_pp': float(local.max()*100)}
        details['smallest_local_gain'] = {'country': str(local.idxmin()[0]), 'origin_id': str(local.idxmin()[1]),
                                        'gain_pp': float(local.min()*100)}
    if len(diagnostics) and 'selected' in diagnostics:
        selected = diagnostics[diagnostics.selected.fillna(False).astype(bool)]
        details['community_selected_fits'] = len(selected)
        if len(selected):
            details['community_silhouette_min'] = float(selected.silhouette.min())
            details['community_silhouette_max'] = float(selected.silhouette.max())
            if 'stability_ari_mean' in selected:
                details['community_mean_ari_min'] = float(selected.stability_ari_mean.min())
    return details


def figure_primary(evaluation, output):
    agg = primary_summary(evaluation)
    plot = agg[(agg.aggregation == 'pooled_country_macro') & (agg.cohort_id == 'operational')]
    order = ['global', 'local', 'hybrid', 'behavioral', 'policy']
    plot = plot.set_index('method').reindex([x for x in order if x in set(plot.method)]).dropna(subset=['value'])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(plot.index[::-1], 100*plot.value[::-1], color='#217C90')
    ax.set_xlabel('Pooled country-macro Order Hit Rate@10 (%)')
    ax.set_title('Historical assortment representation: operational cohort')
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(output / 'primary_comparison.png', dpi=160)
    plt.close(fig)


def figure_country(evaluation, output):
    primary = primary_rows(evaluation)
    rows = primary[primary.cohort_id == 'AC']
    if rows.empty:
        rows = primary[primary.cohort_id == 'operational']
    pooled = rows.groupby(['country', 'method'])[['numerator', 'denominator']].sum()
    pooled['value'] = pooled.numerator / pooled.denominator.replace(0, np.nan)
    p = pooled.value.unstack('method')
    if not {'global', 'local'} <= set(p.columns):
        return
    gain = ((p.local-p['global'])*100).dropna().sort_values()
    fig, ax = plt.subplots(figsize=(10, max(5, len(gain)*.25)))
    ax.barh(gain.index, gain, color=np.where(gain >= 0, '#217C90', '#C2674D'))
    ax.axvline(0, color='#334155', linewidth=.7)
    ax.set_xlabel('Local minus global hit rate (percentage points)')
    ax.set_title('Localization differs across observed markets')
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(output / 'localization_by_market.png', dpi=160)
    plt.close(fig)


def figure_descriptive(monthly, profiles, output):
    if len(monthly):
        series = monthly.groupby('month').orders.sum()
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(pd.to_datetime(series.index), series, marker='o', color='#217C90')
        ax.set_ylabel('Valid positive purchase orders')
        ax.set_title('Observed purchasing over time; final month is incomplete')
        fig.autofmt_xdate()
        fig.tight_layout()
        fig.savefig(output / 'monthly_orders.png', dpi=160)
        plt.close(fig)
    if len(profiles):
        p = profiles.nlargest(10, 'orders').sort_values('orders')
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.barh(p.country, p.orders, color='#217C90')
        ax.set_xlabel('Observed valid positive purchase orders')
        ax.set_title('Retailer coverage is uneven across markets')
        fig.tight_layout()
        fig.savefig(output / 'market_distribution.png', dpi=160)
        plt.close(fig)


def localization_conditions(tables):
    historical = tables['market_history']
    gains = tables['ranking_diagnostics']
    if historical.empty or gains.empty:
        return pd.DataFrame(), pd.DataFrame()
    historical = historical[historical.experiment_id == 'primary']
    gains = gains[(gains.experiment_id == 'primary') & (gains.method == 'local') & (gains.k == 10)]
    joined = historical.merge(gains[['origin_id', 'country', 'absolute_improvement_pp']],
                              on=['origin_id', 'country'], validate='one_to_one')
    features = ['historical_orders', 'identified_order_share', 'repeat_order_share',
                'product_concentration_hhi', 'local_global_overlap', 'top10_stability',
                'reference_similarity', 'max_neighbor_similarity']
    correlations = []
    for feature in features:
        if feature in joined:
            pair = joined[[feature, 'absolute_improvement_pp']].dropna()
            value = (pair[feature].corr(pair.absolute_improvement_pp, method='spearman')
                     if len(pair) > 2 and pair[feature].nunique() > 1 else np.nan)
            correlations.append({'historical_feature':feature,'spearman_with_local_gain':value,
                                 'country_origin_pairs':len(pair)})
    return joined, pd.DataFrame(correlations)


def figure_conditions(joined, output):
    if joined.empty:
        return
    fig, ax = plt.subplots(figsize=(10, 5))
    points = ax.scatter(joined.historical_orders, joined.absolute_improvement_pp,
                        c=joined.identified_order_share, cmap='viridis', edgecolors='white', linewidths=.5)
    ax.set_xscale('log')
    ax.axhline(0, color='#334155', linewidth=.7)
    ax.set_xlabel('Historical market orders (log scale; pre-cutoff)')
    ax.set_ylabel('Local minus global hit rate (percentage points)')
    ax.set_title('Exploratory conditions associated with localization benefit')
    fig.colorbar(points, ax=ax, label='Identified historical order share')
    fig.tight_layout()
    fig.savefig(output / 'localization_conditions.png', dpi=160)
    plt.close(fig)


def figure_history_gains(tables,output):
    summary=tables['history_gain_summary']
    if summary.empty:
        return
    latest=sorted(summary.origin_id.unique())[-1]
    selected=summary[(summary.origin_id==latest)&(summary.k==10)&(summary.metric=='hit_rate')]
    counts=tables['market_profiles'].sort_values(['orders','country'],ascending=[False,True])
    markets=[c for c in counts.country if c in set(selected.country)][:5]
    fig,axes=plt.subplots(1,len(markets),figsize=(4*len(markets),5),sharey=True,squeeze=False)
    for axis,country in zip(axes.ravel(),markets):
        context=selected[selected.country==country]
        for method in ('local','hybrid','policy'):
            rows=context[context.method==method].sort_values('n').dropna(subset=['mean_gain_pp'])
            if len(rows):
                axis.errorbar(rows.n,rows.mean_gain_pp,yerr=rows.std_gain_pp.fillna(0),marker='o',capsize=3,label=method)
        axis.axhline(0,color='#555555',linewidth=.8,linestyle='--')
        axis.set_title(country)
        axis.set_xscale('log')
        axis.set_xticks([50,100,200,500,1000],labels=['50','100','200','500','1000'],rotation=45)
        axis.set_xlabel('Retained complete local orders')
    axes.ravel()[0].set_ylabel('Gain over paired global baseline (percentage points)')
    axes.ravel()[-1].legend()
    fig.suptitle(f'{latest}: simulated information constraints; error bars show sampling-seed standard deviation')
    fig.tight_layout()
    fig.savefig(output/'history_gain.png',dpi=160)
    plt.close(fig)


def write_notebooks(directory, insights, execute=True):
    dataset = directory.name
    quality = json_read(directory, 'data_quality')
    summary = json_read(directory, 'global_summary')
    population_observation = (f"The processed population includes {summary.get('orders', 'unavailable'):,} orders in "
        f"{insights['observed_markets']} markets. Anonymous purchases contribute {summary.get('anonymous_orders', 0):,} orders; "
        'removing them would change the basket population used by demand and association analysis. ')
    if quality.get('canonical_lines') and 'valid_anonymous_lines_retained' in quality:
        population_observation += (f"They also account for {quality['valid_anonymous_lines_retained']/quality['canonical_lines']:.2%} "
            'of retained transaction lines, so line coverage and order coverage should be interpreted separately. ')
    population_observation += 'Missing identifiers restrict customer models without invalidating otherwise valid purchases.'
    setup = f'''from pathlib import Path
import sys
ROOT = next(path for path in [Path.cwd(), *Path.cwd().parents] if (path / 'src/common.py').is_file())
sys.path.insert(0, str(ROOT))
import json
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
from src.artifacts import load_manifest, read_table
from src.evaluation.metrics import aggregate_evaluation
directory = ROOT / 'results' / '{dataset}'
manifest = load_manifest(directory)
assert not manifest.get('fixture', False)
display({{'Python': sys.version.split()[0], 'pandas': pd.__version__, 'dataset_id': manifest['dataset_id']}})
def table(name):
    return read_table(directory, name, manifest)
'''
    definitions = {
        'data_exploration': (
            'Data quality and the observed retail population',
            'What does this retailer record, and which purchases remain after deterministic cleaning?',
            ["quality = json.loads((directory / 'data_quality.json').read_text(encoding='utf-8'))\ndisplay(pd.Series(quality, name='Observed value').to_frame())",
             "profiles = table('market_profiles')\ndisplay(profiles.sort_values('orders', ascending=False))",
             "monthly = table('monthly')\nmonthly.groupby('month').orders.sum().plot(figsize=(10, 4), title='Observed positive purchase orders; final month incomplete')\nplt.ylabel('Orders')\nplt.show()"],
            population_observation),
        'demand_analysis': (
            'International demand and market similarity',
            'Which locally supported products and purchasing patterns differ from the global aggregate?',
            ["products = table('product_demand')\ndisplay(products[products.highlight_lift].sort_values('local_demand_lift', ascending=False).head(30))",
             "similarity = table('market_similarity')\ndisplay(similarity)",
             "profiles = table('market_profiles')\nprofiles.nlargest(12, 'orders').set_index('country').orders.sort_values().plot.barh(figsize=(10, 5))\nplt.xlabel('Observed orders')\nplt.show()"],
            "The high-lift table requires five local supporting orders and displays its underlying counts. Uneven market coverage changes the meaning of the global aggregate. Cosine similarity describes observed purchasing patterns and should not be interpreted as cultural similarity."),
        'behavioral_analysis': (
            'Collective purchasing intelligence',
            'Are the historical customer communities supported and stable, and what relationships do they describe?',
            ["diagnostics = table('community_diagnostics')\ndisplay(diagnostics)",
             "composition = table('community_composition')\ndisplay(composition)",
             "characteristics = table('community_products')\ndisplay(characteristics)",
             "associations = table('associations')\ndisplay(associations.sort_values(['confidence', 'copurchase_count'], ascending=False).head(30))"],
            "Cluster feasibility, silhouette and seed stability must be read together. Market coverage weights determine how much community information can contribute; labeled hybrid fallbacks do not establish behavioral value. Directional co-purchase rules show observed associations, not customer influence or promotional uplift."),
        'evaluation_analysis': (
            'Chronological evaluation and merchandising decisions',
            'When does localization improve representation of later purchases, and what did validation select?',
            ["evaluation = table('evaluation')\nprimary = evaluation[(evaluation.experiment_id == 'primary') & (evaluation.partition == 'test') & (evaluation.k == 10) & (evaluation.metric == 'hit_rate')]\ndisplay(aggregate_evaluation(primary))",
             "selection = table('selection')\ndisplay(selection)\ndisplay(table('revision_summary'))\ndisplay(table('policy_decisions'))\ndisplay(table('budget_availability'))\ndisplay(table('audit_policy_contexts'))\ndisplay(table('audit_bootstrap_sensitivity'))",
             "uncertainty = table('uncertainty')\ndisplay(uncertainty)",
             "display(table('personalized_evaluation'))\ndisplay(table('association_evaluation'))\ndisplay(table('audit_gain_concentration'))\ndisplay(table('audit_catalog_diagnostics'))\ndisplay(table('audit_category_diagnostics'))",
             "robustness = table('robustness')\ncomparison = robustness[(robustness.k == 10) & (robustness.metric == 'hit_rate') & (robustness.cohort_id == 'operational')]\ndisplay(aggregate_evaluation(comparison))\ndisplay(table('volume_sensitivity'))",
             "gains = table('history_gain_summary')\nlatest = sorted(gains.origin_id.unique())[-1]\nmarket = table('market_profiles').sort_values('orders', ascending=False).country.iloc[0]\nchosen = gains[(gains.origin_id == latest) & (gains.country == market) & (gains.k == 10) & (gains.metric == 'hit_rate') & gains.method.isin(['local', 'hybrid', 'policy'])]\ndisplay(chosen)\nmeans = chosen.pivot(index='n', columns='method', values='mean_gain_pp')\nerrors = chosen.pivot(index='n', columns='method', values='std_gain_pp').fillna(0)\nmeans.plot(yerr=errors, marker='o', figsize=(10, 5), title=f'{latest}: simulated information constraints in {market}')\nplt.axhline(0, color='black', linewidth=.8)\nplt.xlabel('Retained complete local orders')\nplt.ylabel('Gain over paired global baseline (percentage points)')\nplt.show()"],
            f"Local rankings improve over global in {insights['positive_local_pairs']} of {insights['defined_local_pairs']} defined operational country-origin pairs and underperform in {insights['negative_local_pairs']}. Common-cohort tables distinguish direct method evidence from fallbacks. Validation selected {insights['policy_frequencies']}; test results do not change those choices. Personalized and complementary-product tasks retain their own denominators.")}
    destination = ROOT / 'notebooks' if dataset=='uci' else ROOT/'notebooks'/dataset
    destination.mkdir(parents=True,exist_ok=True)
    for name, (title, question, codes, observation) in definitions.items():
        nb = nbformat.v4.new_notebook()
        nb.cells = [nbformat.v4.new_markdown_cell(f'# {title}\n\n{question}\n\nDataset `{dataset}`; results are historical and observational.'),
                    nbformat.v4.new_code_cell(setup)]
        nb.cells.extend(nbformat.v4.new_code_cell(code) for code in codes)
        nb.metadata.kernelspec = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
        nb.metadata.dataset_id=dataset
        nb.metadata.manifest_sha256=checksum(directory/'manifest.json')
        if execute:
            kernel = KernelManager(kernel_name='python3')
            kernel.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']
            NotebookClient(nb, km=kernel, timeout=300, kernel_name='python3',
                           resources={'metadata': {'path': str(destination)}}).execute()
            # Observations are appended only after all contributing cells execute successfully.
            nb.cells.append(nbformat.v4.new_markdown_cell('## Interpretation\n\n' + observation))
        (destination / f'{name}.ipynb').write_text(nbformat.writes(nb),encoding='utf-8',newline='\n')


def write_demo(directory, tables, insights, output):
    selection = safe_read(directory,'policy_decisions')
    if not selection.empty:
        selection=selection[selection.policy=='policy_shrinkage']
    else:
        selection=tables['selection']
    if 'experiment_id' in selection:
        selection = selection[selection.experiment_id == 'primary']
    latest = sorted(selection.origin_id.unique())[-1]
    current = selection[selection.origin_id == latest]
    localized = current[current.selected_method != 'global']
    global_choice = current[current.selected_method == 'global']
    profiles = tables['market_profiles']
    reference = ('United Kingdom' if directory.name == 'uci' else
                 profiles.sort_values('orders',ascending=False).country.iloc[0])
    nonreference = global_choice[global_choice.country != reference]
    if len(nonreference):
        global_choice = nonreference
    global_choice = global_choice.sort_values(['validation_orders','country'],ascending=[False,True])
    if len(localized):
        a=localized.country.iloc[0]
        b=global_choice.country.iloc[0] if len(global_choice) else current.country.iloc[-1]
    else:
        support='historical_orders' if 'historical_orders' in current else 'validation_orders'
        a=current.sort_values([support,'country'],ascending=[False,True]).country.iloc[0]
        alternatives=current[current.country!=a]
        positive=alternatives[alternatives[support]>0]
        b=(positive if len(positive) else alternatives).sort_values([support,'country']).country.iloc[0]
    video_status=('An 80-second annotated walkthrough is available as `report/demo_walkthrough.mp4`. '
        'It uses verified actual application captures and has no spoken narration. '
        'It is a screenshot walkthrough rather than continuous screen recording. '
        'The six-minute narrated recording instructions remain available for the course presentation.'
        if verified_video(directory.name) else
        'The actual video has **not been recorded** by this workflow. The supplied script, actual application '
        'and screenshot instructions make recording reproducible. Check narration, legibility '
        'and course submission requirements.')
    text = f'''# Merchandising demonstration and recording workflow

Use the verified `{directory.name}` artifacts and historical origin **{latest}**. This demonstrates historical decisions, not current inventory recommendations. The markets illustrate actual validation choices or differing historical support; they do not change the evaluation cohort.

## Preparation

From the project directory run `python -m streamlit run dashboard/app.py --server.headless true`. Open http://localhost:8501, use a 1440 × 900 or larger browser window, and keep K=10. Close notifications and avoid showing customer identifiers, credentials or terminal environment variables. The dashboard contains anonymized product-discovery examples only.

## Narrated sequence, approximately six minutes

| Time | Screen and action | Narration |
| --- | --- | --- |
| 0:00–0:35 | Executive overview; select `{directory.name}` | “We have ten featured slots for each storefront. The question is when local evidence justifies a different assortment.” Show actual purchase coverage and the historical dates. |
| 0:35–1:20 | Market intelligence; select **{a}** | Read its order count, customer coverage and concentration. Compare local/global penetration and a high-lift product with at least five supporting orders. |
| 1:20–2:20 | Assortment planner; origin **{latest}**, **{a}**, global then policy | Compare actual ranked lists. Read the selected strategy and validation explanation. Explain that the decision existed before the displayed test period. |
| 2:20–3:00 | Collective purchasing intelligence | Show community support and stability, geographic composition and coverage. State explicitly if a community method fell back to hybrid. |
| 3:00–3:45 | Product relationships; choose an assortment product | Read support, confidence and lift; use the bounded network. Explain that an observed complement is not evidence of extra sales from showing a bundle. |
| 3:45–4:40 | Strategy evaluation; same origin and market | Label results retrospective. Compare identical-cohort hit rates, uncertainty and K sensitivity. Keep personalized and basket tasks separate. |
| 4:40–5:30 | Assortment planner; change to **{b}** | Read its actual validation decision and support. If evidence is insufficient, explain global fallback as an evidence limitation, not a demonstrated failure of localization. |
| 5:30–6:00 | Export assortment CSV; data quality | Export the displayed table. Show source/license and limitations. Conclude with the supported decision rather than a causal revenue claim. |

## Screenshots to retain

Save PNG screenshots in `report/screenshots/`: `01_overview.png`, `02_market_{a.replace(' ', '_')}.png`, `03_planner_{a.replace(' ', '_')}.png`, `04_collective.png`, `05_relationships.png`, `06_evaluation.png`, and `07_planner_{b.replace(' ', '_')}.png`. Each screenshot should show dataset, origin and relevant support/fallback labels. When automated captures are supplied, inspect them before recording; data tables remain the numerical source of truth.

## Exact recording instructions

Windows: open the browser on the app, press **Win+G**, use the Capture widget, and start recording with **Win+Alt+R**. Follow the sequence above, using a microphone if narration is needed. Stop with **Win+Alt+R**, review the saved file in Videos/Captures, and copy the accepted recording to `report/demo_video.mp4` only if its size is suitable for the submission channel. Linux: use OBS Studio with a browser-window source and microphone source, output 1920×1080 at 30 fps, record the same sequence, and review the full result. Large video files should be submitted through the course's supported channel rather than Git.

{video_status}
'''
    (output / 'demo_script.md').write_text(text, encoding='utf-8')
    json_write(output / 'demo_configuration.json', {'dataset_id':directory.name,'origin_id':latest,
        'market_a':a,'market_b':b,'k':10,'selection_rule':'Evidence-aware validation choices; illustrative storytelling only','method':'policy_shrinkage',
        'actual_video_recorded':verified_video(directory.name)})


def write_handoff(output):
    text = '''# Component reference

Project components and verification commands are listed below.

| Team member | Components | Evidence and commands |
| --- | --- | --- |
| JaeHakJin | `src/common.py`, `config/`, `src/strategy/`, `src/artifacts.py`, integrated `dashboard/` | `selection.parquet`, frozen protocol, artifact manifest; `python -m pytest tests/test_evaluation.py tests/test_artifacts.py` |
| Roni | `src/data/`, `src/analytics/demand.py`, `market_similarity.py`, acquisition/extraction scripts | `data_quality.json`, `local_validation.json`, `provenance.json`, market profiles, executed data/demand notebooks; `python -m scripts.prepare_data --help`, `python -m pytest tests/test_data.py tests/test_demand.py` |
| 배수홍 | `src/recommendations/models.py`: local/hybrid/community/CF/greedy/transfer | `recommendations.parquet`, community diagnostics/composition, history sensitivity, executed behavioral notebook; `python -m pytest tests/test_methods.py` |
| Deividas | `src/evaluation/`, global baseline, chronological runs and uncertainty | `revision_summary.parquet`, policy regret, paired uncertainty, full grids and run receipts; `python -m pytest tests/test_evaluation.py` |
| 에이데다소이 | `src/analytics/associations.py`, `dashboard/`, `scripts/build_report.py`, notebooks/report/slides/demo | Association/future-rule evaluation, dashboard tests, CSV export, `report/results_presentation.pptx`, `report/demo_script.md`; `python -m pytest tests/test_dashboard.py` |
'''
    (output / 'team_review.md').write_text(text, encoding='utf-8')



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', default='uci', choices=['uci','thelook'])
    parser.add_argument('--no-notebooks', action='store_true', help='Regenerate report/slides without executing notebooks')
    args = parser.parse_args()
    directory = ROOT / 'results' / args.dataset
    manifest = load_manifest(directory)
    if manifest.get('fixture', False):
        raise ValueError('Research materials cannot use fixture artifacts')
    names = ['evaluation','market_profiles','monthly','selection','community_diagnostics',
             'community_composition','community_products','uncertainty','personalized_evaluation',
             'association_evaluation','association_future','threshold_sensitivity','robustness',
             'history_availability','history_gains','history_gain_summary',
             'market_history','ranking_diagnostics','product_demand','volume_sensitivity']
    tables = {name:safe_read(directory,name,manifest) for name in names}
    if tables['evaluation'].empty or primary_rows(tables['evaluation']).empty:
        raise ValueError('Completed primary chronological test results are required')
    expected_origins = {o['origin_id'] for o in manifest.get('origins',[])}
    observed_origins = set(primary_rows(tables['evaluation']).origin_id)
    if expected_origins and expected_origins != observed_origins:
        raise ValueError('Primary results do not cover the complete configured origin set')
    if tables['selection'].empty:
        raise ValueError('Actual validation strategy selections are required')
    output = ROOT / 'report' if args.dataset=='uci' else ROOT/'report'/args.dataset
    figures = output / 'figures'
    figures.mkdir(parents=True,exist_ok=True)
    insights = result_insights(tables['evaluation'],tables['market_profiles'],tables['community_diagnostics'],tables['selection'])
    figure_primary(tables['evaluation'], figures)
    figure_country(tables['evaluation'], figures)
    figure_descriptive(tables['monthly'],tables['market_profiles'],figures)
    figure_conditions(localization_conditions(tables)[0],figures)
    figure_history_gains(tables,figures)
    from scripts.build_revision_report import appendix,dataset_report,read_study
    study=read_study(args.dataset)
    dataset_report(study,output)
    appendix(study,output)
    write_demo(directory,tables,insights,output)
    write_handoff(output)
    if not args.no_notebooks:
        write_notebooks(directory,insights,execute=True)
    json_write(output/'research_materials.json', {'dataset_id':args.dataset,'generated_at':now(),
        'source_manifest_sha256':checksum(directory/'manifest.json'), 'insights':insights,
        'notebooks_executed':verified_notebooks(args.dataset),'actual_video_recorded':verified_video(args.dataset),
        'source_python':sys.version.split()[0]})
    print(f'Research materials generated from {len(tables["evaluation"]):,} actual evaluation rows.')


if __name__ == '__main__':
    main()
