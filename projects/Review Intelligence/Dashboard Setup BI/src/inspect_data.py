from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / 'data' / 'Womens Clothing E-Commerce Reviews.csv'

df = pd.read_csv(DATA_PATH)

print('=== DATASET OVERVIEW ===')
print('Rows:', len(df))
print('Columns:', len(df.columns))
print('\nColumn names:')
for name in df.columns:
    print('-', name)

print('\n=== RECOMMENDATION LABELS ===')
print(df['Recommended IND'].value_counts().sort_index().rename(index={0: 'Not recommended', 1: 'Recommended'}))
print('\nPercentages:')
print((df['Recommended IND'].value_counts(normalize=True).sort_index() * 100).round(2).rename(index={0: 'Not recommended', 1: 'Recommended'}))

print('\n=== MISSING VALUES ===')
print(df.isna().sum())

print('\n=== TOP 10 CLOTHING CATEGORIES ===')
print(df['Class Name'].value_counts().head(10))

print('\n=== INITIAL DATA QUALITY CHECK ===')
print('Rows without review text:', df['Review Text'].isna().sum())
print('Rows without recommendation label:', df['Recommended IND'].isna().sum())
print('Fully duplicated rows:', df.duplicated().sum())
print('\nInspection complete. No changes made to the original dataset.')
