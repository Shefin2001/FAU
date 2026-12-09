"""Figures for the 7-run comparison. usage: python figs.py"""
import numpy as np, pandas as pd, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from runs import ORDER, RUNS, CACHE, HERE
import history as hs

PAL = {"s2": "#257de0", "v6e4": "#f47230", "v6e3": "#00b894", "v4e4": "#f2a600", "v4e3": "#ee7fac", "icem": "#008a17", "k230": "#6a4ce2"}
LAB = {"s2": "Sim2 success (dt 2.5e-4)", "v6e4": "mesh-v6 dt 1e-4", "v6e3": "mesh-v6 dt 1e-3", "v4e4": "ICEM v4 dt 1e-4",
       "v4e3": "ICEM v4 dt 1e-3", "icem": "own ICEM+inflation (1 snap)", "k230": "230k poly (1 snap)"}
LS = {"v6e3": "--", "v4e3": "--"}
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
D = {k: pd.read_csv(os.path.join(HERE, f"hist2_{k}.csv")) for k in ORDER}
LATE = {"s2": 1.0, "v6e4": 0.96, "v6e3": 1.0, "v4e4": 0.64, "v4e3": 1.0, "icem": 1.001, "k230": 1.0}
xm, zm, HG = hs.xm, hs.zm, hs.HG


def M(k, t): return np.load(os.path.join(CACHE, "maps", f"{k}_{t:.3f}.npz"))


# ---------- Fig 1: time histories ----------
P = [("D_contact", "Contact (h<5 µm): diffusion D", None), ("A95_inlet", "Inlet gap (h<20 µm): air share (a<0.95)", None),
     ("menD", "Smeared oil at the meniscus [µm]", None), ("men", "Meniscus distance [mm]", "fischer"),
     ("hp20B", "Track band edge ripple, λ<1.5 mm [µm rms]", None), ("hpBall", "Ball-flank wet-edge ripple, λ<1 mm [µm rms]", None),
     ("ballFr", "Ball flank: diffuse share of wetted wall", None), ("oil", "Oil volume, half model [mm³]", None)]
fig, ax = plt.subplots(2, 4, figsize=(17, 7.6))
for a, (c, title, extra) in zip(ax.ravel(), P):
    for k in ORDER:
        d = D[k]
        if c not in d: continue
        yv = d[c].where(d[c] > 0.5) if c == "hp20B" else d[c]
        if len(d) > 1:
            a.plot(d["t"], yv, color=PAL[k], lw=2 if k in ("v6e4", "s2") else 1.3, ls=LS.get(k, "-"), label=LAB[k])
        else:
            a.plot(d["t"], d[c], "o", ms=8, color=PAL[k], mec="white", mew=1.5, label=LAB[k])
    if extra == "fischer": a.axhspan(1.34, 1.41, color="#cccccc", alpha=0.5, lw=0); a.text(0.02, 1.43, "Fischer 1.34–1.41", color=INK2, fontsize=8)
    for tv in (0.38, 0.76): a.axvline(tv, color="#bbbbbb", lw=0.8, ls=":")
    a.set_title(title, fontsize=9.5, color=INK, loc="left"); a.set_xlabel("flow time [s]")
    if c in ("D_contact", "A95_inlet", "menD", "hpBall"): a.set_yscale("log")
    if c == "hp20B": a.set_ylim(0, 120)
    if c == "men": a.set_ylim(0.6, 4.0)
    if c == "oil": a.set_ylim(1.7, 2.1)
h, l = ax[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=7, frameon=False, fontsize=9)
fig.suptitle("Time history at every saved step (dotted lines: one periodic loop 0.38 s, two loops 0.76 s)", x=0.01, ha="left", color=INK)
fig.tight_layout(rect=(0, 0.05, 1, 0.97)); fig.savefig(os.path.join(HERE, "fig1_timehistory.png"), dpi=130); plt.close(fig)

# ---------- Fig 2: gap air maps ----------
SETS = [("s2", [0.3, 0.6, 1.0]), ("v6e4", [0.3, 0.6, 0.96]), ("v6e3", [0.3, 0.6, 1.0]), ("v4e4", [0.3, 0.6, 0.64]), ("v4e3", [0.3, 0.59, 1.0])]
ix = (xm > 2.6) & (xm < 4.3); iz = zm < 0.95
fig, ax = plt.subplots(len(SETS), 3, figsize=(14, 13), sharex=True, sharey=True)
for r, (k, ts) in enumerate(SETS):
    for cI, t in enumerate(ts):
        H = M(k, t)["GH"]; air = 1 - H / np.maximum(HG, 1e-9); air = np.where(HG < 20, np.clip(air, 0, 1), np.nan)
        a = ax[r, cI]
        im = a.pcolormesh(xm[ix], zm[iz], air[np.ix_(ix, iz)].T, cmap="Blues", vmin=0, vmax=0.15, shading="nearest")
        a.contour(xm[ix], zm[iz], HG[np.ix_(ix, iz)].T, levels=[5, 20], colors=INK2, linewidths=0.5)
        a.set_title(f"{LAB[k]}  t={t:.2f}s", fontsize=9, loc="left"); a.set_aspect("equal"); a.grid(False)
        if r == len(SETS) - 1: a.set_xlabel("x [mm] (rolling →, contact 3.54)")
        if cI == 0: a.set_ylabel("z [mm]")
fig.colorbar(im, ax=ax, shrink=0.6, label="air share of the oil column in the gap (0 = full of oil)")
fig.suptitle("Air in the gap (h<20 µm; contours h = 5 and 20 µm)", x=0.01, ha="left")
fig.savefig(os.path.join(HERE, "fig2_gapmaps.png"), dpi=120, bbox_inches="tight"); plt.close(fig)

# ---------- Fig 3: plan maps (track oil column) ----------
fig, ax = plt.subplots(len(ORDER), 1, figsize=(12, 15), sharex=True)
for a, k in zip(ax, ORDER):
    H = M(k, LATE[k])["GH"]
    im = a.pcolormesh(xm, zm, np.clip(H, 0, 200).T, cmap="Blues", vmin=0, vmax=200, shading="nearest")
    a.set_title(f"{LAB[k]}  t={LATE[k]:.2f}s", fontsize=9, loc="left"); a.set_aspect("equal"); a.set_ylabel("z [mm]"); a.grid(False)
ax[-1].set_xlabel("x [mm]")
fig.colorbar(im, ax=ax, shrink=0.4, label="oil column thickness [µm]")
fig.suptitle("Oil column thickness, plan view (the volume of oil per area, independent of the wall-cell height)", x=0.01, ha="left")
fig.savefig(os.path.join(HERE, "fig3_planmaps.png"), dpi=110, bbox_inches="tight"); plt.close(fig)

# ---------- Fig 4: ball flank wall oil fraction ----------
ix = (xm > 0.5) & (xm < 6.5); iz = (zm > 0.3) & (zm < 3.2)
fig, ax = plt.subplots(4, 2, figsize=(12, 10.5), sharex=True, sharey=True)
for a, k in zip(ax.ravel(), ORDER):
    W = M(k, LATE[k])["GWb"]
    im = a.pcolormesh(xm[ix], zm[iz], W[np.ix_(ix, iz)].T, cmap="Blues", vmin=0, vmax=1, shading="nearest")
    a.set_title(f"{LAB[k]}  t={LATE[k]:.2f}s", fontsize=9, loc="left"); a.set_aspect("equal"); a.grid(False)
ax.ravel()[-1].axis("off")
fig.colorbar(im, ax=ax, shrink=0.5, label="oil fraction in the ball wall cell")
fig.suptitle("Ball surface beside the contact, projected on x-z (fingers and smeared edges)", x=0.01, ha="left")
fig.savefig(os.path.join(HERE, "fig4_ballflank.png"), dpi=110, bbox_inches="tight"); plt.close(fig)

# ---------- Fig 5: improvement factors ----------
def late(k, c, lo=0.6):
    d = D[k]; return d.loc[d["t"] >= lo, c].mean()
MET = [("D_contact", "contact diffusion"), ("A95_contact", "air in contact"), ("A95_inlet", "air in inlet gap"), ("menD", "meniscus smear"),
       ("menW", "meniscus width"), ("hp20B", "track band ripple"), ("hpp20B", "track band ripple p-p"), ("hpBall", "ball-flank ripple"),
       ("ballFr", "ball-flank diffuse share")]
pairs = [("v6e3", "v6e4", "time step 1e-3 → 1e-4 (same mesh v6)", PAL["v6e3"]), ("v4e4", "v6e4", "mesh v4 → v6 (same dt 1e-4)", PAL["v4e4"]),
         ("s2", "v6e4", "v6 dt 1e-4 relative to Sim2 (>1 = still worse)", PAL["s2"])]
fig, a = plt.subplots(figsize=(12, 5))
w = 0.26; xs = np.arange(len(MET))
for j, (A_, B_, lab, col) in enumerate(pairs):
    v = [late(A_, c) / late(B_, c) if j < 2 else late(B_, c) / late(A_, c) for c, _ in MET]
    a.bar(xs + (j - 1) * w, v, w * 0.92, color=col, label=lab, zorder=3)
    for xx, vv in zip(xs + (j - 1) * w, v): a.text(xx, vv * 1.04, f"{vv:.1f}", ha="center", fontsize=7.5, color=INK)
a.axhline(1, color=INK2, lw=1); a.set_yscale("log"); a.set_xticks(xs); a.set_xticklabels([m for _, m in MET], rotation=20, ha="right")
a.set_ylabel("factor (late window t ≥ 0.6 s)"); a.legend(frameon=False, loc="upper left")
a.set_title("Improvement factors: how much better (>1) each change made v6 dt 1e-4, and what is left against Sim2", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig5_factors.png"), dpi=130); plt.close(fig)
# ---------- Fig 6: centre-lane oil supply and the notch at the symmetry plane ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
S6 = [("s2", 1.0), ("v6e4", 0.96), ("v6e3", 1.0), ("v4e4", 0.64)]
for k, t in S6:
    H = M(k, t)["GH"]
    for a, (lo, hi), ttl in ((ax[0], (0, 0.06), "Oil column along the lane at the symmetry plane (z<0.06 mm)"),
                             (ax[1], (0.12, 0.3), "same, just beside it (0.12<z<0.3 mm)")):
        zz = (zm >= lo) & (zm < hi); prof = H[:, zz].mean(1)
        sm = np.convolve(prof, np.ones(10) / 10, mode="same")
        a.plot(xm, sm, color=PAL[k], lw=2 if k in ("s2", "v6e4") else 1.3, ls=LS.get(k, "-"), label=f"{LAB[k]} t={t:.2f}")
        a.set_xlim(-6, 3.0); a.set_ylim(0, 20); a.set_title(ttl, loc="left", fontsize=9.5); a.set_xlabel("x [mm] (contact at 3.54)")
    a = ax[2]
    X, Zg = np.meshgrid(xm, zm, indexing="ij"); air = np.clip(1 - H / np.maximum(HG, 1e-9), 0, 1)
    zb = np.arange(0, 0.6, 0.03); vals = []
    for zl in zb:
        m = (HG < 20) & (X < 3.54) & (X > 2.7) & (Zg >= zl) & (Zg < zl + 0.03); vals.append(air[m].mean())
    a.plot(zb + 0.015, vals, color=PAL[k], lw=2 if k in ("s2", "v6e4") else 1.3, ls=LS.get(k, "-"), marker="o", ms=4, label=LAB[k])
    a.set_title("Inlet-gap air vs distance from symmetry plane", loc="left", fontsize=9.5)
    a.set_xlabel("z [mm]"); a.set_ylabel("mean air share of the column")
ax[0].set_ylabel("oil column [µm] (10-bin running mean)"); ax[0].legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig6_centreline.png"), dpi=130); plt.close(fig)
print("figures written")
