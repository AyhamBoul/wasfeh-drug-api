from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import re

app = FastAPI()

# Allow Flutter web and mobile to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

df = pd.read_csv("data/processed/interactions_clean.csv")

# Pre-build a sorted unique drug name list at startup for fast search
_all_drugs: list[str] = sorted(
    set(df["drug1"].tolist() + df["drug2"].tolist())
)

def clean_text(value: str) -> str:
    value = str(value).lower().strip()
    value = re.sub(r"\s+", " ", value)
    return value


@app.get("/")
def home():
    return {
        "message": "Drug Interaction API Running",
        "total_interactions": len(df),
        "total_drugs": len(_all_drugs),
    }


@app.get("/search")
def search_drugs(q: str, limit: int = 10):
    """Autocomplete: returns drug names that contain the query string."""
    q_clean = clean_text(q)
    if not q_clean:
        return {"results": []}

    # Prefix matches first, then contains matches
    prefix = [d for d in _all_drugs if d.startswith(q_clean)]
    contains = [d for d in _all_drugs if q_clean in d and not d.startswith(q_clean)]
    results = (prefix + contains)[:limit]

    return {"results": results}


@app.get("/check")
def check_interaction(drug1: str, drug2: str):
    """Check if two drugs interact. Returns severity + description."""
    d1 = clean_text(drug1)
    d2 = clean_text(drug2)

    result = df[
        ((df["drug1"] == d1) & (df["drug2"] == d2)) |
        ((df["drug1"] == d2) & (df["drug2"] == d1))
    ]

    if len(result) == 0:
        return {
            "found": False,
            "drug1": drug1,
            "drug2": drug2,
            "severity": "none",
            "description": "No known interaction found.",
        }

    row = result.iloc[0]

    return {
        "found": True,
        "drug1": row["drug1"],
        "drug2": row["drug2"],
        "severity": row["severity"],
        "description": row["description"],
    }
