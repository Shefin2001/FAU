"""[OPUS] before / after pictures of the symmetry plane (z = 0): v10 as built, and the proposal(s)."""
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from symplane import lines
NEW = sys.argv[1]; OUT = sys.argv[2]
G = {t: lines(t) for t in ["v12", NEW]}
BG, W, T, B = "#1b1a18", "#e8835a", "#3b6fe0", "#5fc83a"
def draw(ax, t, xl, yl, aspect=None, lw=.8):
    P, hor, ver = G[t]
    for S in (hor, ver):
        E = np.array(list(S)); seg = P[E]; m = (seg[:, :, 0].max(1) > xl[0]) & (seg[:, :, 0].min(1) < xl[1]); ax.add_collection(LineCollection(seg[m], colors=W, linewidths=lw))
    ax.set_xlim(xl[1], xl[0]); ax.set_ylim(*yl); ax.set_facecolor(BG); ax.tick_params(labelsize=9)
    if aspect: ax.set_aspect(aspect)
    ax.set_xlabel("x [mm]   (contact is to the left, front inlet to the right, as in your photos)", fontsize=9); ax.set_ylabel("y [mm]", fontsize=9)
def dxs(t):
    P, hor, ver = G[t]; x = np.unique(np.round([P[i][0] for e in hor for i in e if abs(P[i][1] - 1.9) < 1e-5], 6)); return x[:-1], np.diff(x) * 1e3
names = {"v12": "NOW: mesh-v10 as built", NEW: "PROPOSED (option A layers, equal x cells)"}
ALT = "t1b"; G1 = dict(G); G1[ALT] = lines(ALT); G = G1
f, a = plt.subplots(3, 1, figsize=(12, 15.6))
info = [("v12", "NOW: mesh-v10 as built", "16 to 8 µm within 3 cells (73 µm)\n17 sharp bends, worst 16°", (1.575, 2.06)),
        (NEW, "OPTION A (recommended): layers ease out along the whole lane", "16 to 8 µm over about 0.8 mm\n4 bends above 5°, worst 8°", (1.25, 2.075)),
        (ALT, "OPTION B: change finished at x = 1.2", "16 to 8 µm over 0.34 mm\n4 bends above 5°, worst 8.5°", (1.38, 2.10))]
for ax, (t, nm, tx, xy) in zip(a, info):
    draw(ax, t, (.55, 2.05), (1.885, 2.40), 1.0, .9); ax.set_title(nm, loc="left", fontsize=13, weight="bold"); ax.axvspan(1.6135, 2.05, color="#4aa3ff", alpha=.10, lw=0)
    ax.text(1.83, 2.375, "Sim2 gap box (not changed)", color="#9cc9ff", ha="center", va="top", fontsize=10)
    ax.annotate(tx, xy, (1.36, 2.33), color="w", fontsize=11, ha="center", va="center", arrowprops=dict(arrowstyle="->", color="w"))
f.suptitle("Change 1: layer lines next to the gap box, symmetry plane (true proportions)", fontsize=14); f.tight_layout(rect=(0, 0, 1, .985)); f.savefig(OUT + "/change1_layers.png", dpi=120); plt.close(f)
G = {t: G[t] for t in ("v12", NEW)}
f, a = plt.subplots(3, 1, figsize=(13, 11), gridspec_kw=dict(height_ratios=[1, 1, 1]))
for ax, t in zip(a, G):
    draw(ax, t, (-6.05, 1.7), (1.85, 2.85), None, .7); ax.set_title(names[t], loc="left", fontsize=13, weight="bold")
c = {"v12": "#c8553d", NEW: "#2a7fb8"}
for t in G:
    x, d = dxs(t); m = x < 1.62; a[2].step(x[m], d[m], where="post", color=c[t], lw=2); a[2].text(-5.95 if t == "v12" else -5.95, d[0] + 8, {"v12": f"now: grows to {d[0]:.0f} µm", NEW: f"proposed: stays at {d[0]:.0f} µm"}[t], color=c[t], ha="right", fontsize=11, weight="bold")
a[2].set_xlim(1.7, -6.05); a[2].set_ylim(0, 340); a[2].set_ylabel("cell length in x [µm]"); a[2].set_xlabel("x [mm]"); a[2].grid(alpha=.3); a[2].set_title("Cell length along the track", loc="left", fontsize=13, weight="bold")
for s in ("top", "right"): a[2].spines[s].set_visible(False)
f.suptitle("Change 2: x spacing from the gap box to the front inlet, symmetry plane (y stretched)", fontsize=14); f.tight_layout(); f.savefig(OUT + "/change2_xspacing.png", dpi=130)
