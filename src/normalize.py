import pandas as pd
from .utils import load_config, normalize_vendor

def normalize_frames(a: pd.DataFrame, b: pd.DataFrame):
    cfg = load_config()
    strip_terms = cfg["vendor"]["strip_terms"]

    a = a.copy(); b = b.copy()
    a["vendor_norm"] = a["vendor"].apply(lambda x: normalize_vendor(x, strip_terms))
    b["vendor_norm"] = b["vendor"].apply(lambda x: normalize_vendor(x, strip_terms))
    a["invoice_no_norm"] = a["invoice_no"].str.lower().str.replace(r"[^a-z0-9\-]", "", regex=True)
    b["invoice_no_norm"] = b["invoice_no"].str.lower().str.replace(r"[^a-z0-9\-]", "", regex=True)
    return a, b
