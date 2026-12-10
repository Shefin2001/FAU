"""Offline check of the journal's rep-menfill idea: oil-filled length of the mid-gap centre strip
(x 0..3.54 mm, z 0..0.05 mm, s_gap 0.4..0.6) for the late snapshots of Sim2 and v6."""
import numpy as np, h5py
from runs import RUNS, geom, datafiles

XC, RB, YB = 3.54, 9.525, 11.427
def s_gap(x, y, z):
    yt = 1.9 + z ** 2 / 32.4
    yb = YB - np.sqrt(np.abs(RB ** 2 - (x - XC) ** 2 - z ** 2))
    return (y - yt) / (yb - yt)

for k in ("s2", "v6e4", "v6e3"):
    g = np.load(geom(k)); c = g["xc"] * 1e3
    s = s_gap(c[:, 0], c[:, 1], c[:, 2])
    m = (c[:, 0] > 0) & (c[:, 0] < XC) & (c[:, 2] < 0.05) & (s > 0.35) & (s < 0.65)
    xe = np.arange(0, XC + 1e-9, 0.025); ix = np.digitize(c[m, 0], xe) - 1
    files = [(t, p) for t, p in datafiles(k) if t and t >= 0.8][-3:]
    for t, p in files:
        a = h5py.File(p, "r")["results/1/phase-2/cells/SV_VOF/1"][()][m]
        fill = np.array([a[ix == i].mean() if (ix == i).any() else np.nan for i in range(len(xe) - 1)])
        L = np.nansum(fill) * 0.025
        # strict 50 % criterion: most downstream bin that is mostly air
        air = np.where(fill < 0.5)[0]; x50 = xe[air.max() + 1] if air.size else 0
        print(f"{k:5s} t={t:5.3f}  fill length (rep-menfill/5e-5) = {L:5.2f} mm   3.54 - x_air50 = {XC - x50:5.2f} mm")
