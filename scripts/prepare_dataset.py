import pandas as pd
import hashlib
import re
import os

df = pd.read_csv("data/raw/db_drug_interactions.csv")

def clean_text(value):
    value = str(value).lower().strip()
    value = re.sub(r"\s+", " ", value)
    return value

df["drug1"] = df["Drug 1"].apply(clean_text)
df["drug2"] = df["Drug 2"].apply(clean_text)
df["description"] = df["Interaction Description"].apply(clean_text)

def detect_severity(text):
    if any(word in text for word in ["contraindicated", "fatal", "life-threatening", "severe", "avoid"]):
        return "major"
    if any(word in text for word in ["monitor", "caution", "increase", "decrease", "may"]):
        return "moderate"
    return "minor"

df["severity"] = df["description"].apply(detect_severity)

def make_id(row):
    a, b = sorted([row["drug1"], row["drug2"]])
    return hashlib.md5(f"{a}|{b}".encode()).hexdigest()

df["interaction_id"] = df.apply(make_id, axis=1)

df = df[["interaction_id", "drug1", "drug2", "severity", "description"]]
df = df.drop_duplicates(subset=["interaction_id"])

os.makedirs("data/processed", exist_ok=True)
os.makedirs("data/exports", exist_ok=True)

df.to_csv("data/processed/interactions_clean.csv", index=False)
df.to_excel("data/exports/interactions_clean.xlsx", index=False)

print("DONE")
print("Clean rows:", len(df))