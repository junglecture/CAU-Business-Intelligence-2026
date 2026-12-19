"""Retrospective request review workspace. Launch with run_demo.py."""
from pathlib import Path
from html import escape
import sqlite3
import math
import sys
import pandas as pd
import pydeck as pdk
import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.display_labels import descriptor_label
from src.review_workspace import load_reviews, save_review, STATUSES, ACTIONS

st.set_page_config(page_title='ThreePT · 민원 검토', page_icon='📍', layout='wide')
PREDICTIONS = ROOT / 'outputs/validation_experiments.parquet'
if not PREDICTIONS.exists():
    PREDICTIONS = ROOT / 'outputs/validation_model_comparison.parquet'
TYPE_NAMES = {'HEAT/HOT WATER': '난방·온수', 'Street Condition': '도로 상태'}
BOROUGHS = {'BRONX': '브롱크스', 'BROOKLYN': '브루클린', 'MANHATTAN': '맨해튼',
            'QUEENS': '퀸스', 'STATEN ISLAND': '스태튼아일랜드', 'Unspecified': '지역 미상'}
MODEL_NAMES = {'lightgbm': 'LightGBM', 'logistic': 'Logistic Regression',
    'decision_tree': 'Decision Tree', 'random_forest': 'Random Forest',
    'lightgbm_without_history': 'LightGBM (without history features)'}

st.markdown('''<style>
.block-container {max-width:1480px;padding-top:2.3rem;padding-bottom:3rem;}
h1 {letter-spacing:-.045em;font-size:2.2rem !important;}
h2,h3 {letter-spacing:-.025em;}
[data-testid="stMetric"] {border:1px solid #dce4ee;border-radius:14px;padding:16px 20px;}
[data-testid="stMetricValue"] {font-size:1.8rem;}
[data-testid="stSidebar"] {border-right:1px solid #dce4ee;}
[data-testid="stSidebar"] .block-container {padding-top:2rem;}
[data-testid="stDataFrame"] {border-radius:12px;}
.stButton button,.stDownloadButton button {border-radius:9px;}
.request-summary {display:flex;justify-content:space-between;align-items:center;gap:24px;background:#f5f8fd;border:1px solid #e1e8f2;border-radius:14px;padding:22px 24px;margin-bottom:18px;}
.request-summary .eyebrow {color:#2563eb;font-size:13px;font-weight:600;margin-bottom:6px;}
.request-summary h3 {margin:0;padding:0;font-size:21px;line-height:1.5;}
.request-meta {color:#64748b;font-size:13px;margin-top:10px;line-height:1.8;}
.request-score {min-width:115px;text-align:right;flex-shrink:0;}
.request-score small {color:#64748b;font-size:12px;}
.request-score strong {display:block;color:#2563eb;font-size:30px;line-height:1.4;}
.context-grid,.action-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:12px 0 22px;}
.context-card {padding:17px 20px;border:1px solid #e1e8f2;border-radius:12px;}
.context-card .label {font-size:14px;color:#475569;}
.context-card strong {display:block;font-size:25px;margin:5px 0 2px;color:#18263b;}
.context-card small {font-size:12px;color:#64748b;}
.action-card {padding:15px 18px;border-radius:10px;background:#f5f8fd;display:flex;gap:10px;align-items:flex-start;}
.action-number {color:#2563eb;font-size:13px;font-weight:700;}
.action-card strong {font-size:14px;display:block;margin-bottom:4px;}
.action-card span {font-size:13px;color:#64748b;line-height:1.6;}
@media(max-width:760px) {.context-grid,.action-grid {grid-template-columns:1fr;} .request-summary {padding:18px;gap:12px;align-items:flex-start;} .request-summary h3 {font-size:18px;} .request-score {min-width:80px;} .request-score strong {font-size:25px;}}
</style>''', unsafe_allow_html=True)


@st.cache_data
def load_data(dataset_stamp, prediction_stamp):
    source = pd.read_parquet(ROOT / 'data/processed/dataset.parquet')
    predictions = pd.read_parquet(PREDICTIONS)
    fields = ['unique_key', 'descriptor', 'borough', 'zip', 'channel', 'latitude',
              'longitude', 'recent_same_type_zip', 'recent_same_type_nearby', 'open_same_type_zip']
    data = predictions.merge(source[fields], on='unique_key', validate='one_to_one', how='left', indicator=True)
    if not data['_merge'].eq('both').all():
        raise ValueError('예측 결과와 원본 데이터의 민원 ID가 일치하지 않습니다.')
    data['week'] = data.created_date.dt.to_period('W-SUN').dt.start_time
    data['month_start'] = data.created_date.dt.to_period('M').dt.start_time
    return data


def number(value):
    return '정보 없음' if pd.isna(value) else f'{int(value):,}건'


try:
    data = load_data((ROOT / 'data/processed/dataset.parquet').stat().st_mtime_ns,
                     PREDICTIONS.stat().st_mtime_ns)
except (OSError, ValueError, KeyError) as error:
    st.error(f'민원 목록을 불러오지 못했습니다. 데이터와 모델 결과 파일을 확인해주세요. {error}')
    st.stop()
if data.empty:
    st.info('표시할 민원이 없습니다.')
    st.stop()

with st.sidebar:
    st.markdown('### ThreePT')
    st.caption('NYC 311 · 민원 검토 지원')
    st.divider()
    st.markdown('#### 검토할 범위')
    period_mode = st.radio('조회 단위', ['월간', '주간'], horizontal=True)
    if period_mode == '월간':
        period = st.selectbox('접수 월', sorted(data.month_start.unique()),
            format_func=lambda v: f'{pd.Timestamp(v):%Y년 %m월}')
        period_start = pd.Timestamp(period)
        period_end = period_start + pd.offsets.MonthBegin(1)
    else:
        period = st.selectbox('접수 주간', sorted(data.week.unique()),
            format_func=lambda v: f'{pd.Timestamp(v):%Y.%m.%d} – {pd.Timestamp(v)+pd.Timedelta(days=6):%m.%d}')
        period_start = pd.Timestamp(period)
        period_end = period_start + pd.Timedelta(days=7)
    borough = st.selectbox('담당 지역', ['전체'] + sorted(data.borough.dropna().unique().tolist()),
        format_func=lambda v: BOROUGHS.get(v, v))
    complaint = st.selectbox('담당 업무', list(TYPE_NAMES),
        format_func=lambda v: TYPE_NAMES[v] + ' 담당')
    budget = st.selectbox('살펴볼 민원 수', ['50건', '10건', '상위 10%'],
        help='선택한 담당 업무·기간·지역 안에서 검토할 건수입니다. 두 업무에서 각각 50건을 선택하면 총 100건입니다.')
    with st.expander('추천 설정'):
        available = [k for k in MODEL_NAMES if k + '_score' in data]
        model = st.selectbox('추천 모델', available, format_func=lambda k: MODEL_NAMES[k])
        st.caption('모델마다 점수의 기준이 다릅니다. 점수는 같은 모델 안에서 순위를 비교하는 참고값입니다.')
    st.divider()
    st.caption('과거 데이터 시연\n\n2024년 1–6월 신규 접수 기록을 사용합니다. 현재 미처리 목록과는 다를 수 있습니다.')

st.caption('검토 지원 / 신규 접수 민원')
st.title(f'{TYPE_NAMES[complaint]} · 조기 점검 목록')
st.write('신규 접수 민원 중 처리가 늦어질 가능성이 높은 대상을 찾아, 배정과 현장 확인이 원활하게 진행되는지 점검합니다.')
st.caption('담당 업무 안에서 순위를 정합니다. 선택한 과거 기간의 신규 접수 기록을 활용한 시연입니다.')
region = BOROUGHS.get(borough, borough)
st.caption(f'{period_start:%Y.%m.%d} – {period_end-pd.Timedelta(days=1):%Y.%m.%d}  ·  {period_mode}  ·  {region}  ·  {TYPE_NAMES.get(complaint, complaint)}')

candidates = data.loc[data.created_date.ge(period_start) & data.created_date.lt(period_end)]
candidates = candidates.loc[candidates.complaint_type.eq(complaint)]
if borough != '전체':
    candidates = candidates.loc[candidates.borough.eq(borough)]
if candidates.empty:
    st.info('이 조건에 해당하는 민원이 없습니다. 지역이나 조회 기간을 바꿔주세요.')
    st.stop()
count = {'50건': 50, '10건': 10, '상위 10%': math.ceil(len(candidates)*.1)}[budget]
score = model + '_score'
ranked = candidates.sort_values([score, 'created_date', 'unique_key'], ascending=[False, True, True]).head(count).copy()
ranked['순위'] = range(1, len(ranked)+1)
reviews = load_reviews()
ranked['검토 상태'] = ranked.unique_key.map(lambda k: reviews.get(str(k), {}).get('review_status', '미검토'))
ranked['다음 조치'] = ranked.unique_key.map(lambda k: reviews.get(str(k), {}).get('next_action', '미정'))
ranked['검토 메모'] = ranked.unique_key.map(lambda k: reviews.get(str(k), {}).get('memo', ''))
ranked['검토 기록 시각 (UTC)'] = ranked.unique_key.map(lambda k: reviews.get(str(k), {}).get('updated_at', ''))
locations = ranked.dropna(subset=['latitude', 'longitude'])
a,b,c = st.columns(3)
a.metric('범위 내 접수 민원', number(len(candidates)))
b.metric('우선 검토 대상', number(len(ranked)))
c.metric('목록 중 검토 완료', f'{int(ranked["검토 상태"].eq("검토 완료").sum()):,} / {len(ranked):,}건')
st.write('')

left, right = st.columns([1.15, 1], gap='large')
with left:
    st.subheader('검토 목록')
    st.caption(f'{TYPE_NAMES[complaint]} 신규 신고 중 점검할 {len(ranked):,}건입니다. 아래에서 민원을 선택하세요.')
    display = ranked[['순위', 'unique_key', 'complaint_type', '검토 상태', score]].copy()
    display['complaint_type'] = display.complaint_type.map(TYPE_NAMES)
    display = display.rename(columns={'unique_key': '민원 번호', 'complaint_type':'유형', 'borough':'지역', score:'지연 예측 점수'})
    st.dataframe(display, hide_index=True, width='stretch', height=350,
        column_config={'지연 예측 점수':st.column_config.ProgressColumn(min_value=0,max_value=1,format='%.3f'),
                       '순위':st.column_config.NumberColumn(width='small')})
    ids = ranked.unique_key.tolist()
    if st.session_state.get('selected_request') not in ids:
        st.session_state['selected_request'] = ids[0]
    labels = {r.unique_key:f'{r["순위"]}위 · {TYPE_NAMES[r.complaint_type]} · #{r.unique_key}' for _,r in ranked.iterrows()}
    selected = st.selectbox('상세를 확인할 민원', ids, key='selected_request', format_func=lambda k:labels[k])
    # Export only information required for the review workflow, without labels/model internals.
    export = ranked[['순위','unique_key','created_date','complaint_type','borough','zip',score,'검토 상태','다음 조치','검토 메모','검토 기록 시각 (UTC)']].rename(
        columns={'unique_key':'민원 번호','created_date':'접수 시각','complaint_type':'유형','borough':'지역','zip':'우편번호',score:'지연 예측 점수'})
    st.download_button('검토 목록 저장 · CSV', export.to_csv(index=False).encode('utf-8-sig'),
        file_name=f'review_{"heat" if complaint == "HEAT/HOT WATER" else "street"}_{period_start:%Y%m%d}.csv', mime='text/csv')
row = ranked.loc[ranked.unique_key.eq(selected)].iloc[0]
with right:
    st.subheader('민원 위치')
    st.caption('파란 점은 검토 대상, 주황색 점은 선택한 민원입니다.')
    if not locations.empty:
        points = locations[['unique_key','latitude','longitude',score]].copy()
        points['score_text'] = points[score].map(lambda v:f'{v:.3f}')
        points['color'] = points.unique_key.map(lambda k:[249,115,22,255] if k==selected else [37,99,235,170])
        points['radius'] = points.unique_key.map(lambda k:11 if k==selected else 5)
        points = points.sort_values('radius')
        center = locations[['latitude','longitude']].median()
        st.pydeck_chart(pdk.Deck(map_provider='carto',map_style='light',
            initial_view_state=pdk.ViewState(latitude=float(center.latitude),longitude=float(center.longitude),zoom=9.5 if borough=='전체' else 10.5),
            layers=[pdk.Layer('ScatterplotLayer',data=points,get_position='[longitude, latitude]',
                get_fill_color='color',get_radius='radius',radius_units='pixels',pickable=True)],
            tooltip={'text':'민원 #{unique_key}\n지연 예측 점수 {score_text}'}),height=350)
    else:
        st.info('이 목록에는 위치 정보가 있는 민원이 없습니다.')
    missing = len(ranked)-len(locations)
    st.caption(f'지도 표시 {len(locations):,}건 · 위치 정보 없음 {missing}건 · 지도 배경을 보려면 인터넷 연결이 필요합니다.')
    if pd.isna(row.latitude) or pd.isna(row.longitude):
        st.caption('선택한 민원은 좌표가 없어 목록과 상세 정보로 확인해주세요.')

st.divider()
st.subheader('민원 상세')
with st.container():
    title = escape(descriptor_label(row.descriptor))
    category = escape(TYPE_NAMES[row.complaint_type])
    area = escape(str(BOROUGHS.get(row.borough,row.borough)))
    postal = escape(str(row['zip']))
    request_id = escape(str(selected))
    st.markdown(f"""<div class="request-summary">
<div><div class="eyebrow">{category} · #{request_id}</div><h3>{title}</h3>
<div class="request-meta">{area} · 우편번호 {postal}<br>접수 {row.created_date:%Y.%m.%d %H:%M}</div></div>
<div class="request-score"><small>지연 예측 점수</small><strong>{row[score]:.3f}</strong></div></div>""", unsafe_allow_html=True)
    st.markdown('**접수 당시 신고 현황**')
    cards = []
    for field,label,period_label in [
        ('recent_same_type_nearby','주변 신고','접수 전 7일 · 같은 유형'),
        ('recent_same_type_zip','같은 우편번호 신고','접수 전 7일 · 같은 유형'),
        ('open_same_type_zip','같은 우편번호 미처리','접수 당시 · 같은 유형')]:
        cards.append(f'<div class="context-card"><div class="label">{label}</div><strong>{number(row[field])}</strong><small>{period_label}</small></div>')
    st.markdown('<div class="context-grid">' + ''.join(cards) + '</div>',unsafe_allow_html=True)
    st.markdown('**검토할 사항**')
    actions = [('01','배정 확인','담당 부서에 배정됐는지, 인계가 누락되지 않았는지 확인'),
               ('02','현장 확인','방문·점검 일정이 잡혔는지, 반복 신고와 연결되는지 확인'),
               ('03','협의 확인','추가 자료나 다른 부서의 협의가 필요한지 확인')]
    action_cards = ''.join(f'<div class="action-card"><div class="action-number">{n}</div><div><strong>{title}</strong><span>{text}</span></div></div>' for n,title,text in actions)
    st.markdown('<div class="action-grid">' + action_cards + '</div>',unsafe_allow_html=True)
    st.markdown('**검토 기록**')
    st.caption('이 컴퓨터에 저장하는 업무 메모입니다. 검토 완료는 현장 문제가 해결됐다는 뜻이 아닙니다.')
    record = reviews.get(str(selected), {})
    with st.form(f'review_form_{selected}'):
        status_col, action_col = st.columns(2)
        status = status_col.selectbox('검토 상태', STATUSES,
            index=STATUSES.index(record.get('review_status', '미검토')), key=f'status_{selected}')
        action = action_col.selectbox('다음 조치', ACTIONS,
            index=ACTIONS.index(record.get('next_action', '미정')), key=f'action_{selected}')
        memo = st.text_area('확인 내용·메모', value=record.get('memo', ''), max_chars=2000,
            placeholder='예: 현장 확인 일정 확인 필요. 같은 건물의 반복 신고인지 확인 예정.', key=f'memo_{selected}')
        submitted = st.form_submit_button('검토 기록 저장', type='primary')
    if submitted:
        try:
            save_review(selected, status, action, memo)
            st.session_state['review_saved'] = str(selected)
            st.rerun()
        except (OSError, ValueError, sqlite3.Error) as error:
            st.error(f'저장하지 못했습니다: {error}')
    if st.session_state.get('review_saved') == str(selected):
        st.success('검토 기록을 저장했습니다. 목록과 CSV에도 반영됩니다.')
        del st.session_state['review_saved']
    if record.get('updated_at'):
        st.caption('최근 저장: ' + pd.Timestamp(record['updated_at']).tz_convert('Asia/Seoul').strftime('%Y.%m.%d %H:%M KST'))

    with st.expander('예측에 영향을 준 정보 자세히 보기'):
        if model.startswith('lightgbm'):
            from src.explain_prediction import explain
            try:
                contributions = explain(model,selected)
                descriptor_rows = contributions['항목'].eq('세부 유형')
                contributions.loc[descriptor_rows, '값'] = contributions.loc[descriptor_rows, '값'].map(descriptor_label)
                contributions['영향 방향'] = contributions['기여도'].map(lambda v:'지연 가능성을 높임' if v>0 else '지연 가능성을 낮춤')
                st.dataframe(contributions[['항목','값','영향 방향']],hide_index=True,width='stretch')
                st.caption('선택한 민원의 예측에 영향이 큰 8개 정보입니다. 통계적 관계이며 지연의 실제 원인을 입증하지 않습니다.')
            except (OSError,ValueError,KeyError) as error:
                st.info(f'예측 설명을 불러오지 못했습니다: {error}')
        else:
            st.write('개별 예측 설명은 추천 설정에서 LightGBM을 선택하면 확인할 수 있습니다.')

with st.expander('이 화면의 데이터와 추천 기준'):
    st.write('2023년 기록으로 학습하고 2024년 상반기 신규 신고를 비교하는 과거 데이터 시연입니다. 선택한 월 또는 주의 신고를 모아 정렬하며, 실제 검토 시점의 전체 미처리 목록을 재구성한 화면은 아닙니다.')
    st.write('장기 지연 기준은 2023년 유형별 처리 시간 상위 10%의 경계입니다. 난방·온수는 81.5시간, 도로 상태는 186.9시간입니다. 공식 처리 기한은 아닙니다.')
    st.write(f'현재 모델: {MODEL_NAMES[model]}. 추천은 개별 신고 단위이며 같은 문제로 추정되는 신고가 여러 번 포함될 수 있습니다. 전화 등 모든 접수 경로를 포함합니다.')
    st.write('배정 여부·현장 방문 일정·부서 협의 상태는 이 데이터에 없으므로 담당자가 별도 확인합니다. 조기 점검으로 실제 처리 시간이 줄어드는지는 운영 검증이 필요합니다.')
    st.caption('민원 수와 지역 필터는 선택한 월 또는 주에 적용됩니다. 월간·주간은 조회 범위이며 최근 신고 수는 항상 각 민원 접수 전 7일 기준입니다. 목록 저장 파일에는 실제 정답이나 평가용 데이터가 포함되지 않습니다.')
