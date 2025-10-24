import argparse, pandas as pd
from .loader import load_and_map
from .normalize import normalize_frames
from .matcher import match
from .report import export_excel

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True, help="Client listing CSV path")
    ap.add_argument("--b", required=True, help="Extracted/OCR/ERP CSV path")
    ap.add_argument("--out", required=True, help="Output CSV path")
    args = ap.parse_args()

    A = load_and_map(args.a, "a")
    B = load_and_map(args.b, "b")
    A, B = normalize_frames(A, B)
    out = match(A, B)

    out.to_csv(args.out, index=False)
    export_excel(out, args.out.replace(".csv", ".xlsx"))
    print("Saved:", args.out, "and Excel report.")
