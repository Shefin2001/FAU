"""mesh-v8 (B10) = mesh-v7 (B9) with two changes inside the Sim2 gap box (x 1.6135-3.54, z 0-1.9265), user request
2026-12-17 after the Sim2-vs-v7 same-box comparison (mesh-v7/sim2_vs_v7_gap/SUMMARY.md):

 1. Across-gap layer law (track -> ball): near-uniform, like Sim2.
    In v7 the rule first cell = min(H/12, 8 um) is already uniform (H/12) in the columns x = 3.54, 3.42, 2.94
    (H <= 91 um), but the column x = 1.54 (H 211-281 um) gets 8 um = 0.03-0.04 H, and ICEM blends that column into
    the whole inlet wedge x 1.54-2.94 -> thin wall cells, thick middle cells (0.13-0.14 H, neighbour ratio up to 1.6).
    v8: two new lattice lines exactly on the Sim2 box boundary, x = 1.6135 (u 1.9265) and z = 1.9265, so the change
    stops at the box: the new column x = 1.6135, z 0-1.8 gets a symmetric 12-layer law with neighbour ratio
    R = 1.06 (first cell 0.072 H on track and ball, middle 0.096 H; Sim2 10 layers ratio 1.10: 0.082 H / 0.117 H).
    Transition columns x = 1.54 (z 0-1.8) and z = 1.9265 (x 1.6135-3.54): first cell = geometric mean of the v7 rule
    (min(H/12, 8 um)) and the box law (W_BLEND = 0.5). A hard jump over the 73 um strip x 1.54-1.6135 gave 2,900 film
    cells below 80 deg (min 64.5); the blend keeps the minimum at v7's 69.4 deg. Further out v7 laws apply.
    Emulated alternatives: law on x = 1.54 itself (no new lines) coarsened the feed lane x 0.5-1.54 from 6-8 um to
    11-15 um; the blend gives 8-11 um (Sim2 poly there: 8 um).
 2. z spacing = Sim2: 14.0 um to z 0.6, then growing to 23.3 um at z 1.2 and 32.3 um at z 1.8 (Sim2 measured:
    14.01 / 23.33 / 32.30 um). z 0-0.12 keeps v7's 12 um (finer than Sim2's 14; keeps the contact AR <= 75).
Everything else (blocking, vertices, associations, x spacing, 12 layers, 8 um cap outside) = v7.
Run:  python design_v10.py"""
import sys, json, numpy as np
import design_v4 as D, design_v6 as D6, design_v7 as D7, design_v9 as D9, sweep_v8 as W8

R_GAP = 1.06          # neighbour-layer ratio of the symmetric law
UL10 = [0.0, 0.12, 0.6, 1.9265, 2.0, 3.75, 4.0, 9.54]     # + u 1.9265 = x 1.6135 (Sim2 box edge)
WL10 = [0.0, 0.12, 0.6, 1.2, 1.8, 1.9265, 3.75, 4.0]      # + z 1.9265 (Sim2 box edge)
I_BOX = (3,)          # lattice column x = 1.6135 (the only box column where v7's rule gives H/12 > 8 um)
JMAX = 4              # z lines 0..JMAX (z 0, 0.12, 0.6, 1.2, 1.8)
W_BLEND = 0.5         # transition columns: first cell = v7^(1-w) * box^w
UCFG = {0: (0.012, 0.012), 1: (0.012, 0.025), 2: (0.025, 0.025), 3: (0.025, 0.025), 4: (0.025, 0.110), 6: (0.075, 0.300)}
WCFG = {0: (0.012, 0.012), 1: (0.012, 0.014), 2: (0.014, 0.0233), 3: (0.0233, 0.0316), 4: (0.0316, 0.0316),
        5: (0.0316, 0.110)}


def sym_first(H, n=12, r=R_GAP):
    """first cell of a symmetric n-layer geometric law with ratio r (n even)"""
    m = n // 2
    return H / (2 * (r ** m - 1) / (r - 1))


def setup():
    ul, wl = D.UL, D.WL
    D.UL, D.WL = UL10, WL10
    try:
        return W8.setup(dict(U=UCFG, W=WCFG))
    finally:
        D.UL, D.WL = ul, wl


def make_FK(S, V):
    FK = D7.make_FK(S, V)                      # v7 laws everywhere (design_v9 patched D7 on import)
    n0, n1 = D.NKC
    for i in I_BOX:
        for j in range(JMAX + 1):
            L = [np.linalg.norm(V[i, j, k + 1] - V[i, j, k]) for k in range(2)]
            t = sym_first(L[0] + L[1], n0 + n1)
            rng = lambda a, b: np.geomspace(min(a, b) * 0.8, max(L[0] / n0, L[1] / n1) * 2, 200)
            c, f0, f1, hs = D7._fit(L, t, t, n0, n1, rng)
            FK[(i, j, 0)], FK[(i, j, 1)] = f0, f1
    I_TR = I_BOX[-1] + 1                       # x = 1.54
    for i, j in [(I_TR, j) for j in range(JMAX + 1)] + [(i, JMAX + 1) for i in range(I_TR)]:
        L = [np.linalg.norm(V[i, j, k + 1] - V[i, j, k]) for k in range(2)]; H = L[0] + L[1]
        t = min(H / (n0 + n1), D9.CAP) ** (1 - W_BLEND) * sym_first(H, n0 + n1) ** W_BLEND
        rng = lambda a, b: np.geomspace(min(a, b) * 0.5, max(L[0] / n0, L[1] / n1) * 3, 200)
        c, f0, f1, hs = D7._fit(L, t, t, n0, n1, rng)
        FK[(i, j, 0)], FK[(i, j, 1)] = f0, f1
    return FK


def mesh(S, V):
    FK = make_FK(S, V)
    L = D.Lattice(V, S["alive"], S["FU"], S["FW"], FK, S["face_surf"]).build()
    X, H, tag = L.assemble(); return X, H, tag, L, FK


if __name__ == "__main__":
    import strip2 as T
    D.mesh = mesh; S = setup()
    print("nU", S["nU"], sum(S["nU"]), " nW", S["nW"], sum(S["nW"]), flush=True)
    res, aux = T.evaluate(S, "B10"); V, X, H, an, eq, q, vn = aux
    print(json.dumps(res), flush=True)
    np.save("V_v10.npy", V); np.save("_v10_X.npy", X); np.save("_v10_H.npy", H)
    D.DB.report(X, H, D.mesh(S, V)[2], S, "mesh-v8 (B10)", out="emulator_report_v10.json")
