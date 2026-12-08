"""Plan view (x-z, mirrored in z) of oil column thickness GH and track-wall oil fraction, with the mesh lines of the
wall cells overlaid as tick marks (x and z cell boundaries on the track)."""
import numpy as np, os, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import oilmaps as om
D = os.path.dirname(os.path.abspath(__file__))
SETS = [("s2", 1.0, "Simulation 2, dt 2.5e-4"), ("e4", 0.6, "mesh-v4, dt 1e-4"), ("e3", 1.0, "mesh-v4, dt 1e-3"), ("v6", 1.0, "mesh-v6, dt 1e-3"), ("v6", 1.2, "mesh-v6, dt 1e-3")]
ZF = np.concatenate([-om.ZE[::-1], om.ZE[1:]]); full = lambda M: np.vstack([M.T[::-1], M.T])
fig, ax = plt.subplots(len(SETS), 2, figsize=(22, 3.3 * len(SETS)))
for i, (k, t, lab) in enumerate(SETS):
    d = np.load(os.path.join(D, f"map_{k}_{t:.2f}.npz"))
    for j, (M, cm, lo, hi, tt) in enumerate(((d["GH"], "turbo", 0, 150, "oil column thickness [µm]"), (d["GWt"], "jet", 0, 1, "track wall-cell oil fraction"))):
        im = ax[i, j].pcolormesh(om.XE, ZF, full(M), cmap=cm, vmin=lo, vmax=hi, rasterized=True)
        ax[i, j].set_aspect("equal"); ax[i, j].set_xlim(-6, 13.08); ax[i, j].set_ylim(-3, 3)
        ax[i, j].set_title(f"{lab}, t={t} s: {tt}", fontsize=10); fig.colorbar(im, ax=ax[i, j], fraction=0.015)
fig.tight_layout(); fig.savefig(os.path.join(D, "planmaps.png"), dpi=80); print("ok")
