"""where do the coarse sensitivity meshes break VC / AR?  python diag_v9s.py half core r [m_wall]"""
import sys, numpy as np, design_v9s as M, design_v4 as D, design_v9 as V9, fog, geom
nm, core, r = sys.argv[1], int(sys.argv[2]) or None, float(sys.argv[3]); mw = int(sys.argv[4]) if len(sys.argv) > 4 else 2
S = M.configure(r, M.CASES[nm]["nk"], core, m_wall=mw); D.mesh = V9.mesh
V = D.vertices(S); X, H, tag, L, FK = D.mesh(S, V); q = fog.quality(X, H)
c = X[H].mean(1); x, y, z = c.T
for key, thr in (("vc", 3.0), ("ar_face", 75.0), ("oq", 0.75)):
    b = q[key] < thr if key == "oq" else q[key] > thr
    print(key, ">", thr, int(b.sum()), "max %.2f" % q[key].max())
    if b.any():
        for a, v in (("x", x), ("y", y), ("z", z)): print("   %s %.3f..%.3f  p50 %.3f" % (a, v[b].min(), v[b].max(), np.median(v[b])))
        # neighbour face direction of the worst jump: compare with cell extents
        i = np.argmin(np.where(b, q[key], 9)) if key == "oq" else np.argmax(q[key] * b); P = X[H[i]]; ext = P.max(0) - P.min(0)
        print("   worst cell centre", np.round(c[i], 4), "extent mm", np.round(ext, 4), "val %.2f" % q[key][i])
print("cells", len(H))
b = q["oq"] < 0.75
if b.any():
    u = geom.CX - x[b]; print("  OQ<0.75 by u=3.54-x:", np.histogram(u, bins=[0,0.06,0.12,0.18,0.24,0.3,0.6,2])[0], "z max %.3f" % z[b].max())
