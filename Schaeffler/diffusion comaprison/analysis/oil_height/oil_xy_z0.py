"""Simple x-y line plot at z = 0: track, ball surface and oil surface y(x).

Oil surface = y_track + h(x), where h(x) is the total oil thickness along the
vertical line at x (cells with oil fraction >= 0.5), from oil_section_z0.py.

Usage:
  python oil_xy_z0.py SECTION.npz OUT.html [--png OUT.png]
"""
import argparse

import numpy as np
import plotly.graph_objects as go


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("npz"); ap.add_argument("out"); ap.add_argument("--png")
    a = ap.parse_args()
    d = np.load(a.npz)
    x, h = d["x_mm"], d["h_oil_um"]
    yt, ytop = d["y_track_mm"], d["y_top_mm"]
    y_oil = yt + h * 1e-3

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=yt, mode="lines", name="track", line=dict(color="black", width=1.5),
                             hovertemplate="x = %{x:.3f} mm<br>track y = %{y:.4f} mm<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=y_oil, mode="lines", name="oil surface (track + h)",
                             line=dict(color="#e8710a", width=2), fill="tonexty",
                             fillcolor="rgba(232,113,10,0.35)", customdata=h,
                             hovertemplate="x = %{x:.3f} mm<br>oil surface y = %{y:.4f} mm"
                                           "<br>oil height h = %{customdata:.2f} µm<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=ytop, mode="lines", name="ball / domain top",
                             line=dict(color="gray", width=1.5),
                             hovertemplate="x = %{x:.3f} mm<br>y = %{y:.4f} mm<extra></extra>"))
    fig.update_layout(title=f"Oil at z = 0 (symmetry plane): y position vs x position",
                      xaxis_title="x (mm)", yaxis_title="y (mm)", template="plotly_white",
                      height=600, legend=dict(orientation="h", y=1.08, x=0))
    fig.write_html(a.out, include_plotlyjs=True, full_html=True)
    print("wrote", a.out)

    if a.png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig2, ax = plt.subplots(2, 1, figsize=(12, 7))
        for axi, (xl, yl) in zip(ax, [((x.min(), x.max()), None), ((1.5, 5.5), (1.899, 1.99))]):
            axi.plot(x, yt, "k", lw=1, label="track")
            axi.fill_between(x, yt, y_oil, color="#e8710a", alpha=0.4, lw=0)
            axi.plot(x, y_oil, color="#e8710a", lw=1.2, label="oil surface (track + h)")
            axi.plot(x, ytop, color="gray", lw=1, label="ball / domain top")
            axi.set_xlim(xl)
            if yl:
                axi.set_ylim(yl)
            axi.set_xlabel("x (mm)"); axi.set_ylabel("y (mm)"); axi.grid(alpha=0.3)
        ax[0].set_title("Oil at z = 0 (symmetry plane)"); ax[1].set_title("Zoom on the contact")
        ax[0].legend(loc="upper right")
        fig2.tight_layout(); fig2.savefig(a.png, dpi=130)
        print("wrote", a.png)


if __name__ == "__main__":
    main()
