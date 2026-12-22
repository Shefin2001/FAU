"""Oil-height plots from Fluent VOF results (.dat.h5 + matching .cas.h5). All lengths in mm.

For every data file it writes, next to the data file (or into --out-dir):
  <name>_oil_map.html        3D surface + top view of oil height over the x-z plane
  <name>_oil_section.html    x-y cross-section at the symmetry plane (oil / air per cell) + oil height
  <name>_oil_xy.html / .png  simple x-y line plot at the symmetry plane: track, ball, oil surface

Oil height at (x, z) = total length of the vertical line inside cells with oil
volume fraction >= 0.5 (change with --threshold). No iso-surface is used.

Examples:
  python oil_plots.py "D:/runs/case-1.000000.dat.h5"
  python oil_plots.py "D:/runs/Simulation 2"                  (every .dat.h5 in the folder)
  python oil_plots.py "/data/run/*.dat.h5" --out-dir plots    (wildcards work)
  python oil_plots.py run.dat.h5 --cas other/mesh.cas.h5 --only xy
"""
import argparse
import glob
import os
import sys
import time


def _use_private_env():
    """Re-run this script with the .venv Python made by install.py, if it is not already running in it."""
    here = os.path.dirname(os.path.abspath(__file__))
    venv = os.path.join(here, ".venv")
    vpy = os.path.join(venv, "Scripts", "python.exe") if os.name == "nt" else os.path.join(venv, "bin", "python")
    if os.path.exists(vpy):
        if os.path.normcase(os.path.realpath(sys.prefix)) != os.path.normcase(os.path.realpath(venv)):
            import subprocess
            sys.exit(subprocess.call([vpy, os.path.abspath(__file__)] + sys.argv[1:]))
    else:
        try:
            import numpy, h5py, plotly, matplotlib  # noqa: F401
        except ImportError as e:
            sys.exit("Missing library (%s). Run the installer once first:  python \"%s\""
                     % (e.name, os.path.join(here, "install.py")))
    sys.path.insert(0, here)  # find oil_core.py next to this file


if __name__ == "__main__":
    _use_private_env()

import numpy as np

import oil_core as C

MM = 1e3          # m -> mm


# ----------------------------------------------------------------------------
# computations
# ----------------------------------------------------------------------------
def compute_map(mesh, tris, vol, vof, thr, dx_mm):
    X = mesh["X"]
    dx = dx_mm / MM
    xg = np.arange(X[:, 0].min() + dx / 2, X[:, 0].max(), dx)
    zg = np.arange(X[:, 2].min() + dx / 2, X[:, 2].max(), dx)
    nx, nz = len(xg), len(zg)
    ncol = nx * nz
    print(f"  map: {nx} x {nz} vertical lines every {dx_mm} mm")
    cell, col, y, by, bcol = C.cast_rays(mesh, tris, xg, zg)
    c, cc, lo, hi = C.chord_segments(cell, col, y, ncol)
    L = hi - lo
    oil = vof[c - 1] >= thr
    gap = np.bincount(cc, L, minlength=ncol)
    h = np.bincount(cc, L * oil, minlength=ncol)
    hit = np.bincount(cc, minlength=ncol) > 0
    blo, bhi = C.boundary_span(by, bcol, ncol)
    ok = hit & np.isfinite(bhi - blo)
    err = np.abs(gap - (bhi - blo))[ok]
    print(f"  check: vertical lines that do not close (> 0.001 mm): {np.count_nonzero(err > 1e-6)} of {ok.sum()}"
          f" (max {err.max() * MM:.4f} mm)")
    dA = dx * dx
    v_oil_cells = vol[vof >= thr].sum()
    print(f"  check: oil volume from lines {h.sum() * dA * 1e9:.4f} mm3, from cells {v_oil_cells * 1e9:.4f} mm3 "
          f"({(h.sum() * dA / v_oil_cells - 1) * 100:+.2f} %)" if v_oil_cells > 0 else "  no oil cells")
    h = np.where(hit, h, np.nan).reshape(nx, nz) * MM
    gap = np.where(hit, gap, np.nan).reshape(nx, nz) * MM
    return xg * MM, zg * MM, h, gap


def compute_section(mesh, tris, vof, thr, dx_mm, z_mm):
    X = mesh["X"]
    dx = dx_mm / MM
    xg = np.arange(X[:, 0].min() + dx / 2, X[:, 0].max(), dx)
    z0 = X[:, 2].min() + z_mm / MM
    zg = np.array([z0, z0 + 1e-6])
    nz = 2
    print(f"  section: {len(xg)} vertical lines every {dx_mm} mm at z = {z0 * MM:.4f} mm")
    cell, col, y, by, bcol = C.cast_rays(mesh, tris, xg, zg)
    s = col % nz == 0
    c, cc, lo, hi = C.chord_segments(cell[s], col[s], y[s], len(xg) * nz)
    ix = cc // nz
    v = vof[c - 1]
    L = hi - lo
    h = np.bincount(ix, L * (v >= thr), minlength=len(xg))
    gap = np.bincount(ix, L, minlength=len(xg))
    bs = bcol % nz == 0
    blo, bhi = C.boundary_span(by[bs], bcol[bs] // nz, len(xg))
    hit = np.isfinite(blo)
    return dict(x=xg * MM, z=z0 * MM, ix=ix, lo=lo * MM, hi=hi * MM, vof=v, h=h * MM, gap=gap * MM,
                track=np.where(hit, blo * MM, np.nan), top=np.where(hit, bhi * MM, np.nan))


# ----------------------------------------------------------------------------
# plots
# ----------------------------------------------------------------------------
def _go():
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    return go, make_subplots


def _r(a, n):
    """Round and turn into plain lists (plotly hover cannot read packed 3D arrays)."""
    a = np.round(np.asarray(a, dtype=float), n)
    return np.where(np.isfinite(a), a, None).tolist()


def plot_map(x, z, h, gap, ball, title, out, thr, plot_step, mirror):
    go, make_subplots = _go()
    if mirror:
        zf = np.r_[-z[::-1], z]
        hf, gf = np.c_[h[:, ::-1], h], np.c_[gap[:, ::-1], gap]
    else:
        zf, hf, gf = z, h, gap
    with np.errstate(invalid="ignore", divide="ignore"):
        fill = np.where(gf > 0, 100 * hf / gf, np.nan)
    vmax = float(np.nanpercentile(hf, 99.5)) or 1.0

    fig = make_subplots(rows=2, cols=1, row_heights=[0.58, 0.42], vertical_spacing=0.06,
                        specs=[[{"type": "surface"}], [{"type": "xy"}]],
                        subplot_titles=("3D view (drag to rotate)", "Top view"))
    hov = ("x = %{x:.3f} mm<br>z = %{y:.3f} mm<br>oil height = %{z:.4f} mm"
           "<br>gap height = %{customdata[0]:.4f} mm<br>gap filled with oil = %{customdata[1]:.1f} %<extra></extra>")
    s = slice(None, None, plot_step)
    # plotly surface quirk: z is indexed [z-row][x-col], but hover customdata is looked up as
    # customdata[x-col][z-row] (handlePick sets index = [col, row]) -> NOT transposed here.
    cd = np.stack([gf[s, s], fill[s, s]], axis=-1)
    fig.add_trace(go.Surface(x=x[s], y=zf[s], z=_r(hf[s, s].T, 4), customdata=_r(cd, 4),
                             colorscale="Viridis", cmin=0, cmax=vmax, hovertemplate=hov,
                             colorbar=dict(title="oil height (mm)", len=0.55, y=0.73)), row=1, col=1)
    cd = np.stack([gf.T, fill.T], axis=-1)
    fig.add_trace(go.Heatmap(x=x, y=zf, z=_r(hf.T, 4), customdata=_r(cd, 4), colorscale="Viridis",
                             zmin=0, zmax=vmax, showscale=False,
                             hovertemplate=hov.replace("%{z:.4f}", "%{z:.4f}")), row=2, col=1)
    fig.add_trace(go.Contour(x=x[s], y=zf[s], z=_r(gf[s, s].T, 4), showscale=False, hoverinfo="skip",
                             contours=dict(coloring="none", showlabels=True, start=0.01, end=0.21, size=0.05,
                                           labelfont=dict(color="white", size=10)),
                             line=dict(color="white", width=1, dash="dot")), row=2, col=1)
    if ball[0] is not None:
        c, r_top = ball
        th = np.linspace(0, 2 * np.pi, 361)
        bx, bz = c[0] + r_top * np.cos(th), c[2] + r_top * np.sin(th)
        inside = (bx >= x[0]) & (bx <= x[-1]) & (bz >= zf[0]) & (bz <= zf[-1])
        bx = np.where(inside, bx, np.nan)
        fig.add_trace(go.Scatter3d(x=bx, y=bz, z=np.zeros_like(bx), mode="lines", hoverinfo="skip",
                                   line=dict(color="white", width=4, dash="dash"),
                                   name="ball outline at domain top"), row=1, col=1)
        fig.add_trace(go.Scatter3d(x=[c[0]], y=[c[2]], z=[0], mode="markers", marker=dict(color="red", size=5),
                                   name="contact", hovertemplate="contact x = %{x:.3f} mm<extra></extra>"),
                      row=1, col=1)
        fig.add_trace(go.Scatter(x=bx, y=bz, mode="lines", line=dict(color="white", width=2, dash="dash"),
                                 showlegend=False, hoverinfo="skip"), row=2, col=1)
        fig.add_trace(go.Scatter(x=[c[0]], y=[c[2]], mode="markers", showlegend=False,
                                 marker=dict(color="red", size=8, symbol="x"),
                                 hovertemplate="contact x = %{x:.3f} mm<extra></extra>"), row=2, col=1)
    xr, zr = x[-1] - x[0], zf[-1] - zf[0]
    fig.update_scenes(xaxis_title="x (mm)", yaxis_title="z (mm)", zaxis_title="oil height (mm)",
                      aspectmode="manual", aspectratio=dict(x=xr / zr, y=1.0, z=0.6),
                      camera=dict(eye=dict(x=0.6, y=-1.9, z=1.1)))
    fig.update_xaxes(title_text="x (mm)", row=2, col=1)
    fig.update_yaxes(title_text="z (mm)", scaleanchor="x2", scaleratio=1, row=2, col=1)
    fig.update_layout(title=title, height=1300, template="plotly_dark", legend=dict(x=0.01, y=0.99))
    fig.add_annotation(text=f"Oil = cells with oil fraction ≥ {thr}. Dotted lines: gap height (mm). "
                            "Dashed circle: where the ball leaves the domain top."
                            + (" Mirrored about the symmetry plane." if mirror else ""),
                       xref="paper", yref="paper", x=0, y=-0.04, showarrow=False, font=dict(size=11))
    fig.write_html(out, include_plotlyjs=True, full_html=True)


def _segments(go, x, lo, hi, v, name, color):
    n = len(x)
    xs, ys, cd = (np.empty(3 * n, dtype=object) for _ in range(3))
    xs[0::3] = xs[1::3] = np.round(x, 5); xs[2::3] = None
    ys[0::3] = np.round(lo, 5); ys[1::3] = np.round(hi, 5); ys[2::3] = None
    cd[0::3] = cd[1::3] = np.round(v, 3); cd[2::3] = None
    return go.Scattergl(x=xs, y=ys, customdata=cd, mode="lines", line=dict(color=color, width=2), name=name,
                        hovertemplate="x = %{x:.3f} mm<br>y = %{y:.4f} mm<br>oil fraction = %{customdata:.3f}"
                                      "<extra>" + name + "</extra>")


def plot_section(S, title, out, thr):
    go, make_subplots = _go()
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.6, 0.4], vertical_spacing=0.07,
                        subplot_titles=(f"x-y cross-section at z = {S['z']:.3f} mm "
                                        f"(each cell: oil if fraction ≥ {thr}, else air)",
                                        "Oil height and gap height along x"))
    x = S["x"][S["ix"]]
    oil = S["vof"] >= thr
    fig.add_trace(_segments(go, x[~oil], S["lo"][~oil], S["hi"][~oil], S["vof"][~oil], "air", "#9ecae1"), 1, 1)
    fig.add_trace(_segments(go, x[oil], S["lo"][oil], S["hi"][oil], S["vof"][oil], "oil", "#f28e2b"), 1, 1)
    fig.add_trace(go.Scatter(x=S["x"], y=S["track"], name="track", line=dict(color="black", width=1.5),
                             hoverinfo="skip"), 1, 1)
    fig.add_trace(go.Scatter(x=S["x"], y=S["top"], name="ball / domain top", line=dict(color="dimgray", width=1.5),
                             hoverinfo="skip"), 1, 1)
    fig.add_trace(go.Scatter(x=S["x"], y=S["gap"], name="gap height", line=dict(color="gray", width=1, dash="dot"),
                             hovertemplate="x = %{x:.3f} mm<br>gap height = %{y:.4f} mm<extra></extra>"), 2, 1)
    fig.add_trace(go.Scatter(x=S["x"], y=S["h"], name="oil height", line=dict(color="#f28e2b", width=2),
                             fill="tozeroy", fillcolor="rgba(242,142,43,0.25)",
                             hovertemplate="x = %{x:.3f} mm<br>oil height = %{y:.4f} mm<extra></extra>"), 2, 1)
    fig.update_yaxes(title_text="y (mm)", row=1, col=1)
    fig.update_yaxes(title_text="height (mm)", rangemode="tozero", row=2, col=1)
    fig.update_xaxes(title_text="x (mm)", row=2, col=1)
    fig.update_layout(title=title, height=900, template="plotly_white", legend=dict(orientation="h", y=1.08, x=0))
    fig.add_annotation(text="Vertical scale is stretched. Drag a box to zoom, double-click to reset.",
                       xref="paper", yref="paper", x=0, y=-0.08, showarrow=False, font=dict(size=11))
    fig.write_html(out, include_plotlyjs=True, full_html=True)


def plot_xy(S, title, out_html, out_png):
    go, _ = _go()
    x, yt, top, h = S["x"], S["track"], S["top"], S["h"]
    y_oil = yt + h
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=yt, name="track", line=dict(color="black", width=1.5),
                             hovertemplate="x = %{x:.3f} mm<br>track y = %{y:.4f} mm<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=y_oil, name="oil surface (track + oil height)", customdata=h,
                             line=dict(color="#e8710a", width=2), fill="tonexty", fillcolor="rgba(232,113,10,0.35)",
                             hovertemplate="x = %{x:.3f} mm<br>oil surface y = %{y:.4f} mm"
                                           "<br>oil height = %{customdata:.4f} mm<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=top, name="ball / domain top", line=dict(color="gray", width=1.5),
                             hovertemplate="x = %{x:.3f} mm<br>y = %{y:.4f} mm<extra></extra>"))
    fig.update_layout(title=title, xaxis_title="x (mm)", yaxis_title="y (mm)", template="plotly_white",
                      height=600, legend=dict(orientation="h", y=1.08, x=0))
    fig.write_html(out_html, include_plotlyjs=True, full_html=True)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    j = int(np.nanargmin(np.where(np.isfinite(top - yt), top - yt, np.inf)))
    xc = x[j]
    f2, ax = plt.subplots(2, 1, figsize=(12, 7))
    near = np.abs(x - xc) < 2.0
    ylim_zoom = (np.nanmin(yt[near]) - 0.001, np.nanmin(yt[near]) + 1.5 * np.nanmax(h[near]) + 0.02)
    for a, (xl, yl) in zip(ax, [((x.min(), x.max()), None), ((xc - 2, xc + 2), ylim_zoom)]):
        a.plot(x, yt, "k", lw=1, label="track")
        a.fill_between(x, yt, y_oil, color="#e8710a", alpha=0.4, lw=0)
        a.plot(x, y_oil, color="#e8710a", lw=1.2, label="oil surface (track + oil height)")
        a.plot(x, top, color="gray", lw=1, label="ball / domain top")
        a.set_xlim(xl)
        if yl:
            a.set_ylim(yl)
        a.set_xlabel("x (mm)"); a.set_ylabel("y (mm)"); a.grid(alpha=0.3)
    ax[0].set_title(title, fontsize=10); ax[1].set_title("Zoom on the contact", fontsize=10)
    ax[0].legend(loc="upper right", fontsize=8)
    f2.tight_layout(); f2.savefig(out_png, dpi=130); plt.close(f2)


# ----------------------------------------------------------------------------
# driver
# ----------------------------------------------------------------------------
def collect(inputs):
    files = []
    for p in inputs:
        if os.path.isdir(p):
            files += sorted(set(glob.glob(os.path.join(p, "*.dat.h5")) + glob.glob(os.path.join(p, "*.dat*.h5"))))
        elif any(ch in p for ch in "*?["):
            files += sorted(glob.glob(p))
        elif os.path.isfile(p):
            files.append(p)
        else:
            print(f"WARNING: not found: {p}")
    seen, out = set(), []
    for f in files:
        k = os.path.abspath(f)
        if k not in seen and ".cas" not in os.path.basename(f):
            seen.add(k); out.append(f)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help=".dat.h5 file(s), folder(s) or wildcard pattern(s)")
    ap.add_argument("--cas", help="case file to use (default: found automatically next to each data file)")
    ap.add_argument("--out-dir", help="where to write the plots (default: next to each data file)")
    ap.add_argument("--only", default="map,section,xy", help="comma list of: map, section, xy")
    ap.add_argument("--threshold", type=float, default=0.5, help="oil if oil fraction >= this (default 0.5)")
    ap.add_argument("--dx-map", type=float, default=0.02, help="spacing of the vertical lines for the map, mm")
    ap.add_argument("--dx-section", type=float, default=0.005, help="spacing along x for the section, mm")
    ap.add_argument("--z-section", type=float, default=0.001,
                    help="distance of the section from the symmetry plane (smallest z), mm")
    ap.add_argument("--plot-step", type=int, default=2, help="3D surface uses every n-th line (lighter file)")
    ap.add_argument("--no-mirror", action="store_true", help="do not mirror the map about the symmetry plane")
    a = ap.parse_args()

    files = collect(a.inputs)
    if not files:
        sys.exit("no data files found")
    want = {w.strip() for w in a.only.split(",")}
    print(f"Python: {sys.executable}  (numpy {np.__version__})")
    cache = {}
    for dat in files:
        t0 = time.time()
        print(f"\n=== {dat}")
        cas = C.find_case(dat, a.cas)
        print(f"  case: {cas}")
        if cas not in cache:
            mesh = C.read_mesh(cas)
            tris = C.fan_triangles(mesh["nn"], mesh["fn"])
            cache = {cas: (mesh, tris, C.cell_volumes(mesh, tris), C.ball_sphere(mesh))}
        mesh, tris, vol, (bc, R) = cache[cas]
        vof = C.read_oil_fraction(dat)
        t = C.flow_time_from_name(dat)
        name = os.path.basename(dat)
        stem = name.split(".dat")[0].replace(" ", "_")
        od = a.out_dir or os.path.dirname(os.path.abspath(dat))
        os.makedirs(od, exist_ok=True)
        tt = f", t = {t:g} s" if t is not None else ""
        if "map" in want:
            x, z, h, gap = compute_map(mesh, tris, vol, vof, a.threshold, a.dx_map)
            ball = (None, None)
            if bc is not None:
                ytop = mesh["X"][:, 1].max()
                ball = (bc * MM, np.sqrt(max(R ** 2 - (ytop - bc[1]) ** 2, 0)) * MM)
            mirror = (not a.no_mirror) and abs(mesh["X"][:, 2].min()) < 1e-9
            out = os.path.join(od, stem + "_oil_map.html")
            plot_map(x, z, h, gap, ball, f"Oil height over the x-z plane — {name}{tt}", out, a.threshold,
                     a.plot_step, mirror)
            np.savez_compressed(os.path.join(od, stem + "_oil_map.npz"), x_mm=x, z_mm=z, oil_height_mm=h,
                                gap_mm=gap, threshold=a.threshold)
            print(f"  wrote {out}")
        if want & {"section", "xy"}:
            S = compute_section(mesh, tris, vof, a.threshold, a.dx_section, a.z_section)
            j = int(np.nanargmin(np.where(S["gap"] > 0, S["gap"], np.inf)))
            print(f"  smallest gap {S['gap'][j]:.5f} mm at x = {S['x'][j]:.3f} mm, oil height there "
                  f"{S['h'][j]:.5f} mm")
            np.savez_compressed(os.path.join(od, stem + "_oil_section.npz"), x_mm=S["x"], z_mm=S["z"],
                                oil_height_mm=S["h"], gap_mm=S["gap"], y_track_mm=S["track"], y_top_mm=S["top"],
                                seg_x_mm=S["x"][S["ix"]], seg_y_in_mm=S["lo"], seg_y_out_mm=S["hi"],
                                seg_oil_fraction=S["vof"], threshold=a.threshold)
            if "section" in want:
                out = os.path.join(od, stem + "_oil_section.html")
                plot_section(S, f"Oil at the symmetry plane — {name}{tt}", out, a.threshold)
                print(f"  wrote {out}")
            if "xy" in want:
                out = os.path.join(od, stem + "_oil_xy.html")
                plot_xy(S, f"Oil at z = {S['z']:.3f} mm: y position vs x position — {name}{tt}", out,
                        out[:-5] + ".png")
                print(f"  wrote {out} (+ .png)")
        print(f"  done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
