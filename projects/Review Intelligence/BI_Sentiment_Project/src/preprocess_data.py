from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

INPUT_FILE = DATA_DIR / "Womens Clothing E-Commerce Reviews.csv"

df = pd.read_csv(INPUT_FILE)

print("=== ORIGINAL DATA ===")
print("Total reviews:", len(df))

# 1. Remove rows without usable review text or labels
df = df.dropna(subset=["Review Text", "Recommended IND"]).copy()
df["Review Text"] = df["Review Text"].astype(str).str.strip()
df = df[df["Review Text"] != ""].copy()

print("Reviews after removing missing text:", len(df))

# 2. Remove duplicate review texts to avoid leakage
before = len(df)
df = df.drop_duplicates(subset=["Review Text"], keep="first").copy()

print("Duplicate review texts removed:", before - len(df))

# 3. Handle missing category information
for col in ["Division Name", "Department Name", "Class Name"]:
    df[col] = df[col].fillna("Unknown")

# 4. Remove unnecessary index column
df = df.drop(columns=["Unnamed: 0"], errors="ignore")

# 5. Confirm labels are integers
df["Recommended IND"] = df["Recommended IND"].astype(int)

print("\n=== CLEANED DATA ===")
print("Total usable reviews:", len(df))
print("\nRecommendation distribution:")
print(df["Recommended IND"].value_counts())
print("\nRecommendation percentages:")
print(df["Recommended IND"].value_counts(normalize=True) * 100)

# 6. Split into training (80%), validation (10%), test (10%)
train_df, temp_df = train_test_split(
    df,
    test_size=0.20,
    random_state=42,
    stratify=df["Recommended IND"]
)

val_df, test_df = train_test_split(
    temp_df,
    test_size=0.50,
    random_state=42,
    stratify=temp_df["Recommended IND"]
)

# 7. Save the prepared datasets
train_df.to_csv(DATA_DIR / "train.csv", index=False)
val_df.to_csv(DATA_DIR / "validation.csv", index=False)
test_df.to_csv(DATA_DIR / "test.csv", index=False)

print("\n=== DATASET SPLIT ===")
print("Training reviews:", len(train_df))
print("Validation reviews:", len(val_df))
print("Testing reviews:", len(test_df))

print("\nPreprocessing completed successfully!")
