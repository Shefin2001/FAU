"""Precursor search for the v6 dt 1e-4 blow-up: per saved snapshot, count cells at the velocity limit (0.5 m/s),
max |p|, oil volume, and where the limited cells sit; plus mesh quality around the blow-up origin.
usage: python explosion_trend.py > explosion_trend.txt"""
import h5py, glob, re, numpy as np
from runs import V6, OLD

G = np.load(OLD + "/g_v6.npz")
xc, vol = G["xc"] * 1e3, G["vol"]; hg = G["h_gap"] * 1e6
files = sorted(glob.glob(V6 + "/1e-4/Mesh5-*.dat.h5")) + [V6 + "/1e-4/explosion/Mesh5-4-0.980000-explosion.dat.h5"]
def tt(f): return float(re.search(r"-(\d+\.\d+)(?:-explosion)?\.dat", f.replace("\\", "/")).group(1))
files = sorted(files, key=tt)
ORIG = np.array([1.70, 2.09, 1.26])  # blow-up origin (max |p| cells at 0.98)
near = np.linalg.norm(xc - ORIG, axis=1) < 0.15
print(f"cells within 0.15 mm of origin {ORIG}: {near.sum()}")
print(f"{'t':>6} {'nLim':>6} {'nLim_air':>8} {'nU>0.25':>8} {'max|p|':>10} {'p99|p|':>9} {'oil':>10} {'nearOrig max|U|':>15} {'nearOrig max|p|':>15}  where-limited(x,z median)")
for f in files:
    r = h5py.File(f, "r")["results/1"]
    u, v, w = (r[f"phase-1/cells/{q}/1"][()] for q in ("SV_U", "SV_V", "SV_W"))
    p = r["phase-1/cells/SV_P/1"][()]; a = r["phase-2/cells/SV_VOF/1"][()]
    U = np.sqrt(u * u + v * v + w * w); lim = U >= 0.4999
    wh = f"{np.median(xc[lim,0]):.2f},{np.median(xc[lim,2]):.2f}" if lim.any() else "-"
    print(f"{tt(f):6.3f} {lim.sum():6d} {(lim & (a < 0.5)).sum():8d} {(U > 0.25).sum():8d} {np.abs(p).max():10.3g} {np.percentile(np.abs(p),99):9.3g} "
          f"{np.sum(a*vol):10.4g} {U[near].max():15.3g} {np.abs(p[near]).max():15.3g}  {wh}")

# mesh around the origin
try:
    q = np.load(OLD + "/q_v6.npz"); print("\nquality cache keys:", q.files)
    for k in q.files:
        arr = q[k]
        if arr.shape[:1] == (len(vol),):
            print(f"  {k:12s} near origin: min {arr[near].min():.4g} median {np.median(arr[near]):.4g} max {arr[near].max():.4g} | whole mesh min {arr.min():.4g} max {arr.max():.4g}")
except Exception as ex:
    print("quality cache:", ex)
d = (vol[near]) ** (1 / 3) * 1e3
print(f"\nnear origin: cube-root cell size {d.min():.1f}..{d.max():.1f} um, cell volume ratio max/min {vol[near].max()/vol[near].min():.1f}, h {hg[near].min():.0f}..{hg[near].max():.0f} um")
# volume jump between face neighbours near origin
c0, c1 = G["f_c0"].astype(np.int64), G["f_c1"].astype(np.int64)
ok = (c1 >= 0) & (c1 < len(vol)) & (c0 >= 0)
c0, c1 = c0[ok], c1[ok]
m = near[c0] | near[c1]
ratio = np.maximum(vol[c0[m]], vol[c1[m]]) / np.maximum(np.minimum(vol[c0[m]], vol[c1[m]]), 1e-30)
print(f"neighbour volume ratio near origin: median {np.median(ratio):.2f}, p99 {np.percentile(ratio,99):.2f}, max {ratio.max():.2f}")
i = np.argmax(ratio); print("  worst pair at", xc[c0[m][i]].round(3), xc[c1[m][i]].round(3))
