import streamlit as st


st.set_page_config(page_title="Should I Open Here? | NextBlock", layout="wide")
st.html(
    """<style>
    .stMainBlockContainer { max-width: 77rem; padding-top: 2.25rem; }
    .stMainBlockContainer [data-testid="stMarkdownContainer"] hr { margin: 0.1rem 0; }
    </style>"""
)

page = st.navigation(
    [
        st.Page("pages/historical_trends.py", title="Historical Trends", default=True),
        st.Page("pages/area_map.py", title="Area Map", url_path="area-map"),
        st.Page("pages/risk_ranking.py", title="Risk Ranking", url_path="risk-ranking"),
        st.Page("pages/district_comparison.py", title="District Comparison", url_path="district-comparison"),
        st.Page("pages/model_evaluation.py", title="Model Evaluation", url_path="model-evaluation"),
    ],
    position="top",
)
page.run()
