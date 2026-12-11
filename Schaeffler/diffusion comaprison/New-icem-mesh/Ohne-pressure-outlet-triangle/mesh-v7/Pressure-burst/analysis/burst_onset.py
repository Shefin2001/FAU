"""[OPUS] Find the first bad step and its origin cell in the bisect output of bisect_burst.jou.
usage: python burst_onset.py [folder=../bisect]  (needs the cache written by burst_diag.py)
For every saved step: max|p|, cells |p|>1e6, velocity-limited cells, oil volume. At the first step with |p|>1e6
it lists the cells whose |p| grew most against the previous file, with position, oil fraction before/after,
layer k (SHEET = k6|k7), mesh quality and face Courant number before the jump."""
import sys, glob, re, h5py, numpy as np
from burst_diag_cache import load_cache  # noqa: E402

B = sys.argv[1] if len(sys.argv) > 1 else "../bisect"
G = load_cache(); xc, h, vol, L, OQ, VR, AR = G["cc"], G["h"], G["vol"], G["L"], G["OQ"], G["VR"], G["AR"]
c0, c1 = G["c0"].astype(np.int64), G["c1"].astype(np.int64); k = c1 >= 0; N = vol.size
fs = sorted(glob.glob(B + "/*.dat.h5"), key=lambda f: float(re.search(r"-(\d+\.\d+)\.dat", f.replace("\\", "/")).group(1)))
if not fs: sys.exit("no data files in " + B)

def load(f):
    r = h5py.File(f, "r")["results/1"]; g = lambda ph, q: r[f"{ph}/cells/{q}/1"][()]
    p = g("phase-1", "SV_P"); U = np.sqrt(g("phase-1", "SV_U") ** 2 + g("phase-1", "SV_V") ** 2 + g("phase-1", "SV_W") ** 2)
    a = g("phase-2", "SV_VOF"); vf = r["phase-1/faces/SV_VFLUX/1"][()]
    s = np.zeros(N); np.add.at(s, c0, np.abs(vf)); np.add.at(s, c1[k], np.abs(vf[k]))
    return p, U, a, 1e-4 * s / (2 * vol)

prev = None
for f in fs:
    p, U, a, Co = load(f)
    t = re.search(r"-(\d+\.\d+)\.dat", f.replace("\\", "/")).group(1)
    print(f"{t}: max|p| {np.abs(p).max():.3g}  n|p|>1e6 {(np.abs(p)>1e6).sum():6d}  nLim {(U>=0.4999).sum():6d}  Co max {Co.max():.3g}  oil mm3 {np.sum(a*vol)*1e9:.5f}")
    if prev is not None and np.abs(p).max() > 1e6 and np.abs(prev[0]).max() < 1e6:
        pp, Up, ap, Cop = prev
        grow = np.abs(p) / (np.abs(pp) + 1e3)
        print(f"\n# FIRST BAD STEP {t}; top-15 cells by |p| growth against the previous file")
        for i in np.argsort(grow)[::-1][:15]:
            print(f"  growth {grow[i]:9.3g} p {pp[i]:9.3g}->{p[i]:9.3g}  a {ap[i]:.2f}->{a[i]:.2f}  |U| {Up[i]:.3f}->{U[i]:.3f}  Co_before {Cop[i]:.3g}  "
                  f"x={xc[i,0]:.3f} y={xc[i,1]:.3f} z={xc[i,2]:.3f} h={h[i]:.1f}um k={L[i]} OQ={OQ[i]:.3f} VR={VR[i]:.2f} AR={AR[i]:.1f}")
        hot = np.abs(p) > 1e6
        print(f"  hot cells {hot.sum()}, centre {(xc[hot]*vol[hot,None]).sum(0)/vol[hot].sum()}, interface cells before (0.05<a<0.95) among them {((ap[hot]>0.05)&(ap[hot]<0.95)).sum()}")
        break
    prev = (p, U, a, Co)
