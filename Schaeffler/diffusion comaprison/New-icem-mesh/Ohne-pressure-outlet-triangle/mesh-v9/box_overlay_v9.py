"""[OPUS] Pictures of the six surfaces of the Sim2 gap box (half model) with a candidate mesh overlaid.
Surfaces: track (y min), ball (y max), front x = 1.6135, mirror plane x = 3.54, symmetry z = 0, side z = 1.9265.
For every Sim2 node on a surface: deviation = distance to the nearest candidate node (um), drawn as a colour map on
Sim2's surface grid; Sim2's mesh lines in black, the candidate's matched nodes joined in red (dashed).
usage: python box_overlay_v9.py <candidate .msh | --emulator | --sim2> [out.png]"""
import sys, pathlib, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "Sim2-gap-hexa")); import compare_sim2gap as CS
R, _, _ = CS.read_msh(CS.REF); R = R * 1e3
G = R[CS.ref_grid(R)][:91]                       # (91 x-lines, 103 z-lines, 11 layers, xyz) mm, half box


def load(arg):
    if arg == "--sim2": return R[R[:, 0] <= 3.54 + 1e-6], "Sim2 itself (self-test)"
    if arg == "--emulator":
        return np.load(HERE.parents[2] / "analysis/mesh_design/agentB_ohne/_v11_X.npy"), "v9 EMULATOR (not ICEM)"
    C = CS.read_msh(arg)[0]; return (C * 1e3 if np.abs(C).max() < 0.1 else C), pathlib.Path(arg).name


def main(arg, out):
    C, label = load(arg)
    d, j = cKDTree(C).query(G.reshape(-1, 3)); P = C[j].reshape(G.shape); d = d.reshape(G.shape[:3]) * 1e3
    # (name, Sim2 grid slice, horizontal coord, vertical coord, labels)
    S = [("track (y min)", np.s_[:, :, 0], 0, 2, "x [mm]", "z [mm]"),
         ("ball (y max)", np.s_[:, :, 10], 0, 2, "x [mm]", "z [mm]"),
         ("front face x = 1.6135", np.s_[0, :, :], 2, 1, "z [mm]", "y [mm]"),
         ("mirror plane x = 3.54", np.s_[90, :, :], 2, 1, "z [mm]", "y [mm]"),
         ("symmetry plane z = 0", np.s_[:, 0, :], 0, 1, "x [mm]", "y [mm]"),
         ("side face z = 1.9265", np.s_[:, 102, :], 0, 1, "x [mm]", "y [mm]")]
    fig, ax = plt.subplots(2, 3, figsize=(17, 10), constrained_layout=True)
    vmax = max(d.max(), 1e-4)
    for a, (nm, sl, h, v, lh, lv) in zip(ax.flat, S):
        g, p, e = G[sl], P[sl], d[sl]
        m = a.pcolormesh(g[..., h], g[..., v], e, cmap="viridis", vmin=0, vmax=vmax, shading="gouraud")
        st = 1 if min(g.shape[:2]) <= 11 else 1
        for q, col, ls, lw in ((g, "k", "-", 0.35), (p, "r", "--", 0.35)):
            for r in range(0, q.shape[0], st): a.plot(q[r, :, h], q[r, :, v], col, ls=ls, lw=lw)
            for c in range(0, q.shape[1], st): a.plot(q[:, c, h], q[:, c, v], col, ls=ls, lw=lw)
        a.set_title(f"{nm}\nmax {e.max():.4f} um   mean {e.mean():.4f} um   nodes > 0.01 um: {(e > 0.01).sum()} / {e.size}", fontsize=10)
        a.set_xlabel(lh); a.set_ylabel(lv)
        if v == 1: a.set_aspect("auto")
    fig.colorbar(m, ax=ax, shrink=0.6, label="deviation from Sim2 node [um]")
    fig.suptitle(f"Sim2 gap box surfaces (black) vs {label} (red dashed); colour = node deviation.  "
                 f"Overall max {d.max():.4f} um, PASS < 0.01 um: {'YES' if d.max() < 0.01 else 'NO'}", fontsize=12)
    fig.savefig(out, dpi=140); print(out, "max %.4f um" % d.max())


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "--sim2"
    main(a, sys.argv[2] if len(sys.argv) > 2 else str(HERE / ("box_overlay_" + a.strip("-").replace(".msh", "") + ".png")))
