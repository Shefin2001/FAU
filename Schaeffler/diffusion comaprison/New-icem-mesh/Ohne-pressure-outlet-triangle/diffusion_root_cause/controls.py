"""[OPUS] Control checks: (1) time-matched v6e4 vs v7, (2) lean / law / dx where the gap air sits,
(3) within one snapshot set: is a gap cell more likely to be mixed if its column leans / is non-uniform (position-matched)?"""
import numpy as np, pandas as pd
from colstack import gap_walls
d = pd.read_csv("out/gm_all.csv")
print("(1) time matched"); q = d[(d.t > .379) & (d.t < .425) & d.run.isin(["v6e4", "v7", "v6e3", "s2", "v4e4"])]
print(q.pivot_table(index=["zone", "t"], columns="run", values="D").round(4).to_string())
print("\n(2) geometry of inlet gap cells at the centre line, x 2.3-3.54, z<0.06 (where the air enters)")
for c in ["sim2", "v4", "v6", "v7", "v8", "v9"]:
    s = np.load(f"out/cs_{c}.npz", allow_pickle=True); C = s["C"]; m = (C[:, 0] > 2.3) & (C[:, 0] < 3.54) & (C[:, 2] < .06) & (s["nl"] >= 8)
    r = []
    for k in np.unique(s["col"][m]):
        l = s["Ly"][s["col"] == k]; r.append(l.max() / l.min())
    print(f" {c:5s} lean x-y p50/p95 {np.percentile(abs(s['lean_x'][m]),50):.2f}/{np.percentile(abs(s['lean_x'][m]),95):.2f} deg, lean z-y p95 {np.percentile(abs(s['lean_z'][m]),95):.2f},"
          f" layer max/min p50/p95 {np.median(r):.2f}/{np.percentile(r,95):.2f}, dx p50 {np.median(s['Lx'][m])*1e3:.1f}, dz p50 {np.median(s['Lz'][m])*1e3:.1f} um")
print("\n(3) v6e4 and v4e4, t>=0.5, h 5-60 um inlet: mixed-cell time share vs lean, z-matched (rank corr inside z/h bins)")
from scipy.stats import spearmanr
for run, tag in (("v6e4", "v6"), ("v4e4", "v4"), ("s2", "sim2")):
    g = np.load(f"out/gm_{run}.npz"); hb = np.load(f"out/hb_{tag}.npz"); C, L, E = hb["C"], hb["L"], hb["E"]
    a = g["a"][np.array(g["t"]) >= .49]; mix = ((a > .05) & (a < .95)).mean(0)
    yt, yb = gap_walls(C[:, 0], C[:, 2]); h = (yb - yt) * 1e3; lean = np.degrees(np.arccos(np.clip(np.abs(E[:, 1, 1]), 0, 1)))
    out = []
    for z0, z1 in ((0, .06), (.06, .3), (.3, .8), (.8, 1.8)):
        for h0, h1 in ((5, 20), (20, 60)):
            m = (C[:, 0] < 3.54) & (C[:, 2] >= z0) & (C[:, 2] < z1) & (h >= h0) & (h < h1)
            if m.sum() > 200 and mix[m].max() > 0: out.append(f"z{z0}-{z1} h{h0}-{h1}: lean p50 {np.median(lean[m]):.1f} mixed {mix[m].mean():.3f} rho(lean) {spearmanr(lean[m], mix[m])[0]:+.2f} rho(h) {spearmanr(h[m], mix[m])[0]:+.2f}")
    print(run); print("   " + "\n   ".join(out))
