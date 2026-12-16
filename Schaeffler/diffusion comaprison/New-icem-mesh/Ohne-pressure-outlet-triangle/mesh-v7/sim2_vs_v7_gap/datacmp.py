"""[OPUS] Flow-side comparison in the same box at the same flow time: oil fill, diffuse share, Courant per grid
direction, flow-to-grid angle, meniscus position and front width (in mm and in cells).
usage: python datacmp.py s2:<dat> v7:<dat> ..."""
import h5py, numpy as np, sys
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad"
DT = {"s2": 2.5e-4, "v7": 1e-4}
def load(key, dat):
    d = dict(np.load(f"{SP}/hx_{key}.npz", allow_pickle=True)); c = d["cell"]
    r = h5py.File(dat, "r")["results/1"]
    a = r["phase-2/cells/SV_VOF/1"][()][c].astype(float)            # phase-2 = oil (density 822 / 882)
    u = np.c_[[r[f"phase-1/cells/SV_{q}/1"][()][c] for q in "UVW"]].T * 1e3   # mm/s
    x, y, z = d["C"].T
    return d, a, u, x, y, z
def menisc(x, z, a, V, zmax=0.1, bx=0.05):
    m = z < zmax; e = np.arange(1.6135, 3.54 + 1e-9, bx); i = np.digitize(x[m], e) - 1
    ok = (i >= 0) & (i < e.size - 1)
    fill = np.bincount(i[ok], (a * V)[m][ok], e.size - 1) / np.maximum(np.bincount(i[ok], V[m][ok], e.size - 1), 1e-30)
    xc = 0.5 * (e[1:] + e[:-1]); has = np.bincount(i[ok], None, e.size - 1) > 0
    fill, xc = fill[has], xc[has]; k = fill.size - 1
    while k >= 0 and fill[k] >= 0.5: k -= 1
    xm = xc[k] if k >= 0 else np.nan
    up = xc[(fill > 0.1) & (fill < 0.9) & (xc < 3.3)]
    return 3.54 - xm, (up.max() - up.min()) if up.size else np.nan, fill, xc
for arg in sys.argv[1:]:
    key, dat = arg.split(":", 1)
    d, a, u, x, y, z = load(key, dat); V = d["V"]; dt = DT[key]
    Lx, Ly, Lz = d["Lx"] * 1e3, d["Ly"] * 1e3, d["Lz"] * 1e3   # um
    co = {q: np.abs((u * d["U" + q]).sum(1)) * dt / (L * 1e-3) for q, L in (("x", Lx), ("y", Ly), ("z", Lz))}
    sp = np.linalg.norm(u, axis=1)
    ang = np.degrees(np.arccos(np.clip(np.max(np.abs(np.c_[[(u * d["U" + q]).sum(1) for q in "xyz"]].T), 1) / np.maximum(sp, 1e-12), 0, 1)))
    men, wid, fill, xc = menisc(x, z, a, V)
    print(f"\n### {key}  {dat.split('/')[-1]}   dt {dt}")
    print(f"meniscus distance (lane z<0.1, column>=50% oil) {men:.3f} mm ; front width fill 0.1->0.9 {wid:.3f} mm = {wid*1e3/24.85:.1f} x-cells")
    tot = (4 * a * (1 - a) * V).sum() / V.sum()
    print(f"box: oil share {(a*V).sum()/V.sum():.3f}, diffuse share D=sum4a(1-a)V/sumV {tot:.4f}")
    regs = {"meniscus x2.0-2.9 z<0.5": (x > 2.0) & (x < 2.9) & (z < 0.5), "inlet gap x2.9-3.54": (x > 2.9) & (x < 3.54),
            "contact |x-3.54|<0.3": np.abs(x - 3.54) < 0.3, "outlet x3.54-4.5": (x > 3.54) & (x < 4.5),
            "upper z>1": z > 1.0}
    print(f"{'region':26s} {'oil':>6s} {'D':>7s} {'a<.95%':>7s} | {'Co_x p50/p99':>14s} {'Co_y p50/p99':>16s} {'Co_z p50/p99':>14s} | {'|u| p50 mm/s':>12s} {'flow-grid ang p50/p90':>22s}")
    for nm, m in regs.items():
        aa, vv = a[m], V[m]
        print(f"{nm:26s} {(aa*vv).sum()/vv.sum():6.3f} {(4*aa*(1-aa)*vv).sum()/vv.sum():7.4f} {100*vv[aa<0.95].sum()/vv.sum():7.2f} | "
              + " ".join(f"{np.median(co[q][m]):6.3f}/{np.percentile(co[q][m],99):<7.3f}" for q in "xyz")
              + f" | {np.median(sp[m]):12.2f} {np.median(ang[m]):10.2f}/{np.percentile(ang[m],90):<8.2f}")
