"""Core of the oil-height tools: read Fluent .cas.h5/.dat.h5 and cast vertical rays.

Method (no iso-surface): at every (x, z) point a vertical ray (along y) is cast
through the real mesh cells. Every face is fan-triangulated; each face the ray
hits gives a crossing height for its two cells. Per cell the crossings are
de-duplicated, sorted and paired, so each cell gives its exact inside
segment(s) [y_in, y_out] -- exact also for non-convex polyhedral cells.
A cell counts as oil when its oil volume fraction >= threshold (default 0.5).

Assumptions: y is the vertical direction (track normal); the oil phase is the
densest phase in the .dat file.
"""
import glob
import os
import re
import sys

import h5py
import numpy as np


# ----------------------------------------------------------------------------
# reading
# ----------------------------------------------------------------------------
def case_cell_count(cas_path):
    with h5py.File(cas_path, "r") as f:
        c = f["meshes/1"].attrs["cellCount"]
        return int(np.ravel(c)[0])


def data_cell_count(dat_path):
    with h5py.File(dat_path, "r") as d:
        for ph in d["results/1"]:
            g = d["results/1"][ph]["cells"]
            if "SV_VOF" in g:
                return len(g["SV_VOF/1"])
    raise ValueError(f"{dat_path}: no volume-fraction field (SV_VOF) - is this a VOF result?")


def find_case(dat_path, explicit=None):
    """Find the .cas.h5 for a .dat.h5: same name prefix first, then any case in
    the same / parent folder with the same cell count."""
    n = data_cell_count(dat_path)
    if explicit:
        if case_cell_count(explicit) != n:
            sys.exit(f"{explicit} has {case_cell_count(explicit)} cells, {dat_path} has {n}")
        return explicit
    folder = os.path.dirname(os.path.abspath(dat_path))
    base = os.path.basename(dat_path)
    m = re.match(r"^(.*?)-\d+(?:\.\d+)?\.dat", base)
    prefix = m.group(1) if m else re.sub(r"\.dat.*$", "", base)
    exact = os.path.join(folder, prefix + ".cas.h5")
    others = sorted(glob.glob(os.path.join(folder, "*.cas.h5"))) + \
        sorted(glob.glob(os.path.join(os.path.dirname(folder), "*.cas.h5")))
    for cand in [exact] + [c for c in others if os.path.abspath(c) != os.path.abspath(exact)]:
        if os.path.isfile(cand):
            try:
                if case_cell_count(cand) == n:
                    if os.path.abspath(cand) != os.path.abspath(exact):
                        print(f"  WARNING: no '{prefix}.cas.h5'; using {os.path.basename(cand)} "
                              f"(same cell count {n}). Pass --cas if this is the wrong mesh.")
                    return cand
            except Exception:
                pass
    sys.exit(f"no .cas.h5 with {n} cells found next to {dat_path}; pass it with --cas")


def flow_time_from_name(path):
    m = re.search(r"-(\d+(?:\.\d+)?)\.dat", os.path.basename(path))
    return float(m.group(1)) if m else None


def read_mesh(cas_path):
    with h5py.File(cas_path, "r") as f:
        m = f["meshes/1"]
        X = m["nodes/coords/1"][()]
        nn = m["faces/nodes/1/nnodes"][()].astype(np.int64)
        fn = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1
        c0 = m["faces/c0/1"][()].astype(np.int64)
        nf = len(c0)
        c1 = np.zeros(nf, np.int64)
        zt = m["faces/zoneTopology"]
        names = zt["name"][()][0].decode().split(";")
        zmin = zt["minId"][()].astype(np.int64) - 1
        zmax = zt["maxId"][()].astype(np.int64)
        zc1, zflags, ztype = zt["c1"][()], zt["flags"][()], zt["zoneType"][()]
        c1_sets = [m["faces/c1"][k][()] for k in sorted(m["faces/c1"].keys(), key=int)]
        cand = [i for i in range(len(zmin)) if zc1[i] != 0 and zflags[i] == 0]
        if len(cand) != len(c1_sets) or any(len(s) != zmax[i] - zmin[i] for s, i in zip(c1_sets, cand)):
            sys.exit("face neighbour (c1) data does not line up with the face zones - unsupported case layout")
        for s, i in zip(c1_sets, cand):
            c1[zmin[i]:zmax[i]] = s.astype(np.int64)
        ncell = int(np.ravel(m.attrs["cellCount"])[0])
    zone_of_face = np.empty(nf, np.int64)
    for i in range(len(zmin)):
        zone_of_face[zmin[i]:zmax[i]] = i
    return dict(X=X, nn=nn, fn=fn, c0=c0, c1=c1, names=names, ztype=ztype,
                zone_of_face=zone_of_face, ncell=ncell)


def read_oil_fraction(dat_path):
    with h5py.File(dat_path, "r") as d:
        best = None
        for ph in d["results/1"]:
            g = d["results/1"][ph]["cells"]
            if "SV_VOF" not in g:
                continue
            rho = float(np.median(g["SV_DENSITY/1"][()]))
            if best is None or rho > best[0]:
                best = (rho, ph, g["SV_VOF/1"][()])
    rho, ph, vof = best
    print(f"  oil phase = {ph} (density {rho:g} kg/m3)")
    return vof


# ----------------------------------------------------------------------------
# geometry
# ----------------------------------------------------------------------------
def fan_triangles(nn, fn):
    off = np.concatenate([[0], np.cumsum(nn)[:-1]])
    ntri = np.clip(nn - 2, 0, None)
    face = np.repeat(np.arange(len(nn)), ntri)
    k = np.arange(ntri.sum()) - np.repeat(np.cumsum(ntri) - ntri, ntri) + 1
    return face, fn[off[face]], fn[off[face] + k], fn[off[face] + k + 1]


def cell_volumes(mesh, tris):
    face, i0, i1, i2 = tris
    X = mesh["X"]
    p0, p1, p2 = X[i0], X[i1], X[i2]
    contrib = np.einsum("ij,ij->i", (p0 + p1 + p2) / 3.0, np.cross(p1 - p0, p2 - p0) / 2.0) / 3.0
    F = np.bincount(face, contrib, minlength=len(mesh["c0"]))
    V = np.zeros(mesh["ncell"] + 1)
    np.add.at(V, mesh["c0"], F)
    has1 = mesh["c1"] > 0
    np.add.at(V, mesh["c1"][has1], -F[has1])
    return np.abs(V[1:])


def ball_sphere(mesh):
    """Least-squares sphere through the wall zones whose name contains 'ball'."""
    zi = [i for i, n in enumerate(mesh["names"]) if "ball" in n.lower() and mesh["ztype"][i] == 3]
    if not zi:
        return None, None
    sel = np.nonzero(np.isin(mesh["zone_of_face"], zi))[0]
    off = np.concatenate([[0], np.cumsum(mesh["nn"])[:-1]])
    idx = np.unique(np.concatenate([mesh["fn"][off[f]:off[f] + mesh["nn"][f]] for f in sel]))
    P = mesh["X"][idx]
    A = np.c_[2 * P, np.ones(len(P))]
    sol = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
    c = sol[:3]
    return c, float(np.sqrt(sol[3] + c @ c))


# ----------------------------------------------------------------------------
# rays
# ----------------------------------------------------------------------------
def cast_rays(mesh, tris, xg, zg, chunk=250_000):
    """Vertical rays at every (xg[i], zg[k]); column index = i * len(zg) + k.
    Returns cell, col, y of every cell crossing and y, col of boundary crossings."""
    face, i0, i1, i2 = tris
    X = mesh["X"]
    x0, nx = xg[0], len(xg)
    z0, nz = zg[0], len(zg)
    dx = xg[1] - xg[0] if nx > 1 else 1.0
    dz = zg[1] - zg[0] if nz > 1 else 1.0
    out_cell, out_col, out_y, b_y, b_col = [], [], [], [], []
    is_bnd = mesh["c1"] == 0
    ntri = len(face)
    for s in range(0, ntri, chunk):
        e = min(s + chunk, ntri)
        f = face[s:e]
        A, B, C = X[i0[s:e]], X[i1[s:e]], X[i2[s:e]]
        ax, az, bx, bz, cx, cz = A[:, 0], A[:, 2], B[:, 0], B[:, 2], C[:, 0], C[:, 2]
        det = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
        span = np.maximum(np.ptp(np.stack([ax, bx, cx]), 0), np.ptp(np.stack([az, bz, cz]), 0))
        ok = np.abs(det) > 1e-10 * span ** 2 + 1e-30          # faces parallel to y are never hit
        ix0 = np.maximum(np.ceil((np.minimum(np.minimum(ax, bx), cx) - x0) / dx - 1e-9).astype(np.int64), 0)
        ix1 = np.minimum(np.floor((np.maximum(np.maximum(ax, bx), cx) - x0) / dx + 1e-9).astype(np.int64), nx - 1)
        iz0 = np.maximum(np.ceil((np.minimum(np.minimum(az, bz), cz) - z0) / dz - 1e-9).astype(np.int64), 0)
        iz1 = np.minimum(np.floor((np.maximum(np.maximum(az, bz), cz) - z0) / dz + 1e-9).astype(np.int64), nz - 1)
        nix, niz = np.clip(ix1 - ix0 + 1, 0, None), np.clip(iz1 - iz0 + 1, 0, None)
        cnt = np.where(ok, nix * niz, 0)
        tot = int(cnt.sum())
        if tot == 0:
            continue
        t = np.repeat(np.arange(e - s), cnt)
        r = np.arange(tot) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        ix = ix0[t] + r // niz[t]
        iz = iz0[t] + r % niz[t]
        px, pz = xg[ix], zg[iz]
        l0 = ((bz[t] - cz[t]) * (px - cx[t]) + (cx[t] - bx[t]) * (pz - cz[t])) / det[t]
        l1 = ((cz[t] - az[t]) * (px - cx[t]) + (ax[t] - cx[t]) * (pz - cz[t])) / det[t]
        l2 = 1.0 - l0 - l1
        hit = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        t, ix, iz, l0, l1, l2 = t[hit], ix[hit], iz[hit], l0[hit], l1[hit], l2[hit]
        y = l0 * A[t, 1] + l1 * B[t, 1] + l2 * C[t, 1]
        col = ix * nz + iz
        fc = f[t]
        for cells in (mesh["c0"][fc], mesh["c1"][fc]):
            keep = cells > 0
            out_cell.append(cells[keep]); out_col.append(col[keep]); out_y.append(y[keep])
        b = is_bnd[fc]
        b_y.append(y[b]); b_col.append(col[b])
        print(f"  rays: {100 * e / ntri:5.1f} %", end="\r")
    print()
    cat = np.concatenate
    return cat(out_cell), cat(out_col), cat(out_y), cat(b_y), cat(b_col)


def chord_segments(cell, col, y, ncol):
    """Exact inside segments of every (cell, column): returns cell, col, y_in, y_out."""
    key = cell * np.int64(ncol) + col
    yq = np.round(y * 1e10).astype(np.int64)                # 0.1 nm de-duplication
    o = np.lexsort((yq, key))
    key, yq, y = key[o], yq[o], y[o]
    keep = np.r_[True, (key[1:] != key[:-1]) | (yq[1:] != yq[:-1])]
    key, y = key[keep], y[keep]
    start = np.r_[True, key[1:] != key[:-1]]
    gid = np.cumsum(start) - 1
    rank = np.arange(len(key)) - np.flatnonzero(start)[gid]
    cnt = np.bincount(gid)
    first = (rank % 2 == 0) & (rank + 1 < cnt[gid])
    i = np.flatnonzero(first)
    return key[i] // ncol, key[i] % ncol, y[i], y[i + 1]


def boundary_span(b_y, b_col, ncol):
    lo = np.full(ncol, np.inf); hi = np.full(ncol, -np.inf)
    np.minimum.at(lo, b_col, b_y); np.maximum.at(hi, b_col, b_y)
    return lo, hi
