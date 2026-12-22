"""[OPUS] Controlled test: a sharp oil front carried through a uniform row of cells, implicit VOF, bounded compressive face
value (NVD: min(2 c, 1), the beta = 2 slope limiter; an approximation of Fluent's 'Compressive', not its source code).
Only one factor changes at a time. Output: front thickness in cells (0.05..0.95) after travelling 100 cells and 'D length' sum 4a(1-a)."""
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
def run(Co, order=1, travel=100, n=260, sweeps=60, r=1.0, scheme="comp"):
    dx = np.ones(n); a = np.where(np.arange(n) < 60, 1.0, 0.0); am = a.copy(); u = 1.0; dt = Co
    for s in range(int(round(travel / Co))):
        b = a.copy(); bm = am.copy(); first = (order == 1 or s == 0); x = a.copy()
        c = Co if first else Co / 1.5; rhs0 = b if first else (4 * b - bm) / 3
        for k in range(sweeps):
            U = np.r_[1.0, x[:-1]]; Dn = np.r_[x[1:], x[-1]]; den = Dn - U
            t = np.where(np.abs(den) > 1e-12, (x - U) / np.where(np.abs(den) > 1e-12, den, 1), 0)
            lim = np.where((t > 0) & (t < 1), np.minimum(2 * t, 1) if scheme == "comp" else t, t)
            fc = (U + lim * den - x)                       # high-order correction on the outflow face
            fc = np.r_[0.0, fc]                            # inflow face: pure oil
            R = rhs0 - c * (fc[1:] - fc[:-1])
            A = diags([np.full(n, 1 + c), np.full(n - 1, -c)], [0, -1], format="csc"); R[0] += c
            y = spsolve(A, R); e = np.abs(y - x).max(); x = x + .5 * (y - x)
            if e < 1e-7: break
        am, a = a, np.clip(x, 0, 1)
    return ((a > .05) & (a < .95)).sum(), (4 * a * (1 - a)).sum(), a
print("\n Co   1st-order: cells / D   2nd-order: cells / D")
for Co in (.1, .25, .5, 1, 2, 3, 4, 5, 10):
    p = run(Co, 1); q = run(Co, 2); print(f"{Co:5.2f}   {p[0]:4d}  {p[1]:6.2f}        {q[0]:4d}  {q[1]:6.2f}", flush=True)
