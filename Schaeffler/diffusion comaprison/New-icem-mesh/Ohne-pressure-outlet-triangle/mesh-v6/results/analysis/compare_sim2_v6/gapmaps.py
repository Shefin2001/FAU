"""Plan-view (x-z) maps around the contact: gap-averaged oil fraction and diffusion 4a(1-a), cells with h<H.
Also the track-wall oil fraction upstream (lane carrying oil into the contact)."""
import h5py, numpy as np, os, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import gapdiff as gd
D = os.path.dirname(os.path.abspath(__file__))
BX = 0.02; XE = np.arange(1.0, 6.5 + 1e-9, BX); ZE = np.arange(0.0, 2.0 + 1e-9, BX)
SETS = [("s2", 0.6), ("s2", 1.0), ("v4e4", 0.6), ("v4e3", 1.0), ("v6e3", 0.6), ("v6e3", 1.0)]
fig, ax = plt.subplots(len(SETS), 2, figsize=(15, 3.0 * len(SETS)))
for i, (k, t) in enumerate(SETS):
    pat, gn, dt = gd.RUNS[k]; g = np.load(os.path.join(gd.SP, gn)); V = g["vol"]
    x, y, z = (g["xc"].astype(float) * 1e3).T; h = g["h_gap"] * 1e6
    a = h5py.File(pat % t, "r")["results/1/phase-2/cells/SV_VOF/1"][()]
    if (a * V).sum() > 0.5 * V.sum(): a = 1 - a
    m = (h < 50) & (x > XE[0]) & (x < XE[-1]) & (z < ZE[-1])
    W, _, _ = np.histogram2d(x[m], z[m], [XE, ZE], weights=V[m])
    A, _, _ = np.histogram2d(x[m], z[m], [XE, ZE], weights=(a * V)[m])
    Df, _, _ = np.histogram2d(x[m], z[m], [XE, ZE], weights=(4 * a * (1 - a) * V)[m])
    with np.errstate(invalid="ignore"):
        A /= W; Df /= W
    for j, (M, cm, lab) in enumerate(((A, "jet", "oil fraction, gap-volume mean (h<50 µm)"), (Df, "magma", "diffusion 4a(1-a), gap mean"))):
        im = ax[i, j].pcolormesh(XE, ZE, M.T, cmap=cm, vmin=0, vmax=1, rasterized=True)
        ax[i, j].set_aspect("equal"); ax[i, j].set_title(f"{k} t={t}  {lab}", fontsize=9)
        ax[i, j].axvline(3.54, color="w", lw=0.5, ls=":"); fig.colorbar(im, ax=ax[i, j], fraction=0.02)
        # contour of h = 5 and 20 um
        xx, zz = np.meshgrid(0.5 * (XE[1:] + XE[:-1]), 0.5 * (ZE[1:] + ZE[:-1]), indexing="ij")
        yt = 18.15 - np.sqrt(16.25 ** 2 - np.minimum(zz, 1.8) ** 2)
        yb = 11.427 - np.sqrt(np.maximum(9.525 ** 2 - (xx - 3.54) ** 2 - zz ** 2, 0))
        ax[i, j].contour(xx, zz, (yb - yt) * 1e3, [5, 20], colors=["w", "c"], linewidths=0.6)
ax[-1, 0].set_xlabel("x [mm]  (flow +x, contact at 3.54)"); ax[-1, 1].set_xlabel("x [mm]")
for a_ in ax[:, 0]: a_.set_ylabel("z [mm]")
fig.tight_layout(); fig.savefig(os.path.join(D, "gapmaps.png"), dpi=90)
print("ok")
