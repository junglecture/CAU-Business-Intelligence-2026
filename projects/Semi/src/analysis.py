import pandas as pd
import networkx as nx

def compute_country_similarity():
    df = pd.read_csv("data/netflix_country_summary.csv")
    countries = df["country_name"].unique()
    country_shows = {c: set(df[df["country_name"] == c]["show_title"].unique()) for c in countries}
    
    results = []
    for c1 in countries:
        for c2 in countries:
            if c1 != c2:
                s1 = country_shows[c1]
                s2 = country_shows[c2]
                intersection = len(s1.intersection(s2))
                union = len(s1.union(s2))
                similarity = round((intersection / union) * 100, 1) if union > 0 else 0
                results.append({"Country_A": c1, "Country_B": c2, "Shared_Titles": intersection, "Taste_Similarity_Pct": similarity})
                
    sim_df = pd.DataFrame(results)
    sim_df.to_csv("data/country_similarity_matrix.csv", index=False)
    print("Country similarity matrix computed.")
    return sim_df

def build_influence_network():
    survey_df = pd.read_csv("data/survey_responses.csv")
    from data_processing import clean_country_name
    survey_df["viewer_country"] = survey_df.iloc[:, 1].apply(clean_country_name)
    origin_col = survey_df.columns[7]
    
    G = nx.DiGraph()
    for _, row in survey_df.iterrows():
        viewer = row["viewer_country"]
        origins = str(row[origin_col]).split(";")
        for org in origins:
            org = org.strip()
            if "Japan" in org: target = "Japan"
            elif "United States" in org: target = "United States"
            elif "South Korea" in org: target = "South Korea"
            elif "China" in org: target = "China"
            elif "France" in org: target = "France"
            else: continue
            
            if G.has_edge(target, viewer):
                G[target][viewer]["weight"] += 1
            else:
                G.add_edge(target, viewer, weight=1)
    return G

if __name__ == "__main__":
    compute_country_similarity()
    build_influence_network()