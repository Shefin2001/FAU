"""Oil distribution and interface metrics for Sim2 (poly+hex), mesh-v4 dt1e-4, mesh-v4 dt1e-3.
Outputs per run/time: npz with column maps (plan view x-z) + metrics printed.
  H      oil column thickness  sum(alpha*V)/A_bin               [um]
  Htr    same, cells nearer the track than the ball              [um]
  Hb     same, cells nearer the ball                             [um]
  Dif    'diffuse oil' sum(V*4a(1-a)) / A_bin                     [um]  (0 for a sharp interface)
  Wt,Wb  wall-cell oil fraction on track / ball (area-weighted per bin)
"""
import h5py, numpy as np, sys, os, glob, re
ROOT = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh"
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/192594149942/scratchpad"
OUT = os.path.dirname(os.path.abspath(__file__))
RUNS = {
    "v6": (ROOT + "/Ohne-pressure-outlet-triangle/mesh-v6/results/1e-3/Mesh5-1-%.6f.dat.h5", "g_v6.npz",
           ROOT + "/Ohne-pressure-outlet-triangle/mesh-v6/results/1e-3/Mesh5-1.cas.h5", ["track"], ["ball"]),
    "s2": (ROOT + "/Combined MESH Results/Simulation 2/Mesh-Interface-created-6-%.6f.dat.h5", "g_s2.npz",
           ROOT + "/Combined MESH Results/Simulation 2/Mesh-Interface-created-6.cas.h5", ["track", "gap-track"], ["ball", "gap-ball"]),
    "e4": (ROOT + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-4/Mesh4-4-%.6f.dat.h5", "g_v4.npz",
           ROOT + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-4/Mesh4-4.cas.h5", ["track"], ["ball"]),
    "e3": (ROOT + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-3/Mesh4-2-%.6f.dat.h5", "g_v4.npz",
           ROOT + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-3/Mesh4-2.cas.h5", ["track"], ["ball"]),
}
BX = 0.02  # bin size mm
XE = np.arange(-6.0, 14.0 + 1e-9, BX); ZE = np.arange(0.0, 4.0 + 1e-9, BX)


def wall_faces(cas, names):
    m = h5py.File(cas, "r")["meshes/1"]; zt = m["faces/zoneTopology"]
    nm = zt["name"][()][0].decode().split(";"); lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64)
    c0 = m["faces/c0/1"][()].astype(np.int64) - 1
    idx = np.concatenate([np.arange(lo[i], hi[i]) for i, n in enumerate(nm) if n in names])
    return idx, c0[idx]


def binsum(x, z, w):
    H, _, _ = np.histogram2d(x, z, bins=[XE, ZE], weights=w); return H


def run(key, times):
    pat, gnpz, cas, tn, bn = RUNS[key]
    g = np.load(os.path.join(SP, gnpz)); V = g["vol"]; xc = g["xc"].astype(float) * 1e3
    fA = g["fA"].astype(float); fC = g["fC"].astype(float) * 1e3
    x, y, z = xc.T; near_t = g["d_track"] < g["d_ball"]
    A = BX * BX * 1e-6  # m2
    ft, ct = wall_faces(cas, tn); fb, cb = wall_faces(cas, bn)
    at = np.linalg.norm(fA[ft], axis=1); ab = np.linalg.norm(fA[fb], axis=1)
    from scipy.spatial import cKDTree
    kt = cKDTree(fC[ft][:, [0, 2]]); _, col = kt.query(np.c_[x, z], workers=-1)
    gx, gz = np.meshgrid(0.5 * (XE[1:] + XE[:-1]), 0.5 * (ZE[1:] + ZE[:-1]), indexing="ij")
    _, gi_t = kt.query(np.c_[gx.ravel(), gz.ravel()], workers=-1); gi_t = gi_t.reshape(gx.shape)
    dball, gi_b = cKDTree(fC[fb][:, [0, 2]]).query(np.c_[gx.ravel(), gz.ravel()], workers=-1)
    gi_b = gi_b.reshape(gx.shape); dball = dball.reshape(gx.shape)
    WTa = binsum(fC[ft, 0], fC[ft, 2], at); WBa = binsum(fC[fb, 0], fC[fb, 2], ab)
    for t in times:
        f = pat % t
        if not os.path.exists(f): print(key, t, "missing"); continue
        r = h5py.File(f, "r")["results/1"]
        a = r["phase-2/cells/SV_VOF/1"][()]
        if (a * V).sum() > 0.5 * V.sum(): a = 1 - a
        rho = r["phase-2/cells/SV_DENSITY/1"][()][:3]
        oil = a * V
        H = binsum(x, z, oil) / A * 1e6
        Htr = binsum(x[near_t], z[near_t], oil[near_t]) / A * 1e6
        Hb = H - Htr
        dif = binsum(x, z, 4 * a * (1 - a) * V) / A * 1e6
        Wt = binsum(fC[ft, 0], fC[ft, 2], a[ct] * at) / np.maximum(WTa, 1e-30)
        Wb = binsum(fC[fb, 0], fC[fb, 2], a[cb] * ab) / np.maximum(WBa, 1e-30)
        Wt[WTa == 0] = np.nan; Wb[WBa == 0] = np.nan
        # column per track face (plan projection), rendered by nearest neighbour on the grid
        colH = np.bincount(col, oil, ft.size) / at * 1e6
        colD = np.bincount(col, 4 * a * (1 - a) * V, ft.size) / at * 1e6
        GH = colH[gi_t]; GD = colD[gi_t]; GWt = a[ct][gi_t]; GWb = np.where(dball < 0.08, a[cb][gi_b], np.nan)
        np.savez_compressed(os.path.join(OUT, f"map_{key}_{t:.2f}.npz"), H=H, Htr=Htr, Hb=Hb, Dif=dif, Wt=Wt, Wb=Wb,
                            GH=GH, GD=GD, GWt=GWt, GWb=GWb)
        # metrics
        tot = oil.sum() * 1e9
        sm = (4 * a * (1 - a) * V).sum() / max(oil.sum(), 1e-30)
        nint = ((a > 0.05) & (a < 0.95)).sum()
        # wetted area of track / ball (alpha>0.5 wall cells), half model, mm2
        wt = at[a[ct] > 0.5].sum() * 1e6; wb = ab[a[cb] > 0.5].sum() * 1e6
        wt_s = at[(a[ct] > 0.05) & (a[ct] < 0.5)].sum() * 1e6
        print(f"{key} t={t:.2f} rho2={rho[0]:.0f} oil={tot:.4f} mm3  smear(4a(1-a)V/aV)={sm:.3f}  n(0.05<a<0.95)={nint}"
              f"  wet track={wt:.2f} mm2 (+{wt_s:.2f} with 0.05<a<0.5)  wet ball={wb:.2f} mm2", flush=True)


if __name__ == "__main__":
    key = sys.argv[1]; times = [float(s) for s in sys.argv[2].split(",")]
    run(key, times)
