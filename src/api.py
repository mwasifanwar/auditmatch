from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
from .loader import load_and_map
from .normalize import normalize_frames
from .matcher import match
from .report import kpis

app = FastAPI(title="AuditMatch API")

class MatchIn(BaseModel):
    a_path: str
    b_path: str

@app.post("/match")
def do_match(inp: MatchIn):
    A = load_and_map(inp.a_path, "a")
    B = load_and_map(inp.b_path, "b")
    A, B = normalize_frames(A, B)
    out = match(A, B)
    return {"kpis": kpis(out).to_dict(orient="records")[0],
            "rows": out.head(2000).to_dict(orient="records")}  # truncate for payload size
