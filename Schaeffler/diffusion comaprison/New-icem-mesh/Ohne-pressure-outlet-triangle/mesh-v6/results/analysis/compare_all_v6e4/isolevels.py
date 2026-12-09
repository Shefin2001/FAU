"""Band width as a top view of an iso-surface / threshold at ANY level: a plan point counts as oil if any cell above it
(between track and ball) has oil fraction >= level. Levels 0.1 / 0.5 / 0.9 / 0.99 (Fischer's meniscus criterion).
Plus the Fluent wall-contour width for reference. Sim2 vs v6 dt1e-4.  usage: python isolevels.py > isolevels.txt"""
import h5py, numpy as np, os
from runs import geom, datafiles, CACHE
SNAP = {"s2": 1.0, "v6e4": 0.96}
LEV = [0.1, 0.5, 0.9, 0.99]
dx = 0.1; dz = 0.02
xe = np.arange(-6, 13.0001, dx); ze = np.arange(0, 4.0001, dz)
ZB = (ze[:-1] > 0.5) & (ze[:-1] < 3.5)
ZONES = (("inlet x<1.6", (-6, 1.6)), ("box 1.6-5.5", (1.6, 5.5)), ("outlet x>5.5", (5.5, 13)))
print("Median width of the side band on the track [mm] seen from above, per display level")
print(f"{'run':5s} {'zone':13s} " + " ".join(f"{'iso>=' + str(l):>9s}" for l in LEV) + f" {'wall a>0.5':>10s}")
for k in SNAP:
    g = np.load(geom(k)); xc = g["xc"] * 1e3
    f = [p for t, p in datafiles(k) if t is not None and abs(t - SNAP[k]) < 1e-6][0]
    a = h5py.File(f, "r")["results/1/phase-2/cells/SV_VOF/1"][()]
    ix = np.clip(np.digitize(xc[:, 0], xe) - 1, 0, len(xe) - 2); iz = np.clip(np.digitize(xc[:, 2], ze) - 1, 0, len(ze) - 2)
    amax = np.zeros((len(xe) - 1, len(ze) - 1)); np.maximum.at(amax, (ix, iz), a)
    has = np.zeros(len(xe) - 1, bool); has[ix] = True
    W = np.nan_to_num(np.load(os.path.join(CACHE, "maps", f"{k}_{SNAP[k]:.3f}.npz"))["GWt"])
    # map cache grid -> nearest of this grid
    import history as hs
    jx = np.clip(np.searchsorted(hs.xm, (xe[:-1] + xe[1:]) / 2), 0, len(hs.xm) - 1); jz = np.clip(np.searchsorted(hs.zm, (ze[:-1] + ze[1:]) / 2), 0, len(hs.zm) - 1)
    Wg = W[np.ix_(jx, jz)]
    zc = ((ze[:-1] + ze[1:]) / 2)[ZB]
    for nm, (x0, x1) in ZONES:
        xs = np.where(((xe[:-1] + xe[1:]) / 2 > x0) & ((xe[:-1] + xe[1:]) / 2 < x1) & has)[0]
        def w(M):
            r = []
            for i in xs:
                zz = zc[M[i, ZB]]; r.append(zz.max() - zz.min() if zz.size else 0.0)
            return np.median(r)
        print(f"{k:5s} {nm:13s} " + " ".join(f"{w(amax >= l):9.2f}" for l in LEV) + f" {w(Wg > 0.5):10.2f}")
