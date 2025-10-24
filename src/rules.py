def amount_match(a, b, tol_abs: float, tol_pct: float):
    if a is None or b is None: return False
    if abs(a - b) <= tol_abs: return True
    if a != 0 and abs(a - b)/abs(a) <= tol_pct: return True
    if b != 0 and abs(a - b)/abs(b) <= tol_pct: return True
    return False

def date_within(a, b, days: int):
    if a is None or b is None: return False
    if str(a) == "NaT" or str(b) == "NaT": return False
    delta = abs((a - b).days)
    return delta <= days
