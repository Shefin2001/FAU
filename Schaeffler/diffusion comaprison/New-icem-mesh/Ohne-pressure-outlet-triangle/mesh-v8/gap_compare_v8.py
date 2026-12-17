"""[OPUS] Sim2 gap hexa vs mesh-v7 vs mesh-v8 inside the Sim2 gap box (x 1.6135-3.54, z 0-1.9265, half model).
Sim2  : the exported Sim2 gap mesh (Hybrid-Mesh-ohne interface/Unconfirmed 724911.crdownload), structured 181x103x11.
v7, v8: the ICEM emulator (agentB_ohne/design_v9.py, design_v10.py). Check: emulated v7 layer stacks are compared with
        the v7 Fluent case (scratch file hx_v7.npz from sim2_vs_v7_gap/hexcells.py) at three columns.
Writes gap_slices.png, gap_layers.png, gap_compare.txt next to this script.   python gap_compare_v8.py"""
import sys, os
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AB = ROOT / "analysis" / "mesh_design" / "agentB_ohne"
sys.path.insert(0, str(AB)); sys.path.insert(0, str(ROOT / "New-icem-mesh" / "Sim2-gap-hexa"))
os.chdir(AB)
import design_v4 as D, design_v9 as D9, design_v10 as D10, geom
import compare_sim2gap as CS

X0, X1, Z1 = 1.6135, 3.54, 1.9265
COL = {"Sim2": "#257de0", "v7": "#f47230", "v8": "#00b894"}
HX7 = Path(r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad/hx_v7.npz")


# ---------------- meshes as column stacks: P[col, layer_node, 3] with x/z of the column centre
def sim2():
    R, _, _ = CS.read_msh(CS.REF); R = R * 1e3                      # m -> mm
    G = R[CS.ref_grid(R)]                                             # (181, 103, 11, 3), layer = increasing y
    return G


def sim2_cells(G):
    """per cell: centre x, z, layer thickness (mean of the 4 corner edges), as [nx, nz, nl]"""
    t = np.linalg.norm(np.diff(G, axis=2), axis=-1)                   # node-edge lengths across the gap
    T = 0.25 * (t[:-1, :-1] + t[1:, :-1] + t[:-1, 1:] + t[1:, 1:])
    C = 0.25 * (G[:-1, :-1] + G[1:, :-1] + G[:-1, 1:] + G[1:, 1:]).mean(2)
    Lz = np.linalg.norm(0.5 * (G[:, 1:] - G[:, :-1])[:-1] + 0.5 * (G[:, 1:] - G[:, :-1])[1:], axis=-1)[:, :, 0]
    return C[..., 0].ravel(), C[..., 2].ravel(), T.reshape(-1, T.shape[2]), Lz.ravel()


def emu(mod):
    D.mesh = mod.mesh; S = mod.setup(); V = D.vertices(S)
    X, H, tag, L, FK = mod.mesh(S, V)
    return X, H, tag


def emu_cells(X, H, tag):
    """gap columns (block k 0 and 1) inside the box: centre x, z, layer thicknesses (12), first-row Lz"""
    gap = tag[:, 2] <= 1
    c = X[H].mean(1)
    key = {}
    for n in np.nonzero(gap)[0]:
        b0, b1, b2, li, lj, lk = tag[n]
        key.setdefault((b0, b1, li, lj), []).append((b2, lk, n))
    xs, zs, T, Lz = [], [], [], []
    for k, v in key.items():
        if len(v) != 12: continue
        v.sort(); cells = [n for _, _, n in v]
        cx, cz = c[cells, 0].mean(), c[cells, 2].mean()
        if not (X0 <= cx <= X1 and cz <= Z1): continue
        Q = X[H[cells]]                                           # (12, 8, 3)
        T.append(np.linalg.norm(Q[:, 4:].mean(1) - Q[:, :4].mean(1), axis=-1))
        q = Q[0]; Lz.append(np.linalg.norm(0.5 * (q[3] + q[2]) - 0.5 * (q[0] + q[1])))
        xs.append(cx); zs.append(cz)
    return np.array(xs), np.array(zs), np.array(T), np.array(Lz)


def nbr(T):
    r = T[:, 1:] / T[:, :-1]; return np.maximum(r, 1 / r).max(1)


def region_stats(x, z, T, out, name):
    h = T.sum(1); f = T / h[:, None]
    regs = {"wedge x 2.0-2.9, z<1.2": (x >= 2.0) & (x < 2.9) & (z < 1.2),
            "wedge x 2.0-2.9, z 1.2-1.8": (x >= 2.0) & (x < 2.9) & (z >= 1.2) & (z < 1.8),
            "contact x 2.94-3.54, z<1.2": (x >= 2.94) & (z < 1.2),
            "box edge x 1.61-2.0, z<1.2": (x < 2.0) & (z < 1.2)}
    for rn, m in regs.items():
        if not m.any(): continue
        rr = nbr(T[m])
        out.append(f"{name:5s} {rn:28s} n {m.sum():6d} | wall/h {np.median(np.r_[f[m, 0], f[m, -1]]):.3f}"
                   f" | max layer/h {np.median(f[m].max(1)):.3f} (p95 {np.percentile(f[m].max(1), 95):.3f})"
                   f" | nbr ratio med {np.median(rr):.3f} p95 {np.percentile(rr, 95):.3f} max {rr.max():.3f}"
                   f" | thickest cell um med {1e3 * np.median(T[m].max(1)):.1f} max {1e3 * T[m].max():.1f}")


def column_at(x, z, T, x0, z0):
    i = np.argmin((x - x0) ** 2 + (z - z0) ** 2); return T[i], x[i], z[i]


# ---------------- slices z = const for the pictures
def emu_slice(X, H, tag, z0):
    """quads (x, height above track) of the gap cells in the z-row nearest z0, face at the row's low z"""
    gap = tag[:, 2] <= 1; c = X[H].mean(1)
    m = np.nonzero(gap & (c[:, 0] >= X0) & (c[:, 0] <= X1))[0]
    n0 = m[np.argmin(np.abs(c[m, 2] - z0))]                         # same z-row = same block j and local j
    sel = np.nonzero(gap & (tag[:, 1] == tag[n0, 1]) & (tag[:, 4] == tag[n0, 4]))[0]
    zc = c[sel, 2].mean()
    Q = X[H[sel]][:, [0, 1, 5, 4]]                                  # j-face: a, b, b2, a2 (x along i, y along k)
    return np.stack([Q[..., 0], 1e3 * (Q[..., 1] - geom.ytrack(Q[..., 2]))], -1), zc


def sim2_slice(G, z0):
    iz = np.argmin(np.abs(G[0, :, 0, 2] - z0))
    P = G[:, iz]                                                    # (181, 11, 3)
    Q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3)
    return np.stack([Q[..., 0], 1e3 * (Q[..., 1] - geom.ytrack(Q[..., 2]))], -1), P[0, 0, 2]


def main():
    out = []
    G = sim2(); s2 = sim2_cells(G)
    E7 = emu(D9); E8 = emu(D10)
    c7 = emu_cells(*E7); c8 = emu_cells(*E8)
    out.append("Cells inside the box (half model): Sim2 %d, v7 %d, v8 %d" % (s2[2].shape[0] * 10, c7[2].size, c8[2].size))
    out.append("Layers across the gap: Sim2 %d, v7 %d, v8 %d" % (s2[2].shape[1], c7[2].shape[1], c8[2].shape[1]))
    out.append("Whole emulated mesh (mirrored): v7 %d cells, v8 %d cells" % (2 * len(E7[1]), 2 * len(E8[1])))
    out.append("\n== across-gap layer law per region (medians over columns; wall/h = first cell / gap height)")
    for nm, cc in (("Sim2", s2), ("v7", c7), ("v8", c8)): region_stats(*cc[:3], out, nm)

    out.append("\n== z spacing Lz on the track row, at x = 2.5 (um)")
    for z0 in (0.06, 0.3, 0.6, 0.9, 1.2, 1.5, 1.75, 1.9):
        row = []
        for nm, cc in (("Sim2", s2), ("v7", c7), ("v8", c8)):
            x, z, T, Lz = cc; i = np.argmin((x - 2.5) ** 2 + (z - z0) ** 2); row.append("%s %5.1f" % (nm, 1e3 * Lz[i]))
        out.append("z %.2f: " % z0 + " | ".join(row))

    out.append("\n== emulator check: v7 emulated vs v7 Fluent case, layer/h from the track (column nearest)")
    if HX7.exists():
        d = np.load(HX7); C, Ly, Lx, Lz_ = d["C"], d["Ly"], d["Lx"], d["Lz"]
        for x0, z0 in ((2.0, 0.05), (2.5, 0.05), (2.9, 0.05), (2.5, 1.0)):
            m = np.nonzero((np.abs(C[:, 0] - x0) < Lx / 2) & (np.abs(C[:, 2] - z0) < Lz_ / 2))[0]
            m = m[np.argsort(C[m, 1])]; fl = Ly[m] / Ly[m].sum()
            fe, xe, ze = column_at(c7[0], c7[1], c7[2], x0, z0); fe = fe / fe.sum()
            out.append(f"x {x0} z {z0}: Fluent ({len(fl)} layers) " + " ".join("%.3f" % v for v in fl))
            out.append(f"           emulator ({len(fe)} layers) " + " ".join("%.3f" % v for v in fe)
                       + "   max |diff| %.4f h" % (np.abs(fl - fe).max() if len(fl) == len(fe) else np.nan))
    else:
        out.append("hx_v7.npz not found: run sim2_vs_v7_gap/hexcells.py on the v7 case first")
    (HERE / "gap_compare.txt").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))

    # ---------------- figure 1: slices
    plt.rcParams.update({"font.size": 9})
    S = {"Sim2": sim2_slice(G, 0.05), "v7": emu_slice(*E7, 0.05), "v8": emu_slice(*E8, 0.05)}
    wins = [("Whole box, x 1.61-3.54 mm", (1.6135, 3.54), (0, 215)),
            ("Inlet wedge (meniscus), x 2.40-2.60", (2.40, 2.60), (0, 75)),
            ("Contact, x 3.30-3.54", (3.30, 3.54), (0, 6))]
    from matplotlib.collections import PolyCollection
    fig, ax = plt.subplots(3, 3, figsize=(15, 9.5), constrained_layout=True)
    for r, nm in enumerate(S):
        Q, zc = S[nm]
        for cI, (tt, xl, yl) in enumerate(wins):
            a = ax[r, cI]
            a.add_collection(PolyCollection(Q, facecolors="none", edgecolors=COL[nm], linewidths=0.35 if cI == 0 else 0.7))
            a.set_xlim(*xl); a.set_ylim(*yl)
            if r == 0: a.set_title(tt, fontsize=10)
            if cI == 0: a.set_ylabel(f"{nm}  (z = {zc:.3f} mm)\nheight above track [um]", fontsize=10)
            if r == 2: a.set_xlabel("x [mm]")
            a.tick_params(labelsize=8)
    fig.suptitle("Gap mesh, slice at z = 0.05 mm (centre lane, where the meniscus distance is read). Track at the bottom, ball on top. "
                 "y axis stretched.", fontsize=11)
    fig.savefig(HERE / "gap_slices.png", dpi=150); plt.close(fig)

    # ---------------- figure 2: layer profiles + Lz + neighbour ratio
    fig, ax = plt.subplots(2, 3, figsize=(15, 8.5), constrained_layout=True)
    for cI, x0 in enumerate((2.0, 2.5, 2.9)):
        a = ax[0, cI]
        for nm, cc in (("Sim2", s2), ("v7", c7), ("v8", c8)):
            T, xx, zz = column_at(cc[0], cc[1], cc[2], x0, 0.05); h = T.sum()
            a.plot(np.arange(1, len(T) + 1), T / h, "-o", color=COL[nm], lw=2, ms=5,
                   label=f"{nm}: {len(T)} layers, h = {1e3 * h:.0f} um")
        a.set_title(f"x = {x0} mm, z = 0.05 mm", fontsize=10); a.set_xlabel("layer (1 = track, last = ball)")
        a.set_ylim(0, 0.16); a.grid(alpha=0.25); a.legend(fontsize=8, loc="lower center")
        if cI == 0: a.set_ylabel("layer thickness / gap height")
    a = ax[1, 0]
    for nm, cc in (("Sim2", s2), ("v7", c7), ("v8", c8)):
        x, z, T, Lz = cc; i = np.nonzero(np.abs(x - 2.5) < 0.02)[0]
        zr = np.round(z[i], 3); keep = []
        for zz in np.unique(zr):                                     # one cell per z-row: the one nearest x = 2.5
            k = i[zr == zz]; keep.append(k[np.argmin(np.abs(x[k] - 2.5))])
        keep = np.array(keep); o = np.argsort(z[keep])
        a.plot(z[keep][o], 1e3 * Lz[keep][o], "-", color=COL[nm], lw=2, label=nm)
    a.set_xlabel("z [mm]"); a.set_ylabel("cell size along z, Lz [um]"); a.set_title("z spacing at x = 2.5 mm", fontsize=10)
    a.grid(alpha=0.25); a.legend(fontsize=8)
    a = ax[1, 1]
    for nm, cc in (("Sim2", s2), ("v7", c7), ("v8", c8)):
        x, z, T, Lz = cc; m = (x >= 2.0) & (x < 2.9) & (z < 1.8); r = np.sort(nbr(T[m]))
        a.plot(r, np.linspace(0, 1, len(r)), color=COL[nm], lw=2, label=nm)
    a.set_xlabel("largest size ratio of neighbouring layers in a column"); a.set_ylabel("share of columns")
    a.set_title("Wedge x 2.0-2.9, z < 1.8", fontsize=10); a.set_xlim(1, 1.7); a.grid(alpha=0.25); a.legend(fontsize=8)
    a = ax[1, 2]
    for nm, cc in (("Sim2", s2), ("v7", c7), ("v8", c8)):
        x, z, T, Lz = cc; m = z < 0.1; o = np.argsort(x[m])
        a.plot(x[m][o], 1e3 * T[m].max(1)[o], ".", ms=2.5, color=COL[nm], label=nm)
    a.set_xlim(1.6, 3.6)
    a.set_xlabel("x [mm]"); a.set_ylabel("thickest layer in the column [um]"); a.set_title("Centre lane z < 0.1 mm", fontsize=10)
    a.grid(alpha=0.25); a.legend(fontsize=8, markerscale=4)
    fig.savefig(HERE / "gap_layers.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    main()
