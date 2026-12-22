"""[OPUS] Which law the across-gap (y) cell heights follow in each mesh, per region, from colstack outputs.
Inlet half only (x < 3.54) so the emulated half meshes (v8, v9) compare like for like."""
import numpy as np, os
OUT = os.path.join(os.path.dirname(__file__), "out")
CASES = ["sim2", "v4", "v6", "v7", "v8", "v9"]
REG = {  # name: (x0, x1, z0, z1)
    "feed lane x0.5-1.6 z<0.6":   (0.5, 1.6, 0.0, 0.6),
    "inlet wedge x1.6-3.0 z<0.6": (1.6135, 3.0, 0.0, 0.6),
    "contact x3.0-3.54 z<0.6":    (3.0, 3.54, 0.0, 0.6),
    "side x1.6-3.54 z0.6-1.9":    (1.6135, 3.54, 0.6, 1.9265),
}


def classify(s):
    """s: layer fractions of one column (track -> ball)."""
    r = s[1:] / s[:-1]; n = s.size
    sym = np.max(np.abs(s - s[::-1])) / s.mean() < 0.05
    mm = s.max() / s.min()
    if mm < 1.05: return "uniform"
    mid = np.argmax(s)
    if sym and abs(mid - (n - 1) / 2) <= 1: return "bigeometric (symmetric)"
    if np.all(r > 0.99) or np.all(r < 1.01): return "geometric one-sided"
    return "asymmetric two-sided"


rows = []
for c in CASES:
    d = np.load(os.path.join(OUT, f"cs_{c}.npz"), allow_pickle=True)
    C, Ly, col, k, nl, h = d["C"], d["Ly"] * 1e3, d["col"], d["k"], d["nl"], d["h"] * 1e3
    lx, lz = d["lean_x"], d["lean_z"]
    full = nl >= 8
    print(f"\n=== {c}")
    for rn, (x0, x1, z0, z1) in REG.items():
        m = full & (C[:, 0] > x0) & (C[:, 0] < x1) & (C[:, 2] > z0) & (C[:, 2] < z1)
        cols = np.unique(col[m])
        if cols.size == 0: print(f"  {rn}: none"); continue
        cls = {}; S = []; W = []; MX = []; NR = []; MM = []
        o = np.lexsort((k, col)); co = col[o]; nlo = nl[o]; Lyo = Ly[o]
        starts = np.searchsorted(co, cols)
        for cc, st in zip(cols, starts):
            n = int(nlo[st]); s = Lyo[st:st + n]
            if s.size != n: continue
            hh = s.sum(); f = s / hh
            cls[classify(f)] = cls.get(classify(f), 0) + 1
            W.append((s[0], s[-1])); MX.append(s.max()); MM.append(f.max() / f.min()); NR.append(np.max(np.maximum(s[1:] / s[:-1], s[:-1] / s[1:])))
            if n == 10 or n == 12: S.append(np.interp(np.linspace(0, 1, 11), np.r_[0, np.cumsum(f)], np.r_[0, np.cumsum(f)]))
        W = np.array(W); tot = sum(cls.values())
        main = max(cls, key=cls.get)
        lam = " | ".join(f"{a} {100*b/tot:.0f}%" for a, b in sorted(cls.items(), key=lambda t: -t[1]))
        print(f"  {rn}: {tot} cols, layers {np.median(nl[m]):.0f}, h p50 {np.median(h[m]):.1f} um")
        print(f"     law: {lam}")
        print(f"     wall cell track/ball p50 {np.median(W[:,0]):.1f}/{np.median(W[:,1]):.1f} um | thickest cell p50/p95 {np.median(MX):.1f}/{np.percentile(MX,95):.1f} um"
              f" | max/min frac p50 {np.median(MM):.2f} | nbr ratio p50/p95/max {np.median(NR):.3f}/{np.percentile(NR,95):.3f}/{np.max(NR):.3f}")
        print(f"     lean in x-y plane p50/p95 |deg| {np.median(np.abs(lx[m])):.1f}/{np.percentile(np.abs(lx[m]),95):.1f}"
              f" | lean in z-y plane p50/p95 {np.median(np.abs(lz[m])):.1f}/{np.percentile(np.abs(lz[m]),95):.1f}")
        rows.append((c, rn, main, tot, np.median(W[:, 0]), np.median(MX), np.median(MM), np.percentile(NR, 95),
                     np.median(np.abs(lx[m])), np.percentile(np.abs(lx[m]), 95)))
np.save(os.path.join(OUT, "layerlaw_rows.npy"), np.array(rows, dtype=object))
