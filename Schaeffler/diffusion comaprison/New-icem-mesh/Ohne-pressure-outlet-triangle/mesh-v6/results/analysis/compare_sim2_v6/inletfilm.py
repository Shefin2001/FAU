"""Oil film carried into the contact: along the inlet lane (z<0.5 mm) compare film thickness with wall-cell height.
For x-stations upstream of the contact: oil column thickness H on the track side and ball side (um),
wall-cell height (V/A of track/ball wall cells), wall-cell oil fraction, and the share of the column that is diffuse."""
import h5py, numpy as np, os
import gapdiff as gd
SETS = [("s2", 0.6), ("s2", 1.0), ("v4e4", 0.6), ("v6e3", 0.6), ("v6e3", 1.0)]
XS = [-5.0, -3.0, -1.0, 0.5, 1.5, 2.2, 2.6, 2.9, 3.2]
for k, t in SETS:
    pat, gn, dt = gd.RUNS[k]; g = np.load(os.path.join(gd.SP, gn)); V = g["vol"]
    x, y, z = (g["xc"].astype(float) * 1e3).T
    dtk = g["d_track"] * 1e6; dbl = g["d_ball"] * 1e6; h = g["h_gap"] * 1e6
    fA = g["fA"].astype(float); c0 = g["f_c0"].astype(np.int64)
    a = h5py.File(pat % t, "r")["results/1/phase-2/cells/SV_VOF/1"][()]
    if (a * V).sum() > 0.5 * V.sum(): a = 1 - a
    print(f"\n== {k} t={t}   (lane z<0.4 mm; H in um = oil volume / plan area; hw = wall-cell height)")
    for wn in ("track", "ball"):
        key = "wall_track" if wn == "track" else "wall_ball"
        if key in g.files and g[key].size and g[key].max() < c0.size and gn == "g_v6.npz":
            fw = g[key]
        else:
            import oilmaps_paths as op; fw = op.wall(gn, wn)
        cw = c0[fw]; Aw = np.linalg.norm(fA[fw], axis=1); hw = V[cw] / Aw * 1e6
        xw, zw = x[cw], z[cw]
        print(f"  {wn}: ", end="")
        for xs in XS:
            m = (np.abs(xw - xs) < 0.1) & (zw < 0.4)
            if m.sum() == 0: print(f"x{xs}: -  ", end=""); continue
            print(f"x{xs:+.1f}: hw {np.median(hw[m]):4.1f} a_w {np.mean(a[cw][m]):.2f} | ", end="")
        print()
    # film thickness per station, track side (cells nearer track) and ball side
    for xs in XS:
        m = (np.abs(x - xs) < 0.1) & (z < 0.4)
        nt = m & (dtk < dbl); nb = m & (dbl <= dtk)
        area = 0.2 * 0.4 * 1e-6
        Ht = (a[nt] * V[nt]).sum() / area * 1e6; Hb = (a[nb] * V[nb]).sum() / area * 1e6
        Dt = (4 * a[nt] * (1 - a[nt]) * V[nt]).sum() / area * 1e6; Db = (4 * a[nb] * (1 - a[nb]) * V[nb]).sum() / area * 1e6
        hh = np.median(h[m])
        print(f"   x={xs:+.1f} gap {hh:7.1f} um | track film H {Ht:6.1f} um (diffuse {Dt:5.1f}) | ball film H {Hb:6.1f} um (diffuse {Db:5.1f})")
