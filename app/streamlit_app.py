import streamlit as st, pandas as pd, plotly.express as px, os
from src.loader import load_and_map
from src.normalize import normalize_frames
from src.matcher import match
from src.report import kpis, export_excel

st.set_page_config(page_title="AuditMatch", layout="wide")
st.title("🧾 AuditMatch — Invoice Matching & Discrepancies")

a_path = st.text_input("Client listing (A)", "data/inputs/client_listing.csv")
b_path = st.text_input("Extracted / ERP (B)", "data/inputs/extracted.csv")
go = st.button("Run Matching")

if go:
    with st.spinner("Processing..."):
        A = load_and_map(a_path, "a")
        B = load_and_map(b_path, "b")
        A, B = normalize_frames(A, B)
        out = match(A, B)
        out_path = "data/outputs/match_result.csv"
        out.to_csv(out_path, index=False)
        export_excel(out, out_path.replace(".csv",".xlsx"))

    st.success("Done.")
    st.subheader("Summary")
    k = kpis(out)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total", int(k.loc[0,"total"]))
    c2.metric("Matches", int(k.loc[0,"matches"]))
    c3.metric("Discrepancies", int(k.loc[0,"discrepancies"]))
    c4.metric("Match Rate", f"{k.loc[0,'match_rate_%']}%")

    st.subheader("Status Distribution")
    fig = px.histogram(out, x="status")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Table (first 500 rows)")
    st.dataframe(out.head(500))

    st.download_button("Download CSV", out.to_csv(index=False), "match_result.csv")
    with open("data/outputs/audit_report.xlsx", "rb") as f:
        st.download_button("Download Excel Report", f.read(), "audit_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
