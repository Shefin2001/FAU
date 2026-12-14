"""mesh-v7 sensitivity family (Option A, approved 2026-12-14): the v7 (B9) blocking coarsened evenly in all three
directions, as in Fischer's grid study (N1/N2/N3 = 396k/187k/94k, r ~ 1.26 per direction).
 - blocking, vertices, associations, geometry, SHEET position: identical to v7;
 - layers across the gap: 12 (7/5) -> 10 (6/4) for 1/2, 8 (5/3) for 1/4;
 - every in-plane target size of the v7 config G4 multiplied by r (counts re-derived by the same graded() rule);
 - first wall cell caps (8 um on track/ball, 20 um track cap HT, 20 um inlet strip HW_STRIP) multiplied by r;
 - 0.2 mm wall block at x = -0.46 / z = 4: 3 -> 2 cells;
 - contact core (x, z < 0.12 mm) count chosen so the contact aspect ratio stays <= 75.
usage:  python design_v9s.py half|quarter|count   (count: scan r for the target cell counts)"""
import sys, json, numpy as np
import design_v4 as D, design_v6 as D6, design_v7 as D7, sweep_v8 as W8
import design_v9 as V9          # installs the v7 column laws (8 um cap incl. side columns)

# growth-ratio guard: in a column whose layer growth would exceed v7's worst column (2.72), the first wall cells
# are enlarged step by step (x1.05) until it is back under RLIM. Only the few outer air columns trigger it.
RLIM = 2.75
GROWN = {}
_fit0 = D7._fit


JUNCTION = False           # True: the guard also checks the cell-size jump across the SHEET


def _crit(best, L):
    c = best[0]
    if JUNCTION and best[2] is not None:
        a = np.diff(best[1])[-1] * L[0]; b = np.diff(best[2])[0] * L[1]; c = max(c, a / b, b / a)
    return c


def _fit_guard(L, t0, t1, n0, n1, hs_range, stop_ratio=None, correct=True):
    best = _fit0(L, t0, t1, n0, n1, hs_range, stop_ratio, correct); g = 1.0
    while _crit(best, L) > RLIM and g < 4.0:
        g *= 1.05
        best = _fit0(L, t0 * g, (t1 * g) if t1 else t1, n0, n1, hs_range, stop_ratio, correct)
    if g > 1.0: GROWN[(round(L[0], 4), round(L[1], 4))] = (round(t0 * 1e3, 2), round(g, 3), round(float(best[0]), 2))
    return best


D7._fit = _fit_guard
V7_CELLS = 197532                                   # half model
G4 = W8.CFG["G4"]
CASES = {"half": dict(nk=(6, 4), target=V7_CELLS / 2, core=None),
         "quarter": dict(nk=(5, 3), target=V7_CELLS / 4, core=None)}


RING_LAYER_SCALE = False   # True: ring next to the core (segment 1 in x and z) scaled by the layer factor, not r


def configure(r, nk, core=None, m_wall=2):
    """set the module globals for a coarsening factor r (in-plane, wall caps) and layer split nk"""
    D.NKC[:] = list(nk)
    rl = 12.0 / sum(nk)                              # realised factor across the gap
    V9.CAP = 0.008 * rl; D7.HCAP = V9.CAP
    D6.HT = 0.02 * rl; D6.HW_STRIP = 0.02 * rl
    D6.M_WALL = m_wall
    cfg = {a: {s: (s1 * r, s2 * r) for s, (s1, s2) in G4[a].items()} for a in ("U", "W")}
    S = W8.setup(cfg)
    if core:                                         # contact core: uniform, `core` cells over 0.12 mm in x and z
        for key, nkey in (("FU", "nU"), ("FW", "nW")):
            S[key][0] = np.linspace(0, 1, core + 1); S[nkey][0] = core
        # keep the graded neighbour starting at the core cell size
        for key, nkey, Lv, a in (("FU", "nU", S["U"], "U"), ("FW", "nW", S["W"], "W")):
            s1, s2 = cfg[a][1]; s1 = 0.12 / core
            if RING_LAYER_SCALE: s2 = G4[a][1][1] * rl
            f, n = D7.graded(Lv[2] - Lv[1], s1, s2); S[key][1] = f; S[nkey][1] = n
    return S


def ncells(S):
    iw = S["iw"]; n0, n1 = D.NKC
    return sum(S["nU"][:iw]) * sum(S["nW"]) * (n0 + n1) + sum(S["nU"][iw:]) * sum(S["nW"]) * n0


def find_r(nk, target, core=None, mw=2):
    best = None
    lo = 1.15 if sum(nk) >= 10 else 1.45
    for r in np.arange(lo, lo + 0.40001, 0.01):
        S = configure(r, nk, core, m_wall=mw); n = ncells(S)
        if best is None or abs(n - target) < abs(best[1] - target): best = (r, n, S["nU"], S["nW"])
    return best


if __name__ == "__main__":
    arg = sys.argv[1]
    if arg == "count":
        S = configure(1.0, (7, 5), m_wall=3); print("v7 check", ncells(S), S["nU"], S["nW"])
        for nm, c in CASES.items():
            for core in (None, 6, 7, 8, 9):
                r, n, nU, nW = find_r(c["nk"], c["target"], core)
                print(nm, "core", core, "r %.3f" % r, "cells", n, "(%.3f of v7)" % (n / V7_CELLS), nU, nW, flush=True)
        sys.exit()
    import strip2 as T
    c = CASES[arg]; core = int(sys.argv[2]) if len(sys.argv) > 2 else None
    mw = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    RING_LAYER_SCALE = len(sys.argv) > 6 and sys.argv[6] == "ring"
    JUNCTION = len(sys.argv) > 7 and sys.argv[7] == "junction"
    r = float(sys.argv[3]) if len(sys.argv) > 3 and float(sys.argv[3]) > 0 else find_r(c["nk"], c["target"], core, mw)[0]
    S = configure(r, c["nk"], core, m_wall=mw); D.mesh = V9.mesh
    print("r %.3f nk %s core %s cells(analytic) %d nU %s nW %s CAP %.2f um" % (r, c["nk"], core, ncells(S), S["nU"], S["nW"], V9.CAP * 1e3), flush=True)
    res, aux = T.evaluate(S, arg); V, X, H, an, eq, q, vn = aux
    arg_ = arg; arg = arg + (sys.argv[5] if len(sys.argv) > 5 else "")
    np.save("V_v9s_%s.npy" % arg, V)
    print(json.dumps({k: v for k, v in res.items() if k not in ("U", "W")}), flush=True)
    rep, _ = D.DB.report(X, H, D.mesh(S, V)[2], S, "mesh-v7 %s (r %.3f)" % (arg, r), out="emulator_report_v9s_%s.json" % arg)
    print("columns with enlarged wall cells (L0, L1 mm) -> (target um, factor, ratio):", flush=True)
    for k_, v_ in sorted(GROWN.items()): print("  ", k_, v_)
    json.dump(dict(junction=JUNCTION, ring=RING_LAYER_SCALE, grown={str(k_): v_ for k_, v_ in GROWN.items()}, r=r, nk=c["nk"], core=core, m_wall=mw, nU=S["nU"], nW=S["nW"], cap_um=V9.CAP * 1e3), open("v9s_%s_params.json" % arg, "w"))
