"""[OPUS] mesh-v10 box check (same box as v9): the gap box of an exported v9 mesh (Fluent .msh, half or mirrored) against Simulation 2.
1. Every Sim2 gap node (half x <= 3.54, or the full box when the file is mirrored) is matched to the nearest v9 node.
   PASS = max offset < 0.01 um, reported per region (track, ball, between; front, contact core, shoulder).
2. No extra nodes: the number of v9 nodes strictly inside the box (x 1.6135-5.4665, z < 1.9265, y < 2.6) must equal
   Sim2's number there, so v9 has no node that Sim2 lacks.
usage: python box_check_v10.py <v9 export .msh>     |     python box_check_v10.py --selftest"""
import sys, pathlib, numpy as np
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "Sim2-gap-hexa")); import compare_sim2gap as CS

R, _, _ = CS.read_msh(CS.REF); R = R * 1e3
G = R[CS.ref_grid(R)]                                        # (181, 103, 11, 3) mm
mm = lambda a: a * 1e3 if np.abs(a).max() < 0.1 else a      # ICEM exports metres
E = 1e-5                                                     # mm (0.01 um) margin for "strictly inside"


def inside(P, xhi):
    return (P[:, 0] > 1.6135 + E) & (P[:, 0] < xhi - E) & (P[:, 2] < 1.9265 - E) & (P[:, 1] < 2.6)


def main(path):
    C = R.copy() if path == "--selftest" else mm(CS.read_msh(path)[0])
    full = C[:, 0].max() > 3.6
    g = G if full else G[:91]
    xhi = 5.4665 if full else 3.54 + E
    print(f"v9 nodes {len(C):,} ({'mirrored' if full else 'half'}); Sim2 box nodes compared {g[..., 0].size:,}")
    d, j = cKDTree(C).query(g.reshape(-1, 3)); d = d.reshape(g.shape[:3]) * 1e3          # um
    ii, jj, kk = np.meshgrid(np.arange(g.shape[0]), np.arange(103), np.arange(11), indexing="ij")
    regions = [("track (layer 0)", kk == 0), ("ball (layer 10)", kk == 10), ("between (layers 1-9)", (kk > 0) & (kk < 10)),
               ("z < 0.6023", jj <= 43), ("z 0.6023-1.8", (jj > 43) & (jj <= 98)), ("shoulder z > 1.8", jj > 98)]
    for nm, m in regions:
        v = d[m]; print(f"  {nm:22s} nodes {v.size:7,d}  max {v.max():.4f} um  p99 {np.percentile(v, 99):.4f} um  > 0.01 um: {(v > 0.01).sum()}")
    w = np.unravel_index(np.argmax(d), d.shape)
    print(f"  worst node: x {g[w][0]:.4f} z {g[w][2]:.4f} layer {w[2]}: {d[w]:.4f} um")
    shared = j.size - len(np.unique(j))
    nv, nr = inside(C, xhi).sum(), inside(R if full else R[R[:, 0] <= 3.54 + E], xhi).sum()
    print(f"  nodes strictly inside the box: v9 {nv:,}  Sim2 {nr:,}  (Sim2 nodes sharing a v9 node: {shared})")
    ok = d.max() < 0.01 and nv == nr and shared == 0
    print("BOX RESULT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "--selftest")
