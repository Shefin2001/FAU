"""Ball wall-cell oil fraction seen from the side (+z looking at x-y), only the near half z>0, plus the wall-cell size on the ball."""
import numpy as np, h5py, os, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import gapdiff as gd, oilmaps_paths as op
D = os.path.dirname(os.path.abspath(__file__))
SETS = [("s2", 1.0, "Simulation 2, dt 2.5e-4"), ("v4e4", 0.6, "mesh-v4, dt 1e-4"), ("v4e3", 1.0, "mesh-v4, dt 1e-3"), ("v6e3", 1.0, "mesh-v6, dt 1e-3"), ("v6e3", 1.2, "mesh-v6, dt 1e-3")]
fig, ax = plt.subplots(len(SETS), 1, figsize=(16, 3.6 * len(SETS)))
for i, (k, t, lab) in enumerate(SETS):
    pat, gn, dt = gd.RUNS[k]; g = np.load(os.path.join(gd.SP, gn)); V = g["vol"]
    fw = op.wall(gn, "ball"); fC = g["fC"][fw].astype(float) * 1e3; c = g["f_c0"][fw].astype(np.int64)
    a = h5py.File(pat % t, "r")["results/1/phase-2/cells/SV_VOF/1"][()]
    if (a * V).sum() > 0.5 * V.sum(): a = 1 - a
    m = fC[:, 2] > 0
    # view from +z: draw farthest first so the visible (largest z) face is on top
    o = np.argsort(fC[m, 2])
    sc = ax[i].scatter(fC[m, 0][o], fC[m, 1][o], c=a[c][m][o], s=2, cmap="jet", vmin=0, vmax=1, marker="s", linewidths=0)
    ax[i].set_xlim(-0.6, 7.7); ax[i].set_ylim(1.9, 3.8); ax[i].set_aspect("equal")
    ax[i].set_title(f"{lab}, t={t}: ball wall-cell oil fraction, side view from +z (x right, y up)", fontsize=10)
    fig.colorbar(sc, ax=ax[i], fraction=0.015)
fig.tight_layout(); fig.savefig(os.path.join(D, "ballview.png"), dpi=80); print("ok")
