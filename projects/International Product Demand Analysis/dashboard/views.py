"""Streamlit views; all calculations here are reporting over saved aggregates."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.artifacts import assortment_csv

METHOD_LABELS = {
    'global': 'Global popularity', 'local': 'Local popularity',
    'hybrid': 'Selected hybrid', 'behavioral': 'Behavioral communities',
    'policy': 'Original stability policy', 'adaptive': 'Original stability policy',
    'policy_shrinkage':'Evidence-aware policy', 'policy_mean':'Shrunk mean policy (sensitivity)',
    'similarity_product':'Related-market purchasing', 'similarity_category':'Related-market categories',
    'global_no_uk':'Global popularity without UK history', 'oracle_hindsight':'Global/local/hybrid hindsight bound',
    'greedy_global': 'Global greedy coverage', 'greedy_local': 'Local greedy coverage',
    'global_greedy': 'Global greedy coverage', 'local_greedy': 'Local greedy coverage',
    'transfer': 'Cross-market transfer', 'cross_market': 'Cross-market transfer',
}

LIMITATIONS = (
    'UCI records purchases from one UK-based retailer in 2009–2011. Markets have very unequal histories, '
    'customer identifiers are incomplete, and unusually large purchases can affect value-based measures. '
    'Recorded positive purchases are not verified fulfilment. Product exposure, inventory and merchandising '
    'decisions are unobserved. Historical coverage measures basket representation; it does not establish '
    'sales uplift, profit, cultural differences or interpersonal influence. TheLook behavior is synthetic '
    'and is evaluated separately. Three historical origins and customer-clustered uncertainty cannot '
    'guarantee future performance.'
)


def label(method):
    return METHOD_LABELS.get(str(method), str(method).replace('_', ' ').capitalize())


def table(frame: pd.DataFrame, columns=None, height=None):
    if frame.empty:
        st.info('These analytical results are unavailable in the current artifact set.'
                if frame.attrs.get('availability')=='missing_artifact' else
                'No eligible observations are available for this selection.')
        return
    frame=frame.drop(columns=['customer_id','order_id','profile_products'],errors='ignore').copy()
    if 'evaluation_order_count' in frame:
        small=frame.evaluation_order_count.between(1,4)
        for field in ['value','numerator','denominator']:
            if field in frame:
                frame.loc[small,field]=np.nan
        if small.any():
            frame.loc[small,'display_note']='Fewer than five baskets; individual-market outcome withheld'
    if 'community' in frame and 'orders' in frame:
        frame=frame[frame.orders>=5]
    if columns:
        frame = frame[[column for column in columns if column in frame]]
    labels={column:str(column).replace('_',' ').capitalize() for column in frame.columns}
    labels.update({'product_id':'Product code','product_name':'Product','country':'Market',
        'historical_support':'Global supporting orders','local_support':'Local supporting orders',
        'k':'Featured slots','q':'Identified-order share','actual_method':'Actual strategy',
        'marginal_gain':'Marginal historical order coverage'})
    st.dataframe(frame, use_container_width=True, hide_index=True, height=height,column_config=labels)


def subset(frame: pd.DataFrame, **filters) -> pd.DataFrame:
    result = frame
    for field, value in filters.items():
        if field in result and value is not None:
            result = result[result[field].astype(str) == str(value)]
    return result.copy()


def first_column(frame, choices):
    return next((column for column in choices if column in frame), None)


def chart(frame, kind, x, y, **kwargs):
    if frame.empty or x not in frame or y not in frame:
        return
    fig = getattr(px, kind)(frame, x=x, y=y, template='plotly_white', **kwargs)
    fig.update_layout(margin=dict(l=10, r=10, t=35, b=10), font=dict(family='Arial', size=13))
    st.plotly_chart(fig, use_container_width=True)


def metric_number(value, digits=0):
    if value is None or pd.isna(value):
        return 'Unavailable'
    return f'{float(value):,.{digits}f}'


def latest_context(frame: pd.DataFrame, origin, country=None):
    return subset(frame, origin_id=origin, country=country)


def historical_assortment(recommendations, origin, country, method, k):
    """Return the exact precomputed ranking prefix for a supported context."""
    if not 1 <= int(k) <= 50:
        raise ValueError('The assortment budget must be between 1 and 50.')
    result = subset(recommendations, origin_id=origin, country=country, method=method)
    if result.empty:
        return result
    if 'rank' not in result:
        raise ValueError('The ranking artifact is missing product ranks.')
    result = result.sort_values(['rank', 'product_id'], kind='stable').head(int(k)).copy()
    if result['product_id'].duplicated().any():
        raise ValueError('The ranking contains duplicate product identifiers.')
    result['requested_k'] = int(k)
    result['actual_list_size'] = len(result)
    result['actual_k']=len(result)
    result['shortfall']=len(result)<int(k)
    return result


def complementary_suggestions(rules, rankings, anchor, country, k=5):
    """Rank precomputed rules and fill remaining slots from saved popularity."""
    relevant = rules[rules['antecedent'].astype(str) == str(anchor)] if not rules.empty else rules
    local = subset(relevant, country=country)
    global_rules = relevant[relevant['country'].astype(str).str.upper().isin(['GLOBAL', 'ALL'])] if 'country' in relevant else relevant
    scope = local if not local.empty else global_rules
    fallback = country != 'GLOBAL' and local.empty
    output, used = [], {str(anchor)}
    names = dict(zip(rankings['product_id'].astype(str), rankings['product_name'])) if {'product_id', 'product_name'}.issubset(rankings) else {}
    sort_fields = [column for column in ['confidence', 'lift', 'copurchase_count', 'consequent'] if column in scope]
    if sort_fields:
        scope = scope.sort_values(sort_fields, ascending=[column == 'consequent' for column in sort_fields])
    for _, row in scope.iterrows():
        product = str(row['consequent'])
        if product not in used:
            output.append({**row.to_dict(), 'product_id': product, 'product_name': row.get('consequent_name', names.get(product)), 'source': 'Global rule fallback' if fallback else ('Global rule' if country == 'GLOBAL' else 'Local rule')})
            used.add(product)
        if len(output) >= k:
            break
    fills = ['global'] if country == 'GLOBAL' else ['local', 'global']
    for method in fills:
        candidates = subset(rankings, method=method)
        if not candidates.empty:
            candidates = candidates.sort_values(['rank', 'product_id'])
        for _, row in candidates.iterrows():
            product = str(row['product_id'])
            if product in used:
                continue
            actual=row.get('actual_method',method)
            source=f'{label(actual)} fallback' if actual!=method else f'{label(method)} fill'
            output.append({'antecedent': str(anchor), 'consequent': product, 'product_id': product, 'product_name': row.get('product_name'), 'source':source,'country':country})
            used.add(product)
            if len(output) >= k:
                break
        if len(output) >= k:
            break
    return pd.DataFrame(output[:k])


def executive(data, origin, country, manifest):
    st.header('Executive overview')
    st.write('Understand the retailer’s observed demand before choosing featured products for a market.')
    summary = data.json('global_summary')
    profiles = data.table('market_profiles')
    monthly = data.table('monthly')
    all_markets = st.checkbox('Show all markets in descriptive charts', value=True, key='overview_all')
    selected_profiles = profiles if all_markets else subset(profiles, country=country)
    series = monthly if all_markets else subset(monthly, country=country)
    date_col = first_column(series, ['month', 'period', 'order_month'])
    if date_col and not series.empty:
        series[date_col] = pd.to_datetime(series[date_col])
        minimum, maximum = series[date_col].min().date(), series[date_col].max().date()
        dates = st.date_input('Descriptive reporting period', (minimum, maximum), min_value=minimum, max_value=maximum, key='reporting_dates')
        if len(dates) == 2:
            series = series[(series[date_col].dt.date >= dates[0]) & (series[date_col].dt.date <= dates[1])]
        st.caption('This reporting filter changes descriptive charts only. Recommendation cutoffs and evaluation cohorts stay fixed.')
    order_col = first_column(selected_profiles, ['orders', 'order_count', 'valid_orders'])
    value_col = first_column(selected_profiles, ['transaction_value', 'recorded_value', 'purchase_value', 'value'])
    customer_col = first_column(selected_profiles, ['customers', 'customer_count', 'identified_customers'])
    currency = summary.get('currency', 'GBP' if manifest['dataset_id'] == 'uci' else 'USD')
    cards = st.columns(4)
    cards[0].metric('Recorded purchase value', f"{currency} {metric_number(selected_profiles[value_col].sum() if value_col else summary.get('transaction_value'), 0)}")
    cards[1].metric('Orders', metric_number(selected_profiles[order_col].sum() if order_col else summary.get('orders')))
    cards[2].metric('Observed markets', metric_number(len(selected_profiles)))
    cards[3].metric('Identified customers', metric_number(summary.get('customers', summary.get('customer_count')) if all_markets else (selected_profiles[customer_col].sum() if customer_col else None)))
    st.caption('Summary indicators describe the complete available dataset for the selected markets. The date filter below them applies to monthly charts.')
    st.write(f"**Observed catalog:** {metric_number(summary.get('products', summary.get('product_count')))} products. **Currency:** {currency}.")
    st.write(f"**Observed period:** {summary.get('first_purchase', 'Unavailable')} to {summary.get('last_purchase', 'Unavailable')}.")
    if order_col and not selected_profiles.empty:
        chart(selected_profiles.nlargest(15, order_col), 'bar', 'country', order_col, labels={order_col: 'Valid purchase orders', 'country': 'Market'})
    monthly_orders = first_column(series, ['orders', 'order_count'])
    monthly_value = first_column(series, ['transaction_value', 'recorded_value', 'value'])
    if date_col and monthly_orders:
        totals = series.groupby(date_col, as_index=False)[[column for column in [monthly_orders, monthly_value] if column]].sum()
        chart(totals, 'line', date_col, monthly_orders, markers=True, labels={date_col: 'Month', monthly_orders: 'Orders'})
        if monthly_value:
            chart(totals, 'line', date_col, monthly_value, markers=True, labels={date_col: 'Month', monthly_value: f'Recorded purchase value ({currency})'})
        if 'partial_final_month' in series and series['partial_final_month'].any():
            st.caption('The final observed month is incomplete. Its lower total should not be interpreted as a comparable full-month decline.')
    st.subheader('Historical strategy performance')
    st.caption('Retrospective test results. These summarize subsequently observed purchases, not future sales forecasts.')
    performance = subset(data.table('evaluation'), origin_id=origin, k=10, metric='hit_rate', partition='test', experiment_id='primary', cohort_id='operational')
    if performance.empty:
        performance = subset(data.table('evaluation'), origin_id=origin, k=10, metric='order_hit_rate', partition='test', experiment_id='primary')
    if not performance.empty and 'country' in performance and not all_markets:
        performance = subset(performance, country=country)
    if not performance.empty:
        aggregate = performance.groupby('method', as_index=False).agg(mean_country_hit_rate=('value', 'mean'))
        chart(aggregate, 'bar', 'method', 'mean_country_hit_rate', labels={'method': 'Strategy', 'mean_country_hit_rate': 'Mean country Order Hit Rate@10'})
    else:
        st.info('The selected historical evaluation is unavailable.')


def market_intelligence(data, origin, country, manifest):
    st.header('Market intelligence')
    st.write(f'Examine the purchasing evidence for **{country}** and its relationship with the wider retailer.')
    profile = subset(data.table('market_profiles'), country=country)
    if not profile.empty:
        row = profile.iloc[0]
        cards = st.columns(4)
        cards[0].metric('Orders', metric_number(row.get('orders')))
        cards[1].metric('Identified order coverage', f"{row.get('customer_coverage', float('nan')):.1%}")
        cards[2].metric('Mean distinct basket size', metric_number(row.get('average_basket_size'), 1))
        cards[3].metric('Observed products', metric_number(row.get('products')))
        st.write(f"The largest identified customer accounts for {row.get('top_customer_value_share', float('nan')):.1%} of identified customers’ recorded purchase value. "
                 f"The top 10 products account for {row.get('top10_product_occurrence_share', float('nan')):.1%} of product-order occurrences.")
    with st.expander('Complete market profile'):
        table(profile)
    st.caption('Descriptive statistics use all observed periods. The assortment planner uses only its selected historical cutoff.')
    products = subset(data.table('product_demand'), country=country)
    order_col = first_column(products, ['orders', 'local_orders', 'order_count', 'historical_support'])
    lift_col = first_column(products, ['local_demand_lift', 'local_lift', 'demand_lift', 'lift'])
    tabs = st.tabs(['Popular products', 'Local demand lift', 'Trends', 'Market similarity'])
    with tabs[0]:
        if order_col:
            products = products.sort_values([order_col, 'product_id'], ascending=[False, True])
        table(products.head(50))
        st.caption('Distinct-order frequency counts each product once per basket. Quantity and recorded value measure different aspects of demand.')
    with tabs[1]:
        if lift_col and order_col:
            supported = products[products[order_col] >= 5].sort_values([lift_col, order_col], ascending=False)
            table(supported.head(40))
            st.caption('Only products present in at least five local orders are highlighted. Lift divides local order penetration by global order penetration; counts remain essential for interpretation.')
        else:
            st.info('Product lift evidence is unavailable.')
    with tabs[2]:
        monthly = subset(data.table('monthly'), country=country)
        month = first_column(monthly, ['month', 'period', 'order_month'])
        orders = first_column(monthly, ['orders', 'order_count'])
        if month and orders:
            chart(monthly, 'line', month, orders, markers=True, labels={month: 'Month', orders: 'Orders'})
            if 'partial_final_month' in monthly and monthly['partial_final_month'].any():
                st.caption('The final observed month is incomplete; compare complete months when judging changes in demand.')
        table(monthly)
    with tabs[3]:
        similarity = data.table('market_similarity')
        left = first_column(similarity, ['country', 'country_a', 'market_a'])
        right = first_column(similarity, ['neighbor', 'country_b', 'other_country', 'market_b'])
        score = first_column(similarity, ['similarity', 'cosine_similarity'])
        if left and right and score:
            selected = similarity[similarity[left] == country].sort_values(score, ascending=False)
            table(selected.head(15))
            countries = sorted(set(similarity[left]) & set(similarity[right]))
            if countries:
                matrix = similarity.pivot_table(index=left, columns=right, values=score).reindex(index=countries, columns=countries)
                fig = px.imshow(matrix, zmin=0, zmax=1, labels={'color': 'Cosine similarity'}, color_continuous_scale='Blues', aspect='auto')
                st.plotly_chart(fig, use_container_width=True)
        else:
            table(similarity)
        st.caption('Similar product frequencies describe purchasing patterns within this retailer. They do not establish cultural similarity.')


def assortment_planner(data, origin, country, manifest):
    st.header('Assortment planner')
    st.write('Choose a historical campaign assortment and inspect the evidence available before that campaign began.')
    origin_info = next((row for row in manifest['origins'] if row['origin_id'] == origin), {})
    cutoff = origin_info.get('test_start', 'Unavailable')
    st.info(f'Historical campaign: {origin} · purchase history before {cutoff}. Actual product availability is unknown.')
    rankings = subset(data.table('recommendations'), origin_id=origin, country=country)
    revised=subset(data.table('revision_recommendations'),origin_id=origin,country=country)
    if not revised.empty:
        rankings=pd.concat([rankings,revised],ignore_index=True)
    if rankings.empty:
        st.warning('No ranking artifact exists for this market and historical origin.')
        return
    methods = list(dict.fromkeys(['policy_shrinkage','policy', 'adaptive', 'global', 'local', 'hybrid', 'behavioral', 'similarity_product','similarity_category','transfer', 'greedy_global', 'greedy_local'] + sorted(rankings['method'].unique())))
    methods = [method for method in methods if method in set(rankings['method'])]
    col1, col2 = st.columns([2, 1])
    requested=st.query_params.get('strategy',methods[0])
    method = col1.selectbox('Assortment strategy', methods,index=methods.index(requested) if requested in methods else 0, format_func=label, key='planner_strategy')
    k = col2.number_input('Featured product slots', min_value=1, max_value=50, value=10, step=1, key='planner_k')
    if k not in (5, 10, 20):
        st.warning(f'K = {k} is supported for ranking generation but has not been evaluated. Strategy selection was validated at K = 10.')
    else:
        st.caption(f'Historical coverage comparisons are available for {k} featured slots.')
    selection = subset(data.table('selection'), origin_id=origin, country=country, experiment_id='primary')
    improved=subset(data.table('policy_decisions'),origin_id=origin,country=country,policy='policy_shrinkage')
    if not improved.empty:
        selection=improved
        info=improved.iloc[0]
        a,b,c=st.columns(3)
        campaign_history=subset(data.table('market_history'),origin_id=origin,country=country)
        history_orders=campaign_history.iloc[0].historical_orders if len(campaign_history) else info.historical_orders
        a.metric('Orders in campaign history',metric_number(history_orders))
        b.metric('Validation baskets',metric_number(info.validation_orders))
        evidence=json.loads(info.evidence)
        chosen=evidence.get(info.selected_method,{})
        c.metric('Shrunk validation gain',f"{chosen.get('shrunk_gain',0)*100:+.2f} pp" if info.validation_orders>0 else 'Unavailable')
        st.caption('The estimated gain uses earlier validation baskets, with shrinkage toward no advantage. It is not a future sales forecast.')
    if not selection.empty:
        selected_col = first_column(selection, ['selected_method', 'selected'])
        selected = selection.iloc[0][selected_col] if selected_col else 'Unavailable'
        st.subheader(f'Recommended strategy: {label(selected)}')
        reason_col = first_column(selection, ['reason', 'fallback_reason', 'explanation'])
        if reason_col and pd.notna(selection.iloc[0][reason_col]):
            st.write(('Use the shared bestseller list: earlier purchases do not justify a different local mix.' if selected=='global' else
                      'Earlier baskets support adapting this market’s product mix.') if not improved.empty else str(selection.iloc[0][reason_col]))
        with st.expander('Supporting validation evidence'):
            st.caption('The evidence-aware policy requires historical eligibility, ten validation customer clusters and a shrunk gain above 0.5 percentage points after a one-standard-error penalty. Strategy selection was validated at K = 10.' if not improved.empty else
                       'The original policy uses validation support, monthly stability and a predefined practical-improvement threshold.')
            if not improved.empty:
                st.write(str(improved.iloc[0].reason))
                st.caption(f"Strategy support was assessed on {metric_number(improved.iloc[0].historical_orders)} orders available before validation; the campaign history also includes the permitted validation period.")
            table(selection)
            for column in ('evidence', 'evidence_json', 'monthly_evidence'):
                if column in selection:
                    for value in selection[column].dropna().head(1):
                        try:
                            st.json(json.loads(value) if isinstance(value, str) else value)
                        except ValueError:
                            st.write(str(value))
    recommendation = historical_assortment(rankings, origin, country, method, k)
    if not recommendation.empty:
        reasons={'global':'Frequently purchased across recorded markets','local':'Frequently purchased in this market',
            'hybrid':'Balances local purchases and the global mix','behavioral':'Shared historical purchase patterns',
            'transfer':'Purchases in related markets','similarity_product':'Purchases in related markets',
            'similarity_category':'Related market category preferences','greedy_global':'Adds coverage of distinct historical baskets',
            'greedy_local':'Adds coverage of distinct local baskets'}
        recommendation['inclusion_reason']=recommendation.actual_method.map(reasons).fillna('Historical purchasing evidence')
    actual = ', '.join(label(value) for value in recommendation.get('actual_method', pd.Series(dtype=str)).dropna().unique())
    st.write(f'**Displayed strategy:** {label(method)} · **Actual method:** {actual or label(method)} · **Products:** {len(recommendation)} / {k}')
    if len(recommendation) < k:
        st.warning('The historical candidate catalog contains fewer supported products than the requested budget.')
    if 'fallback_reason' in recommendation:
        reasons = recommendation['fallback_reason'].dropna().astype(str)
        reasons = reasons[~reasons.isin(['', 'None', 'nan'])]
        if len(reasons):
            st.warning('Fallback evidence: ' + '; '.join(reasons.unique()))
    columns = ['rank','product_name','product_id','local_support','historical_support','inclusion_reason']
    table(recommendation, columns)
    with st.expander('Detailed product evidence'):
        if 'catalog_id' in recommendation and len(recommendation):
            st.caption(f"Historical catalog: {recommendation.iloc[0]['catalog_id']} · values in {'GBP' if manifest['dataset_id'] == 'uci' else 'USD'}.")
        table(recommendation,['rank','product_id','score','local_penetration','global_penetration','local_lift','historical_value','marginal_gain','actual_method','fallback_reason'])
    st.caption('Scores rank historical relevance. They are not purchase probabilities or expected revenue. Support counts, penetration and lift describe only pre-campaign history.')
    if 'greedy' in method:
        st.caption('Marginal coverage is the additional fraction of historical orders covered by each product after the preceding selections; zero-gain popularity fills are labeled.')
    st.download_button('Export this assortment as CSV', data=assortment_csv(recommendation), file_name=f'{manifest["dataset_id"]}_{origin}_{country}_{method}_K{k}.csv', mime='text/csv', key='assortment_export')
    with st.expander('Compare global, local and hybrid assortments', expanded=True):
        a, b, c = st.columns(3)
        global_list = historical_assortment(rankings, origin, country, 'global', k)
        local_list = historical_assortment(rankings, origin, country, 'local', k)
        with a:
            st.write('**Global popularity**')
            table(global_list, ['rank', 'product_id', 'product_name', 'score'])
        with b:
            st.write('**Local popularity**')
            if not local_list.empty and 'actual_method' in local_list and not local_list.actual_method.eq('local').all():
                st.caption('Local support is insufficient for this strategy; the displayed comparison uses its labeled global fallback.')
            table(local_list, ['rank', 'product_id', 'product_name', 'score'])
        with c:
            st.write('**Hybrid popularity**')
            table(historical_assortment(rankings,origin,country,'hybrid',k),['rank','product_id','product_name','score'])
        ga, la = set(global_list.get('product_id', [])), set(local_list.get('product_id', []))
        if ga | la:
            st.write(f'The lists share {len(ga & la)} products; Jaccard overlap is {len(ga & la) / len(ga | la):.1%}.')


def collective(data, origin, country, manifest):
    st.header('Collective purchasing intelligence')
    st.write('Customers contribute purchasing histories from which the system identifies shared preferences. These are analytical groups, without observed social connections.')
    diagnostics = subset(data.table('community_diagnostics'), origin_id=origin)
    st.subheader('Community support and stability')
    table(diagnostics)
    st.caption('Communities require feasible group sizes and a positive training-only silhouette. Stability across random seeds is reported rather than assumed.')
    composition = subset(data.table('community_composition'), origin_id=origin)
    products = subset(data.table('community_products'), origin_id=origin)
    tabs = st.tabs(['Market composition', 'Characteristic products', 'Cross-market transfer', 'Personalized discovery'])
    with tabs[0]:
        selected = subset(composition, country=country)
        if 'orders' in selected:
            selected=selected[selected.orders>=5]
        group = first_column(selected, ['community', 'cluster', 'community_id'])
        weight = first_column(selected, ['order_weight', 'weight', 'order_share'])
        if group and weight:
            chart(selected.assign(**{group: selected[group].astype(str)}), 'bar', group, weight, labels={group: 'Behavioral community', weight: 'Share of identified historical orders'})
        table(selected)
        with st.expander('Geographic composition across markets'):
            table(composition)
        st.caption('The primary market composition is weighted by identified orders. Anonymous purchases enter the hybrid component of the behavioral recommendation; missing identities are never invented.')
        st.subheader('Behavior-informed market assortment')
        table(subset(data.table('recommendations'), origin_id=origin, country=country, method='behavioral').head(20),
              ['rank', 'product_id', 'product_name', 'score', 'q', 'community_score', 'hybrid_score', 'actual_method', 'fallback_reason'])
    with tabs[1]:
        group = first_column(products, ['community', 'cluster', 'community_id'])
        if group and not products.empty:
            selected_group = st.selectbox('Behavioral community', sorted(products[group].unique()), key='community_group')
            table(subset(products, **{group: selected_group}).head(50))
        else:
            table(products)
    with tabs[2]:
        rankings = subset(data.table('recommendations'), origin_id=origin, country=country)
        if 'method' in rankings:
            rankings = rankings[rankings['method'].isin(['transfer','similarity_product','similarity_category'])]
        table(rankings[rankings['rank']<=10], ['method','rank', 'product_id', 'product_name', 'score', 'historical_support', 'actual_method', 'fallback_reason'])
        table(subset(data.table('similarity_neighbors'),origin_id=origin,country=country))
        st.write('Related-market purchasing uses normalized historical demand and reliable donors, with shrinkage toward local evidence. Category similarity is available only with verified category labels. These continuous relationships are separate from customer communities.')
    with tabs[3]:
        examples = subset(data.table('personalized_examples'), origin_id=origin)
        example_col = first_column(examples, ['example_id', 'profile_id', 'example'])
        if example_col and not examples.empty:
            example = st.selectbox('Anonymous historical profile', sorted(examples[example_col].unique()), key='profile_example')
            table(subset(examples, **{example_col: example}))
        else:
            table(examples)
        st.caption('Example labels do not expose customer identifiers. Item-based similarity scores support personalized product discovery; they answer a different question from market assortment selection and basket associations.')


def relationship_network(rules: pd.DataFrame, anchor: str):
    """Draw at most 30 products with rule evidence available through hover."""
    if rules.empty:
        return None
    rules = rules.head(29).copy()
    products = [str(anchor)] + list(dict.fromkeys(rules['consequent'].astype(str)))[:29]
    positions = {products[0]: (0.0, 0.0)}
    for index, product in enumerate(products[1:]):
        angle = 2 * np.pi * index / max(1, len(products) - 1)
        positions[product] = (np.cos(angle), np.sin(angle))
    edges_x, edges_y = [], []
    for product in products[1:]:
        edges_x.extend([0, positions[product][0], None])
        edges_y.extend([0, positions[product][1], None])
    edge_trace = go.Scatter(x=edges_x, y=edges_y, mode='lines', line=dict(color='#b9c8db', width=1.5), hoverinfo='skip')
    hover = [f'Anchor product: {anchor}']
    for product in products[1:]:
        row = rules[rules['consequent'].astype(str) == product].iloc[0]
        hover.append(f'Product: {product}<br>{row.get("consequent_name", "")}<br>Confidence: {row.get("confidence", float("nan")):.3f}<br>Lift: {row.get("lift", float("nan")):.2f}<br>Co-purchase baskets: {row.get("copurchase_count", "Unavailable")}')
    node_trace = go.Scatter(x=[positions[p][0] for p in products], y=[positions[p][1] for p in products], text=products,
                            hovertext=hover, hoverinfo='text', mode='markers+text', textposition='top center',
                            marker=dict(size=[22] + [13] * (len(products) - 1), color=['#ef9b32'] + ['#2463a5'] * (len(products) - 1)))
    fig = go.Figure([edge_trace, node_trace])
    fig.update_layout(showlegend=False, height=500, margin=dict(l=20, r=20, t=20, b=20), plot_bgcolor='white',
                      xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor='x'))
    return fig


def relationships(data, origin, country, manifest):
    st.header('Product relationships')
    st.write('Inspect historical co-purchases to support complementary product selection. An association does not establish that displaying a bundle causes additional sales.')
    rules = subset(data.table('associations'), origin_id=origin)
    rankings = subset(data.table('recommendations'), origin_id=origin, country=country)
    if rules.empty:
        st.info('Association results are unavailable; suggestions use saved popularity.' if rules.attrs.get('availability')=='missing_artifact' else
                'Historical mining found no rules meeting the declared support thresholds. Suggestions below are popularity fills.')
        rules = pd.DataFrame(columns=['antecedent', 'consequent', 'country', 'confidence', 'lift', 'copurchase_count'])
    if not {'antecedent', 'consequent'}.issubset(rules):
        st.info('The association artifact is missing anchor and complementary product identifiers.')
        return
    scope = st.radio('Association context', ['Selected market', 'Global'], horizontal=True, key='rules_scope')
    local = subset(rules, country=country)
    global_rules = rules[rules['country'].astype(str).str.upper().isin(['GLOBAL', 'ALL'])] if 'country' in rules else rules
    anchors = sorted(set(rules['antecedent'].astype(str)) | set(rankings.get('product_id', pd.Series(dtype=str)).astype(str)))
    if not anchors:
        st.info('No historically supported anchor products are available for this origin.')
        return
    names = dict(zip(rankings['product_id'].astype(str), rankings['product_name'])) if {'product_id', 'product_name'}.issubset(rankings) else {}
    for id_column, name_column in [('antecedent', 'antecedent_name'), ('consequent', 'consequent_name')]:
        if name_column in rules:
            names.update(dict(zip(rules[id_column].astype(str), rules[name_column])))
    requested_anchor = st.query_params.get('anchor')
    anchor = st.selectbox('Anchor product', anchors, index=anchors.index(requested_anchor) if requested_anchor in anchors else 0,
                          format_func=lambda product: f'{product} · {names[product]}' if product in names else product, key='rule_anchor')
    local_anchor = local[local['antecedent'].astype(str) == anchor]
    global_anchor = global_rules[global_rules['antecedent'].astype(str) == anchor]
    if scope == 'Selected market' and local_anchor.empty:
        st.warning('Global fallback: this anchor has insufficient local association support. Remaining slots use local popularity, then global popularity.')
        selected = global_anchor
    else:
        selected = local_anchor if scope == 'Selected market' else global_anchor
    anchor_rules = selected[selected['antecedent'].astype(str) == anchor].copy()
    sort_columns = [column for column in ['confidence', 'lift', 'copurchase_count', 'consequent'] if column in anchor_rules]
    if sort_columns:
        anchor_rules = anchor_rules.sort_values(sort_columns, ascending=[column == 'consequent' for column in sort_columns])
    st.subheader('Complementary products')
    suggestions = complementary_suggestions(rules, rankings, anchor, country if scope == 'Selected market' else 'GLOBAL')
    table(suggestions, ['antecedent', 'consequent', 'product_name', 'support', 'confidence', 'lift', 'copurchase_count', 'source', 'country'])
    with st.expander('Underlying supported rules'):
        table(anchor_rules.head(29), ['antecedent', 'consequent', 'support', 'confidence', 'lift', 'copurchase_count', 'country'])
    fig = relationship_network(anchor_rules, anchor)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
    st.caption('The network contains at most 30 products around the selected anchor. Confidence ranks rules first, then lift and co-purchase support. Arrows in the table are directional; network lines summarize the same anchor relationships.')
    future = subset(data.table('association_future'), origin_id=origin)
    if not future.empty:
        st.caption('Future rule reproduction appears in Strategy evaluation, separately from the historical evidence shown here.')


def evaluation(data, origin, country, manifest):
    st.header('Strategy evaluation')
    st.warning('Retrospective evaluation: these outcomes occurred after each recommendation cutoff. They are not evidence available to the historical assortment planner.')
    k = st.selectbox('Evaluated assortment budget', [5, 10, 20], index=1, key='evaluation_k')
    revised=data.table('revision_summary')
    if not revised.empty:
        st.subheader('Compare policies and market weighting')
        a,b=st.columns(2)
        scopes=sorted(revised.scope.unique())
        scope=a.selectbox('Market population',scopes,index=scopes.index('all') if 'all' in scopes else 0,key='revision_scope')
        aggregation=b.selectbox('Weighting',['macro','micro'],format_func=lambda x:'Equal weight per market' if x=='macro' else 'Weight by observed orders',key='revision_weighting')
        summary=subset(revised,scope=scope,aggregation=aggregation,k=k,metric='hit_rate')
        chart(summary.assign(strategy=summary.method.map(label)),'bar','strategy','value',labels={'value':'Held-out basket hit rate','strategy':'Strategy'})
        table(summary)
        st.caption('The global/local/hybrid hindsight bound selects among those three methods using test outcomes and cannot be deployed. Greedy and continuous similarity can exceed this family-specific bound. All operational strategies share target baskets within each population.')
        if aggregation == 'macro':
            st.caption('Each market is pooled across periods before equal weighting. Bounds are unavailable when market cluster support is insufficient; a defined point estimate does not imply precise evidence.')
        with st.expander('Policy decisions, uncertainty and availability'):
            table(subset(data.table('policy_decisions'),origin_id=origin,country=country))
            table(subset(data.table('revision_uncertainty'),scope=scope,aggregation=aggregation,k=k))
            table(subset(data.table('budget_availability'),origin_id=origin,country=country,k=k))
            table(subset(data.table('availability_coverage'),k=k))
            table(subset(data.table('policy_regret'),origin_id=origin,country=country,k=k))
            table(subset(data.table('cold_start'),origin_id=origin,country=country,k=k))
            st.caption('Intervals are pointwise exploratory paired customer-cluster intervals, not simultaneous proof across the many comparisons. Cold-start sensitivity hides all target-market history.')
            st.caption('Revised policies choose among global, local and hybrid at K=10 and reuse that choice at K=5 and K=20. A [0, 0] paired interval describes identical observed hit outcomes, not proven future equivalence.')
        diagnostics=data.table('audit_catalog_diagnostics')
        if manifest['dataset_id']=='thelook' and not diagnostics.empty:
            with st.expander('Why are product-level hit rates so low?'):
                current=subset(diagnostics,origin_id=origin,country='ALL',k=k)
                table(current[['diagnostic','test_orders','covered_orders','hit_rate','historical_catalog_size',
                    'historical_catalog_ceiling','uniform_random_expected_hit']])
                st.caption('Uniform random is an analytical expected hit rate for the historical catalog. Hindsight popularity/greedy use test outcomes as retrospective diagnostics; greedy is a heuristic, not an exact optimum. Category coverage is a separate task. TheLook is a synthetic stress test, not independent commercial validation.')
    frame = data.table('evaluation')
    if frame.empty:
        st.info('Chronological evaluation artifacts are unavailable.')
        return
    experiments = sorted(frame['experiment_id'].dropna().unique()) if 'experiment_id' in frame else ['primary']
    experiment = st.selectbox('Experimental configuration', experiments, index=experiments.index('primary') if 'primary' in experiments else 0, key='evaluation_experiment')
    selected = subset(frame, experiment_id=experiment, partition='test', k=k)
    cohorts = sorted(selected['cohort_id'].dropna().unique()) if 'cohort_id' in selected else ['operational']
    if cohorts:
        cohort = st.selectbox('Comparison cohort', cohorts, index=cohorts.index('operational') if 'operational' in cohorts else 0, key='evaluation_cohort')
        selected = subset(selected, cohort_id=cohort)
    metrics = sorted(selected['metric'].dropna().unique()) if 'metric' in selected else []
    if not metrics:
        st.info('No metrics are available for the selected configuration.')
        return
    primary = 'hit_rate' if 'hit_rate' in metrics else ('order_hit_rate' if 'order_hit_rate' in metrics else metrics[0])
    metric = st.selectbox('Evaluation measure', metrics, index=metrics.index(primary), key='evaluation_metric')
    values = subset(selected, metric=metric)
    tabs = st.tabs(['Selected market', 'All markets and periods', 'Uncertainty', 'Robustness', 'Greedy coverage', 'Personalized', 'Complementary products'])
    with tabs[0]:
        context = subset(values, origin_id=origin, country=country)
        supported=context[context.evaluation_order_count>=5] if 'evaluation_order_count' in context else context
        chart(supported, 'bar', 'method', 'value', labels={'method': 'Strategy', 'value': metric.replace('_', ' ').capitalize()})
        table(context)
        st.caption('Paired methods share the stated cohort, target orders and budget. Operational results include labeled fallbacks; A–C and A–D cohorts isolate directly eligible methods.')
        table(subset(data.table('selection'), origin_id=origin, country=country, experiment_id=experiment))
        st.subheader('Improvement, overlap and catalog coverage')
        table(subset(data.table('ranking_diagnostics'), origin_id=origin, country=country, k=k, experiment_id=experiment))
    with tabs[1]:
        table(values)
        if {'origin_id', 'method', 'value'}.issubset(values):
            supported=values[values.evaluation_order_count>=5] if 'evaluation_order_count' in values else values
            macro = supported.groupby(['origin_id', 'method'], as_index=False)['value'].mean()
            chart(macro, 'line', 'origin_id', 'value', color='method', markers=True,
                  labels={'origin_id': 'Historical origin', 'value': 'Mean among displayed markets (at least five baskets)'})
        for name in ['aggregate_evaluation', 'assortment_coverage', 'market_history', 'new_market_diagnostic']:
            aggregate = data.table(name)
            if not aggregate.empty:
                st.subheader(name.replace('_', ' ').capitalize())
                table(subset(aggregate, k=k, experiment_id=experiment))
    with tabs[2]:
        uncertainty = subset(data.table('uncertainty'), k=k)
        uncertainty_keys=['origin_id','country','method']
        actual=subset(frame,experiment_id='primary',partition='test',k=10,metric='hit_rate',cohort_id='operational')
        if not uncertainty.empty and set(uncertainty_keys+['actual_method','fallback_count']).issubset(actual):
            actual=actual[uncertainty_keys+['actual_method','fallback_count']].drop_duplicates(uncertainty_keys)
            uncertainty=uncertainty.merge(actual,on=uncertainty_keys,how='left',validate='many_to_one')
            uncertainty['actual_method']=uncertainty.actual_method.fillna(uncertainty.method)
        if 'k' not in uncertainty:
            st.caption('These intervals apply to the primary Order Hit Rate@10 comparison, regardless of the budget selected above.')
        context = subset(uncertainty, origin_id=origin, country=country)
        if {'method', 'difference', 'lower', 'upper'}.issubset(context) and not context.empty:
            plot = context.copy()
            plot['difference_pp'] = plot['difference'] * 100
            plot['upper_error'] = (plot['upper'] - plot['difference']).clip(lower=0) * 100
            plot['lower_error'] = (plot['difference'] - plot['lower']).clip(lower=0) * 100
            plot['strategy']=plot.apply(lambda row:label(row['method'])+(
                f" ({label(row['actual_method'])})" if row.get('actual_method',row['method'])!=row['method'] else ''),axis=1)
            chart(plot, 'scatter', 'difference_pp', 'strategy', error_x='upper_error', error_x_minus='lower_error',
                  labels={'difference_pp': 'Difference from global (percentage points)', 'strategy': 'Requested and actual strategy'})
        table(uncertainty)
        st.caption('Paired percentile intervals use 1,000 bootstrap replicates with customer clusters preserved. Each anonymous order is a separate cluster; dependence among anonymous purchases remains unobservable. Intervals describe uncertainty under these assumptions and do not tune the policy.')
        st.caption('Fallback rows describe the actual strategy shown, and do not supply independent evidence for the unavailable method.')
    with tabs[3]:
        gains=subset(data.table('history_gain_summary'),origin_id=origin,country=country,k=k,metric=metric)
        if not gains.empty:
            st.subheader('Localization gain under restricted local history')
            plot=gains[gains.method.isin(['global','local','hybrid','policy'])].dropna(subset=['mean_gain_pp'])
            chart(plot,'line','n','mean_gain_pp',color='method',error_y='std_gain_pp',markers=True,
                  labels={'n':'Retained complete local orders','mean_gain_pp':'Paired gain over global (percentage points)'})
            table(gains)
            st.caption('Means and error bars summarize the ten configured sampling seeds. Error bars show seed standard deviation, not a confidence interval or a causal effect of acquiring more data.')
        robustness = data.table('robustness')
        selected_robustness = subset(robustness, k=k, origin_id=origin, country=country, metric=metric)
        table(selected_robustness)
        volume=subset(data.table('volume_sensitivity'),origin_id=origin)
        if not volume.empty:
            st.subheader('Population affected by bulk-purchase sensitivities')
            table(volume)
            st.caption('These are retailer-wide pre-cutoff thresholds and affected shares. Orders or customer totals strictly above the historical 99th percentile are flagged; ties are retained.')
        if {'n', 'method', 'value'}.issubset(selected_robustness):
            local_history = subset(selected_robustness, cohort_id='operational').dropna(subset=['n', 'value'])
            if not local_history.empty:
                summary = local_history.groupby(['n', 'method'], as_index=False).agg(mean=('value', 'mean'), standard_deviation=('value', 'std'))
                chart(summary, 'line', 'n', 'mean', color='method', error_y='standard_deviation', markers=True,
                      labels={'n': 'Retained local historical orders', 'mean': 'Mean across configured sampling seeds'})
        for name in ['local_history', 'history_restriction', 'eligibility_sensitivity', 'threshold_sensitivity']:
            extra = data.table(name)
            if not extra.empty:
                st.subheader(name.replace('_', ' ').capitalize())
                table(extra)
                size = first_column(extra, ['n', 'local_orders', 'sample_size'])
                gain = first_column(extra, ['improvement', 'difference', 'gain', 'value'])
                if size and gain:
                    numeric = extra[[size, gain]].apply(pd.to_numeric, errors='coerce').dropna()
                    if not numeric.empty:
                        plot = numeric.groupby(size, as_index=False)[gain].mean()
                        chart(plot, 'line', size, gain, markers=True, labels={size: 'Retained local historical orders', gain: 'Mean measured result'})
        st.caption('Restricted-history experiments remove omitted complete orders from every model input, including global statistics and catalogs. They simulate information constraints rather than independent market interventions.')
    with tabs[4]:
        greedy = subset(selected, origin_id=origin, country=country)
        if 'method' in greedy:
            greedy = greedy[greedy['method'].isin(['greedy_global','greedy_local','global','local','hybrid','behavioral','transfer','similarity_product'])]
        table(greedy)
        rankings = subset(data.table('recommendations'), origin_id=origin, country=country)
        if 'method' in rankings:
            rankings = rankings[rankings['method'].str.contains('greedy')]
        table(rankings.head(2 * k), ['method', 'rank', 'product_id', 'product_name', 'marginal_gain', 'historical_support'])
        st.caption('Greedy selection chooses the product covering the most previously uncovered historical orders at each step. Historical marginal gains do not guarantee future gains.')
        table(subset(data.table('method_runtime'),origin_id=origin,k=k))
    with tabs[5]:
        table(subset(data.table('personalized_evaluation'), origin_id=origin, k=k))
        st.caption('Personalized evaluation uses identified customers only, with separate warm/cold cohorts and repeat/novel-item tasks. Macro customer recall and order hit rate answer a different question from market assortment coverage.')
    with tabs[6]:
        table(subset(data.table('association_operational'),origin_id=origin))
        st.caption('Operational complement evaluation includes sparse and unseen markets, with explicit global-rule and popularity fallbacks. The directly eligible comparison below uses markets meeting local-rule support requirements.')
        table(subset(data.table('association_evaluation'), origin_id=origin))
        table(subset(data.table('association_future'), origin_id=origin).head(200))
        st.caption('Each eligible historical anchor hides the other future basket products. Scores first average across anchors within a basket and then across baskets. Complementary-product K is fixed at 5; historically unseen targets remain in the denominator.')


def quality(data, origin, country, manifest):
    st.header('Data quality and limitations')
    st.write(LIMITATIONS)
    tabs = st.tabs(['Provenance', 'Cleaning and coverage', 'Eligibility', 'Reproducibility'])
    with tabs[0]:
        st.json(data.json('provenance'))
        if manifest['dataset_id'] == 'thelook':
            st.warning('TheLook uses synthetic purchasing behavior. Its findings are supplementary methodological evidence.')
        st.write('[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) · [TheLook eCommerce](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce)')
    with tabs[1]:
        st.json(data.json('data_quality'))
        table(data.table('market_profiles'))
        st.caption('Valid anonymous purchases remain in demand, assortment and basket analyses. Customer models use identified historical records only.')
    with tabs[2]:
        st.dataframe(pd.DataFrame([
            {'Task': 'Descriptive analytics / global fallback', 'Historical evidence': 'Any valid historical orders'},
            {'Task': 'Local / hybrid automatic eligibility', 'Historical evidence': 'At least 50 orders'},
            {'Task': 'Behavioral market method', 'Historical evidence': '200 orders, 30 identified customers, 50 identified orders; valid community model'},
            {'Task': 'Market associations', 'Historical evidence': '200 baskets and at least 5 co-purchases; lift > 1'},
            {'Task': 'Global associations', 'Historical evidence': 'At least 10 co-purchases; lift > 1'},
            {'Task': 'Automatic strategy selection', 'Historical evidence': '50 validation orders; 20 in each month; improvement and stability rules'},
        ]), hide_index=True, use_container_width=True)
        table(subset(data.table('selection'), origin_id=origin, experiment_id='primary'))
        st.caption('These thresholds are predefined operational assumptions. Insufficient evidence is distinct from measured poor performance.')
    with tabs[3]:
        st.write(f"**Artifact version:** {manifest['schema_version']} · **Generated:** {manifest.get('generated_at', 'Unavailable')}")
        st.code(f"Dataset: {manifest['dataset_id']}\nConfiguration: {manifest['config_id']}\nSource snapshot SHA-256: {manifest['source_checksum']}")
        rows = [{'artifact': name, 'rows': entry.get('rows'), 'bytes': entry.get('bytes'), 'sha256': entry['sha256']} for name, entry in manifest['files'].items()]
        table(pd.DataFrame(rows))
        for name in ['reproducibility', 'protocol', 'access_status']:
            info = data.json(name)
            if info:
                with st.expander(name.replace('_', ' ').capitalize()):
                    st.json(info)
