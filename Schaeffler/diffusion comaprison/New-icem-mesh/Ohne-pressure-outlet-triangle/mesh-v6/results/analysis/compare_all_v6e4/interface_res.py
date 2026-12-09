"""(1) Band width as Fischer shows it (oil body: oil column above a threshold) vs as a Fluent wall contour shows it
(wall-cell oil fraction). (2) Resolution where the oil-air interface actually sits: for every interface cell
(0.05<a<0.95) its size in x, y, z, by region, Sim2 vs v6 dt1e-4.
usage: python interface_res.py > interface_res.txt"""
import h5py, numpy as np, os
from runs import RUNS, geom, datafiles, CACHE
import history as hs

xm, zm, HG = hs.xm, hs.zm, hs.HG
SNAP = {"s2": 1.0, "v6e4": 0.96}

# ---------- (1) band width: display comparison ----------
print("(1) Oil-band width on the TRACK [mm], late snapshot, by how it is displayed (band = z-extent of the side band, z 0.5-3.5)")
print("    'oil body' = oil column > threshold (Fischer-like view of where oil is); 'wall contour' = wall-cell oil fraction > threshold (Fluent wall plot)")
ZB = (zm > 0.5) & (zm < 3.5)
def width(mask2d, xs):
    w = []
    for i in np.where(xs)[0]:
        zz = zm[ZB][mask2d[i, ZB]]
        w.append(zz.max() - zz.min() if zz.size else 0.0)
    return np.median(w)
print(f"{'run':5s} {'x-zone':14s} {'body>10um':>9s} {'body>2um':>9s} {'wall a>0.5':>10s} {'wall a>0.05':>11s}   ball: {'wall a>0.5':>10s} {'wall a>0.05':>11s}")
for k in SNAP:
    M = np.load(os.path.join(CACHE, "maps", f"{k}_{SNAP[k]:.3f}.npz")); GH, GWt, GWb = M["GH"], M["GWt"], M["GWb"]
    for nm, (x0, x1) in (("inlet -6..1.6", (-6, 1.6)), ("box 1.6..5.5", (1.6, 5.5)), ("outlet 5.5..13", (5.5, 13))):
        xs = (xm > x0) & (xm < x1)
        b = np.nan_to_num(GWb, nan=0)
        print(f"{k:5s} {nm:14s} {width(GH > 10, xs):9.2f} {width(GH > 2, xs):9.2f} {width(GWt > 0.5, xs):10.2f} {width(GWt > 0.05, xs):11.2f}   "
              f"{'':6s}{width(b > 0.5, xs):10.2f} {width(b > 0.05, xs):11.2f}")

# ---------- (2) resolution at the interface ----------
REG = [  # name, condition on (x, z, h_gap um, dT um, dB um)
    ("meniscus (inlet wedge, h 20-300)", lambda x, z, h, t, b: (x > 1.8) & (x < 3.4) & (z < 1.5) & (h >= 20) & (h < 300)),
    ("thin gap h<20 (contact+outlet)", lambda x, z, h, t, b: h < 20),
    ("outlet cavitation fingers (h 20-300)", lambda x, z, h, t, b: (x >= 3.54) & (x < 5.5) & (z < 1.2) & (h >= 20) & (h < 300)),
    ("band surface on TRACK, box x1.6-5.5", lambda x, z, h, t, b: (x >= 1.6) & (x < 5.5) & (z >= 0.6) & (t < b) & (h >= 300)),
    ("band surface on TRACK, inlet x<1.6", lambda x, z, h, t, b: (x < 1.6) & (t < b) & (h >= 20)),
    ("band surface on TRACK, outlet x>5.5", lambda x, z, h, t, b: (x >= 5.5) & (t < b) & (h >= 20)),
    ("film/band on BALL (flank), z>0.8", lambda x, z, h, t, b: (b <= t) & (z > 0.8) & (h >= 20)),
    ("centre lane film, x<1.8, z<0.3", lambda x, z, h, t, b: (x < 1.8) & (z < 0.3) & (h >= 20)),
]
print("\n(2) Cell size where the interface sits (interface cell = 0.05<a<0.95). Median dx / dz / dy [um] (dy = across the film / wall-normal),")
print("    'wall dist' = median distance of the interface cell centre to the nearer wall [um]; 'h_feat' = median local oil column in that region [um]")
out = {}
for k in SNAP:
    g = np.load(geom(k)); xc = g["xc"] * 1e3; N = len(xc)
    fC = g["fC"] * 1e3; c0 = g["f_c0"].astype(np.int64); c1 = g["f_c1"].astype(np.int64)
    lo = np.full((N, 3), np.inf); hi = np.full((N, 3), -np.inf)
    for c in (c0, c1):
        ok = (c >= 0) & (c < N)
        for d in range(3):
            np.minimum.at(lo[:, d], c[ok], fC[ok, d]); np.maximum.at(hi[:, d], c[ok], fC[ok, d])
    ext = (hi - lo) * 1e3  # um
    h = g["h_gap"] * 1e6; t = g["d_track"] * 1e6; b = g["d_ball"] * 1e6
    f = [p for tt, p in datafiles(k) if tt is not None and abs(tt - SNAP[k]) < 1e-6][0]
    a = h5py.File(f, "r")["results/1/phase-2/cells/SV_VOF/1"][()]
    itf = (a > 0.05) & (a < 0.95)
    x, z = xc[:, 0], xc[:, 2]
    out[k] = (x, z, h, t, b, ext, itf)
print(f"{'region':38s} {'run':5s} {'n itf':>7s} {'dx':>7s} {'dz':>7s} {'dy':>7s} {'wall dist':>9s}")
for nm, cond in REG:
    for k in SNAP:
        x, z, h, t, b, ext, itf = out[k]
        m = itf & cond(x, z, h, t, b)
        if m.sum() == 0: print(f"{nm:38s} {k:5s} {0:7d}"); continue
        e = np.median(ext[m], 0)
        print(f"{nm:38s} {k:5s} {m.sum():7d} {e[0]:7.1f} {e[2]:7.1f} {e[1]:7.1f} {np.median(np.minimum(t[m], b[m])):9.1f}")
