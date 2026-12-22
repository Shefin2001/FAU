"""[OPUS] mesh-v10 (B12) = mesh-v9 (design_v11) with ONE change: Sim2-like 8 um film cells in the feed lane.
Why: the oil film arriving at the inlet meniscus is only 1.3-7 um thick in every run. v9's first cells there are 13-20 um
(step column 20 um, buffer columns copy the box law 0.082 h = 16 um), as in the diffusive v4/v6; Sim2 has 8 um
(diffusion_root_cause/ROOT_CAUSE.md).
 - step column x -0.46 (and inlet strip): first track cell 20 -> 8 um
 - buffer columns at x 1.54: first cell on both walls 8 / 9 / 13 um at z 0 / 0.602 / 1.8, v9's law at z 1.9265 / 2.0
   (8 um on the shoulder corner gives 45-51 deg cells)
 - box, buffer at the side (z 2.0), blocking, vertices, node counts: unchanged.
Run: python design_v12.py"""
import os, json, numpy as np
os.environ["V11_BUF"] = "copy"; os.environ["V11_TSTEP"] = "0.008"
import design_v11 as V11
D, D7 = V11.D, V11.D7
FIRST = {0: 0.008, 1: 0.009, 2: 0.013}                 # lattice j -> first cell (mm) on the x = 1.54 columns
_base = V11.make_FK


def make_FK(S, V):
    FK = _base(S, V); n0, n1 = D.NKC; i = V11.IBUF
    for j, t in FIRST.items():
        L = [np.linalg.norm(V[i, j, k + 1] - V[i, j, k]) for k in range(2)]; h = min(t, 0.082 * (L[0] + L[1]))
        c, f0, f1, hs = D7._fit(L, h, h, n0, n1, lambda a, b: np.geomspace(min(a, b) * .5, max(L[0] / n0, L[1] / n1) * 3, 200))
        FK[(i, j, 0)], FK[(i, j, 1)] = f0, f1
    return FK


V11.make_FK = make_FK
if __name__ == "__main__":
    from scipy.spatial import cKDTree
    D.mesh = V11.mesh; S = V11.setup(); D.vertices = V11.vertices; V = V11.vertices(S); np.save("V_v12.npy", V)
    X, H, tag, L, FK = V11.mesh(S, V); np.save("_v12_X.npy", X); np.save("_v12_H.npy", H); out = {}
    m = {}
    for nm, (x, h) in dict(v8=(np.load("_v10_X.npy"), np.load("_v10_H.npy")), v9=(np.load("_v11_X.npy"), np.load("_v11_H.npy")), v10=(X, H)).items():
        o = V11.outside_mask(x, h); out[nm], (q, an, eq, dr) = V11.metrics(x, h, o); out[nm].update(cells_full=2 * len(h), ang_lt60=int((an[o] < 60).sum()), ang_lt75=int((an[o] < 75).sum()), vc_gt3=int((q["vc"][o] > 3).sum()))
        print(nm, {k: round(v, 3) for k, v in out[nm].items()}, flush=True)
    c = X[H].mean(1); b = (c[:, 0] > 1.6135) & (c[:, 2] < 1.9265); X9, H9 = np.load("_v11_X.npy"), np.load("_v11_H.npy"); c9 = X9[H9].mean(1); b9 = (c9[:, 0] > 1.6135) & (c9[:, 2] < 1.9265)
    d = cKDTree(X9[np.unique(H9[b9])]).query(X[np.unique(H[b])])[0]; out["box_max_node_shift_um"] = float(d.max() * 1e3); print("box: max node shift against v9 [um]", d.max() * 1e3, "cells", b.sum(), b9.sum())
    json.dump(out, open("emulator_report_v12.json", "w"), indent=1)
