import pandas as pd
from pathlib import Path

def kpis(df: pd.DataFrame):
    total = len(df)
    match = (df["status"]=="MATCH").sum()
    disc = (df["status"]=="DISCREPANCY").sum()
    miss_a = (df["status"]=="MISSING_IN_A").sum()
    miss_b = (df["status"]=="MISSING_IN_B").sum()
    dup = (df["status"]=="DUPLICATE").sum()
    poss = (df["status"]=="POSSIBLE_MATCH").sum()
    return pd.DataFrame([{
        "total": total, "matches": match, "discrepancies": disc,
        "missing_in_a": miss_a, "missing_in_b": miss_b, "duplicates": dup,
        "possible_matches": poss, "match_rate_%": round(100*match/max(1,total),2)
    }])

def export_excel(df: pd.DataFrame, path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
        kpis(df).to_excel(writer, index=False, sheet_name="Summary")
        df[df["status"]=="MATCH"].to_excel(writer, index=False, sheet_name="Matches")
        df[df["status"]=="DISCREPANCY"].to_excel(writer, index=False, sheet_name="Discrepancies")
        df[df["status"]=="MISSING_IN_A"].to_excel(writer, index=False, sheet_name="Missing_in_A")
        df[df["status"]=="MISSING_IN_B"].to_excel(writer, index=False, sheet_name="Missing_in_B")
        df[df["status"]=="DUPLICATE"].to_excel(writer, index=False, sheet_name="Duplicates")
        df[df["status"]=="POSSIBLE_MATCH"].to_excel(writer, index=False, sheet_name="Possible_Matches")
