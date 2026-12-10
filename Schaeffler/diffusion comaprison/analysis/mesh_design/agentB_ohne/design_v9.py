"""mesh-v7 (B9) = mesh-v6 (B8) with finer wall cells outside the contact box. Two changes, both wall-normal only:
 1. first cell on TRACK and BALL = min(H/12, 8 um) in every column (v6: min(H/12, 20 um));
 2. the side columns at z = 3.8 / 4 (v6 kept v4's laws there, 18-26 um on the outer flank) also get the 8 um cap,
    so the whole outer flank z 1.8-3.8 (ball fingers at z 2.0-2.5) is 5-8 um instead of 12-26 um.
Blocking, vertices, associations, in-plane edges and node counts (12 layers: 7 below SHEET, 5 above) are unchanged.
Import to apply (make_rpl_v9.py does); run for the emulator check:  python design_v9.py"""
import json, numpy as np
import design_v4 as D, design_v6 as D6, design_v7 as D7, sweep_v8 as W8

CAP = 0.008                     # mm
D7.HCAP = CAP
_orig = D7.column_laws


def column_laws(L, top_wall=False, side=False):
    if not side:
        return _orig(L)
    n0, n1 = D.NKC; H = L[0] + L[1]
    rng = lambda a, b: np.geomspace(min(a, b or a) * 0.5, max(L[0] / n0, (L[1] / n1) if L[1] else 0) * 3, 160)
    h = min(D6.g_of(H) * H / (n0 + n1), CAP)
    c, f0, f1, hs = D7._fit(L, min(h, L[0] / n0), min(h, L[1] / n1) if L[1] else None, n0, n1, rng)
    return f0, f1, hs


D7.column_laws = column_laws
setup = lambda: W8.setup(W8.CFG["G4"])
make_FK = D7.make_FK; mesh = D7.mesh

if __name__ == "__main__":
    import strip2 as T
    D.mesh = mesh; S = setup()
    res, aux = T.evaluate(S, "B9"); V, X, H, an, eq, q, vn = aux
    print(json.dumps(res), flush=True)
    np.save("_v9_X.npy", X); np.save("_v9_H.npy", H)
    D.DB.report(X, H, D.mesh(S, V)[2], S, "mesh-v7 (B9)", out="emulator_report_v9.json")
