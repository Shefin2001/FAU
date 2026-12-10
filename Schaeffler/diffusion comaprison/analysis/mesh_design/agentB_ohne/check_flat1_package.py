"""Checks of the Flattened/Mesh1 package against the CAD and against mesh-v7:
 1. every vertex on a CAD point / every ECURVES edge end lies on its curve (curves evaluated from the tin)
 2. every BALL / TRACK boundary-face vertex lies on its family's surface (model)
 3. diff to build_OHNE_B9.rpl: topology, node counts, vertex shifts, spacing changes
usage: python check_flat1_package.py OUTDIR"""
import sys, re, numpy as np
from scipy.interpolate import BSpline
import geom_flat as G

OUT = sys.argv[1]
V7 = "../../../New-icem-mesh/Ohne-pressure-outlet-triangle/mesh-v7/build_OHNE_B9.rpl"


def tin_curves(path):
    L = open(path).read().split("\n"); C = {}; P = {}
    i = 0
    while i < len(L):
        m = re.match(r"define_curve .*name (\S+)", L[i])
        mp = re.match(r"prescribed_point (\S+) (\S+) (\S+) .*name (\S+)", L[i])
        if mp: P[mp.group(4)] = np.array([float(mp.group(k)) for k in (1, 2, 3)])
        if m and L[i + 1].strip() == "bspline":
            n, order, rat = [int(v) for v in L[i + 2].split(",")]
            vals = []; j = i + 3
            need = (n + order) + n * (4 if rat else 3)
            while len(vals) < need:
                vals += [float(v) for v in L[j].split(",") if v.strip()]; j += 1
            kn = np.array(vals[:n + order]); cp = np.array(vals[n + order:]).reshape(n, 4 if rat else 3)
            if rat:
                w = cp[:, 3:]; Hc = cp                      # tetin stores rational points premultiplied (w x, w y, w z, w)
                b = BSpline(kn, Hc, order - 1); t = np.linspace(kn[order - 1], kn[n], 400001); Q = b(t); Q = Q[:, :3] / Q[:, 3:]
            else:
                b = BSpline(kn, cp, order - 1); t = np.linspace(kn[order - 1], kn[n], 400001); Q = b(t)
            C[m.group(1)] = Q; i = j; continue
        i += 1
    return C, P


def rpl_tables(path):
    t = open(path).read()
    def block(name):
        s = t.index("set %s {" % name); e = t.index("\n}", s)
        return [r.strip("{} ").split() for r in t[s:e].split("\n")[1:] if r.strip()]
    V = {tuple(map(int, r[:3])): np.array(list(map(float, r[3:6]))) for r in block("VERTS")}
    return V, block("VPOINTS"), block("EDGES"), block("BFACES"), block("ECURVES")


C, P = tin_curves(OUT + "/Flattened_v7_sheet.tin")
V, VP, E, BF, EC = rpl_tables(OUT + "/build_FLAT1.rpl")
bad = 0
for i, j, k, p in VP:
    d = np.linalg.norm(V[(int(i), int(j), int(k))] - P[p])
    if d > 1e-9: bad += 1; print("  point mismatch", i, j, k, p, d)
print("1a. vertices on CAD points: %d / %d within 1 nm" % (len(VP) - bad, len(VP)))
worst = 0; nb = 0
for r in EC:
    a, b, c = (int(v) for v in r[:3]); a2, b2, c2 = (int(v) for v in r[3:6]); cur = r[6]
    Q = C[cur]
    for v in (V[(a, b, c)], V[(a2, b2, c2)]):
        d = np.min(np.linalg.norm(Q - v, axis=1)); worst = max(worst, d)
        if d > 2e-8: nb += 1; print("  edge end off curve", r, "%.3g m" % d)
print("1b. curve edges: %d, ends off their curve (> 20 nm): %d, worst %.2e m" % (len(EC), nb, worst))
# 2. wall faces
for fam, fn in (("BALL", lambda p: p[1] - 1e-3 * G.yball(1e3 * p[0], 1e3 * p[2])), ("TRACK", lambda p: p[1] - 1e-3 * G.ytrack(1e3 * p[2]))):
    ds = [abs(fn(V[tuple(map(int, r[1 + 3 * q:4 + 3 * q]))])) for r in BF if r[0] == fam for q in range(4)]
    print("2.  %s face vertices: %d, max distance to the surface %.2e m" % (fam, len(ds), max(ds)))
# 3. against mesh-v7
V7v, VP7, E7, BF7, EC7 = rpl_tables(V7)
assert set(V) == set(V7v), "vertex set differs"
dv = np.array([np.linalg.norm(V[k] - V7v[k]) for k in V]); print("3a. same 140 lattice vertices; shift vs v7: max %.3f um, mean %.3f um" % (1e6 * dv.max(), 1e6 * dv.mean()))
e7 = {tuple(r[:6]): r for r in E7}; ef = {tuple(r[:6]): r for r in E}
assert set(e7) == set(ef)
nd = sum(e7[k][6] != ef[k][6] for k in e7); print("3b. same 330 edges; node counts changed: %d" % nd)
ch = []
for k in e7:
    if e7[k][7] == "hyperbolic" and ef[k][7] == "hyperbolic":
        h7, hf = float(e7[k][8]), float(ef[k][8]); ch.append((abs(hf / h7 - 1), k, h7, hf))
ch.sort(reverse=True)
print("3c. first-spacing changes > 1 %%: %d of %d graded edges; largest:" % (sum(c[0] > 0.01 for c in ch), len(ch)))
for c in ch[:6]:
    print("     edge %s  v7 %.3g m -> flat %.3g m" % (" ".join(c[1]), c[2], c[3]))
fm = {"SYM-PLANE-YZ": "SYM-YZ", "BALL-FRONT-PERIODIC-FACE": "BALL-PERIODIC-FRONT-FACE"}
print("3d. boundary faces identical after renaming:", sorted([fm.get(r[0], r[0])] + r[1:] for r in BF7) == sorted(BF))
print("3e. curve edges: v7 %d, flat %d" % (len(EC7), len(EC)))


