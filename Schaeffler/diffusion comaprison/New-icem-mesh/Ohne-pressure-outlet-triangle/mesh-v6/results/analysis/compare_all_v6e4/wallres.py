"""Where is wall refinement missing? For every wall-adjacent cell on track and ball (Sim2 and v6 dt1e-4, late snapshot):
cell height (2 x centroid wall distance), oil fraction a, equivalent film = a x height. A wall cell with 0.05<a<0.9 holds a
film thinner than the cell (unresolved). Binned in x-z (0.5 x 0.25 mm) and by named region; also the fast air cells (>0.25 m/s).
usage: python wallres.py > wallres.txt   (writes fig7_wallres.png)"""
import h5py, numpy as np, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from runs import RUNS, geom, datafiles, HERE
import oilmaps_paths_local as op

SNAP = {"s2": 1.0, "v6e4": 0.96}
REG = [  # name, surface, x-range, z-range (mm)
    ("centre lane, inlet feed", "track", (-6, 2.3), (0, 0.3)),
    ("inlet side band (track)", "track", (-6, 2.3), (0.3, 3.0)),
    ("inlet wedge / meniscus (track)", "track", (2.3, 3.3), (0, 1.5)),
    ("contact (track)", "track", (3.3, 3.8), (0, 0.5)),
    ("outlet centre (track)", "track", (3.8, 6.0), (0, 0.6)),
    ("outlet / side bands (track)", "track", (3.8, 13), (0.6, 3.0)),
    ("ball, inlet wedge", "ball", (2.0, 3.3), (0, 0.8)),
    ("ball, outlet wedge", "ball", (3.8, 5.5), (0, 0.8)),
    ("ball flank, inlet side", "ball", (0.5, 3.54), (0.8, 3.2)),
    ("ball flank, outlet side", "ball", (3.54, 6.5), (0.8, 3.2)),
]
res = {}
for k in ("s2", "v6e4"):
    g = np.load(geom(k)); xc = g["xc"] * 1e3; c0 = g["f_c0"].astype(np.int64); fA = g["fA"]
    dT, dB = g["d_track"] * 1e6, g["d_ball"] * 1e6
    cas = RUNS[k][1]; ft = op.wall(cas, RUNS[k][5]); fb = op.wall(cas, RUNS[k][6])
    f = [p for t, p in datafiles(k) if t is not None and abs(t - SNAP[k]) < 1e-6][0]
    r = h5py.File(f, "r")["results/1"]; a = r["phase-2/cells/SV_VOF/1"][()]
    U = np.sqrt(sum(r[f"phase-1/cells/{q}/1"][()] ** 2 for q in ("SV_U", "SV_V", "SV_W")))
    out = {}
    for s, fc, d in (("track", ft, dT), ("ball", fb, dB)):
        c = c0[fc]; out[s] = dict(x=xc[c, 0], z=xc[c, 2], hc=2 * d[c], a=a[c], A=np.linalg.norm(fA[fc], axis=1))
    out["fast"] = xc[U > 0.25]
    res[k] = out

print("wall-cell resolution by region (wetted = a>0.05; unresolved = 0.05<a<0.9; film = a x cell height)")
print(f"{'region':32s} {'run':5s} {'cell h [um] med':>15s} {'wetted':>7s} {'unresolved %':>12s} {'film in unres. [um] p25/med':>27s} {'fast air cells':>14s}")
for name, s, (x0, x1), (z0, z1) in REG:
    for k in ("s2", "v6e4"):
        W = res[k][s]; m = (W["x"] >= x0) & (W["x"] < x1) & (W["z"] >= z0) & (W["z"] < z1)
        wet = m & (W["a"] > 0.05); un = wet & (W["a"] < 0.9)
        film = (W["a"] * W["hc"])[un]
        fa = res[k]["fast"]; nf = ((fa[:, 0] >= x0) & (fa[:, 0] < x1) & (fa[:, 2] >= z0) & (fa[:, 2] < z1)).sum()
        fs = f"{np.percentile(film,25):6.1f} / {np.median(film):6.1f}" if un.any() else "-"
        print(f"{name:32s} {k:5s} {np.median(W['hc'][m]) if m.any() else np.nan:15.1f} {wet.sum():7d} "
              f"{100*un.sum()/max(wet.sum(),1):11.0f}% {fs:>27s} {nf:14d}")

# hot-spot list: 0.5 x 0.25 mm bins where v6 is mostly unresolved and Sim2 is not
print("\nbins (0.5 mm in x, 0.25 mm in z) where >=50% of v6 wetted wall cells are unresolved, sorted by count")
xb = np.arange(-6, 13.01, 0.5); zb = np.arange(0, 3.51, 0.25)
rows = []
for s in ("track", "ball"):
    H = {}
    for k in ("s2", "v6e4"):
        W = res[k][s]; wet = W["a"] > 0.05; un = wet & (W["a"] < 0.9)
        nw, _, _ = np.histogram2d(W["x"][wet], W["z"][wet], [xb, zb]); nu, _, _ = np.histogram2d(W["x"][un], W["z"][un], [xb, zb])
        hh, _, _ = np.histogram2d(W["x"], W["z"], [xb, zb], weights=W["hc"]); nn, _, _ = np.histogram2d(W["x"], W["z"], [xb, zb])
        H[k] = (nw, nu, hh / np.maximum(nn, 1))
    nw6, nu6, h6 = H["v6e4"]; nw2, nu2, h2 = H["s2"]
    for i in range(len(xb) - 1):
        for j in range(len(zb) - 1):
            if nw6[i, j] >= 10 and nu6[i, j] / nw6[i, j] >= 0.5:
                rows.append((nu6[i, j], s, xb[i], xb[i + 1], zb[j], zb[j + 1], 100 * nu6[i, j] / nw6[i, j], h6[i, j],
                             100 * nu2[i, j] / max(nw2[i, j], 1) if nw2[i, j] else np.nan, h2[i, j]))
rows.sort(reverse=True)
print(f"{'surface':6s} {'x [mm]':>12s} {'z [mm]':>11s} {'v6 unres %':>10s} {'v6 cell h':>9s} {'S2 unres %':>10s} {'S2 cell h':>9s}")
for n, s, xa, xbb, za, zbb, pu, hv, p2, hs in rows[:30]:
    print(f"{s:6s} {xa:5.1f}..{xbb:5.1f} {za:4.2f}..{zbb:4.2f} {pu:9.0f}% {hv:8.1f}u {p2:9.0f}% {hs:8.1f}u")

# figure: per surface, v6 wall-cell oil fraction class map + Sim2, fast air cells overlaid
fig, ax = plt.subplots(2, 2, figsize=(15, 7.5), sharex=True, sharey=True)
from matplotlib.colors import ListedColormap, BoundaryNorm
cm = ListedColormap(["#ffffff", "#f2a600", "#257de0"]); nm = BoundaryNorm([0, 0.05, 0.9, 1.01], 3)
for r_, s in enumerate(("track", "ball")):
    for c_, k in enumerate(("s2", "v6e4")):
        W = res[k][s]; a_ = ax[r_, c_]
        a_.scatter(W["x"], W["z"], c=W["a"], cmap=cm, norm=nm, s=1.2, lw=0, rasterized=True)
        fa = res[k]["fast"]; a_.scatter(fa[:, 0], fa[:, 2], s=6, c="#d62728", lw=0, label="air cell >0.25 m/s")
        a_.set_xlim(-1, 8); a_.set_ylim(0, 3.3); a_.set_aspect("equal")
        a_.set_title(f"{RUNS[k][0]}  –  {s} wall cells (median height {np.median(W['hc']):.0f} µm)", loc="left", fontsize=10)
        if r_ == 1: a_.set_xlabel("x [mm] (contact 3.54)")
        if c_ == 0: a_.set_ylabel("z [mm]")
ax[0, 0].legend(loc="upper left", fontsize=8, frameon=True)
fig.suptitle("Wall cells: white = dry, ORANGE = film thinner than the cell (unresolved, 0.05<α<0.9), blue = full;  red = fast air cells",
             x=0.01, ha="left")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig7_wallres.png"), dpi=130)
