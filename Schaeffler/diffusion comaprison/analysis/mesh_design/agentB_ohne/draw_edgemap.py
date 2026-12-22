"""[OPUS] map of the ICEM edges to change by hand in v10 (option A)."""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from symplane import lines
P, hor, ver = lines("v12"); O = "../../../New-icem-mesh/Ohne-pressure-outlet-triangle/mesh-v11-proposal/"
f = plt.figure(figsize=(13, 10.5)); g = f.add_gridspec(2, 2, height_ratios=[1.25, 1], width_ratios=[1.15, 1])
def grid(ax, xl, yl):
    for S in (hor, ver):
        s = P[np.array(list(S))]; m = (s[:, :, 0].max(1) > xl[0]) & (s[:, :, 0].min(1) < xl[1]); ax.add_collection(LineCollection(s[m], colors="#c9c4bd", linewidths=.7))
    ax.set_xlim(xl[1], xl[0]); ax.set_ylim(*yl); ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm]")
a = f.add_subplot(g[0, 0]); grid(a, (1.36, 1.74), (1.89, 2.17)); a.set_aspect(1); a.axvspan(1.6135, 1.74, color="#4aa3ff", alpha=.12, lw=0); a.text(1.678, 2.155, "Sim2 box\n(do not touch)", ha="center", va="top", color="#1c62a8", fontsize=10)
LO, UP = "#d1495b", "#1b7f5c"
a.plot([1.54, 1.54], [1.9, 2.0137], color=LO, lw=4); a.plot([1.54, 1.54], [2.0137, 2.1143], color=UP, lw=4)
for y, n in ((1.9, "track end"), (2.0137, "middle vertex"), (2.1143, "ball end")): a.plot(1.54, y, "ko", ms=7); a.annotate(n, (1.54, y), (1.525, y + .006), fontsize=10)
a.text(1.505, 1.955, "LOWER edge", color=LO, fontsize=13, weight="bold"); a.text(1.505, 2.062, "UPPER edge", color=UP, fontsize=13, weight="bold")
a.set_title("1. The column at x = 1.54 (here z = 0, symmetry plane)", loc="left", weight="bold")
b = f.add_subplot(g[0, 1]); b.set_xlim(1.9, .9); b.set_ylim(-.15, 2.3); b.axvspan(1.6135, 1.9, ymin=.061, ymax=.8476, color="#4aa3ff", alpha=.15, lw=0); b.text(1.75, 1.0, "Sim2\nbox", ha="center", color="#1c62a8", fontsize=11); b.axvline(1.54, color="k", lw=1.2)
for z, t in ((0, "column 1: z = 0"), (.602, "column 2: z = 0.602"), (1.8, "column 3: z = 1.8")): b.plot(1.54, z, "o", ms=13, color=LO, mec=UP, mew=4); b.text(1.48, z, t, va="center", fontsize=12, weight="bold")
for z in (1.9265, 2.0): b.plot(1.54, z, "x", color="#777", ms=9, mew=2)
b.text(1.48, 1.99, "z = 1.927 and 2.0: leave as they are", va="center", fontsize=9.5, color="#666"); b.set_xlabel("x [mm]"); b.set_ylabel("z [mm]"); b.set_title("2. Top view: three columns, 6 edges", loc="left", weight="bold")
c = f.add_subplot(g[1, :]); grid(c, (-6.1, 1.7), (1.82, 2.85))
for y in (1.9, 2.6): c.plot([-.46, -6], [y, y], color="#e08e00", lw=4)
c.plot([-.46, -.46, -6, -6], [1.9, 2.6, 1.9, 2.6], "ko", ms=6); c.text(-3.2, 2.66, "inlet edges x = −0.46 to −6: change ONE, copy to all parallel edges", ha="center", color="#a86800", fontsize=12.5, weight="bold"); c.set_title("3. The inlet block (y stretched)", loc="left", weight="bold")
f.suptitle("Edges to change in mesh-v10 for option A", fontsize=15); f.tight_layout(); f.savefig(O + "edge_map.png", dpi=115)
