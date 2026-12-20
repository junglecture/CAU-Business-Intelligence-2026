import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
from sklearn.decomposition import PCA

from src.data_processing import process_survey_data, process_official_netflix_data
from src.country_metadata import get_continent, get_primary_language, get_language_group

st.set_page_config(page_title="GlobalStream Analytics", layout="wide")

if not os.path.exists("data/netflix_country_summary.csv"):
    process_official_netflix_data()

netflix_df = pd.read_csv("data/netflix_country_summary.csv")
survey_df = process_survey_data()

all_available_countries = sorted(netflix_df["country_name"].unique())


def _count_multiselect(series, label_map=None, split_commas=False):
    """Count occurrences in a semicolon-delimited survey column."""
    tokens = series.dropna().astype(str).str.split(";").explode().str.strip()
    if label_map:
        tokens = tokens.replace(label_map)
    if split_commas:
        tokens = tokens.str.split(",").explode().str.strip()
        if label_map:
            tokens = tokens.replace(label_map)
    tokens = tokens[tokens != ""]
    return tokens.value_counts().sort_values(ascending=True)


def render_survey_section():
    st.subheader("Field Survey Ground Truth (Chung-Ang University Sample)")
    st.write("Empirical insights into how international students discover, consume, and engage with foreign streaming content.")

    survey_countries = sorted(survey_df["country"].unique())
    selected_survey_countries = st.multiselect(
        "Filter by Respondent Nationality:",
        options=survey_countries,
        default=survey_countries
    )
    filtered_survey = (
        survey_df[survey_df["country"].isin(selected_survey_countries)]
        if selected_survey_countries
        else survey_df.iloc[0:0]
    )

    total_resp = len(filtered_survey)
    unique_nations = filtered_survey["country"].nunique() if total_resp > 0 else 0
    avg_influence = round(filtered_survey["cultural_influence_score"].mean(), 1) if total_resp > 0 else 0.0
    orig_lang_pct = round(
        (filtered_survey["subtitle_preference"].astype(str).str.contains("Original language", case=False, na=False).sum() / total_resp) * 100, 1
    ) if total_resp > 0 else 0.0

    sm1, sm2, sm3, sm4 = st.columns(4)
    sm1.metric("Respondents", total_resp)
    sm2.metric("Nationalities Represented", unique_nations)
    sm3.metric("Avg Cultural Influence", f"{avg_influence} / 5")
    sm4.metric("Original Language Share", f"{orig_lang_pct}%")

    if total_resp == 0:
        st.info("Select at least one nationality above to view survey insights.")
        return

    platform_labels = {
        "YouTube (for shows / series)": "YouTube",
        "Local country platform (e.g., Canal+, TVING, Wavve, Globoplay, etc.)": "Local Platform",
        "Crunchy roll": "Crunchyroll"
    }
    discovery_labels = {
        "Social media buzz (TikTok, Instagram, Twitter/X)": "Social Media Buzz",
        "Streaming platform recommendations (Homepage / Top 10)": "Platform Recommendations",
        "Recommendations from friends or family": "Friends & Family",
        "Online forums and communities (Reddit, Discord)": "Online Forums",
        "Trailers on YouTube": "YouTube Trailers"
    }

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        disc_counts = _count_multiselect(filtered_survey["discovery_channel"], label_map=discovery_labels)
        fig_disc = px.bar(
            x=disc_counts.values,
            y=disc_counts.index,
            orientation="h",
            title="Discovery Channels for Foreign Content",
            labels={"x": "Mentions", "y": "Channel"},
            color_discrete_sequence=["#2563eb"]
        )
        fig_disc.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_disc, use_container_width=True)

    with col_s2:
        sub_counts = filtered_survey["subtitle_preference"].value_counts()
        fig_sub = px.pie(
            names=sub_counts.index,
            values=sub_counts.values,
            hole=0.4,
            title="Viewing Preferences (Subtitles vs Dubbing)",
            color_discrete_sequence=["#2563eb", "#10b981", "#60a5fa"]
        )
        fig_sub.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_sub, use_container_width=True)

    col_s3, col_s4 = st.columns(2)
    with col_s3:
        plat_counts = _count_multiselect(filtered_survey["platforms"], label_map=platform_labels, split_commas=True)
        fig_plat = px.bar(
            x=plat_counts.values,
            y=plat_counts.index,
            orientation="h",
            title="Streaming Platforms Used Regularly",
            labels={"x": "Respondents", "y": "Platform"},
            color_discrete_sequence=["#10b981"]
        )
        fig_plat.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_plat, use_container_width=True)

    with col_s4:
        genre_counts = _count_multiselect(filtered_survey["favorite_genres"])
        fig_genre = px.bar(
            x=genre_counts.values,
            y=genre_counts.index,
            orientation="h",
            title="Top Favorite Genres",
            labels={"x": "Selections", "y": "Genre"},
            color_discrete_sequence=["#2563eb"]
        )
        fig_genre.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_genre, use_container_width=True)

    col_s5, col_s6 = st.columns(2)
    with col_s5:
        origin_counts = _count_multiselect(filtered_survey["foreign_content_origin"])
        fig_origin = px.bar(
            x=origin_counts.values,
            y=origin_counts.index,
            orientation="h",
            title="Most Watched Foreign Content Origins",
            labels={"x": "Mentions", "y": "Region / Country"},
            color_discrete_sequence=["#10b981"]
        )
        fig_origin.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_origin, use_container_width=True)

    with col_s6:
        freq_counts = filtered_survey["foreign_watch_frequency"].value_counts()
        fig_freq = px.bar(
            x=freq_counts.index,
            y=freq_counts.values,
            title="Foreign Content Watching Frequency",
            labels={"x": "Frequency", "y": "Respondents"},
            color_discrete_sequence=["#2563eb"]
        )
        fig_freq.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_freq, use_container_width=True)

    st.markdown("#### Respondent Profiles & Cultural Impact")
    display_cols = [
        "country",
        "age_group",
        "watch_hours_category",
        "foreign_watch_frequency",
        "subtitle_preference",
        "cultural_influence_score",
        "favorite_foreign_title"
    ]
    table_df = filtered_survey[display_cols].copy()
    table_df["favorite_foreign_title"] = table_df["favorite_foreign_title"].fillna("—")
    st.dataframe(
        table_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "country": st.column_config.TextColumn("Nationality"),
            "age_group": st.column_config.TextColumn("Age Group"),
            "watch_hours_category": st.column_config.TextColumn("Weekly Hours"),
            "foreign_watch_frequency": st.column_config.TextColumn("Foreign Watch Freq."),
            "subtitle_preference": st.column_config.TextColumn("Audio / Subtitles"),
            "cultural_influence_score": st.column_config.NumberColumn("Cultural Impact (1-5)", format="%d / 5"),
            "favorite_foreign_title": st.column_config.TextColumn("Favorite Foreign Title")
        }
    )


KEY_GLOBAL_MARKETS = [
    "France", "Germany", "Spain", "Italy", "Denmark",
    "United Kingdom", "United States", "Brazil", "Mexico", "Argentina",
    "South Korea", "Japan", "India", "Thailand", "Turkey",
    "Poland", "South Africa", "Nigeria", "Australia", "Egypt",
    "Saudi Arabia", "Canada", "Portugal"
]

CONTINENT_COLORS = {
    "Europe": "#2563eb",
    "Asia": "#f59e0b",
    "North America": "#10b981",
    "South America": "#ec4899",
    "Africa": "#8b5cf6",
    "Oceania": "#06b6d4",
    "Other": "#94a3b8"
}

LANGUAGE_COLORS = {
    "English": "#10b981",
    "Spanish": "#ec4899",
    "French": "#2563eb",
    "Arabic": "#8b5cf6",
    "German": "#06b6d4",
    "Portuguese": "#f97316",
    "Other Languages": "#f59e0b"
}


@st.cache_data
def compute_taste_map_data(df):
    """Compute pairwise Jaccard taste similarity, shared title counts, and PCA 2D coordinates."""
    pivot = df.pivot_table(
        index="country_name",
        columns="show_title",
        values="weeks_in_top10",
        aggfunc="max",
        fill_value=0
    )
    binary = (pivot > 0).astype(float)
    inter = binary.values @ binary.values.T
    row_sums = binary.values.sum(axis=1)
    union = row_sums[:, None] + row_sums[None, :] - inter
    jaccard = np.where(union > 0, (inter / union) * 100.0, 0.0)

    countries = binary.index
    sim_df = pd.DataFrame(jaccard, index=countries, columns=countries)
    shared_df = pd.DataFrame(inter.astype(int), index=countries, columns=countries)

    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(sim_df.values)
    explained = pca.explained_variance_ratio_ * 100.0

    pca_df = pd.DataFrame({
        "country_name": countries,
        "PC1": coords[:, 0],
        "PC2": coords[:, 1],
        "total_titles": row_sums.astype(int),
        "continent": [get_continent(c) for c in countries],
        "primary_language": [get_primary_language(c) for c in countries],
        "language_group": [get_language_group(c) for c in countries]
    })
    return sim_df, shared_df, pca_df, explained


def _build_pca_scatter(plot_df, color_col, color_map, explained, show_labels):
    """Build a clean 2D PCA scatter plot colored by continent or language group."""
    df_local = plot_df.copy()
    df_local["label"] = df_local["country_name"] if show_labels else ""

    fig = px.scatter(
        df_local,
        x="PC1",
        y="PC2",
        color=color_col,
        color_discrete_map=color_map,
        category_orders={color_col: list(color_map.keys())},
        text="label",
        hover_name="country_name",
        hover_data={
            "continent": True,
            "primary_language": True,
            "total_titles": True,
            "PC1": False,
            "PC2": False,
            "label": False
        },
        labels={
            "PC1": f"Taste Dimension 1 ({explained[0]:.1f}% var.)",
            "PC2": f"Taste Dimension 2 ({explained[1]:.1f}% var.)",
            "continent": "Continent",
            "primary_language": "Primary Language",
            "total_titles": "Unique Top 10 Titles",
            color_col: ""
        }
    )
    fig.update_traces(
        marker=dict(size=10 if show_labels else 8, line=dict(width=0.8, color="#0f172a")),
        textposition="top center",
        textfont=dict(size=10)
    )
    x_pad = (df_local["PC1"].max() - df_local["PC1"].min()) * 0.14
    y_pad = (df_local["PC2"].max() - df_local["PC2"].min()) * 0.16
    fig.update_layout(
        height=480,
        margin=dict(l=0, r=10, t=15, b=95),
        xaxis=dict(range=[df_local["PC1"].min() - x_pad, df_local["PC1"].max() + x_pad]),
        yaxis=dict(range=[df_local["PC2"].min() - y_pad, df_local["PC2"].max() + y_pad]),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.2,
            xanchor="left",
            x=0,
            title_text=""
        )
    )
    return fig


def render_global_netflix_section():
    tab1, tab2, tab3, tab4 = st.tabs([
        "Level 1: Single Country Inspector",
        "Level 2: Bilateral Country Matcher",
        "Level 3: Global Content Diffusion",
        "Level 4: Cultural Taste Map (PCA)"
    ])

    with tab1:
        st.subheader("Level 1: National Viewing Profile (Single Country Analysis)")

        selected_country = st.selectbox(
            "Select Country to Inspect:",
            all_available_countries,
            index=all_available_countries.index("France") if "France" in all_available_countries else 0
        )
        category_filter = st.radio("Content Category:", ["All", "Films", "TV"], horizontal=True)

        country_data = netflix_df[netflix_df["country_name"] == selected_country]

        filtered = country_data.copy()
        if category_filter != "All":
            filtered = filtered[filtered["category"] == category_filter]

        top_shows = filtered.sort_values(by="weeks_in_top10", ascending=False).head(10)

        total_titles = len(filtered)
        longest_hit_weeks = filtered["weeks_in_top10"].max() if total_titles > 0 else 0
        longest_hit_title = filtered.loc[filtered["weeks_in_top10"].idxmax(), "show_title"] if total_titles > 0 else "N/A"
        avg_weeks = round(filtered["weeks_in_top10"].mean(), 1) if total_titles > 0 else 0

        format_counts = country_data["category"].value_counts()
        tv_share = round((format_counts.get("TV", 0) / len(country_data)) * 100, 1) if len(country_data) > 0 else 0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Unique Titles Analyzed", total_titles)
        m2.metric("Longest Running Hit", f"{longest_hit_weeks} Wks", help=longest_hit_title)
        m3.metric("Average Lifespan in Top 10", f"{avg_weeks} Wks")
        m4.metric("TV Series Share (Overall)", f"{tv_share}%")

        col_left, col_right = st.columns([2, 1])

        with col_left:
            st.markdown(f"Top 10 Most Enduring Titles in {selected_country} (Cumulative Weeks in Top 10):")
            fig_bar = px.bar(
                top_shows,
                x="weeks_in_top10",
                y="show_title",
                orientation="h",
                color="category",
                color_discrete_map={"Films": "#2563eb", "TV": "#10b981"},
                labels={"weeks_in_top10": "Weeks in Top 10", "show_title": "Title", "category": "Format"}
            )
            fig_bar.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_right:
            st.markdown(f"Format Consumption Split in {selected_country}:")
            fig_pie = px.pie(
                names=format_counts.index,
                values=format_counts.values,
                hole=0.4,
                color=format_counts.index,
                color_discrete_map={"Films": "#2563eb", "TV": "#10b981"}
            )
            fig_pie.update_layout(margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown(f"Hit Longevity Distribution in {selected_country}:")
        fig_hist = px.histogram(
            filtered,
            x="weeks_in_top10",
            nbins=20,
            labels={"weeks_in_top10": "Cumulative Weeks in Top 10"},
            color_discrete_sequence=["#2563eb"]
        )
        fig_hist.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_hist, use_container_width=True)

    with tab2:
        st.subheader("Level 2: Bilateral Taste Similarity (Country vs Country)")
        st.write("Measures the catalog overlap of popular hits between two national markets.")

        colA, colB = st.columns(2)
        default_c1 = all_available_countries.index("France") if "France" in all_available_countries else 0
        default_c2 = (
            all_available_countries.index("Switzerland")
            if "Switzerland" in all_available_countries
            else (1 if len(all_available_countries) > 1 else 0)
        )

        c1 = colA.selectbox("Select Country 1:", all_available_countries, index=default_c1)
        c2 = colB.selectbox("Select Country 2:", all_available_countries, index=default_c2)

        df1 = netflix_df[netflix_df["country_name"] == c1]
        df2 = netflix_df[netflix_df["country_name"] == c2]

        s1 = set(df1["show_title"])
        s2 = set(df2["show_title"])

        shared_shows = sorted(list(s1.intersection(s2)))
        union_shows = s1.union(s2)

        similarity_score = round((len(shared_shows) / len(union_shows)) * 100, 1) if len(union_shows) > 0 else 0

        col_metric1, col_metric2, col_metric3 = st.columns(3)
        col_metric1.metric(f"Total Hits in {c1}", len(s1))
        col_metric2.metric(f"Total Hits in {c2}", len(s2))
        col_metric3.metric("Shared Common Hits", len(shared_shows))

        col_vis1, col_vis2 = st.columns([1, 2])

        with col_vis1:
            st.markdown("Cultural Overlap Gauge:")
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=similarity_score,
                number={"suffix": "%"},
                title={"text": "Taste Similarity"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#2563eb"},
                    "steps": [
                        {"range": [0, 30], "color": "#f1f5f9"},
                        {"range": [30, 60], "color": "#cbd5e1"},
                        {"range": [60, 100], "color": "#93c5fd"}
                    ]
                }
            ))
            fig_gauge.update_layout(height=280, margin=dict(l=45, r=45, t=50, b=20))
            st.plotly_chart(fig_gauge, use_container_width=True)

        with col_vis2:
            st.markdown(f"Top 10 Shared Hits Comparison (Weeks in Top 10 in {c1} vs {c2}):")
            if c1 == c2:
                st.info(f"You selected **{c1}** for both markets. Pick two different countries to compare bilateral taste overlap.")
            if shared_shows:
                top_shared_names = (
                    df1[df1["show_title"].isin(shared_shows)]
                    .groupby("show_title", as_index=False)["weeks_in_top10"]
                    .max()
                    .sort_values(by="weeks_in_top10", ascending=False)["show_title"]
                    .head(10)
                    .tolist()
                )

                comp_data = []
                for t in top_shared_names:
                    w1 = df1[df1["show_title"] == t]["weeks_in_top10"].max()
                    comp_data.append({"Title": t, "Weeks": w1, "Country": c1})
                    if c1 != c2:
                        w2 = df2[df2["show_title"] == t]["weeks_in_top10"].max()
                        comp_data.append({"Title": t, "Weeks": w2, "Country": c2})

                comp_df = pd.DataFrame(comp_data)

                fig_comp = px.bar(
                    comp_df,
                    x="Weeks",
                    y="Title",
                    color="Country",
                    barmode="group",
                    orientation="h",
                    color_discrete_map={c1: "#2563eb", c2: "#10b981"},
                    labels={"Weeks": "Weeks in Top 10", "Title": "Shared Show"}
                )
                fig_comp.update_layout(yaxis=dict(autorange="reversed"), height=300, margin=dict(l=0, r=0, t=10, b=0))
                st.plotly_chart(fig_comp, use_container_width=True)
            else:
                st.info("No common titles found between these two countries in the Top 10 records.")

    with tab3:
        st.subheader("Level 3: Global Content Diffusion (Country to World)")
        st.write("Analyzes cross-border reach and tracks how individual titles travel across international markets.")

        global_diffusion = netflix_df.groupby("show_title").agg(
            countries_count=("country_name", "nunique"),
            total_weeks_worldwide=("weeks_in_top10", "sum"),
            category=("category", "first")
        ).reset_index()

        top_global_hits = global_diffusion.sort_values(by=["countries_count", "total_weeks_worldwide"], ascending=False).head(10)

        col_g1, col_g2 = st.columns([1, 1])

        with col_g1:
            st.markdown("Top 10 Universal Hits (Ranked by Number of Countries Reached):")
            fig_global = px.bar(
                top_global_hits,
                x="countries_count",
                y="show_title",
                orientation="h",
                color="category",
                color_discrete_map={"Films": "#2563eb", "TV": "#10b981"},
                labels={"countries_count": "Countries in Top 10", "show_title": "Title"}
            )
            fig_global.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig_global, use_container_width=True)

        with col_g2:
            st.markdown("Track Global Footprint for Any Title:")
            all_titles = sorted(netflix_df["show_title"].unique())
            selected_title = st.selectbox("Select Title:", all_titles, index=0)

            title_footprint = (
                netflix_df[netflix_df["show_title"] == selected_title]
                .groupby("country_name", as_index=False)["weeks_in_top10"]
                .max()
                .sort_values(by="weeks_in_top10", ascending=False)
            )

            st.metric(f"Countries Reached by '{selected_title}'", len(title_footprint))

            fig_footprint = px.bar(
                title_footprint,
                x="country_name",
                y="weeks_in_top10",
                labels={"country_name": "Country", "weeks_in_top10": "Weeks in Top 10"},
                color="weeks_in_top10",
                color_continuous_scale="Blues"
            )
            fig_footprint.update_layout(margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig_footprint, use_container_width=True)

    with tab4:
        st.subheader("Level 4: Global Cultural Taste Maps (PCA)")
        st.write("Projects Netflix markets into a 2D taste space using PCA on Top 10 catalog overlap (60.8% variance explained). Closer countries share more similar viewing tastes.")

        sim_df, shared_df, pca_df, explained = compute_taste_map_data(netflix_df)

        map_scope = st.radio(
            "Countries Shown on PCA Maps:",
            ["Key Global Markets (Readable)", "All 94 Countries"],
            horizontal=True,
            key="pca_map_scope"
        )

        if map_scope == "Key Global Markets (Readable)":
            pca_plot_df = pca_df[pca_df["country_name"].isin(KEY_GLOBAL_MARKETS)].copy()
            show_labels = True
        else:
            pca_plot_df = pca_df.copy()
            show_labels = False

        col_cont, col_lang = st.columns(2)

        with col_cont:
            st.markdown("#### By Continent")
            fig_cont = _build_pca_scatter(
                pca_plot_df,
                color_col="continent",
                color_map=CONTINENT_COLORS,
                explained=explained,
                show_labels=show_labels
            )
            st.plotly_chart(fig_cont, use_container_width=True)

        with col_lang:
            st.markdown("#### By Most Spoken Language")
            fig_lang = _build_pca_scatter(
                pca_plot_df,
                color_col="language_group",
                color_map=LANGUAGE_COLORS,
                explained=explained,
                show_labels=show_labels
            )
            st.plotly_chart(fig_lang, use_container_width=True)

        st.divider()
        st.subheader("Find Most Similar Markets to a Country")

        ctrl1, ctrl2 = st.columns([2, 1])
        default_target = all_available_countries.index("France") if "France" in all_available_countries else 0
        target_country = ctrl1.selectbox(
            "Select a Country:",
            all_available_countries,
            index=default_target,
            key="pca_target_country"
        )
        top_n = ctrl2.slider("Number of Similar Countries:", min_value=3, max_value=15, value=8, key="pca_top_n")

        target_sims = sim_df[target_country].drop(target_country).sort_values(ascending=False)
        top_similar = target_sims.head(top_n)

        top_sim_df = pd.DataFrame({
            "Country": top_similar.index,
            "Taste Similarity (%)": top_similar.values.round(1),
            "Shared Titles": [shared_df.loc[target_country, c] for c in top_similar.index],
            "Continent": [get_continent(c) for c in top_similar.index],
            "Language": [get_primary_language(c) for c in top_similar.index]
        })

        closest_country = top_sim_df.iloc[0]["Country"]
        closest_score = top_sim_df.iloc[0]["Taste Similarity (%)"]

        pm1, pm2, pm3 = st.columns(3)
        pm1.metric("Closest Market Match", closest_country, f"{closest_score}% similarity")
        pm2.metric("Shared Top 10 Titles (Top Match)", int(top_sim_df.iloc[0]["Shared Titles"]))
        pm3.metric("Region & Language", get_continent(target_country), get_primary_language(target_country), delta_color="off")

        col_sim, col_world = st.columns([2, 3])

        with col_sim:
            st.markdown(f"#### Top {top_n} Most Similar to {target_country}")
            fig_top_sim = px.bar(
                top_sim_df.sort_values("Taste Similarity (%)", ascending=True),
                x="Taste Similarity (%)",
                y="Country",
                orientation="h",
                hover_data=["Shared Titles", "Continent", "Language"],
                color="Taste Similarity (%)",
                color_continuous_scale="Blues",
                text="Taste Similarity (%)"
            )
            fig_top_sim.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig_top_sim.update_layout(
                height=340,
                margin=dict(l=0, r=45, t=25, b=0),
                coloraxis_showscale=False,
                xaxis=dict(range=[0, min(115, float(top_sim_df["Taste Similarity (%)"].max()) * 1.25)])
            )
            st.plotly_chart(fig_top_sim, use_container_width=True)

            st.dataframe(
                top_sim_df,
                use_container_width=True,
                hide_index=True,
                height=220
            )

        with col_world:
            st.markdown(f"#### Geographic Taste Similarity World Map ({target_country})")
            geo_df = pd.DataFrame({
                "country_name": sim_df.index,
                "Taste Similarity (%)": sim_df[target_country].values.round(1),
                "Shared Titles": shared_df[target_country].values
            })
            fig_geo = px.choropleth(
                geo_df,
                locations="country_name",
                locationmode="country names",
                color="Taste Similarity (%)",
                hover_name="country_name",
                hover_data=["Shared Titles"],
                color_continuous_scale="Blues",
                range_color=[0, 100]
            )
            fig_geo.update_geos(
                bgcolor="rgba(0,0,0,0)",
                showframe=False,
                showcoastlines=True,
                coastlinecolor="#475569",
                landcolor="#1e293b",
                lakecolor="rgba(0,0,0,0)"
            )
            fig_geo.update_layout(
                height=560,
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig_geo, use_container_width=True)


st.title("GlobalStream: Cross-Country Streaming Intelligence")
st.markdown("Business Intelligence Platform for International Content Strategy and Global Diffusion")

section = st.radio(
    "Select App Section:",
    options=[
        "Section 1: Audience Survey Ground Truth",
        "Section 2: Global Netflix Analytics (Levels 1–4)"
    ],
    horizontal=True,
    label_visibility="collapsed"
)
st.divider()

if section == "Section 1: Audience Survey Ground Truth":
    render_survey_section()
else:
    render_global_netflix_section()
