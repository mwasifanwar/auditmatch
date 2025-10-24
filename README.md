# AuditMatch — Automated Invoice Matching & Discrepancy Detection

**What it does**
- Loads **Client Listing (A)** and **Extracted/OCR/ERP (B)** invoices.
- Normalizes vendor names, invoice numbers, dates, and amounts.
- Matches with a robust strategy:
  1. **Strict key**: invoice_no + amount (within tolerance) + date window.
  2. **Fallback**: fuzzy vendor match + invoice_no, or amount-only near matches.
- Flags discrepancies: **MISSING_IN_A / MISSING_IN_B**, **AMOUNT_MISMATCH**, **DATE_MISMATCH**, **VENDOR_MISMATCH**, **DUPLICATE**, **POSSIBLE_MATCH**.
- Exports a polished **Excel report** with separate sheets and color-coded issues.
- Includes a **Streamlit dashboard** and **FastAPI** for programmatic matching.

> Educational demo for audit workflows. Adjust thresholds in `config.yaml`.

---

## Quickstart

```bash
git clone https://github.com/<your-username>/auditmatch.git
cd auditmatch
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
