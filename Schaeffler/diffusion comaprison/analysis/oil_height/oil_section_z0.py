"""x-y cross-section of the oil at the symmetry plane (z = 0) + oil height h(x).

Same method as oil_thickness_map.py (vertical rays through the real cells, no
iso-surface, oil = volume fraction >= 0.5), but on one row of rays just off the
symmetry plane (z = --z-um, default 1 um). Each cell the ray passes through
gives an exact segment [y_in, y_out]; those segments are drawn as the
cross-section, coloured oil / air, and summed into h(x).

Usage:
  python oil_section_z0.py CASE.cas.h5 DATA.dat.h5 OUT.html [--dx 0.005] [--z-um 1]
"""
import argparse
import os

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import oil_thickness_map as M


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cas"); ap.add_argument("dat"); ap.add_argument("out")
    ap.add_argument("--dx", type=float, default=0.005, help="x spacing of the rays in mm")
    ap.add_argument("--z-um", type=float, default=1.0, help="z of the ray row in um (symmetry plane is z = 0)")
    a = ap.parse_args()

    mesh = M.read_mesh(a.cas)
    vof, t_flow = M.read_oil_fraction(a.dat)
    face, i0, i1, i2 = M.fan_triangles(mesh["nn"], mesh["fn"])
    X = mesh["X"]
    dx = a.dx * 1e-3
    xg = np.arange(X[:, 0].min() + dx / 2, X[:, 0].max(), dx)
    z0 = a.z_um * 1e-6
    zg = np.array([z0, z0 + 1e-6])                      # 2 rows (cast_rays needs a spacing); row 0 is used
    nz = len(zg)
    cell, col, y, by, bcol, _ = M.cast_rays(mesh, face, i0, i1, i2, xg, zg)
    sel = col % nz == 0
    c, cc, ylo, yhi = M.chord_segments(cell[sel], col[sel], y[sel], len(xg) * nz)
    ix = cc // nz
    v = vof[c - 1]
    oil = v >= M.OIL_THRESHOLD
    L = yhi - ylo
    h_oil = np.bincount(ix, L * oil, minlength=len(xg))
    h_gap = np.bincount(ix, L, minlength=len(xg))
    bs = bcol % nz == 0
    ytrack = np.full(len(xg), np.inf); ytop = np.full(len(xg), -np.inf)
    np.minimum.at(ytrack, bcol[bs] // nz, by[bs]); np.maximum.at(ytop, bcol[bs] // nz, by[bs])
    hit = np.isfinite(ytrack)
    print(f"z = {z0*1e6:g} um, {len(xg)} rays, {len(c):,} cell segments")
    print(f"closure: max |h_gap - (top - track)| = {np.nanmax(np.abs(h_gap - (ytop - ytrack))[hit])*1e6:.3f} um")
    j = np.argmin(np.where(hit, h_gap, np.inf))
    print(f"smallest gap {h_gap[j]*1e6:.2f} um at x = {xg[j]*1e3:.3f} mm, oil there {h_oil[j]*1e6:.2f} um")

    # oil layer that touches the track (for the meniscus): first oil segment from the bottom
    np.savez_compressed(os.path.splitext(a.out)[0] + ".npz", x_mm=xg * 1e3, h_oil_um=h_oil * 1e6,
                        h_gap_um=h_gap * 1e6, y_track_mm=ytrack * 1e3, y_top_mm=ytop * 1e3,
                        seg_x_mm=xg[ix] * 1e3, seg_ylo_mm=ylo * 1e3, seg_yhi_mm=yhi * 1e3, seg_vof=v,
                        z_um=a.z_um)
    plot(xg * 1e3, ix, ylo * 1e3, yhi * 1e3, v, oil, h_oil * 1e6, h_gap * 1e6,
         np.where(hit, ytrack * 1e3, np.nan), np.where(hit, ytop * 1e3, np.nan),
         a.out, t_flow, a.z_um, os.path.basename(a.dat), a.dx)
    print("wrote", a.out)


def segments_trace(x, ylo, yhi, name, color, width, vof):
    """Vertical segments as one line trace with None breaks (exact, no resampling)."""
    n = len(x)
    xs = np.empty(3 * n, dtype=object); ys = np.empty(3 * n, dtype=object); cd = np.empty(3 * n, dtype=object)
    xs[0::3] = x; xs[1::3] = x; xs[2::3] = None
    ys[0::3] = ylo; ys[1::3] = yhi; ys[2::3] = None
    cd[0::3] = vof; cd[1::3] = vof; cd[2::3] = None
    return go.Scattergl(x=xs, y=ys, mode="lines", line=dict(color=color, width=width), name=name,
                        customdata=cd, connectgaps=False,
                        hovertemplate="x = %{x:.3f} mm<br>y = %{y:.4f} mm<br>oil fraction = %{customdata:.3f}"
                                      "<extra>" + name + "</extra>")


def plot(xmm, ix, ylo, yhi, v, oil, h_oil, h_gap, ytrack, ytop, out, t_flow, z_um, src, dxmm):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.6, 0.4], vertical_spacing=0.07,
                        subplot_titles=(f"Cross-section in the x-y plane at z = {z_um:g} µm "
                                        f"(symmetry plane), oil = fraction ≥ {M.OIL_THRESHOLD}",
                                        "Oil height h(x) at z = 0 (sum of oil along each vertical line)"))
    x = xmm[ix]
    fig.add_trace(segments_trace(x[~oil], ylo[~oil], yhi[~oil], "air", "#9ecae1", 2, v[~oil]), row=1, col=1)
    fig.add_trace(segments_trace(x[oil], ylo[oil], yhi[oil], "oil", "#f28e2b", 2, v[oil]), row=1, col=1)
    fig.add_trace(go.Scatter(x=xmm, y=ytrack, mode="lines", line=dict(color="black", width=1.5),
                             name="track", hoverinfo="skip"), row=1, col=1)
    fig.add_trace(go.Scatter(x=xmm, y=ytop, mode="lines", line=dict(color="dimgray", width=1.5),
                             name="ball / domain top", hoverinfo="skip"), row=1, col=1)

    fig.add_trace(go.Scatter(x=xmm, y=h_gap, mode="lines", line=dict(color="gray", width=1, dash="dot"),
                             name="gap (track to ball/top)",
                             hovertemplate="x = %{x:.3f} mm<br>gap = %{y:.2f} µm<extra></extra>"), row=2, col=1)
    fig.add_trace(go.Scatter(x=xmm, y=h_oil, mode="lines", line=dict(color="#f28e2b", width=2),
                             fill="tozeroy", fillcolor="rgba(242,142,43,0.25)", name="oil height h(x)",
                             hovertemplate="x = %{x:.3f} mm<br>oil = %{y:.2f} µm<extra></extra>"), row=2, col=1)

    fig.update_yaxes(title_text="y (mm)", row=1, col=1)
    fig.update_yaxes(title_text="height (µm)", row=2, col=1, rangemode="tozero")
    fig.update_xaxes(title_text="x (mm)", row=2, col=1)
    title = f"Oil at the symmetry plane — {src}" + (f", t = {t_flow:g} s" if t_flow is not None else "") + \
            f" — rays every {dxmm:g} mm"
    fig.update_layout(title=title, height=900, template="plotly_white", hovermode="closest",
                      legend=dict(orientation="h", y=1.08, x=0))
    fig.add_annotation(text="Vertical scale is stretched (gap ≈ 2 µm at the contact, 1.1 mm far away). "
                            "Drag a box to zoom; double-click to reset. Each vertical stroke is one ray; "
                            "each coloured piece is the exact part of one mesh cell.",
                       xref="paper", yref="paper", x=0, y=-0.08, showarrow=False, font=dict(size=11))
    fig.write_html(out, include_plotlyjs=True, full_html=True)


if __name__ == "__main__":
    main()
