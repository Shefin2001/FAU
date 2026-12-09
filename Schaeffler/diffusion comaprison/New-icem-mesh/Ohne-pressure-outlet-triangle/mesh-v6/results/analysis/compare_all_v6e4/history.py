"""Time history of gap diffusion, meniscus and wave metrics for every snapshot of every run.
usage: python history.py <runkey> [<runkey> ...]   -> hist_<key>.csv here, maps in CACHE/maps/<key>_<t>.npz

Per snapshot:
  oil            total oil volume (mm3, half model)
  smear          sum 4a(1-a)V / sum aV  (whole domain; 0 = perfectly sharp)
  D_<zone>       sum 4a(1-a)V / sum V in the zone; A95_<zone> = volume share with a<0.95 (air in an oil-filled zone)
                 zones by local gap h: contact h<5 um, gap 5-20, inlet side x<3.54 h<20, outlet side, wedge 20-100,
                 core strip |x-3.54|<0.06 h<300, z-strip z<0.12 h<300
  Co50/Co99_<z>  Courant number (outflow volume flux * dt / V) in contact and meniscus zones
  men            meniscus distance (mm): walk upstream from the contact along the lane z<0.1 while the column is >=50% full
  menD           diffuse oil column at the meniscus (um): mean sum 4a(1-a)V/A over x in men+-0.1 mm, z<0.4
  menW           meniscus interface width along x (mm): x-extent over which the lane fill goes 0.1 -> 0.9
  e{20,50}{B,F}  band outer-edge rms (um) behind (x 7.6..13) / in front (x -6..-0.5) at column thickness 20/50 um,
                 p{..} peak-to-peak (um), l{..} dominant wavelength (mm)
  cenA/cenB      band oil centroid (mm from symmetry plane) behind / in front
  ballFr         ball flank (x 1.5..5.5, z 0.8..3.0): share of the wetted ball-wall area (a>0.05) that is diffuse (0.05<a<0.95)
  ballEdge       ball flank wet-edge waviness: rms (um) of the outermost z with wall a>0.5, over x 1.5..5.5
"""
import h5py, numpy as np, os, sys, csv
from scipy.spatial import cKDTree
from runs import RUNS, CACHE, HERE, datafiles, geom

BX = 0.02
XE = np.arange(-6.0, 14.0 + 1e-9, BX); ZE = np.arange(0.0, 4.0 + 1e-9, BX)
xm = 0.5 * (XE[1:] + XE[:-1]); zm = 0.5 * (ZE[1:] + ZE[:-1])
GX, GZ = np.meshgrid(xm, zm, indexing="ij")
yt_ = np.where(GZ <= 1.8, 18.15 - np.sqrt(16.25 ** 2 - np.minimum(GZ, 1.8) ** 2), 2.0)
r2_ = 9.525 ** 2 - (GX - 3.54) ** 2 - GZ ** 2
HG = (np.where(r2_ > 0, 11.427 - np.sqrt(np.maximum(r2_, 0)), 2.6) - yt_) * 1e3  # local gap um (capped 0.6 mm where no ball)
HG = np.where(r2_ > 0, HG, np.minimum(HG, 600))
XC = 3.54
os.makedirs(os.path.join(CACHE, "maps"), exist_ok=True)


def zones(x, z, h):
    return {"contact": h < 5, "gap5_20": (h >= 5) & (h < 20), "inlet": (x < XC) & (h < 20), "outlet": (x > XC) & (h < 20),
            "wedge20_100": (h >= 20) & (h < 100), "core": (np.abs(x - XC) < 0.06) & (h < 300), "zstrip": (z < 0.12) & (h < 300),
            "meniscus": (x > 1.8) & (x < 3.0) & (z < 0.5)}


def edge_stats(H, lo, hi, thr):
    idx = np.where((xm > lo) & (xm < hi))[0]; e = []
    for i in idx:
        j = np.where(H[i] > thr)[0]; e.append(zm[j.max()] if j.size else np.nan)
    e = np.array(e); e = e[np.isfinite(e)]
    if e.size < 10: return np.nan, np.nan, np.nan
    s = e - e.mean(); P = np.abs(np.fft.rfft(s)) ** 2; f = np.fft.rfftfreq(s.size, BX); k = 1 + np.argmax(P[1:])
    return s.std() * 1e3, (np.percentile(e, 98) - np.percentile(e, 2)) * 1e3, 1 / f[k]


def run(key):
    lab, cas, pat, dt, gname, tn, bn = RUNS[key]
    g = np.load(geom(key)); V = g["vol"].astype(float); xc = g["xc"].astype(float) * 1e3; x, y, z = xc.T
    h = g["h_gap"].astype(float) * 1e6; c0 = g["f_c0"].astype(np.int64); c1 = g["f_c1"].astype(np.int64)
    fA = g["fA"].astype(float); fC = g["fC"].astype(float) * 1e3
    if tn:  # named wall zones
        import oilmaps_paths_local as op; ft = op.wall(cas, tn); fb = op.wall(cas, bn)
    else:   # 230k / ICEM-inflation: walls found geometrically by geom.py
        ft, fb = g["wall_track"].astype(np.int64), g["wall_ball"].astype(np.int64)
    ct, cb = c0[ft], c0[fb]; at = np.linalg.norm(fA[ft], axis=1); ab = np.linalg.norm(fA[fb], axis=1)
    kt = cKDTree(fC[ft][:, [0, 2]]); _, col = kt.query(np.c_[x, z], workers=-1)
    _, gi_t = kt.query(np.c_[GX.ravel(), GZ.ravel()], workers=-1); gi_t = gi_t.reshape(GX.shape)
    db, gi_b = cKDTree(fC[fb][:, [0, 2]]).query(np.c_[GX.ravel(), GZ.ravel()], workers=-1)
    gi_b = gi_b.reshape(GX.shape); db = db.reshape(GX.shape)
    Z = zones(x, z, h)
    lane = zm < 0.1; lane4 = zm < 0.4
    fl = (xm > 1.5) & (xm < 5.5); fz = (zm > 0.8) & (zm < 3.0)
    rows = []
    files = datafiles(key)
    for t, f in files:
        r = h5py.File(f, "r")["results/1"]
        if t is None:
            import re; t = float(re.search(r"\n\(flow-time ([0-9.eE+-]+)\)", h5py.File(cas, "r")["settings/Rampant Variables"][()][0].decode("latin1")).group(1))
        a = r["phase-2/cells/SV_VOF/1"][()].astype(float)
        if (a * V).sum() > 0.5 * V.sum(): a = 1 - a
        row = {"t": round(t, 4), "oil": (a * V).sum() * 1e9,
               "smear": (4 * a * (1 - a) * V).sum() / max((a * V).sum(), 1e-30)}
        # Courant
        try:
            mf = r["phase-1/faces/SV_FLUX/1"][()]; rf = r["phase-1/faces/SV_DENSITY/1"][()]
            nf = min(mf.size, c0.size); vf = np.where(rf[:nf] > 0, mf[:nf] / np.where(rf[:nf] > 0, rf[:nf], 1), 0)
            out = np.zeros(V.size); ok = c0[:nf] >= 0
            np.add.at(out, c0[:nf][ok], np.maximum(vf[ok], 0)); m = c1[:nf] >= 0; np.add.at(out, c1[:nf][m], np.maximum(-vf[m], 0))
            Co = out * dt / V
        except Exception:
            Co = None
        for zn, zmk in Z.items():
            aa = a[zmk]; vv = V[zmk]
            row["D_" + zn] = (4 * aa * (1 - aa) * vv).sum() / vv.sum()
            row["A95_" + zn] = vv[aa < 0.95].sum() / vv.sum()
            if Co is not None and zn in ("contact", "meniscus", "core"):
                row["Co50_" + zn] = np.median(Co[zmk]); row["Co99_" + zn] = np.percentile(Co[zmk], 99)
        # column maps (one column per track face, nearest-neighbour onto 20 um grid)
        oil = a * V
        colH = np.bincount(col, oil, ft.size) / at * 1e6
        colD = np.bincount(col, 4 * a * (1 - a) * V, ft.size) / at * 1e6
        GH = colH[gi_t]; GD = colD[gi_t]; GWt = a[ct][gi_t]; GWb = np.where(db < 0.08, a[cb][gi_b], np.nan)
        np.savez_compressed(os.path.join(CACHE, "maps", f"{key}_{t:.3f}.npz"), GH=GH.astype(np.float32), GD=GD.astype(np.float32),
                            GWt=GWt.astype(np.float32), GWb=GWb.astype(np.float32))
        # meniscus
        fill = GH / np.maximum(HG, 1e-9); fzl = fill[:, lane].mean(1)
        i0 = np.searchsorted(xm, XC); i = i0
        while i > 0 and fzl[i - 1] >= 0.5: i -= 1
        row["men"] = XC - xm[i]
        mm = (np.abs(xm - xm[i]) <= 0.1)
        row["menD"] = np.nanmean(GD[np.ix_(mm, lane4)])
        seg = fzl[max(i - 40, 0):i0]; xs = xm[max(i - 40, 0):i0]
        try:
            x10 = xs[np.where(seg >= 0.1)[0][0]]; x90 = xs[np.where(seg >= 0.9)[0][0]]; row["menW"] = x90 - x10
        except IndexError:
            row["menW"] = np.nan
        # bands
        for thr in (20, 50):
            for nm, lo, hi in (("B", 7.6, 13.0), ("F", -6.0, -0.5)):
                rr, pp, ll = edge_stats(GH, lo, hi, thr)
                row[f"e{thr}{nm}"] = rr; row[f"p{thr}{nm}"] = pp; row[f"l{thr}{nm}"] = ll
        for nm, lo, hi in (("A", 6, 12), ("B", -5, 1)):
            msk = (xm > lo) & (xm < hi); Hs = np.nansum(GH[msk], 0)
            row["cen" + nm] = (Hs * zm).sum() / max(Hs.sum(), 1e-30)
        # ball flank
        W = GWb[np.ix_(fl, fz)]; wet = W > 0.05
        row["ballFr"] = ((W > 0.05) & (W < 0.95)).sum() / max(wet.sum(), 1)
        e = []
        for k in range(W.shape[0]):
            j = np.where(W[k] > 0.5)[0]
            if j.size: e.append(zm[fz][j.max()])
        row["ballEdge"] = np.std(e) * 1e3 if len(e) > 10 else np.nan
        rows.append(row)
        print(key, f"t={t:.3f}", " ".join(f"{k}={v:.4g}" for k, v in row.items() if k in ("oil", "smear", "D_contact", "A95_inlet", "men", "menD", "e20B", "ballFr")), flush=True)
    with open(os.path.join(HERE, f"hist_{key}.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    for k in sys.argv[1:]: run(k)
