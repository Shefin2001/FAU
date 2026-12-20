"""[OPUS] mesh-v9 (B11) = mesh-v8 H-grid with Simulation 2's gap box embedded conformally (user request 2026-12-20).

Box (half model): x 1.6135-3.54, z 0-1.9265, track -> ball. Inside it the blocking, vertices and edge laws are
Simulation 2's own (Sim2-gap-hexa/input/Hexamesh-blocked_testttt.blk):
  lattice lines u = 0 / 0.38606 / 1.9265 (x 3.54 / 3.15394 / 1.6135), w = 0 / 0.60234 / 1.8 / 1.9265,
  28 + 62 cells in x, 43 + 55 + 4 in z, ONE block across the gap with 10 layers (no SHEET inside the box),
  the x = 3.15394 line bends to x = 3.15 at z = 1.9265 (as in Sim2).
Buffer ring (no SHEET either): u 1.9265-2.0 (x 1.54-1.6135) and w 1.9265-2.0, so the SHEET split of the outer
blocks puts its vertices on the buffer's outer edges, never on a box edge.
Outside: v8's H-grid rules (v7 column laws, 8 um first cell on track and ball), but 10 layers (5 below the SHEET,
5 above) instead of 12, and v8's lattice lines x 2.94 / 3.42, z 0.12 / 0.6 / 1.2 replaced by the box lines.
Emulator note: box edges get the in-plane fractions of the Sim2 front/track edges (one law per lattice segment) and
the exact Sim2 column fractions; the emulated box is therefore close to, not identical with, Sim2. The box's real
quality is Sim2's own (measured separately).
Run:  python design_v11.py"""
import sys, json, numpy as np
import design_v4 as D, design_v6 as D6, design_v7 as D7, design_v9 as D9, sweep_v8 as W8, geom

sys.path.insert(0, "../../../New-icem-mesh/Sim2-gap-hexa")
import compare_sim2gap as CS

import os
SPLIT = [int(a) for a in os.environ.get("V11_SPLIT", "5,5").split(",")]   # layers below / above the SHEET
T_STEP = float(os.environ.get("V11_TSTEP", "0.020"))                      # first track cell at the step column (0 = v8 rule)
TAG = os.environ.get("V11_TAG", "v11")
D.NKC = SPLIT
KM = SPLIT[0]                              # Sim2 node index on the SHEET level of the box columns
# SHEET at mid-gap (5 of 10 layers below) instead of v8's 7/12, so it meets Sim2's symmetric box columns without a
# layer jump in the buffer ring; the ramp to y = 2.6 at the step (u 1.5 -> 4) is unchanged
import helpers4 as HP
from scipy.interpolate import RegularGridInterpolator
HP.F_IN = 0.5 if KM == 5 else 0.5 + 0.1194   # 6 + 4: Sim2 node 6 sits at 0.6194 of the gap
HP._T1 = RegularGridInterpolator((HP._X, HP.WW), HP.ycl(HP.S1_exact, HP._XX, HP._ZZ), bounds_error=False, fill_value=None)
geom.SURF["SHEET"] = HP.project_graph(HP.S1)
X_MID = 3.15393645                         # Sim2 vertex x (blk), mm
U_EXTRA = float(os.environ.get("V11_UEXTRA", "0"))    # optional extra x line (u) outside the buffer (tested: no gain)
W_EXTRA = float(os.environ.get("V11_WEXTRA", "0"))    # optional extra z line (tested: no gain)
BUF = os.environ.get("V11_BUF", "copy")                # buffer outer columns: "copy" Sim2 fractions, "blend" (v8 style)
TZ = float(os.environ.get("V11_TZ", "1.0"))           # side buffer columns (z = 2.0): share of v8's z tilt kept
UL11 = sorted([0.0, 3.54 - X_MID, 1.9265, 2.0, 3.75, 4.0, 9.54] + ([U_EXTRA] if U_EXTRA else []))
WL11 = sorted([0.0, 0.602345, 1.8, 1.9265, 2.0, 3.75, 4.0] + ([W_EXTRA] if W_EXTRA else []))
IBOX, JBOX = 2, 3                          # last box lattice line (u 1.9265, w 1.9265)
IBUF, JBUF = 3, 4                          # buffer outer lines (u 2.0, w 2.0)
SIM_I = {0: 90, 1: 62, 2: 0}               # lattice i -> Sim2 x-line (0 = x 1.6135, 90 = x 3.54)
SIM_J = {0: 0, 1: 43, 2: 98, 3: 102}       # lattice j -> Sim2 z-line
W_BLEND = 0.5


def _mid(a, b, L0, L):                    # cell size at the extra line on a hyperbolic a -> b ramp (linear estimate)
    return a + (b - a) * L0 / L


if U_EXTRA:
    _su = _mid(0.025, 0.110, U_EXTRA - 2.0, 1.75)
    UCFG = {2: (0.0245, 0.0245), 3: (0.025, _su), 4: (_su, 0.110), 6: (0.075, 0.300)}
else:
    UCFG = {2: (0.0245, 0.0245), 3: (0.025, 0.110), 5: (0.075, 0.300)}
if W_EXTRA:
    _sw = _mid(0.0316, 0.110, W_EXTRA - 2.0, 1.75)
    WCFG = {3: (0.0316, 0.0316), 4: (0.0316, _sw), 5: (_sw, 0.110)}
else:
    WCFG = {3: (0.0316, 0.0316), 4: (0.0316, 0.110)}

_R = None
_base_vertices = D.vertices


def sim2_grid():
    global _R
    if _R is None:
        R, _, _ = CS.read_msh(CS.REF); R = R * 1e3; _R = R[CS.ref_grid(R)]      # (181, 103, 11, 3) mm
    return _R


def _frac(P):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return s / s[-1]


def _midgap(P):
    """emulator stand-in for layer 5 of the one-block box (Sim2 columns are symmetric: mid-gap), blended in the
    buffer ring to the SHEET height of the outer column (ICEM interpolates the buffer block between the two)."""
    import helpers4 as HP
    sh = np.shape(P); P = np.array(P, float).reshape(-1, 3); x, z = P[:, 0], P[:, 2]
    yt, yb = geom.ytrack(z), geom.yball(x, z)
    fs = (HP.S1(x, z) - yt) / (yb - yt)
    s = np.clip(np.maximum((3.54 - x - 1.9265) / 0.0735, (z - 1.9265) / 0.0735), 0, 1)
    P[:, 1] = yt + (HP.F_IN + (fs - HP.F_IN) * s) * (yb - yt); return P.reshape(sh)


geom.SURF["MIDGAP"] = _midgap


def setup():
    ul, wl = D.UL, D.WL
    D.UL, D.WL = UL11, WL11
    try:
        S = W8.setup(dict(U=UCFG, W=WCFG))
    finally:
        D.UL, D.WL = ul, wl
    G = sim2_grid()
    # in-plane laws of the box segments: Sim2's track edges (x along z = 0, z along x = 1.6135)
    S["FU"][0] = _frac(G[90:61:-1, 0, 0]); S["nU"][0] = 28
    S["FU"][1] = _frac(G[62::-1, 0, 0]); S["nU"][1] = 62
    for s, (a, b) in enumerate([(0, 43), (43, 98), (98, 102)]):
        S["FW"][s] = _frac(G[0, a:b + 1, 0]); S["nW"][s] = b - a
    sheet = S["face_surf"]

    def face_surf(kind, i, j, k):
        if kind == "k" and k == 1 and i < IBOX and j < JBOX:
            return "MIDGAP"                # box: no SHEET (emulator stand-in: mid-gap layer)
        if kind == "k" and k == 1 and i <= IBOX and j <= JBOX:
            return None                    # buffer: no SHEET (interpolated between box mid-gap and SHEET)
        return sheet(kind, i, j, k)
    S["face_surf"] = face_surf
    return S


def vertices(S):
    V = _base_vertices(S); V0 = V.copy()
    G = sim2_grid()
    # x line 1 bends to x = 3.15 at z = 1.9265 (Sim2): outside the box it stays at 3.15
    S2 = dict(S); S2["U"] = S["U"].copy(); S2["U"][1] = 3.54 - 3.15
    V2 = _base_vertices(S2)
    V[1, JBOX + 1:] = V2[1, JBOX + 1:]
    for i, si in SIM_I.items():
        for j, sj in SIM_J.items():
            V[i, j, 0], V[i, j, 1], V[i, j, 2] = G[si, sj, 0], G[si, sj, KM], G[si, sj, 10]
    # buffer outer columns take the plan tilt of the neighbouring box column (Sim2 columns are near vertical);
    # v8's mean-normal tilt there met the box columns at a 17.7 deg cell angle
    import helpers4 as HP
    pairs = [((IBUF, j), (IBOX, min(j, JBOX))) for j in range(JBUF + 1)] + [((i, JBUF), (i, JBOX)) for i in range(IBUF)]
    for (i, j), (bi, bj) in pairs:
        T = V[i, j, 0]; d = (V[bi, bj, 2] - V[bi, bj, 0]).copy()
        if j == JBUF:                      # side: keep v8's tilt in z (columns square to the sloped ball), x as the box
            d[2] = TZ * (V0[i, j, 2, 2] - V0[i, j, 0, 2])
        bx, bz = T[0] + d[0], T[2] + d[2]
        V[i, j, 2] = (bx, float(geom.yball(bx, bz)), bz)
        mx, mz = T[0] + HP.F_IN * d[0], T[2] + HP.F_IN * d[2]
        V[i, j, 1] = (mx, float(HP.S1(np.array(mx), np.array(mz))), mz)
    return V


def make_FK(S, V):
    FK = D7.make_FK(S, V)                  # v7 laws (8 um cap, design_v9 patch), now with 5 + 5 layers
    G = sim2_grid(); n0, n1 = D.NKC
    for i, si in SIM_I.items():
        for j, sj in SIM_J.items():
            c = G[si, sj]
            FK[(i, j, 0)], FK[(i, j, 1)] = _frac(c[:KM + 1]), _frac(c[KM:])
    if T_STEP > 0:                         # step column x = -0.46 (+ wall block, inlet strip): larger first track cell
        iw, NJ = S["iw"], S["NJ"]
        for j in range(NJ):
            L = [np.linalg.norm(V[iw, j, k + 1] - V[iw, j, k]) for k in range(2)]; H = L[0] + L[1]
            hb = min(D6.g_of(H) * H / 12, L[1] / n1) if j >= NJ - 2 else min(H / 12, L[1] / n1, D9.CAP)
            ht = min(L[0] / n0, T_STEP)
            rng = lambda a, b: np.geomspace(a, max(a, L[0] / n0, L[1] / n1) * 2, 80)
            c_, f0, f1, hs = D7._fit(L, ht, hb, n0, n1, rng, stop_ratio=D6.RMAX, correct=j < NJ - 2)
            FK[(iw, j, 0)], FK[(iw, j, 1)] = f0, f1
            for i in range(iw + 1, S["NI"]): FK[(i, j, 0)] = f0
            FK[(iw - 1, j, 0)], FK[(iw - 1, j, 1)] = f0, f1
    trans = [(IBUF, j) for j in range(JBUF + 1)] + [(i, JBUF) for i in range(IBUF)]
    for i, j in trans:
        if BUF == "copy":                  # buffer outer columns: the layer fractions of the neighbouring box column, so
            bi, bj = min(i, IBOX), min(j, JBOX)   # the layer lines run straight through the 73 um ring
            FK[(i, j, 0)], FK[(i, j, 1)] = FK[(bi, bj, 0)], FK[(bi, bj, 1)]; continue
        L = [np.linalg.norm(V[i, j, k + 1] - V[i, j, k]) for k in range(2)]; H = L[0] + L[1]
        t = min(H / (n0 + n1), D9.CAP) ** (1 - W_BLEND) * (0.082 * H) ** W_BLEND
        rng = lambda a, b: np.geomspace(min(a, b) * 0.5, max(L[0] / n0, L[1] / n1) * 3, 200)
        c_, f0, f1, hs = D7._fit(L, t, t, n0, n1, rng)
        FK[(i, j, 0)], FK[(i, j, 1)] = f0, f1
    return FK


def mesh(S, V):
    FK = make_FK(S, V)
    L = D.Lattice(V, S["alive"], S["FU"], S["FW"], FK, S["face_surf"]).build()
    X, H, tag = L.assemble(); return X, H, tag, L, FK


def detratio(X, H):
    """ICEM-style 2x2x2 determinant: min / max of the 8 corner Jacobians (1 = parallelepiped)."""
    P = X[H]                                               # (n, 8, 3), order a b c d a2 b2 c2 d2
    nb = {0: (1, 3, 4), 1: (2, 0, 5), 2: (3, 1, 6), 3: (0, 2, 7), 4: (7, 5, 0), 5: (4, 6, 1), 6: (5, 7, 2), 7: (6, 4, 3)}
    J = np.stack([np.einsum("nd,nd->n", np.cross(P[:, a] - P[:, c], P[:, b] - P[:, c]), P[:, e] - P[:, c])
                  for c, (a, b, e) in nb.items()], 1)
    return J.min(1) / J.max(1)


def metrics(X, H, outside):
    q = D.fog.quality(X, H); an, eq = D.angles(X, H); dr = detratio(X, H); m = outside
    return dict(cells=int(m.sum()), ang_min=float(an[m].min()), ar_max=float(q["ar_face"][m].max()),
                vc_max=float(q["vc"][m].max()), det_min=float(dr[m].min()), oq_min=float(q["oq"][m].min()),
                eq_min=float(eq[m].min()), inverted=int((q["vol"] <= 0).sum())), (q, an, eq, dr)


def outside_mask(X, H):
    c = X[H].mean(1); return (c[:, 0] < 1.6135 - 1e-9) | (c[:, 2] > 1.9265 + 1e-9)


if __name__ == "__main__":
    D.mesh = mesh
    S = setup(); D.vertices = vertices
    print("nU", S["nU"], sum(S["nU"]), " nW", S["nW"], sum(S["nW"]), flush=True)
    V = vertices(S); np.save("V_%s.npy" % TAG, V)
    X, H, tag, L, FK = mesh(S, V)
    np.save("_%s_X.npy" % TAG, X); np.save("_%s_H.npy" % TAG, H)
    m9, _ = metrics(X, H, outside_mask(X, H))
    X8, H8 = np.load("_v10_X.npy"), np.load("_v10_H.npy")
    m8, _ = metrics(X8, H8, outside_mask(X8, H8))
    print("cells half %d, mirrored %d (v8 %d)" % (len(H), 2 * len(H), 2 * len(H8)))
    rule = {"ang_min": 1, "ar_max": -1, "vc_max": -1, "det_min": 1, "oq_min": 1, "eq_min": 1}
    out = dict(cells_half=len(H), cells_mirrored=2 * len(H), v8=m8, v9=m9, check={})
    for k, sgn in rule.items():
        a, b = m8[k], m9[k]
        ok = b >= a * 0.99 if sgn > 0 else b <= a * 1.01
        out["check"][k] = dict(v8=a, v9=b, change_pct=100 * (b / a - 1), within_1pct=bool(ok))
        print("  outside %-8s v8 %10.4f  v9 %10.4f  (%+.2f %%) %s" % (k, a, b, 100 * (b / a - 1), "OK" if ok else "WORSE"))
    json.dump(out, open("emulator_report_%s.json" % TAG, "w"), indent=1)
    D.DB.report(X, H, tag, S, "mesh-v9 (B11)", out="emulator_report_%s_regions.json" % TAG)
