"""Hotel complaint dashboard - Team ESILV.

Run from the team folder:  streamlit run app/app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

RES = Path(__file__).resolve().parent.parent / "results"
TOPIC_LABELS = {
    "noise": "Noise", "cleanliness": "Cleanliness", "staff": "Staff", "room": "Room",
    "food": "Food & breakfast", "price": "Price", "facilities": "Facilities", "location": "Location",
}

st.set_page_config(page_title="Hotel complaint priorities", layout="wide")


@st.cache_data
def load():
    pri = pd.read_csv(RES / "hotel_priorities.csv")
    trend = pd.read_csv(RES / "hotel_topic_trend.csv")
    impact = pd.read_csv(RES / "topic_impact.csv", index_col=0)
    nat = pd.read_csv(RES / "nationality_topics.csv", index_col=0)
    return pri, trend, impact, nat


pri, trend, impact, nat = load()
hotels = pri.drop_duplicates("Hotel_Name").set_index("Hotel_Name")

st.title("What makes hotel guests unhappy?")
st.caption("515K Booking.com reviews, 1,492 hotels in 6 European countries (2015-2017). "
           "Priority = share of reviews mentioning a topic x points that topic costs on the review score.")

col_a, col_b = st.columns([1, 2])
with col_a:
    country = st.selectbox("Country", ["All"] + sorted(hotels["country"].unique()))
    pool = hotels if country == "All" else hotels[hotels["country"] == country]
    pool = pool[pool["reviews"] >= 50].sort_values("reviews", ascending=False)
    hotel = st.selectbox(f"Hotel ({len(pool)} with 50+ reviews)", pool.index)

h = hotels.loc[hotel]
rows = pri[pri["Hotel_Name"] == hotel].sort_values("rank")

with col_b:
    m1, m2, m3 = st.columns(3)
    m1.metric("Reviews", f"{int(h['reviews']):,}")
    m2.metric("Average guest score", f"{h['avg_score']:.2f} / 10")
    m3.metric("Reviews scored 6 or less", f"{h['low_share']:.0%}")

st.subheader("Fix first")
top = rows.head(3)
cards = st.columns(3)
for card, (_, r) in zip(cards, top.iterrows()):
    card.markdown(f"**{int(r['rank'])}. {TOPIC_LABELS[r['topic']]}**")
    card.write(f"Mentioned in {r['mention_share']:.0%} of reviews, "
               f"costs about {r['points_lost']:.2f} points each time.")

left, right = st.columns(2)
with left:
    st.markdown("**All topics for this hotel**")
    chart = rows.assign(Topic=rows["topic"].map(TOPIC_LABELS))
    fig = px.bar(chart.sort_values("priority"), x="priority", y="Topic", orientation="h",
                 hover_data={"mention_share": ":.1%", "points_lost": ":.2f"})
    fig.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=0), xaxis_title="Priority score", yaxis_title=None)
    st.plotly_chart(fig, width="stretch")
with right:
    st.markdown("**Share of reviews mentioning each top-3 topic, by quarter**")
    t = trend[trend["Hotel_Name"] == hotel]
    t = t.melt(id_vars=["quarter"], value_vars=list(top["topic"]), var_name="topic", value_name="share")
    t["topic"] = t["topic"].map(TOPIC_LABELS)
    fig = px.line(t, x="quarter", y="share", color="topic", markers=True)
    fig.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=0), yaxis_tickformat=".0%",
                      xaxis_title=None, yaxis_title=None, legend_title=None)
    st.plotly_chart(fig, width="stretch")

with st.expander("How much does each topic cost? (all hotels)"):
    imp = impact.rename(index=TOPIC_LABELS).reset_index(names="Topic")
    st.dataframe(imp, hide_index=True, width="stretch")

with st.expander("Market view: complaints by guest nationality (top 20 nationalities)"):
    st.caption("A market view, not a cultural profile: shares depend on which hotels each group stays in.")
    view = nat.drop(columns="reviews").rename(columns=TOPIC_LABELS)
    st.dataframe(view.style.format("{:.1%}").background_gradient(axis=None, cmap="Blues"), width="stretch")
