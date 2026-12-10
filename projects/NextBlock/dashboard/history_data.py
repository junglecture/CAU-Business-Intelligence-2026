from pathlib import Path

import pandas as pd
import streamlit as st


DATA_PATH = Path(__file__).resolve().parents[1] / "data/public/historical_cafe_dataset_v1_1.csv"


@st.cache_data
def load_history(path: Path, modified_at: int) -> pd.DataFrame:
    # Include the file modification time in the cache key.
    return pd.read_csv(path, dtype={"area": str}).sort_values("quarter")
