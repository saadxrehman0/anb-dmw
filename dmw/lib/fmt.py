"""One formatter for every number shown in the DMW (TREE B4.6).

Rule: compute from full-precision inputs, round ONCE, here, at display. Never round an
intermediate result, never re-round a printed figure, never type a figure by hand.
Rounding is half away from zero on the decimal value (same as Excel ROUND):
-19.4465 -> -19.4 ; 0.05 -> 0.1 ; -0.05 -> -0.1.
Binary floats miss most decimals by a hair: 9992.91 - 10110.56 is stored as -117.64999999999964, not -117.65, and
would show as -117.6. _q() clears that storage error (9 decimals, far below any source figure) before the one rounding.
"""
from decimal import Decimal, ROUND_HALF_UP

def _q(x, dp):
    d = Decimal(repr(round(float(x), 9)))  # the decimal meant, without the float's storage error
    return d.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)

def rnd(x, dp=1):
    """The shown figure as a number, where a rule works from shown figures (I2.3). Never Python's round(): 12.25 -> 12.2."""
    return float(_q(x, dp))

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
    assert num(9992.91 - 10110.56) == "-117.7" and num(11031.32 - 10949.27) == "82.1"   # exact ties -117.65, 82.05
    assert num(-117.6499) == "-117.6"   # a figure truly below the tie stays below it
    assert bps((5.29242 - 5.22742) * 100) == "7 bps" and rnd(12250000 / 1e6) == 12.3
    assert num(10182.37, 2) == "10,182.37"
    assert bps(-20.0) == "(20) bps" and bps(-0.3) == "0 bps"
    print("fmt self-test ok")
