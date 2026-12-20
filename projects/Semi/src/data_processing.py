import os
import pandas as pd

def clean_country_name(val):
    if pd.isna(val):
        return "Unknown"
    v = str(val).strip().lower()
    if "french" in v or "france" in v:
        return "France"
    elif "denmark" in v or "danish" in v:
        return "Denmark"
    elif "korea" in v:
        return "South Korea"
    elif "china" in v:
        return "China"
    elif "bulgaria" in v:
        return "Bulgaria"
    elif "swiss" in v or "switzerland" in v:
        return "Switzerland"
    return val.strip().title()

def process_survey_data(filepath="data/survey_responses.csv"):
    df = pd.read_csv(filepath)
    col_mapping = {
        df.columns[1]: "country",
        df.columns[2]: "age_group",
        df.columns[3]: "platforms",
        df.columns[4]: "watch_hours_category",
        df.columns[5]: "favorite_genres",
        df.columns[6]: "foreign_watch_frequency",
        df.columns[7]: "foreign_content_origin",
        df.columns[8]: "subtitle_preference",
        df.columns[9]: "discovery_channel",
        df.columns[10]: "cultural_influence_score",
        df.columns[11]: "favorite_foreign_title"
    }
    df = df.rename(columns=col_mapping)
    df["country"] = df["country"].apply(clean_country_name)
    df["cultural_influence_score"] = pd.to_numeric(df["cultural_influence_score"], errors="coerce").fillna(3)
    return df

def process_official_netflix_data(filepath="data/all-weeks-countries.csv"):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return None

    sep = "\t" if filepath.endswith(".tsv") else ","
    try:
        df_netflix = pd.read_csv(filepath, sep=sep, encoding="utf-8")
    except UnicodeDecodeError:
        df_netflix = pd.read_csv(filepath, sep=sep, encoding="latin-1")

    df_netflix.columns = [c.strip().lower() for c in df_netflix.columns]
    
    df_filtered = df_netflix[df_netflix["country_name"].notna()].copy()
    
    summary = df_filtered.groupby(["country_name", "category", "show_title"]).agg(
        weeks_in_top10=("cumulative_weeks_in_top_10", "max"),
        best_rank=("weekly_rank", "min")
    ).reset_index()
    
    summary.to_csv("data/netflix_country_summary.csv", index=False)
    print("Official Netflix data processed for all countries successfully.")
    return summary

if __name__ == "__main__":
    process_survey_data()
    process_official_netflix_data()