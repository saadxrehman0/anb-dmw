"""One formatter for every number shown in the DMW (TREE B4.6).

Rule: compute from full-precision inputs, round ONCE, here, at display. Never round an
intermediate result, never re-round a printed figure, never type a figure by hand.
Rounding is half away from zero on the decimal value (same as Excel ROUND):
-19.4465 -> -19.4 ; 0.05 -> 0.1 ; -0.05 -> -0.1.
"""
from decimal import Decimal, ROUND_HALF_UP

def _q(x, dp):
    d = Decimal(repr(float(x)))           # the float's shortest exact decimal form
    return d.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)

def num(x, dp=1):
    """1234.5678 -> '1,234.6'"""
    q = _q(x, dp)
    if q == 0: q = abs(q)                 # no '-0.0'
    return f"{q:,.{dp}f}"

def pct(x, dp=1):
    """x already in percent: -19.4465 -> '-19.4%'"""
    return num(x, dp) + "%"

def change_pct(new, old, dp=1):
    """(new/old - 1) in percent, rounded once."""
    return pct((new / old - 1) * 100, dp)

def bps(x):
    """x in bps: -20.4 -> '(20) bps', 0 -> '0 bps'"""
    q = _q(x, 0)
    if q == 0: return "0 bps"
    return f"({abs(q):,.0f}) bps" if q < 0 else f"{q:,.0f} bps"

if __name__ == "__main__":
    assert pct(-19.446457) == "-19.4%"
    assert pct(-19.45) == "-19.5%"      # a true tie goes away from zero
    assert pct(0.05) == "0.1%" and pct(-0.04) == "0.0%"
    assert num(10182.37, 2) == "10,182.37"
    assert bps(-20.0) == "(20) bps" and bps(-0.3) == "0 bps"
    print("fmt self-test ok")
