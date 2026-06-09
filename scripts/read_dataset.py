import pandas as pd

# قراءة الملف
df = pd.read_csv(
    "data/raw/db_drug_interactions.csv"
)

# أول 5 صفوف
print(df.head())

# أسماء الأعمدة
print(df.columns)

# عدد الصفوف
print("ROWS:", len(df))