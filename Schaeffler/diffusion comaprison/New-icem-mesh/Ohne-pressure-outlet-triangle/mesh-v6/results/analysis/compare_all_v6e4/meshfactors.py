"""Mesh factors for all five meshes, region by region: in-plane cell size dx/dz, cell height dy, cells across the gap,
wall-cell height and in-plane size on ball and track, and quality (OQ, AR, volume change, equiangle).
usage: python meshfactors.py > meshfactors.txt   (also writes meshfactors.csv)"""
import numpy as np, os, csv
from runs import RUNS, CACHE, OLD
import oilmaps_paths_local as op

MESHES = [("s2", "Sim2 poly+hexa"), ("v6", "mesh-v6"), ("v4", "ICEM mesh-v4"), ("icem", "own ICEM w/ inflation"), ("k230", "230k poly")]
RK = {"s2": "s2", "v6": "v6e4", "v4": "v4e4", "icem": "icem", "k230": "k230"}


def load(name):
    p = os.path.join(CACHE, name)
    return np.load(p if os.path.exists(p) else os.path.join(OLD, name))


def ext(g):
    fC = g["fC"].astype(float) * 1e3; N = g["vol"].size
    lo = np.full((N, 3), 1e9); hi = np.full((N, 3), -1e9)
    for c in (g["f_c0"].astype(np.int64), g["f_c1"].astype(np.int64)):
        m = c >= 0; np.minimum.at(lo, c[m], fC[m]); np.maximum.at(hi, c[m], fC[m])
    return (hi - lo) * 1e3


def regions(x, y, z, h, dw):
    far = (x < 1) | (x > 6.5)
    return {
        "A contact h<5um": h < 5,
        "B gap 5-20um": (h >= 5) & (h < 20),
        "C inlet meniscus 2<x<3 z<1 h<150": (x > 2.0) & (x < 3.0) & (z < 1.0) & (h < 150),
        "D outlet fingers 4<x<6 z<1 h<300": (x > 4.0) & (x < 6.0) & (z < 1.0) & (h < 300),
        "E horseshoe rim 2<x<5 1<z<2.4": (x > 2) & (x < 5) & (z > 1.0) & (z < 2.4) & (h < 400),
        "F core strip |x-3.54|<0.06 h<300": (np.abs(x - 3.54) < 0.06) & (h < 300),
        "G z-strip z<0.12 h<300": (z < 0.12) & (h < 300),
        "H lane far z<0.4 wall<60um": far & (z < 0.4) & (dw < 60),
        "I band far 0.5<z<2.4 wall<60um": far & (z > 0.5) & (z < 2.4) & (dw < 60),
        "J inlet end x<-4": x < -4,
        "K outlet end x>11": x > 11,
        "L upper air y>2.9": y > 2.9,
    }


WREG = {"ball": [("ball flank 1.5<x<5.5 2.2<y<2.9", lambda x, y, z: (x > 1.5) & (x < 5.5) & (y > 2.2) & (y < 2.9)),
                 ("ball near contact 2.5<x<4.5 y<2.2", lambda x, y, z: (x > 2.5) & (x < 4.5) & (y < 2.2)),
                 ("ball far x<1|x>6", lambda x, y, z: (x < 1) | (x > 6))],
        "track": [("track lane far z<0.5", lambda x, y, z: ((x < 1) | (x > 6.5)) & (z < 0.5)),
                  ("track band edge far 1.6<z<2.6", lambda x, y, z: ((x < 1) | (x > 6.5)) & (z > 1.6) & (z < 2.6)),
                  ("track beside contact 1.5<x<5.5 1.2<z<2.6", lambda x, y, z: (x > 1.5) & (x < 5.5) & (z > 1.2) & (z < 2.6))]}

rows = []
for mk, lab in MESHES:
    rk = RK[mk]; g = load(RUNS[rk][4]); q = load("q_" + mk + ".npz")
    V = g["vol"]; x, y, z = (g["xc"].astype(float) * 1e3).T; h = g["h_gap"] * 1e6
    dw = np.minimum(g["d_track"], g["d_ball"]) * 1e6; E = ext(g)
    print(f"\n######## {mk} ({lab})  cells {V.size}  | global OQ min {q['oq'].min():.2f} AR max {q['ar'].max():.0f} VC max {q['vc'].max():.1f}"
          f" eq min {q['eq'].min():.2f}")
    for rn, m in regions(x, y, z, h, dw).items():
        if m.sum() == 0: print(f"  {rn:36s} (none)"); continue
        d = {"mesh": mk, "region": rn, "n": int(m.sum()), "dx": np.median(E[m, 0]), "dz": np.median(E[m, 2]), "dy": np.median(E[m, 1]),
             "dx90": np.percentile(E[m, 0], 90), "dz90": np.percentile(E[m, 2], 90),
             "across": np.median(h[m] / np.maximum(E[m, 1], 1e-6)) if h[m].max() < 500 else np.nan,
             "oq_min": q["oq"][m].min(), "oq_p01": np.percentile(q["oq"][m], 1), "ar_p50": np.median(q["ar"][m]), "ar_max": q["ar"][m].max(),
             "vc_p99": np.percentile(q["vc"][m], 99), "vc_max": q["vc"][m].max(), "eq_min": q["eq"][m].min()}
        rows.append(d)
        print(f"  {rn:36s} n={d['n']:7d} | dx {d['dx']:6.1f} (p90 {d['dx90']:6.1f}) dz {d['dz']:6.1f} (p90 {d['dz90']:6.1f}) dy {d['dy']:6.2f} um"
              f" | across {d['across']:5.1f} | OQ min {d['oq_min']:.2f} p01 {d['oq_p01']:.2f} | AR p50 {d['ar_p50']:5.1f} max {d['ar_max']:6.1f}"
              f" | VC p99 {d['vc_p99']:5.2f} max {d['vc_max']:6.2f} | eq min {d['eq_min']:.2f}")
    fA = g["fA"].astype(float); c0 = g["f_c0"].astype(np.int64)
    for wn in ("ball", "track"):
        names = RUNS[rk][5] if wn == "track" else RUNS[rk][6]
        fw = op.wall(RUNS[rk][1], names) if names else g["wall_" + wn].astype(np.int64)
        C = g["fC"][fw].astype(float) * 1e3; A = np.linalg.norm(fA[fw], axis=1)
        hw = V[c0[fw]] / A * 1e6; dp = np.sqrt(A) * 1e6
        for rn, f in WREG[wn]:
            m = f(*C.T)
            if m.sum() == 0: continue
            rows.append({"mesh": mk, "region": "WALL " + rn, "n": int(m.sum()), "hw": np.median(hw[m]), "hw10": np.percentile(hw[m], 10),
                         "hw90": np.percentile(hw[m], 90), "inplane": np.median(dp[m])})
            print(f"  WALL {rn:40s} n={m.sum():6d} wall-cell height p50 {np.median(hw[m]):5.1f} (p10 {np.percentile(hw[m],10):5.1f}"
                  f" p90 {np.percentile(hw[m],90):5.1f}) um  in-plane p50 {np.median(dp[m]):6.1f} um")

keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("mesh", "region", "n"), k))
with open("meshfactors.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
