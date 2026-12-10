"""Trade-off variants for the flattened geometry (Flattened/Mesh1), all with the mesh-v7 rules:
  A    exact v7 replication (lattice core 12 um to x 3.42 / z 0.12)
  B    12 um uniform core stretched over the whole flat patch (x 3.34, z 0.30); rest of the grading unchanged
  C<k> A on a geometry whose rim is rounded (smooth max of sphere and flat, blend k um) - would need a CAD fillet
  BC<k> both
usage: python sweep_flat1.py A B C0.3 BC0.3 ..."""
import sys, json, numpy as np
import geom_flat as G
sys.modules["geom"] = G
_ys, _yf = G.ysphere, G.yflat


def set_blend(k):
    if k <= 0:
        G.yball = lambda x, z: np.maximum(_ys(x, z), _yf(z))
    else:
        G.yball = lambda x, z: k * np.logaddexp(_ys(x, z) / k, _yf(z) / k)


def setup(core):
    S = D6.setup(); U, W = S["U"], S["W"]
    if core:
        U[1] = 0.20; W[1] = 0.30
    cfg = dict(U={0: (0.012, 0.012), 1: (0.012, 0.025), 2: (0.025, 0.025), 3: (0.025, 0.110), 5: (0.075, 0.300)},
               W={0: (0.012, 0.012), 1: (0.012, 0.016), 2: (0.016, 0.030), 3: (0.030, 0.036), 4: (0.036, 0.110)})
    for key, nkey, Lv, segs in (("FU", "nU", U, cfg["U"]), ("FW", "nW", W, cfg["W"])):
        for s, (s1, s2) in segs.items():
            f, n = D7.graded(Lv[s + 1] - Lv[s], s1, s2); S[key][s] = f; S[nkey][s] = n
    return S


if __name__ == "__main__":
    for tag in sys.argv[1:2]:          # one variant per process: helper SHEET tables are built on import
        core = tag.startswith("B"); k = float(tag.split("C")[1]) * 1e-3 if "C" in tag else 0.0
        set_blend(k)
        if k > 0:
            # a rounded rim would also have to be in the ball surface used for projection
            def p_ball(P, _k=k):
                Q = G.SURF["BALL_SHARP"](P)
                Q[..., 1] = G.yball(Q[..., 0], Q[..., 2]); return Q
            G.SURF.setdefault("BALL_SHARP", G.p_ball); G.SURF["BALL"] = p_ball
        else:
            G.SURF["BALL"] = G.SURF.get("BALL_SHARP", G.p_ball)
        global D, D6, D7, D9, T
        import design_v4 as D, design_v6 as D6, design_v7 as D7, design_v9 as D9, strip2 as T
        D.mesh = D9.mesh
        S = setup(core); res, aux = T.evaluate(S, tag)
        X, H = aux[1], aux[2]; q = aux[5]; c = X[H].mean(1)
        gap = (c[:, 0] > 3.0) & (c[:, 2] < 0.6) & (c[:, 1] < 1.91)
        print(json.dumps({x: res[x] for x in ("tag", "cells", "nU", "nW", "oq75", "oqmin", "armax", "angmin", "vcn", "vcn3")}
                         | {"gap_oq<0.5": int((gap & (q["oq"] < 0.5)).sum()), "gap_ar>75": int((gap & (q["ar_face"] > 75)).sum()),
                            "centre_gap_um": round(1e3 * float(G.yball(3.54, 0.0) - G.ytrack(0.0)), 3),
                            "rim_gap_um": round(1e3 * float(G.yball(3.54 - 0.17889, 0.0) - G.ytrack(0.0)), 3)}), flush=True)
