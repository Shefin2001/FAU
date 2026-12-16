"""[OPUS] Strict mesh comparison of the Sim2 gap hexa zone and the v7 cells in the same box (from hexcells.py output).
All lengths um. Bins by cell centroid. Layers = cells in bin / track-wall cells in bin (exact for stacked columns)."""
import numpy as np, sys
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad"
D = {k: dict(np.load(f"{SP}/hx_{k}.npz", allow_pickle=True)) for k in ("s2", "v7")}
for k, d in D.items():
    d["x"], d["y"], d["z"] = d["C"].T
    for L in ("Lx", "Ly", "Lz"): d[L] = d[L] * 1e3
    # in-plane rotation of the x grid line (deg, from +x axis, in x-z plane) and in-plane skew (angle between x and z lines)
    ux, uz = d["Ux"], d["Uz"]
    d["rot"] = np.degrees(np.arctan2(np.abs(ux[:, 2]), np.abs(ux[:, 0])))
    d["skew"] = np.abs(90 - np.degrees(np.arccos(np.clip(np.abs((ux * uz).sum(1)), 0, 1))))
    d["tilt"] = np.degrees(np.arccos(np.clip(np.abs(d["Uy"][:, 1]), 0, 1)))   # across-gap line vs y axis
    d["AR"] = np.maximum(np.maximum(d["Lx"], d["Lz"]), d["Ly"]) / np.minimum(np.minimum(d["Lx"], d["Lz"]), d["Ly"])
def gap(x, z):
    zz = np.minimum(z, 1.8); yt = np.where(z <= 1.8, 18.15 - np.sqrt(16.25 ** 2 - zz ** 2), 2.0)
    return (11.427 - np.sqrt(9.525 ** 2 - (x - 3.54) ** 2 - z ** 2) - yt) * 1e3
print("== totals")
for k, d in D.items():
    print(f"{k}: cells {d['V'].size}, volume {d['V'].sum():.6f} mm3, track-wall cells {d['wall_t'].sum()}, ball-wall cells {d['wall_b'].sum()}, "
          f"layers {d['V'].size/d['wall_t'].sum():.2f}, OQ min {d['OQ'].min():.3f} p01 {np.percentile(d['OQ'],1):.3f}, AR max {d['AR'].max():.0f}")
XB = [1.6135, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2, 3.4, 3.54, 3.68, 3.9, 4.2, 4.6, 5.0, 5.4665]
ZB = [(0, 0.1), (0.4, 0.6), (0.9, 1.1), (1.5, 1.7), (1.8, 1.9265)]
cols = ["n", "layers", "Lx", "Lz", "Ly_mid", "Ly_trk", "Ly_ball", "rot", "skew", "tilt", "OQ"]
def stats(d, m):
    if m.sum() == 0: return None
    wt = m & d["wall_t"]; wb = m & d["wall_b"]; nt = max(wt.sum(), 1)
    mid = m & ~d["wall_t"] & ~d["wall_b"]
    return [m.sum(), m.sum() / nt, np.median(d["Lx"][m]), np.median(d["Lz"][m]), np.max(d["Ly"][mid]) if mid.any() else np.nan,
            np.median(d["Ly"][wt]) if wt.any() else np.nan, np.median(d["Ly"][wb]) if wb.any() else np.nan,
            np.max(d["rot"][m]), np.max(d["skew"][m]), np.max(d["tilt"][m]), np.min(d["OQ"][m])]
for z0, z1 in ZB:
    print(f"\n== z {z0}-{z1} mm   (per x bin: Sim2 | v7)   gap h at bin centre")
    print("x-bin          h_um | " + " ".join(f"{c:>15s}" for c in cols))
    for x0, x1 in zip(XB[:-1], XB[1:]):
        out = []
        for k in ("s2", "v7"):
            d = D[k]; m = (d["x"] >= x0) & (d["x"] < x1) & (d["z"] >= z0) & (d["z"] < z1); out.append(stats(d, m))
        h = gap(0.5 * (x0 + x1), 0.5 * (z0 + z1))
        if None in out: continue
        print(f"{x0:5.2f}-{x1:5.2f} {h:7.1f} | " + " ".join(f"{a:7.3g}|{b:<7.3g}" for a, b in zip(*out)))
