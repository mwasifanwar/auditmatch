import re, os, yaml, pandas as pd
from dateutil import parser as dparser

def load_config(path="config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

def pick_col(df: pd.DataFrame, candidates: list[str]):
    cols = {c.lower(): c for c in df.columns}
    for name in candidates:
        if name.lower() in cols:
            return cols[name.lower()]
    return None

def safe_parse_date(x):
    if pd.isna(x): return pd.NaT
    try:
        return pd.to_datetime(dparser.parse(str(x), dayfirst=False, fuzzy=True))
    except:
        return pd.NaT

def normalize_vendor(v: str, strip_terms=None):
    if pd.isna(v): return ""
    s = str(v).lower()
    s = re.sub(r"[^a-z0-9\s&\-\.]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    if strip_terms:
        for t in strip_terms:
            s = s.replace(f" {t.lower()} ", " ")
            if s.endswith(" "+t.lower()): s = s[:-(len(t)+1)]
            if s.startswith(t.lower()+" "): s = s[(len(t)+1):]
        s = re.sub(r"\s+", " ", s).strip()
    return s
