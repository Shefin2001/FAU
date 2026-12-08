"""Wall-cell height (V/A) and in-plane size on ball and track, in the regions where fingers/waves appear."""
import numpy as np, os
import gapdiff as gd, oilmaps_paths as op
for k, gn in (("s2", "g_s2.npz"), ("v6", "g_v6.npz"), ("v4", "g_v4.npz")):
    g = np.load(os.path.join(gd.SP, gn)); V = g["vol"]; fA = g["fA"].astype(float); c0 = g["f_c0"].astype(np.int64)
    print(f"\n## {k}")
    for wn, regs in (("ball", (("ball flank beside contact 1.5<x<5.5, 2.2<y<2.9", lambda x, y, z: (x > 1.5) & (x < 5.5) & (y > 2.2) & (y < 2.9)),
                                ("ball band far x<1|x>6, 2.3<y<3.0", lambda x, y, z: ((x < 1) | (x > 6)) & (y > 2.3) & (y < 3.0)),
                                ("ball near contact 2.5<x<4.5, y<2.2", lambda x, y, z: (x > 2.5) & (x < 4.5) & (y < 2.2)))),
                      ("track", (("track band outer edge far, 1.6<z<2.6", lambda x, y, z: ((x < 1) | (x > 6.5)) & (z > 1.6) & (z < 2.6)),
                                 ("track lane far z<0.5", lambda x, y, z: ((x < 1) | (x > 6.5)) & (z < 0.5)),
                                 ("track beside contact 1.5<x<5.5, 1.2<z<2.6", lambda x, y, z: (x > 1.5) & (x < 5.5) & (z > 1.2) & (z < 2.6))))):
        fw = op.wall(gn, wn); C = g["fC"][fw].astype(float) * 1e3; A = np.linalg.norm(fA[fw], axis=1)
        hw = V[c0[fw]] / A * 1e6; dp = np.sqrt(A) * 1e6
        for rn, f in regs:
            m = f(*C.T)
            if m.sum() == 0: continue
            print(f"  {rn:48s} n={m.sum():6d}  wall-cell height p50 {np.median(hw[m]):5.1f} (p10 {np.percentile(hw[m],10):5.1f} p90 {np.percentile(hw[m],90):5.1f}) um"
                  f"  in-plane p50 {np.median(dp[m]):6.1f} (p90 {np.percentile(dp[m],90):6.1f}) um")
