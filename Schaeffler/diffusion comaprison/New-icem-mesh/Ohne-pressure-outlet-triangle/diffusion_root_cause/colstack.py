"""[OPUS] Across-gap cell stacks for any hex mesh (Fluent .cas.h5 or emulator X/H .npy), same code for every mesh.

For every hex cell between track and ball in x XLO..XHI, z 0..ZHI, y < 2.6 mm:
  centroid, Lx / Ly / Lz (distance between opposite face centroids), the across-gap direction (y face pair),
  its lean in the x-y plane and the z-y plane (deg, 0 = vertical), and the cell above it.
Columns are followed from the track cell upwards, so each cell gets (column id, layer k, layers in column, column h).

usage:
  python colstack.py fluent <case.cas.h5> <out.npz>
  python colstack.py emu <X.npy> <H.npy> <out.npz>
"""
import sys, numpy as np

XLO, XHI, ZLO, ZHI, YMAX = 0.3, 5.4665, 0.0, 1.9265, 2.6
HEX_FACES = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
HEX_OPP = [(0, 1), (2, 4), (3, 5)]


def gap_walls(x, z):
    zt = np.minimum(np.abs(z), 1.8)
    yt = np.where(np.abs(z) <= 1.8, 18.15 - np.sqrt(16.25 ** 2 - zt ** 2), 2.0)
    r2 = 9.525 ** 2 - (x - 3.54) ** 2 - z ** 2
    yb = np.where(r2 > 0, 11.427 - np.sqrt(np.maximum(r2, 0)), np.inf)
    return yt, yb


def finish(C, FCa, FCb, up, cellid, zone, out):
    """FCa/FCb: (M,3,3) opposite face centroids for the 3 pairs; up: function(pair_index_array, is_b) -> neighbour."""
    M = C.shape[0]
    D = FCb - FCa; L = np.linalg.norm(D, axis=2); U = D / L[..., None]
    iy = np.argmax(np.abs(U[:, :, 1]), 1)
    ux = np.abs(U[:, :, 0]).copy(); ux[np.arange(M), iy] = -1; ix = np.argmax(ux, 1); iz = 3 - ix - iy
    g = lambda a, i: a[np.arange(M), i]
    Uy = g(U, iy) * np.sign(g(U, iy)[:, 1])[:, None]          # pointing to +y
    lean_x = np.degrees(np.arctan2(Uy[:, 0], Uy[:, 1]))        # + = top leans downstream (+x)
    lean_z = np.degrees(np.arctan2(Uy[:, 2], Uy[:, 1]))
    b_is_top = g(D, iy)[:, 1] > 0                              # face b above face a
    upn = up(iy, b_is_top)                                     # global id of the neighbour above (or -1)
    loc = {c: i for i, c in enumerate(cellid)}
    upl = np.array([loc.get(int(u), -1) for u in upn])
    has_below = np.zeros(M, bool); has_below[upl[upl >= 0]] = True
    col = np.full(M, -1); k = np.full(M, -1); ncol = 0
    for s in np.where(~has_below)[0]:
        i, kk = s, 0
        while i >= 0 and col[i] < 0:
            col[i] = ncol; k[i] = kk; kk += 1; i = upl[i]
        ncol += 1
    nl = np.bincount(col)[col]
    Ly = g(L, iy); h = np.bincount(col, weights=Ly)[col]
    np.savez_compressed(out, cell=cellid, zone=zone, C=C, Lx=g(L, ix), Ly=Ly, Lz=g(L, iz), lean_x=lean_x, lean_z=lean_z,
                        col=col, k=k, nl=nl, h=h, up=upl)
    print(f"saved {out}: {M} cells, {ncol} columns, layers {np.unique(nl, return_counts=True)}")


def from_emu(Xf, Hf, out):
    X = np.load(Xf); H = np.load(Hf)
    C = X[H].mean(1)
    yt, yb = gap_walls(C[:, 0], C[:, 2])
    reg = (C[:, 0] > XLO) & (C[:, 0] < XHI) & (C[:, 2] > ZLO) & (C[:, 2] < ZHI) & (C[:, 1] < YMAX) & \
          (C[:, 1] > yt - 0.002) & (C[:, 1] < yb + 0.002)
    cells = np.where(reg)[0]; Hr = H[cells]
    FC = np.stack([X[Hr[:, list(f)]].mean(1) for f in HEX_FACES], 1)   # (M,6,3)
    FCa = np.stack([FC[:, a] for a, b in HEX_OPP], 1); FCb = np.stack([FC[:, b] for a, b in HEX_OPP], 1)
    # face key -> cells (all cells of the mesh, so the neighbour above can be found)
    keys = {}
    cand = np.where((C[:, 0] > XLO - 0.3) & (C[:, 0] < XHI + 0.3) & (C[:, 2] < ZHI + 0.3) & (C[:, 1] < YMAX + 0.3))[0]
    for j, f in enumerate(HEX_FACES):
        kk = np.sort(H[cand][:, list(f)], 1)
        for c, key in zip(cand, map(tuple, kk)):
            keys.setdefault(key, []).append(c)

    def up(iy, b_is_top):
        res = np.full(cells.size, -1)
        for m in range(cells.size):
            a, b = HEX_OPP[iy[m]]; f = HEX_FACES[b if b_is_top[m] else a]
            key = tuple(sorted(Hr[m, list(f)]))
            nb = [c for c in keys[key] if c != cells[m]]
            res[m] = nb[0] if nb else -1
        return res
    finish(C[cells], FCa, FCb, up, cells, np.array(["emu"] * cells.size), out)


def from_fluent(cas, out):
    import h5py
    f = h5py.File(cas, "r"); m = f["meshes/1"]
    X = np.concatenate([m["nodes/coords"][k][()] for k in sorted(m["nodes/coords"].keys(), key=int)]) * 1e3
    nn = m["faces/nodes/1/nnodes"][()].astype(np.int64); nodes = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1
    nf = nn.size; off = np.concatenate([[0], np.cumsum(nn)])
    c0 = m["faces/c0/1"][()].astype(np.int64) - 1
    zt = m["faces/zoneTopology"]; names = zt["name"][()][0].decode().split(";")
    lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64); ty = zt["zoneType"][()]
    c1 = np.full(nf, -1, np.int64)
    t = np.concatenate([m["faces/c1/" + k][()] for k in sorted(m["faces/c1"].keys(), key=int)]).astype(np.int64) - 1
    for allowed in ((2,), (2, 12, 8)):
        has = sorted((a, b) for a, b, cc, tt in zip(lo, hi, zt["c1"][()], ty) if cc != 0 and tt in allowed)
        if sum(b - a for a, b in has) == t.size: break
    p = 0
    for a, b in has: c1[a:b] = t[p:p + b - a]; p += b - a
    fz = np.empty(nf, object)
    for i, nm in enumerate(names): fz[lo[i]:hi[i]] = nm
    skip = np.array([(":" in (z or "")) or ("non-overlapping" in (z or "")) for z in fz])
    fid = np.repeat(np.arange(nf), nn); FCall = np.zeros((nf, 3)); np.add.at(FCall, fid, X[nodes]); FCall /= np.maximum(nn, 1)[:, None]
    N = int(m["cells/zoneTopology/maxId"][()].max())
    cz = m["cells/zoneTopology"]; cn = cz["name"][()][0].decode().split(";")
    czone = np.empty(N, object)
    for i, nm in enumerate(cn): czone[cz["minId"][()][i] - 1:cz["maxId"][()][i]] = nm
    keep = ~skip
    inc = np.concatenate([c0[keep], c1[keep & (c1 >= 0)]]); incf = np.concatenate([np.where(keep)[0], np.where(keep & (c1 >= 0))[0]])
    o = np.argsort(inc, kind="stable"); inc, incf = inc[o], incf[o]
    cnt = np.bincount(inc, minlength=N); start = np.concatenate([[0], np.cumsum(cnt)])
    cap = np.zeros((N, 3)); np.add.at(cap, inc, FCall[incf]); cap /= np.maximum(cnt, 1)[:, None]
    yt, yb = gap_walls(cap[:, 0], cap[:, 2])
    reg = (cap[:, 0] > XLO) & (cap[:, 0] < XHI) & (cap[:, 2] > ZLO) & (cap[:, 2] < ZHI) & (cap[:, 1] < YMAX) & \
          (cap[:, 1] > yt - 0.002) & (cap[:, 1] < yb + 0.002) & (cnt == 6)
    cells = np.where(reg)[0]
    Fi = incf[start[cells][:, None] + np.arange(6)]
    okq = (nn[Fi] == 4).all(1); cells, Fi = cells[okq], Fi[okq]
    fn = nodes[off[Fi][..., None] + np.arange(4)]
    share = (fn[:, :, None, :, None] == fn[:, None, :, None, :]).any(-1).any(-1)
    M = cells.size
    good = ((~share).sum(2) == 1).all(1); cells, Fi, share = cells[good], Fi[good], share[good]; M = cells.size
    opp = np.argmax(~share & ~np.eye(6, dtype=bool)[None], axis=2)
    a0 = np.zeros(M, np.int64); b0 = opp[:, 0]
    rest = np.ones((M, 6), bool); rest[np.arange(M), a0] = False; rest[np.arange(M), b0] = False
    a1 = np.argmax(rest, 1); b1 = opp[np.arange(M), a1]
    rest[np.arange(M), a1] = False; rest[np.arange(M), b1] = False
    a2 = np.argmax(rest, 1); b2 = opp[np.arange(M), a2]
    PA = np.stack([a0, a1, a2], 1); PB = np.stack([b0, b1, b2], 1)
    fa = Fi[np.arange(M)[:, None], PA]; fb = Fi[np.arange(M)[:, None], PB]

    def up(iy, b_is_top):
        face = np.where(b_is_top, fb[np.arange(M), iy], fa[np.arange(M), iy])
        return np.where(c0[face] == cells, c1[face], c0[face])
    finish(cap[cells], FCall[fa], FCall[fb], up, cells, np.array([str(z) for z in czone[cells]]), out)


if __name__ == "__main__":
    if sys.argv[1] == "fluent": from_fluent(sys.argv[2], sys.argv[3])
    else: from_emu(sys.argv[2], sys.argv[3], sys.argv[4])
