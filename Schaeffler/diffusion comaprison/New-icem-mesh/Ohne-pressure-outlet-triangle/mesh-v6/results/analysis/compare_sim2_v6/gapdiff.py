"""Gap / contact diffusion and Courant per zone for Sim2, v4 (1e-4, 1e-3) and v6 (1e-3).
Diffusion measure per zone: D = sum(4a(1-a)V) / sum(V)  (0 for a sharp, fully filled or empty zone),
plus share of cells with 0.05<a<0.95 and the mean oil fraction.
Zones by local gap height h (ball-track distance at the cell's x,z) and by position.
usage: python gapdiff.py  -> gapdiff.txt (stdout)
"""
import h5py, numpy as np, os
R = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh"
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/192594149942/scratchpad"
RUNS = {  # key: (dat pattern, geom, dt)
    "s2": (R + "/Combined MESH Results/Simulation 2/Mesh-Interface-created-6-%.6f.dat.h5", "g_s2.npz", 2.5e-4),
    "v4e4": (R + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-4/Mesh4-4-%.6f.dat.h5", "g_v4.npz", 1e-4),
    "v4e3": (R + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-3/Mesh4-2-%.6f.dat.h5", "g_v4.npz", 1e-3),
    "v6e3": (R + "/Ohne-pressure-outlet-triangle/mesh-v6/results/1e-3/Mesh5-1-%.6f.dat.h5", "g_v6.npz", 1e-3),
}
TIMES = {"s2": [0.1, 0.3, 0.6, 1.0], "v4e4": [0.1, 0.3, 0.6], "v4e3": [0.1, 0.3, 0.59, 1.0], "v6e3": [0.1, 0.3, 0.6, 1.0, 1.2]}
G = {}


def zones(g):
    x, y, z = (g["xc"].astype(float) * 1e3).T
    h = g["h_gap"] * 1e6; dw = np.minimum(g["d_track"], g["d_ball"]) * 1e6
    return {
        "contact h<5um": h < 5,
        "gap 5<h<20um": (h >= 5) & (h < 20),
        "wedge 20<h<100um": (h >= 20) & (h < 100),
        "wedge 100<h<300um": (h >= 100) & (h < 300),
        "  inlet side x<3.54, h<20": (x < 3.54) & (h < 20),
        "  outlet side x>3.54, h<20": (x > 3.54) & (h < 20),
        "  core strip |x-3.54|<0.06, h<300": (np.abs(x - 3.54) < 0.06) & (h < 300),
        "  z-strip z<0.12, h<300": (z < 0.12) & (h < 300),
    }


def main():
  for k, (pat, gn, dt) in RUNS.items():
      if gn not in G:
          g = np.load(os.path.join(SP, gn)); G[gn] = (g, zones(g))
      g, Z = G[gn]; V = g["vol"]; c0 = g["f_c0"].astype(np.int64); c1 = g["f_c1"].astype(np.int64)
      for t in TIMES[k]:
          f = pat % t
          if not os.path.exists(f): print(k, t, "missing"); continue
          r = h5py.File(f, "r")["results/1"]
          a = r["phase-2/cells/SV_VOF/1"][()]
          if (a * V).sum() > 0.5 * V.sum(): a = 1 - a  # make a = oil fraction
          mf = r["phase-1/faces/SV_FLUX/1"][()]; rf = r["phase-1/faces/SV_DENSITY/1"][()]
          nf = min(mf.size, c0.size); vf = np.where(rf[:nf] > 0, mf[:nf] / np.where(rf[:nf] > 0, rf[:nf], 1), 0)
          out = np.zeros(V.size); ok = c0[:nf] >= 0
          np.add.at(out, c0[:nf][ok], np.maximum(vf[ok], 0)); m = c1[:nf] >= 0; np.add.at(out, c1[:nf][m], np.maximum(-vf[m], 0))
          Co = out * dt / V
          print(f"\n== {k} t={t:.2f} dt={dt:g}  oil {(a*V).sum()*1e9:.3f} mm3   global Co max {Co.max():.1f} p99.9 {np.percentile(Co,99.9):.2f}")
          for zn, zm in Z.items():
              if zm.sum() == 0: continue
              aa = a[zm]; vv = V[zm]; itf = (aa > 0.05) & (aa < 0.95)
              D = (4 * aa * (1 - aa) * vv).sum() / vv.sum()
              print(f"   {zn:36s} n={zm.sum():6d} mean a {np.average(aa,weights=vv):.3f}  D {D:.3f}  itf share {itf.mean():.3f}"
                    f"  a<0.95 share(vol) {vv[aa<0.95].sum()/vv.sum():.3f}  | Co p50 {np.median(Co[zm]):5.2f} p99 {np.percentile(Co[zm],99):6.2f} max {Co[zm].max():6.1f}")


if __name__ == "__main__":
    main()
