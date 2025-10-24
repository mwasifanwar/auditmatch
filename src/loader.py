import pandas as pd
from .utils import load_config, pick_col, safe_parse_date

def load_and_map(path: str, side: str):
    cfg = load_config()
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    m = cfg["columns"][side]

    inv = pick_col(df, m["invoice_no"])
    amt = pick_col(df, m["amount"])
    ven = pick_col(df, m.get("vendor", []))
    dat = pick_col(df, m.get("date", []))
    cur = pick_col(df, m.get("currency", []))

    if not inv or not amt:
        raise ValueError(f"{side}: Must have invoice_no and amount columns.")

    out = pd.DataFrame({
        "invoice_no": df[inv].astype(str).str.strip(),
        "amount": pd.to_numeric(df[amt], errors="coerce"),
        "vendor": df[ven].astype(str).str.strip() if ven else "",
        "date": df[dat] if dat else None,
        "currency": df[cur].astype(str).str.strip() if cur else "",
        "src_row": df.index
    })
    out["date"] = out["date"].apply(safe_parse_date)
    return out
