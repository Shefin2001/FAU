"""max vertical cell-size ratio per column (track->ball, across the SHEET) for v7 and coarse variants"""
import sys, numpy as np, design_v9s as M, design_v4 as D, design_v7 as D7
def colstats(S):
    V = D.vertices(S); FK = D7.make_FK(S, V); out = []
    for (i, j, k), f in FK.items():
        if k != 0 or (i, j, 1) not in FK or FK[(i, j, 1)] is None: continue
        L0 = np.linalg.norm(V[i, j, 1] - V[i, j, 0]); L1 = np.linalg.norm(V[i, j, 2] - V[i, j, 1])
        d = np.r_[np.diff(f) * L0, np.diff(FK[(i, j, 1)]) * L1]
        rr = np.maximum(d[1:] / d[:-1], d[:-1] / d[1:]); out.append((rr.max(), L0 + L1, d[0] * 1e3, i, j))
    a = np.array(out); return a
for tag, r, nk, mw in [("v7", 1.0, (7, 5), 3)] + [(t, float(r), tuple(map(int, nk.split("/"))), 2) for t, r, nk in (a.split(":") for a in sys.argv[1:])]:
    S = M.configure(r, nk, 9 if tag != "v7" else None, m_wall=mw); a = colstats(S)
    air = a[:, 1] > 0.3
    print("%-10s nk %s  col ratio max %.2f (air %.2f, p95 air %.2f)  cols>2.5: %d" % (tag, nk, a[:, 0].max(), a[air, 0].max(), np.percentile(a[air, 0], 95), (a[:, 0] > 2.5).sum()), flush=True)

if False: pass
