import pandas as pd
from rapidfuzz import fuzz, process
from .utils import load_config
from .rules import amount_match, date_within

def _dedupe(df: pd.DataFrame, keys):
    return df.groupby(keys, dropna=False).size().reset_index(name="dup_count")

def _fuzzy_vendor(a_vendor_norm, b_list):
    if not a_vendor_norm: return ("", 0)
    choice, score, _ = process.extractOne(a_vendor_norm, b_list, scorer=fuzz.token_set_ratio)
    return (choice, score)

def match(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    cfg = load_config()
    tol_abs = cfg["amount"]["tolerance_abs"]
    tol_pct = cfg["amount"]["tolerance_pct"]
    days = cfg["date"]["tolerance_days"]
    vendor_thresh = cfg["vendor"]["fuzzy_threshold"]

    # strict merge by invoice_no_norm
    merged = a.merge(b, on="invoice_no_norm", how="outer", suffixes=("_a", "_b"), indicator=True)

    rows = []
    for _, r in merged.iterrows():
        status = ""
        issue = ""

        # existence
        if r["_merge"] == "left_only":
            status = "MISSING_IN_B"; issue = "Invoice appears in A, missing in B"
        elif r["_merge"] == "right_only":
            status = "MISSING_IN_A"; issue = "Invoice appears in B, missing in A"
        else:
            # both sides exist → evaluate
            am_ok = amount_match(r["amount_a"], r["amount_b"], tol_abs, tol_pct)
            dt_ok = date_within(r["date_a"], r["date_b"], days)

            # vendor check (fuzzy if both present)
            v_score = 100 if not r.get("vendor_norm_a") or not r.get("vendor_norm_b") else \
                fuzz.token_set_ratio(str(r["vendor_norm_a"]), str(r["vendor_norm_b"]))
            ven_ok = (v_score >= vendor_thresh)

            if am_ok and dt_ok and ven_ok:
                status = "MATCH"; issue = ""
            else:
                status = "DISCREPANCY"
                details = []
                if not am_ok: details.append("AMOUNT_MISMATCH")
                if not dt_ok: details.append("DATE_MISMATCH")
                if not ven_ok: details.append(f"VENDOR_MISMATCH({v_score})")
                issue = "|".join(details)

        rows.append({
            "invoice_no": r.get("invoice_no_a") or r.get("invoice_no_b"),
            "invoice_no_a": r.get("invoice_no_a"),
            "invoice_no_b": r.get("invoice_no_b"),
            "amount_a": r.get("amount_a"),
            "amount_b": r.get("amount_b"),
            "date_a": r.get("date_a"),
            "date_b": r.get("date_b"),
            "vendor_a": r.get("vendor_a"),
            "vendor_b": r.get("vendor_b"),
            "vendor_norm_a": r.get("vendor_norm_a"),
            "vendor_norm_b": r.get("vendor_norm_b"),
            "currency_a": r.get("currency_a"),
            "currency_b": r.get("currency_b"),
            "status": status,
            "issue": issue
        })

    out = pd.DataFrame(rows)

    # duplicates
    keys = cfg["dedupe"]["consider_keys"]
    dup_a = _dedupe(out.dropna(subset=[k+"_a" if k!="invoice_no" else "invoice_no_a" for k in keys]),
                    ["invoice_no_a","amount_a","vendor_a"])
    dup_b = _dedupe(out.dropna(subset=[k+"_b" if k!="invoice_no" else "invoice_no_b" for k in keys]),
                    ["invoice_no_b","amount_b","vendor_b"])

    out = out.merge(dup_a, how="left", left_on=["invoice_no_a","amount_a","vendor_a"], right_on=["invoice_no_a","amount_a","vendor_a"])
    out = out.rename(columns={"dup_count":"dup_count_a"})
    out = out.merge(dup_b, how="left", left_on=["invoice_no_b","amount_b","vendor_b"], right_on=["invoice_no_b","amount_b","vendor_b"])
    out = out.rename(columns={"dup_count":"dup_count_b"})

    out["dup_flag"] = ((out["dup_count_a"].fillna(0) > 1) | (out["dup_count_b"].fillna(0) > 1))
    out.loc[out["dup_flag"] & (out["status"]=="MATCH"), "status"] = "DUPLICATE"

    # possible matches by fuzzy vendor when missing on one side but same amount & close date
    need_candidates = out[(out["status"].isin(["MISSING_IN_A","MISSING_IN_B"]))].copy()
    if len(need_candidates):
        b_vendors = out["vendor_norm_b"].dropna().astype(str).unique().tolist()
        for i, r in need_candidates.iterrows():
            if r["status"] == "MISSING_IN_B" and pd.notna(r["amount_a"]) and pd.notna(r["date_a"]):
                # try find in B side with similar amount & date, vendor fuzzy
                candidates = out[out["invoice_no_b"].isna() == False]
                candidates = candidates[ candidates["amount_b"].notna() & candidates["date_b"].notna() ]
                candidates = candidates[candidates["date_b"].between(r["date_a"] - pd.Timedelta(days=days),
                                                                    r["date_a"] + pd.Timedelta(days=days))]
                candidates["am_ok"] = candidates["amount_b"].apply(lambda x: amount_match(r["amount_a"], x, tol_abs, tol_pct))
                cand2 = candidates[candidates["am_ok"]]
                if len(cand2):
                    vbest, vscore = _fuzzy_vendor(r["vendor_norm_a"], cand2["vendor_norm_b"].astype(str).tolist())
                    if vscore >= vendor_thresh:
                        out.loc[i, "status"] = "POSSIBLE_MATCH"
                        out.loc[i, "issue"] = f"SUGGEST_B_VENDOR≈{vbest}({vscore})"

    return out
