"""Oil thickness map over the x-z plane from a Fluent VOF result (.cas.h5 + .dat.h5).

No iso-surface. At every (x, z) grid point a vertical ray (along y) is cast through
the actual mesh cells:
  * every face is fan-triangulated and projected onto the x-z plane;
  * each face the ray hits gives a crossing height y for its owner (c0) and
    neighbour (c1) cell;
  * a cell's vertical length in that column = max(y) - min(y) of its crossings;
  * oil thickness = sum of lengths of cells with oil volume fraction >= 0.5
    (0.5 ... 1 counts as oil, < 0.5 as air).
So the value is the total oil thickness in the column: oil on the track and oil
stuck to the ball both count.

Self-checks printed at the end:
  1. column closure: sum of all cell lengths == top boundary y - bottom boundary y;
  2. volume closure: sum(oil thickness * dA) == sum(volume of oil cells).

Usage:
  python oil_thickness_map.py CASE.cas.h5 DATA.dat.h5 OUT.html [--dx 0.02]
"""
import argparse
import os
import sys

import h5py
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

OIL_THRESHOLD = 0.5


# ----------------------------------------------------------------------------
# reading
# ----------------------------------------------------------------------------
def read_mesh(cas_path):
    f = h5py.File(cas_path, "r")
    m = f["meshes/1"]
    X = m["nodes/coords/1"][()]                       # (N,3) m
    nn = m["faces/nodes/1/nnodes"][()].astype(np.int64)
    fn = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1   # 0-based
    c0 = m["faces/c0/1"][()].astype(np.int64)        # 1-based cell ids
    nf = len(c0)
    c1 = np.zeros(nf, np.int64)

    zt = m["faces/zoneTopology"]
    names = zt["name"][()][0].decode().split(";")
    zmin = zt["minId"][()].astype(np.int64) - 1
    zmax = zt["maxId"][()].astype(np.int64)            # exclusive (0-based)
    zc1 = zt["c1"][()]
    zflags = zt["flags"][()]
    # c1 datasets are stored in zone order for zones with neighbour cells,
    # skipping periodic-shadow zones (their neighbour lives in faces/shadow).
    c1_sets = [m["faces/c1"][k][()] for k in sorted(m["faces/c1"].keys(), key=int)]
    cand = [i for i in range(len(zmin)) if zc1[i] != 0 and zflags[i] == 0]
    if len(cand) != len(c1_sets) or any(len(s) != zmax[i] - zmin[i] for s, i in zip(c1_sets, cand)):
        sys.exit("c1 datasets do not line up with the interior face zones - check the case file layout")
    for s, i in zip(c1_sets, cand):
        c1[zmin[i]:zmax[i]] = s.astype(np.int64)

    zone_of_face = np.empty(nf, np.int64)
    for i in range(len(zmin)):
        zone_of_face[zmin[i]:zmax[i]] = i
    ncell = int(m.attrs["cellCount"][0]) if np.ndim(m.attrs["cellCount"]) else int(m.attrs["cellCount"])
    return dict(X=X, nn=nn, fn=fn, c0=c0, c1=c1, names=names,
                zone_of_face=zone_of_face, ncell=ncell)


def read_oil_fraction(dat_path):
    d = h5py.File(dat_path, "r")
    res = d["results/1"]
    best = None
    for ph in res:
        g = res[ph]["cells"]
        if "SV_VOF" not in g:
            continue
        rho = float(np.median(g["SV_DENSITY/1"][()]))
        if best is None or rho > best[0]:
            best = (rho, ph, g["SV_VOF/1"][()])
    rho, ph, vof = best
    print(f"oil phase = {ph} (density {rho:g} kg/m3)")
    t = None
    try:
        sv = d["settings/Rampant Variables"][()]
        sv = sv[0].decode() if hasattr(sv[0], "decode") else str(sv)
        i = sv.find("(flow-time ")
        if i >= 0:
            t = float(sv[i + 11:sv.find(")", i)])
    except Exception:
        pass
    return vof, t


# ----------------------------------------------------------------------------
# triangles
# ----------------------------------------------------------------------------
def fan_triangles(nn, fn):
    """Return (face_id, i0, i1, i2) node indices for a fan triangulation."""
    off = np.concatenate([[0], np.cumsum(nn)[:-1]])
    ntri = np.clip(nn - 2, 0, None)
    face = np.repeat(np.arange(len(nn)), ntri)
    k = np.arange(ntri.sum()) - np.repeat(np.cumsum(ntri) - ntri, ntri) + 1
    i0 = fn[off[face]]
    i1 = fn[off[face] + k]
    i2 = fn[off[face] + k + 1]
    return face, i0, i1, i2


def cell_volumes(mesh, face, i0, i1, i2):
    """Divergence theorem: V_cell = sum over its faces of (1/3) x.n dA."""
    X = mesh["X"]
    p0, p1, p2 = X[i0], X[i1], X[i2]
    contrib = np.einsum("ij,ij->i", (p0 + p1 + p2) / 3.0, np.cross(p1 - p0, p2 - p0) / 2.0) / 3.0
    F = np.bincount(face, contrib, minlength=len(mesh["c0"]))
    V = np.zeros(mesh["ncell"] + 1)
    np.add.at(V, mesh["c0"], F)
    has1 = mesh["c1"] > 0
    np.add.at(V, mesh["c1"][has1], -F[has1])
    return np.abs(V[1:])


# ----------------------------------------------------------------------------
# ray casting
# ----------------------------------------------------------------------------
def cast_rays(mesh, face, i0, i1, i2, xg, zg, chunk=250_000):
    X = mesh["X"]
    x0, dx, nx = xg[0], xg[1] - xg[0], len(xg)
    z0, dz, nz = zg[0], zg[1] - zg[0], len(zg)
    recs_key, recs_cell, recs_col, recs_y = [], [], [], []
    bnd_y, bnd_col, bnd_zone = [], [], []
    is_bnd = mesh["c1"] == 0
    ntri = len(face)
    for s in range(0, ntri, chunk):
        e = min(s + chunk, ntri)
        f = face[s:e]
        A, B, C = X[i0[s:e]], X[i1[s:e]], X[i2[s:e]]
        ax, az, bx, bz, cx, cz = A[:, 0], A[:, 2], B[:, 0], B[:, 2], C[:, 0], C[:, 2]
        det = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
        span = np.maximum(np.ptp(np.stack([ax, bx, cx]), 0), np.ptp(np.stack([az, bz, cz]), 0))
        ok = np.abs(det) > 1e-10 * span ** 2 + 1e-30        # drop faces parallel to y
        ix0 = np.ceil((np.minimum(np.minimum(ax, bx), cx) - x0) / dx - 1e-9).astype(np.int64)
        ix1 = np.floor((np.maximum(np.maximum(ax, bx), cx) - x0) / dx + 1e-9).astype(np.int64)
        iz0 = np.ceil((np.minimum(np.minimum(az, bz), cz) - z0) / dz - 1e-9).astype(np.int64)
        iz1 = np.floor((np.maximum(np.maximum(az, bz), cz) - z0) / dz + 1e-9).astype(np.int64)
        ix0, iz0 = np.maximum(ix0, 0), np.maximum(iz0, 0)
        ix1, iz1 = np.minimum(ix1, nx - 1), np.minimum(iz1, nz - 1)
        nix, niz = np.clip(ix1 - ix0 + 1, 0, None), np.clip(iz1 - iz0 + 1, 0, None)
        cnt = np.where(ok, nix * niz, 0)
        tot = int(cnt.sum())
        if tot == 0:
            continue
        t = np.repeat(np.arange(e - s), cnt)
        r = np.arange(tot) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        ix = ix0[t] + r // niz[t]
        iz = iz0[t] + r % niz[t]
        px, pz = x0 + ix * dx, z0 + iz * dz
        l0 = ((bz[t] - cz[t]) * (px - cx[t]) + (cx[t] - bx[t]) * (pz - cz[t])) / det[t]
        l1 = ((cz[t] - az[t]) * (px - cx[t]) + (ax[t] - cx[t]) * (pz - cz[t])) / det[t]
        l2 = 1.0 - l0 - l1
        tol = -1e-9
        hit = (l0 >= tol) & (l1 >= tol) & (l2 >= tol)
        t, ix, iz, l0, l1, l2 = t[hit], ix[hit], iz[hit], l0[hit], l1[hit], l2[hit]
        y = l0 * A[t, 1] + l1 * B[t, 1] + l2 * C[t, 1]
        col = ix * nz + iz
        fc = f[t]
        for cells in (mesh["c0"][fc], mesh["c1"][fc]):
            keep = cells > 0
            recs_cell.append(cells[keep]); recs_col.append(col[keep]); recs_y.append(y[keep].astype(np.float64))
        b = is_bnd[fc]
        bnd_y.append(y[b]); bnd_col.append(col[b]); bnd_zone.append(mesh["zone_of_face"][fc[b]])
        print(f"  triangles {e:>9,}/{ntri:,}", end="\r")
    print()
    cell = np.concatenate(recs_cell); col = np.concatenate(recs_col); y = np.concatenate(recs_y)
    return cell, col, y, np.concatenate(bnd_y), np.concatenate(bnd_col), np.concatenate(bnd_zone)


def chord_segments(cell, col, y, ncol):
    """Every inside segment of every (cell, column): returns cell, col, y_in, y_out.

    Same de-duplication and pairing as column_lengths, but keeps each segment
    instead of summing, so a cross-section can be drawn.
    """
    key = cell * np.int64(ncol) + col
    yq = np.round(y * 1e10).astype(np.int64)
    o = np.lexsort((yq, key))
    key, yq, y = key[o], yq[o], y[o]
    keep = np.r_[True, (key[1:] != key[:-1]) | (yq[1:] != yq[:-1])]
    key, y = key[keep], y[keep]
    start = np.r_[True, key[1:] != key[:-1]]
    gid = np.cumsum(start) - 1
    rank = np.arange(len(key)) - np.flatnonzero(start)[gid]
    cnt = np.bincount(gid)
    lo = (rank % 2 == 0) & (rank + 1 < cnt[gid])           # first of each pair
    i = np.flatnonzero(lo)
    return key[i] // ncol, key[i] % ncol, y[i], y[i + 1]


def column_lengths(cell, col, y, ncol):
    """Length of each (cell, column) chord.

    Crossings are de-duplicated (a ray through a shared triangle edge or a
    vertex is reported by several triangles), sorted by y and paired:
    L = (y2 - y1) + (y4 - y3) + ...  This is exact for non-convex polyhedra,
    where the ray leaves the cell and enters it again (max - min would also
    count the part outside the cell).
    """
    key = cell * np.int64(ncol) + col
    yq = np.round(y * 1e10).astype(np.int64)            # 0.1 nm de-duplication
    o = np.lexsort((yq, key))
    key, yq, y = key[o], yq[o], y[o]
    keep = np.r_[True, (key[1:] != key[:-1]) | (yq[1:] != yq[:-1])]
    key, y = key[keep], y[keep]
    start = np.r_[True, key[1:] != key[:-1]]
    gid = np.cumsum(start) - 1
    rank = np.arange(len(key)) - np.flatnonzero(start)[gid]
    cnt = np.bincount(gid)
    usable = rank < (cnt[gid] // 2) * 2                  # drop an unpaired last crossing
    sgn = np.where(rank % 2 == 1, 1.0, -1.0) * usable
    L = np.bincount(gid, sgn * y)
    k = key[start]
    return k // ncol, k % ncol, L


# ----------------------------------------------------------------------------
# ball
# ----------------------------------------------------------------------------
def fit_sphere(P):
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    c = sol[:3]
    return c, np.sqrt(sol[3] + c @ c)


def ball_nodes(mesh):
    names = mesh["names"]
    zi = [i for i, n in enumerate(names) if n in ("ball", "gap-ball")]
    sel = np.isin(mesh["zone_of_face"], zi)
    off = np.concatenate([[0], np.cumsum(mesh["nn"])[:-1]])
    idx = np.concatenate([mesh["fn"][off[f]:off[f] + mesh["nn"][f]] for f in np.nonzero(sel)[0]])
    return mesh["X"][np.unique(idx)]


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cas"); ap.add_argument("dat"); ap.add_argument("out")
    ap.add_argument("--dx", type=float, default=0.02, help="grid spacing in mm (x and z)")
    ap.add_argument("--plot-step", type=int, default=2, help="3D surface uses every n-th grid point")
    a = ap.parse_args()

    print("reading mesh ..."); mesh = read_mesh(a.cas)
    vof, t_flow = read_oil_fraction(a.dat)
    if len(vof) != mesh["ncell"]:
        sys.exit("cell count of .dat and .cas differ")
    oil = vof >= OIL_THRESHOLD

    face, i0, i1, i2 = fan_triangles(mesh["nn"], mesh["fn"])
    print(f"{len(face):,} triangles from {np.count_nonzero(mesh['nn'] >= 3):,} faces")
    V = cell_volumes(mesh, face, i0, i1, i2)

    X = mesh["X"]
    dx = a.dx * 1e-3
    xg = np.arange(X[:, 0].min() + dx / 2, X[:, 0].max(), dx)
    zg = np.arange(X[:, 2].min() + dx / 2, X[:, 2].max(), dx)
    nx, nz = len(xg), len(zg)
    print(f"grid {nx} x {nz} columns at {a.dx} mm")

    print("casting rays ...")
    cell, col, y, by, bcol, bzone = cast_rays(mesh, face, i0, i1, i2, xg, zg)
    ccell, ccol, L = column_lengths(cell, col, y, nx * nz)
    ncol = nx * nz
    fluid = np.bincount(ccol, L, minlength=ncol)
    thick = np.bincount(ccol, L * oil[ccell - 1], minlength=ncol)
    hitcols = np.bincount(ccol, minlength=ncol) > 0

    # ---- check 1: column closure against the boundary faces hit by the ray
    ytop = np.full(ncol, -np.inf); ybot = np.full(ncol, np.inf)
    np.maximum.at(ytop, bcol, by); np.minimum.at(ybot, bcol, by)
    span = ytop - ybot
    good = hitcols & np.isfinite(span)
    err = np.abs(fluid[good] - span[good])
    print(f"check 1 column closure: median |sum L - span| = {np.median(err)*1e6:.3f} um, "
          f"99th pct = {np.percentile(err, 99)*1e6:.2f} um, "
          f"columns off by > 1 um: {np.count_nonzero(err > 1e-6)} of {good.sum()} (max {err.max()*1e6:.1f} um)")

    # ---- check 2: volume closure
    dA = dx * dx
    v_ray = thick.sum() * dA
    v_cells = V[oil].sum()
    v_fluid_ray, v_fluid_cells = fluid.sum() * dA, V.sum()
    print(f"check 2 volume: oil  ray {v_ray*1e9:.4f} mm3 vs cells {v_cells*1e9:.4f} mm3 "
          f"({(v_ray/v_cells-1)*100:+.2f} %)")
    print(f"               fluid ray {v_fluid_ray*1e9:.4f} mm3 vs cells {v_fluid_cells*1e9:.4f} mm3 "
          f"({(v_fluid_ray/v_fluid_cells-1)*100:+.2f} %)")

    thick = np.where(hitcols, thick, np.nan).reshape(nx, nz)
    fluid = np.where(hitcols, fluid, np.nan).reshape(nx, nz)

    # ---- ball
    c, R = fit_sphere(ball_nodes(mesh))
    ytopdom = X[:, 1].max()
    r_top = np.sqrt(max(R ** 2 - (ytopdom - c[1]) ** 2, 0))
    print(f"ball: centre ({c[0]*1e3:.4f}, {c[1]*1e3:.4f}, {c[2]*1e3:.4f}) mm, R = {R*1e3:.4f} mm, "
          f"outline radius at y = {ytopdom*1e3:.3f} mm: {r_top*1e3:.3f} mm")
    imin = np.unravel_index(np.nanargmin(fluid), fluid.shape)
    print(f"smallest gap {np.nanmin(fluid)*1e6:.2f} um at x = {xg[imin[0]]*1e3:.3f}, z = {zg[imin[1]]*1e3:.3f} mm")

    np.savez_compressed(os.path.splitext(a.out)[0] + ".npz", x_mm=xg * 1e3, z_mm=zg * 1e3,
                        oil_um=thick * 1e6, gap_um=fluid * 1e6, threshold=OIL_THRESHOLD)

    make_html(xg * 1e3, zg * 1e3, thick * 1e6, fluid * 1e6, c * 1e3, r_top * 1e3,
              a.out, t_flow, a.plot_step, os.path.basename(a.dat))
    print("wrote", a.out)


def mirror(zmm, F):
    """Mirror about z = 0: z -> [-z reversed, z], field likewise (axis 1)."""
    return np.r_[-zmm[::-1], zmm], np.c_[F[:, ::-1], F]


def make_html(xmm, zmm, oil, gap, cmm, r_top, out, t_flow, step, src):
    zf, oilf = mirror(zmm, oil)
    _, gapf = mirror(zmm, gap)
    fill = np.where(gapf > 0, 100 * oilf / gapf, np.nan)
    f32 = lambda a: np.asarray(a, dtype=np.float32)      # halves the HTML size
    vmax = float(np.nanpercentile(oilf, 99.5))
    title = f"Oil thickness (cells with oil fraction ≥ {OIL_THRESHOLD}) — {src}" + \
            (f", t = {t_flow:g} s" if t_flow is not None else "")

    fig = make_subplots(rows=2, cols=1, row_heights=[0.58, 0.42], vertical_spacing=0.06,
                        specs=[[{"type": "surface"}], [{"type": "xy"}]],
                        subplot_titles=("3D view (drag to rotate)", "Top view"))

    s = slice(None, None, step)
    cd3 = np.dstack([gapf[s, s], fill[s, s]]).transpose(1, 0, 2)
    fig.add_trace(go.Surface(
        x=f32(xmm[s]), y=f32(zf[s]), z=f32(oilf[s, s].T), customdata=f32(cd3),
        colorscale="Viridis", cmin=0, cmax=vmax,
        colorbar=dict(title="oil (µm)", len=0.55, y=0.73),
        hovertemplate="x = %{x:.3f} mm<br>z = %{y:.3f} mm<br>oil = %{z:.2f} µm"
                      "<br>gap = %{customdata[0]:.2f} µm<br>filled = %{customdata[1]:.1f} %<extra></extra>"),
        row=1, col=1)

    # ball outline + contact in 3D (drawn at oil = 0)
    th = np.linspace(0, 2 * np.pi, 361)
    bx, bz = cmm[0] + r_top * np.cos(th), cmm[2] + r_top * np.sin(th)
    inside = (bx >= xmm[0]) & (bx <= xmm[-1]) & (np.abs(bz) <= zmm[-1])
    bx3, bz3 = np.where(inside, bx, np.nan), np.where(inside, bz, np.nan)
    fig.add_trace(go.Scatter3d(x=bx3, y=bz3, z=np.zeros_like(bx3), mode="lines",
                               line=dict(color="white", width=4, dash="dash"),
                               name="ball outline at domain top", hoverinfo="skip"), row=1, col=1)
    fig.add_trace(go.Scatter3d(x=[cmm[0]], y=[cmm[2]], z=[0], mode="markers",
                               marker=dict(color="red", size=5), name="contact (ball centre)",
                               hovertemplate="contact x = %{x:.3f} mm<extra></extra>"), row=1, col=1)

    cd2 = np.dstack([gapf, fill]).transpose(1, 0, 2)
    fig.add_trace(go.Heatmap(
        x=f32(xmm), y=f32(zf), z=f32(oilf.T), customdata=f32(cd2),
        colorscale="Viridis", zmin=0, zmax=vmax, showscale=False,
        hovertemplate="x = %{x:.3f} mm<br>z = %{y:.3f} mm<br>oil = %{z:.2f} µm"
                      "<br>gap = %{customdata[0]:.1f} µm<br>filled = %{customdata[1]:.0f} %<extra></extra>"),
        row=2, col=1)
    fig.add_trace(go.Contour(
        x=f32(xmm[s]), y=f32(zf[s]), z=f32(gapf[s, s].T), contours=dict(coloring="none", showlabels=True,
                                              start=10, end=210, size=50,
                                              labelfont=dict(color="white", size=10)),
        line=dict(color="white", width=1, dash="dot"), showscale=False, hoverinfo="skip",
        name="gap height (µm)"), row=2, col=1)
    fig.add_trace(go.Scatter(x=np.where(inside, bx, np.nan), y=bz, mode="lines",
                             line=dict(color="white", width=2, dash="dash"),
                             name="ball outline at domain top", showlegend=False, hoverinfo="skip"),
                  row=2, col=1)
    fig.add_trace(go.Scatter(x=[cmm[0]], y=[cmm[2]], mode="markers",
                             marker=dict(color="red", size=8, symbol="x"), showlegend=False,
                             hovertemplate="contact x = %{x:.3f} mm<extra></extra>"), row=2, col=1)

    xr, zr = xmm[-1] - xmm[0], 2 * zmm[-1]
    fig.update_scenes(xaxis_title="x (mm)", yaxis_title="z (mm)", zaxis_title="oil (µm)",
                      aspectmode="manual", aspectratio=dict(x=xr / zr * 1.0, y=1.0, z=0.6),
                      camera=dict(eye=dict(x=0.6, y=-1.9, z=1.1)))
    fig.update_xaxes(title_text="x (mm)", row=2, col=1)
    fig.update_yaxes(title_text="z (mm)", scaleanchor="x2", scaleratio=1, row=2, col=1)
    fig.update_layout(title=title, height=1300, template="plotly_dark",
                      legend=dict(x=0.01, y=0.99),
                      annotations=list(fig.layout.annotations) + [dict(
                          text="Dotted lines: track-to-ball gap height (µm). Dashed circle: where the ball leaves "
                               "the domain top. Mirrored about the symmetry plane z = 0.",
                          xref="paper", yref="paper", x=0, y=-0.04, showarrow=False, font=dict(size=11))])
    fig.write_html(out, include_plotlyjs=True, full_html=True)


if __name__ == "__main__":
    main()
