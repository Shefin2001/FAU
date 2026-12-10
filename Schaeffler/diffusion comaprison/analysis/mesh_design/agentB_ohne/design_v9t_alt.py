"""ALTERNATIVE mesh-v7t (not packaged): 8 um first cell on the TRACK only; the BALL keeps mesh-v6's rule
(min(H/12, 20 um) in gap columns, v4 law in the side columns). Same blocking / node counts as v6 and v7.
usage: python design_v9t_alt.py"""
import json, numpy as np
import design_v4 as D, design_v6 as D6, design_v7 as D7, sweep_v8 as W8

CT, CB = 0.008, 0.02            # first-cell cap on track / ball [mm]


def column_laws(L, top_wall=False, side=False):
    n0, n1 = D.NKC; H = L[0] + L[1]
    rng = lambda a, b: np.geomspace(min(a, b or a) * 0.5, max(L[0] / n0, (L[1] / n1) if L[1] else 0) * 3, 160)
    if side:
        h4 = D6.g_of(H) * H / (n0 + n1)
        t0, t1 = min(h4, CT, L[0] / n0), (min(h4, L[1] / n1) if L[1] else None)
    else:
        t0 = min(H / (n0 + n1), CT, L[0] / n0); t1 = min(H / (n0 + n1), CB, L[1] / n1) if L[1] else None
    c, f0, f1, hs = D7._fit(L, t0, t1, n0, n1, rng)
    return f0, f1, hs


def make_FK(S, V):
    NI, NJ, iw = S["NI"], S["NJ"], S["iw"]; FK = {}
    for i in range(iw):
        for j in range(NJ):
            L = [np.linalg.norm(V[i, j, k + 1] - V[i, j, k]) for k in range(2)]
            FK[(i, j, 0)], FK[(i, j, 1)], _ = column_laws(L, side=j >= NJ - 2)
    for j in range(NJ):                    # step column x = -0.46 and the inlet strip (as design_v7, two caps)
        L = [np.linalg.norm(V[iw, j, k + 1] - V[iw, j, k]) for k in range(2)]
        n0, n1 = D.NKC; H = L[0] + L[1]
        hb = min(D6.g_of(H) * H / 12, L[1] / n1) if j >= NJ - 2 else min(H / 12, L[1] / n1, CB)
        ht = min(L[0] / n0, CT)
        rng = lambda a, b: np.geomspace(a, max(a, L[0] / n0, L[1] / n1) * 2, 80)
        c, f0, f1, hs = D7._fit(L, ht, hb, n0, n1, rng, stop_ratio=D6.RMAX, correct=j < NJ - 2)
        FK[(iw, j, 0)], FK[(iw, j, 1)] = f0, f1
        for i in range(iw + 1, NI): FK[(i, j, 0)] = f0
        FK[(iw - 1, j, 0)], FK[(iw - 1, j, 1)] = FK[(iw, j, 0)], FK[(iw, j, 1)]
    return FK


def mesh(S, V):
    FK = make_FK(S, V); L = D.Lattice(V, S["alive"], S["FU"], S["FW"], FK, S["face_surf"]).build()
    X, H, tag = L.assemble(); return X, H, tag, L, FK


if __name__ == "__main__":
    import strip2 as T
    D.mesh = mesh; D7.make_FK = make_FK; D7.mesh = mesh
    S = W8.setup(W8.CFG["G4"])
    res, aux = T.evaluate(S, "B9t"); V, X, H, an, eq, q, vn = aux
    print(json.dumps(res), flush=True)
    np.save("_v9t_X.npy", X); np.save("_v9t_H.npy", H)
    D.DB.report(X, H, D.mesh(S, V)[2], S, "mesh-v7t (track only)", out="emulator_report_v9t.json")
