"""[OPUS] Cell stack across the gap at fixed (x,z) points: every cell height as a fraction of the local gap, Sim2 vs v7."""
import numpy as np
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad"
D = {k: dict(np.load(f"{SP}/hx_{k}.npz", allow_pickle=True)) for k in ("s2", "v7")}
for x0, z0 in [(2.2, 0.05), (2.45, 0.05), (2.7, 0.3), (2.4, 1.0), (3.3, 0.05), (2.4, 1.7)]:
    print(f"\n(x,z)=({x0},{z0})")
    for k, d in D.items():
        x, y, z = d["C"].T
        m = (np.abs(x - x0) < d["Lx"] / 2) & (np.abs(z - z0) < d["Lz"] / 2)
        i = np.where(m)[0]; i = i[np.argsort(y[i])]
        # keep one column: nearest in (x,z) per layer -> group by y order, take cells whose xz distance is minimal
        dist = np.hypot(x[i] - x0, z[i] - z0); keep = dist <= np.min(dist) + 0.6 * np.min(d["Lx"][i])
        i = i[keep]; ly = d["Ly"][i] * 1e3; h = ly.sum()
        print(f"  {k}: {i.size:2d} cells, h {h:6.2f} um, Lx {np.median(d['Lx'][i])*1e3:5.1f}, Lz {np.median(d['Lz'][i])*1e3:5.1f} | Ly/h: " + " ".join(f"{v/h:.3f}" for v in ly)
              + f" | max {ly.max():.2f} um")
