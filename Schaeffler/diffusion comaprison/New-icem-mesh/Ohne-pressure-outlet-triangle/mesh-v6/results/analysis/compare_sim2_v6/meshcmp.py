"""Region-by-region mesh comparison Sim2 vs v6 (and v4): cell extents dx/dy/dz (face-centroid bounding box),
cells across the local gap, AR, face volume change, OQ, equiangle.  -> meshcmp.txt"""
import numpy as np, os
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/192594149942/scratchpad"
OLDQ = r"C:/Users/Shefin/AppData/Local/Temp/claude/a5a6bd0d96946f55/aa23d4a8-b714-4394-9300-cf415ca0ffdd/scratchpad"


def ext(g):
    fC = g["fC"].astype(float) * 1e3; N = g["vol"].size
    lo = np.full((N, 3), 1e9); hi = np.full((N, 3), -1e9)
    for c in (g["f_c0"].astype(np.int64), g["f_c1"].astype(np.int64)):
        m = c >= 0; np.minimum.at(lo, c[m], fC[m]); np.maximum.at(hi, c[m], fC[m])
    return (hi - lo) * 1e3  # um


def regions(g):
    x, y, z = (g["xc"].astype(float) * 1e3).T
    h = g["h_gap"] * 1e6; dw = np.minimum(g["d_track"], g["d_ball"]) * 1e6
    far = (x < 1) | (x > 6.5)
    return {
        "A contact h<5um": h < 5,
        "B gap 5-20um": (h >= 5) & (h < 20),
        "C inlet meniscus 2.0<x<3.0, z<1, h<150": (x > 2.0) & (x < 3.0) & (z < 1.0) & (h < 150),
        "D outlet fingers 4.0<x<6.0, z<1, h<300": (x > 4.0) & (x < 6.0) & (z < 1.0) & (h < 300),
        "E horseshoe rim 2<x<5, 1.0<z<2.4, h<400": (x > 2) & (x < 5) & (z > 1.0) & (z < 2.4) & (h < 400),
        "F lane far z<0.4, wall<60um": far & (z < 0.4) & (dw < 60),
        "G band far 0.5<z<2.4, wall<60um": far & (z > 0.5) & (z < 2.4) & (dw < 60),
        "H band far 0.5<z<2.4, wall 60-300um": far & (z > 0.5) & (z < 2.4) & (dw >= 60) & (dw < 300),
        "I track flat z>1.9, wall<100um": (z > 1.9) & (g["d_track"] * 1e6 < 100),
        "J upper air y>3.0 (near top outlets)": y > 3.0,
        "K inlet end x<-4": x < -4,
        "L outlet end x>11": x > 11,
        "M mid air, wall>300um, y<3": (dw > 300) & (y < 3.0),
    }


for key, gn, qn in (("s2", "g_s2.npz", "q_s2.npz"), ("v6", "g_v6.npz", "q_v6.npz"), ("v4", "g_v4.npz", None)):
    g = np.load(os.path.join(SP, gn)); E = ext(g); h = g["h_gap"] * 1e6
    q = np.load(os.path.join(SP, qn)) if qn else np.load(os.path.join(OLDQ, "icem_q.npz")) if False else None
    print(f"\n######## {key}  cells {g['vol'].size}")
    for rn, m in regions(g).items():
        if m.sum() == 0: print(f"  {rn:44s} (none)"); continue
        s = f"  {rn:44s} n={m.sum():7d} | dx {np.median(E[m,0]):6.1f} ({np.percentile(E[m,0],10):5.1f}-{np.percentile(E[m,0],90):6.1f})" \
            f" dz {np.median(E[m,2]):6.1f} ({np.percentile(E[m,2],10):5.1f}-{np.percentile(E[m,2],90):6.1f})" \
            f" dy {np.median(E[m,1]):6.2f} ({np.percentile(E[m,1],10):5.2f}-{np.percentile(E[m,1],90):6.2f}) um"
        if h[m].max() < 500:
            s += f" | cells across gap ~{np.median(h[m]/np.maximum(E[m,1],1e-6)):4.1f}"
        if q is not None:
            s += f" | AR p50 {np.median(q['ar'][m]):5.1f} max {q['ar'][m].max():6.1f} | VC p99 {np.percentile(q['vc'][m],99):5.2f} max {q['vc'][m].max():6.2f}" \
                 f" | OQ min {q['oq'][m].min():.2f} p01 {np.percentile(q['oq'][m],1):.2f}"
        print(s)
