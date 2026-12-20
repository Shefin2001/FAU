"""[OPUS] Stage 0/1 check: nodes of an exported ICEM mesh (half or mirrored, Fluent .msh) against the Sim2 gap grid.
Every Sim2 half-grid node (x <= 3.54) is matched to the nearest candidate node. Report max / p99 offset per region:
  box     Sim2 grid i <= 62  (x 1.6135-3.1539)  -> must stay < 0.01 um in stage 1
  buffer  62 < i <= 73       (x 3.1539-3.3056)  -> informational (its outer column law is not Sim2's)
  outside i > 73             (x 3.3056-3.54)    -> informational (split across the gap)
usage: python stage1_compare.py <export.msh>  [--selftest]"""
import sys, pathlib, numpy as np
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "Sim2-gap-hexa")); import compare_sim2gap as CS
R, _, _ = CS.read_msh(CS.REF); R = R * 1e3; G = R[CS.ref_grid(R)][:91]   # (91,103,11,3), mm, half
mm = lambda a: a * 1e3 if np.abs(a).max() < 0.1 else a          # exported files are in metres
def main(path):
    if path == "--selftest":
        C = R[R[:, 0] <= 3.54 + 1e-6]; print("self-test: Sim2 reference nodes with x <= 3.54")
    else:
        C, _, _ = CS.read_msh(path); C = mm(C)
    print(f"candidate nodes {len(C):,} (Sim2 half 103,103; mirrored 205,073)")
    d, j = cKDTree(C).query(G.reshape(-1, 3)); d = d.reshape(G.shape[:3]) * 1e3   # um
    share = len(np.unique(j)) != j.size
    ii = np.arange(91)[:, None, None] * np.ones(G.shape[:3])
    ok = True
    for nm, m in [("box (i <= 62)", ii <= 62), ("buffer (62 < i <= 73)", (ii > 62) & (ii <= 73)), ("outside (i > 73)", ii > 73)]:
        v = d[m]; print(f"  {nm:24s} nodes {v.size:6d}  max {v.max():.4f} um  p99 {np.percentile(v, 99):.4f} um  > 0.01 um: {(v > 0.01).sum()}")
        if nm.startswith("box"): ok = v.max() < 0.01
    if share: print("  note: some Sim2 nodes share the same nearest candidate node (large offsets make the matching ambiguous)")
    w = np.unravel_index(np.argmax(np.where(ii <= 62, d, -1)), d.shape)
    print(f"  worst box node: i {w[0]} (x {G[w][0]:.4f}), z-line {w[1]} (z {G[w][2]:.4f}), layer {w[2]}: {d[w]:.4f} um")
    print("STAGE RESULT (box):", "PASS" if ok else "FAIL")
if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "--selftest")
