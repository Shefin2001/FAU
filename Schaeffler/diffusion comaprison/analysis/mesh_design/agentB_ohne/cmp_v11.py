"""[OPUS] mesh-v9 vs mesh-v8, outside the Sim2 box only, per emulator region (film / air / strip / crease):
worst values and the number of cells below 80 / 75 deg, plus the first track cell along z = 0 in the feed lane.
usage: python cmp_v11.py TAG   (reads _TAG_X.npy, _TAG_H.npy, V_TAG.npy; same environment variables as the run)"""
import sys, json, numpy as np
import design_v4 as D, design_v11 as M, design_v10 as V10


def region_stats(X, H, tag, S):
    R, _ = D.DB.regions(X, H, tag, S); an, eq = D.angles(X, H); q = D.fog.quality(X, H); dr = M.detratio(X, H)
    out = M.outside_mask(X, H); res = {}
    for nm, m in R.items():
        m = m & out
        if not m.any(): continue
        res[nm] = dict(n=int(m.sum()), ang_min=round(float(an[m].min()), 2), lt80=int((an[m] < 80).sum()), lt75=int((an[m] < 75).sum()),
                       eq_min=round(float(eq[m].min()), 4), oq_min=round(float(q["oq"][m].min()), 4), ar_max=round(float(q["ar_face"][m].max()), 2),
                       vc_max=round(float(q["vc"][m].max()), 3), det_min=round(float(dr[m].min()), 4))
    return res


def first_cells(X, H):
    c = X[H].mean(1); P = X[H]; out = {}
    for x0 in [-0.40, -0.30, -0.10, 0.10, 0.30, 0.60, 1.00, 1.30, 1.50]:
        m = (np.abs(c[:, 0] - x0) < 0.03) & (c[:, 2] < 0.03); k = np.where(m)[0][np.argmin(c[m, 1])]
        out[x0] = round(float(np.ptp(P[k][:, 1])) * 1e3, 1)
    return out


if __name__ == "__main__":
    tg = sys.argv[1]
    D.mesh = M.mesh; S = M.setup(); D.vertices = M.vertices
    X, H, V = np.load("_%s_X.npy" % tg), np.load("_%s_H.npy" % tg), np.load("V_%s.npy" % tg)
    tag = M.mesh(S, V)[2]; r9 = region_stats(X, H, tag, S)
    D.mesh = V10.mesh; S8 = V10.setup()
    X8, H8, V8 = np.load("_v10_X.npy"), np.load("_v10_H.npy"), np.load("V_v10.npy")
    r8 = region_stats(X8, H8, V10.mesh(S8, V8)[2], S8)
    print("outside the box, per region (v8 -> v9):")
    for nm in r8:
        a, b = r8[nm], r9.get(nm, {})
        print("  %-6s " % nm + "  ".join("%s %s->%s" % (k, a[k], b.get(k)) for k in a))
    f8, f9 = first_cells(X8, H8), first_cells(X, H)
    print("first track cell [um] at z~0:", {x: (f8[x], f9[x]) for x in f8})
    json.dump(dict(v8=r8, v9=r9, first_cell_v8=f8, first_cell_v9=f9), open("cmp_%s.json" % tg, "w"), indent=1)
