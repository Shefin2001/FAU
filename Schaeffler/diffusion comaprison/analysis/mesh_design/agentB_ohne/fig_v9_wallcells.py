"""Figure for the mesh-v7 package: first-cell height on the track and at the top wall (ball, or FRONT-TOP in the
inlet strip is excluded) in the emulated mesh-v6 (B8) and mesh-v7 (B9), half model, seen from above.
usage: python fig_v9_wallcells.py OUT.png"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap


FACES6 = ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [3, 2, 6, 7], [0, 3, 7, 4], [1, 2, 6, 5])
OPP = (1, 0, 3, 2, 5, 4)
BC, RB = np.array([3.54, 11.427, 0.0]), 9.525           # ball centre [mm] and radius (3/4 in ball)


def walls(Xf, Hf):
    """boundary faces found by topology (used by one cell only); classified by geometry: BALL = on the sphere,
    TRACK = lower wall y <= 2.0 mm off the cut planes. First-cell height = distance from the wall-face centroid to the
    centroid of the opposite face of the same cell."""
    X = np.load(Xf); H = np.load(Hf); n = len(H)
    F = np.concatenate([np.sort(H[:, f], 1) for f in FACES6]); owner = np.tile(np.arange(n), 6); loc = np.repeat(np.arange(6), n)
    u, inv, cnt = np.unique(F, axis=0, return_inverse=True, return_counts=True)
    b = cnt[inv.ravel()] == 1
    ow, lf = owner[b], loc[b]
    fc = np.stack([X[H[ow][:, FACES6[k]]].mean(1) for k in range(6)], 0)        # 6 x nb x 3 face centroids
    idx = np.arange(len(ow))
    wc = fc[lf, idx]; oc = fc[np.array(OPP)[lf], idx]
    h = np.linalg.norm(oc - wc, axis=1) * 1e3                                    # um
    r = np.linalg.norm(wc - BC, axis=1)
    onplane = (np.abs(wc[:, 0] + 6) < 1e-6) | (np.abs(wc[:, 0] - 3.54) < 1e-6) | (np.abs(wc[:, 0] + 0.46) < 1e-6) \
        | (np.abs(wc[:, 2]) < 1e-6) | (np.abs(wc[:, 2] - 4) < 1e-6)
    ball = (np.abs(r - RB) < 2e-3) & ~onplane
    track = (wc[:, 1] <= 2.0001) & ~onplane & ~ball
    return wc, h, np.where(track)[0], np.where(ball)[0]

def main(out):
    runs = [("mesh-v6", "_v8_X.npy", "_v8_H.npy"), ("mesh-v7", "_v9_X.npy", "_v9_H.npy")]
    bounds = [0, 6, 9, 12, 16, 20, 30, 120]
    cmap = ListedColormap(["#0b3d91", "#2a7fd4", "#8cc4ee", "#f3d27a", "#f0a050", "#d9502a", "#8c1d18"])
    norm = BoundaryNorm(bounds, cmap.N)
    fig, ax = plt.subplots(2, 2, figsize=(13, 7.2), sharex=True, sharey=True, constrained_layout=True)
    for col, (nm, xf, hf) in enumerate(runs):
        c, dy, bot, top = walls(xf, hf)
        for row, (idx, wall) in enumerate(((bot, "track (bottom wall)"), (top, "ball"))):
            a = ax[row, col]
            sc = a.scatter(c[idx, 0], c[idx, 2], c=dy[idx], s=1.2, marker="s", cmap=cmap, norm=norm, linewidths=0)
            a.set_title(f"{nm}: first cell on the {wall}", fontsize=10)
            a.add_patch(plt.Rectangle((1.6, 0), 1.94, 1.8, fill=False, ec="k", lw=1, ls="--"))
            m = (c[idx, 0] < 1.6) | (c[idx, 2] > 1.8)
            a.text(0.01, 0.97, f"outside the box: median {np.median(dy[idx][m]):.1f} µm, max {dy[idx][m].max():.0f} µm",
                   transform=a.transAxes, va="top", fontsize=8.5, bbox=dict(fc="white", ec="none", alpha=0.85))
            a.set_xlim(-6, 3.6); a.set_ylim(0, 4)
    for a in ax[:, 0]: a.set_ylabel("z  [mm]  (0 = symmetry plane)")
    for a in ax[-1]: a.set_xlabel("x  [mm]  (rolling direction →, contact at 3.54)")
    cb = fig.colorbar(sc, ax=ax, shrink=0.85, ticks=bounds); cb.set_label("first-cell height [µm]")
    fig.suptitle("Wall-cell height, half model seen from above. Dashed box: contact box, unchanged (x 1.6–3.54 here, mirrored to 5.5; z 0–1.8). Half model x −6…3.54, mirrored about x = 3.54", fontsize=11)
    fig.savefig(out, dpi=150)


if __name__ == "__main__":
    main(sys.argv[1])
