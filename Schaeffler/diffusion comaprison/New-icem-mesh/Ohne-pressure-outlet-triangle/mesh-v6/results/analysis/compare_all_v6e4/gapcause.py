"""Did the missing wall refinement (v6 first cell 16-22 um outside the box x 1.6-5.5, z<1.8) cause the gap air in v6?
Follow the centre-lane oil (oil column, z<0.06 and z<0.3) along the whole loop: leaving the box at x=5.5, through the
coarse zones (5.5..13, then periodic -6..1.6), arriving at the meniscus. Compare Sim2 / v6 / v4, and correlate in time.
usage: python gapcause.py > gapcause.txt   (writes fig8_gapcause.png)"""
import numpy as np, pandas as pd, os, glob, re
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from runs import CACHE, HERE
import history as hs

xm, zm, HG = hs.xm, hs.zm, hs.HG
PAL = {"s2": "#257de0", "v6e4": "#f47230", "v6e3": "#00b894", "v4e4": "#f2a600"}
LAB = {"s2": "Sim2 (8 µm wall cells everywhere)", "v6e4": "v6 dt 1e-4 (16–22 µm outside box)", "v6e3": "v6 dt 1e-3", "v4e4": "v4 dt 1e-4 (21–30 µm)"}
LATE = {"s2": [0.8, 0.9, 1.0], "v6e4": [0.8, 0.9, 0.96], "v6e3": [0.8, 0.9, 1.0], "v4e4": [0.6, 0.62, 0.64]}

def times(k):
    out = []
    for f in glob.glob(os.path.join(CACHE, "maps", f"{k}_*.npz")):
        m = re.search(rf"{k}_(\d+\.\d+)\.npz", os.path.basename(f)); out.append(float(m.group(1)))
    return sorted(out)

def lane(H, z1, z0=0.0):
    zz = (zm >= z0) & (zm < z1); return H[:, zz].mean(1)

def at(prof, x0, x1):
    m = (xm >= x0) & (xm < x1); return np.nanmean(prof[m])

print("centre-lane oil column [um], mean of late snapshots; z<0.06 (on the mirror line) and z<0.3 (centre lane)")
print(f"{'run':5s} {'band':6s} {'leave box x5.3-5.5':>18s} {'x 8-9':>7s} {'x 12-13':>8s} {'x -6..-5':>9s} {'x -1..0':>8s} {'enter box 1.4-1.6':>17s} {'x 2.0-2.2':>9s} {'kept 5.5->1.6':>13s}")
prof = {}
for k in LATE:
    av = [t for t in times(k) if any(abs(t - u) < 1e-6 for u in LATE[k])]
    Hs = [np.load(os.path.join(CACHE, "maps", f"{k}_{t:.3f}.npz"))["GH"] for t in av]
    for z1, nm in ((0.06, "z<0.06"), (0.3, "z<0.3")):
        p = np.mean([lane(H, z1) for H in Hs], 0); prof[(k, nm)] = p
        v = [at(p, a, b) for a, b in ((5.3, 5.5), (8, 9), (12, 13), (-6, -5), (-1, 0), (1.4, 1.6), (2.0, 2.2))]
        print(f"{k:5s} {nm:6s} {v[0]:18.2f} {v[1]:7.2f} {v[2]:8.2f} {v[3]:9.2f} {v[4]:8.2f} {v[5]:17.2f} {v[6]:9.2f} {100*v[5]/max(v[0],1e-9):12.0f}%")

# time correlation in v6e4: lane oil arriving at the box (x 1.0-1.6, z<0.06) vs inlet-gap air
print("\nv6e4 over time: lane oil arriving (x 1.0-1.6, z<0.06) [um], lane oil leaving (x 5.0-5.5) [um], inlet-gap air share")
D = pd.read_csv(os.path.join(HERE, "hist2_v6e4.csv")).set_index("t")
rows = []
for t in times("v6e4"):
    H = np.load(os.path.join(CACHE, "maps", f"v6e4_{t:.3f}.npz"))["GH"]; p = lane(H, 0.06)
    air = D.loc[D.index[np.argmin(abs(D.index - t))], "A95_inlet"]
    rows.append((t, at(p, 1.0, 1.6), at(p, 5.0, 5.5), air))
R = np.array(rows)
for t, a_, b_, c_ in R[::3]: print(f"  t={t:5.2f}  arriving {a_:6.2f}  leaving {b_:6.2f}  air {100*c_:5.1f}%")
late = R[:, 0] >= 0.3
print(f"  correlation (t>=0.3) arriving-oil vs gap air: r = {np.corrcoef(R[late,1], R[late,3])[0,1]:.2f}")

# figure
fig, ax = plt.subplots(1, 2, figsize=(16, 4.8), gridspec_kw={"width_ratios": [2.3, 1]})
a = ax[0]
for k in LATE:
    a.plot(xm, np.convolve(prof[(k, "z<0.06")], np.ones(10) / 10, "same"), color=PAL[k], lw=2 if k in ("s2", "v6e4") else 1.3,
           ls="--" if k == "v6e3" else "-", label=LAB[k])
for x0, x1 in ((-6, 1.6), (5.5, 13)):
    a.axvspan(x0, x1, color="#f2a600", alpha=0.10, lw=0)
a.axvspan(1.6, 5.5, color="#257de0", alpha=0.06, lw=0)
a.text(-5.8, 18.5, "v6 wall cells 15–20 µm (Sim2 8)", fontsize=8.5); a.text(5.7, 18.5, "v6 wall cells 16–20 µm (Sim2 8)", fontsize=8.5)
a.text(1.7, 18.5, "box: same as Sim2", fontsize=8.5)
a.annotate("contact", (3.54, 0), (3.54, 5), ha="center", fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
a.set_xlim(-6, 13); a.set_ylim(0, 20); a.set_xlabel("x [mm]  (periodic: oil leaving at x = 13 re-enters at x = −6)")
a.set_ylabel("oil column on the mirror line, z<0.06 mm [µm]"); a.legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1, 0.93))
a.set_title("Oil carried along the mirror line, late time (mean of 3 snapshots)", loc="left", fontsize=10)
b = ax[1]
b.plot(R[:, 0], R[:, 1], color=PAL["v6e4"], lw=2, label="lane oil arriving at the box (x 1.0–1.6) [µm]")
b.plot(R[:, 0], 100 * R[:, 3], color="#555555", lw=1.5, ls=":", label="inlet-gap air [%]")
b.axvline(0.38, color="#bbbbbb", lw=0.8, ls=":"); b.axvline(0.76, color="#bbbbbb", lw=0.8, ls=":")
b.set_xlabel("flow time [s]"); b.set_ylim(0, 10); b.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, 0.92))
b.text(0.02, 9.5, "until 0.37 s the feed is the initial oil pool (~260 µm, off scale)", fontsize=8, color="#555555")
b.set_title("v6 dt 1e-4: feed oil vs gap air over time", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig8_gapcause.png"), dpi=130)
