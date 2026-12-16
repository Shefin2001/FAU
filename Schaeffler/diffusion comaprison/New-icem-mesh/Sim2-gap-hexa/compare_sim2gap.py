"""[OPUS] Node-by-node check of a rebuilt gap hexamesh against the Simulation 2 gap mesh.

Usage:  python compare_sim2gap.py <candidate.msh> [--tol-um 0.01]

Reference: ../../Hybrid-Mesh-ohne interface/Unconfirmed 724911.crdownload
(the ICEM gap mesh, 205,073 nodes / 183,600 hex; verified identical to the
gap-region zone of Simulation 2's Mesh-Interface-created-6.cas.h5, max 0.0 um).

Reads Fluent .msh (ASCII or binary, single or double precision node sections).
Unit is detected (m or mm). Pass = every reference node has a candidate node
within tol (default 0.01 um) and the counts are identical.
"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
REF = HERE.parents[1] / "Hybrid-Mesh-ohne interface" / "Unconfirmed 724911.crdownload"
NX, NZ, NY = 181, 103, 11


def read_msh(path):
    """Return (nodes [N,3] in file units, n_cells, cell type counts)."""
    b = Path(path).read_bytes()
    nodes, ncell, ctypes = [], 0, {}
    pos = 0
    hdr = re.compile(rb"\((20|30)?(10|12) \(([0-9a-fA-F]+) ([0-9a-fA-F]+) ([0-9a-fA-F]+) ([0-9a-fA-F]+)(?: ([0-9a-fA-F]+))?\)")
    for m in hdr.finditer(b):
        prec, sec = m.group(1), m.group(2)
        zid, f, l, t = (int(m.group(k), 16) for k in range(3, 7))
        nd = int(m.group(7), 16) if m.group(7) else 3
        if sec == b"12":
            if zid != 0:
                ncell += l - f + 1
                ctypes[nd] = ctypes.get(nd, 0) + l - f + 1
            continue
        if zid == 0:      # declaration only
            continue
        n = l - f + 1
        p = b.find(b"(", m.end()) + 1
        if prec is None:  # ASCII
            end = b.find(b")", p)
            a = np.array(b[p:end].split(), float).reshape(n, nd)
        else:
            dt = "<f8" if prec == b"30" else "<f4"
            a = np.frombuffer(b[p:p + n * nd * np.dtype(dt).itemsize], dtype=dt).reshape(n, nd).astype(float)
        nodes.append(a)
    return np.vstack(nodes), ncell, ctypes


def ref_grid(R):
    """Sort reference nodes into a 181 x 103 x 11 grid (x-line, z-line, layer)."""
    def lines(a):
        o = np.argsort(a)
        br = np.r_[0, np.nonzero(np.diff(a[o]) > 3e-3)[0] + 1]
        lab = np.empty(len(a), int)
        for k, (s, e) in enumerate(zip(br, np.r_[br[1:], len(a)])):
            lab[o[s:e]] = k
        return lab, len(br)
    lx, nx = lines(R[:, 0])
    lz, nz = lines(R[:, 2])
    assert (nx, nz) == (NX, NZ), (nx, nz)
    order = np.lexsort((R[:, 1], lx * NZ + lz))
    return order.reshape(NX, NZ, NY)


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    tol = float(args[args.index("--tol-um") + 1]) if "--tol-um" in args else 0.01
    R, rc, rt = read_msh(REF)
    C, cc, ct = read_msh(args[0])
    R *= 1e3
    scale = 1e3 if np.ptp(C[:, 0]) < 0.1 else 1.0   # m -> mm
    C *= scale
    print(f"reference : {len(R):,} nodes, {rc:,} cells {rt}")
    print(f"candidate : {len(C):,} nodes, {cc:,} cells {ct} (scale x{scale:g})")

    d, _ = cKDTree(C).query(R)
    du = d * 1e3
    g = ref_grid(R)
    D = du[g]                                         # [x-line, z-line, layer]
    print(f"\nreference -> nearest candidate node, um: max {du.max():.5f}  p99 {np.percentile(du, 99):.5f}  mean {du.mean():.5f}")
    dr, _ = cKDTree(R).query(C)
    print(f"candidate -> nearest reference node, um: max {dr.max()*1e3:.5f}")

    xi, zi = np.arange(NX), np.arange(NZ)
    regions = {
        "track wall (layer 0)": D[:, :, 0],
        "ball wall (layer 10)": D[:, :, 10],
        "interior layers 1-9": D[:, :, 1:10],
        "front face x=1.6135": D[0], "rear face x=5.4665": D[-1],
        "side face z=1.9265": D[:, -1], "sym face z=0": D[:, 0],
        "X1 x<3.1539": D[:62], "X2 core": D[62:119], "X3 x>3.9261": D[119:],
        "Z1 z<0.6163": D[:, :45], "Z2 0.6163-1.8": D[:, 44:99], "Z3 shoulder": D[:, 98:],
    }
    print("\nper region, um          max        p99")
    for k, v in regions.items():
        print(f"  {k:22s} {v.max():10.5f} {np.percentile(v, 99):10.5f}")
    w = np.unravel_index(np.argmax(D), D.shape)
    p = R[g[w]]
    print(f"\nworst node: x-line {w[0]}, z-line {w[1]}, layer {w[2]} at ({p[0]:.5f}, {p[1]:.6f}, {p[2]:.5f}) mm, {D[w]:.5f} um")
    bad = np.argwhere(D.max(axis=2) > tol)
    if len(bad):
        print(f"columns over {tol} um: {len(bad)}; x-line range {bad[:,0].min()}-{bad[:,0].max()}, z-line range {bad[:,1].min()}-{bad[:,1].max()}")
    ok = du.max() < tol and len(C) == len(R) and cc == rc and ct == rt
    print(f"\nRESULT: {'PASS' if ok else 'FAIL'} (tol {tol} um, counts {'equal' if (len(C), cc) == (len(R), rc) else 'DIFFER'})")
    np.save(HERE / "offset_grid_um.npy", D)


if __name__ == "__main__":
    main()
