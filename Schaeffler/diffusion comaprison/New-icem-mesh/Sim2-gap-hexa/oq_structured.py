"""[OPUS] Fluent orthogonal quality (true volume centroid) of a structured hexa grid G[nx,nz,ny,3] (mm).
usage: python oq_structured.py [mesh.msh]   (default: the Sim2 reference gap mesh)"""
import sys
import numpy as np
import compare_sim2gap as C


def oq(G):
    P = G.transpose(0, 2, 1, 3)                     # [x, y, z]
    c = lambda a, b, d: P[a:P.shape[0] - 1 + a, b:P.shape[1] - 1 + b, d:P.shape[2] - 1 + d]
    n = [c(i, j, k) for k in (0, 1) for j in (0, 1) for i in (0, 1)]   # 8 corners, x fastest
    F = {"x-": (0, 4, 6, 2), "x+": (1, 3, 7, 5), "y-": (0, 1, 5, 4), "y+": (2, 6, 7, 3), "z-": (0, 2, 3, 1), "z+": (4, 5, 7, 6)}
    r = sum(n) / 8
    A, Fc, V, M = {}, {}, 0, 0
    for k, (a, b, cc, d) in F.items():
        Av = 0.5 * np.cross(n[cc] - n[a], n[d] - n[b])          # outward area vector
        fc = (n[a] + n[b] + n[cc] + n[d]) / 4
        vp = np.einsum("...i,...i", fc - r, Av) / 3
        A[k], Fc[k] = Av, fc
        V = V + vp; M = M + vp[..., None] * (r + 0.75 * (fc - r))
    cen = M / V[..., None]
    q = np.ones(V.shape)
    for k in F:
        ax = "xyz".index(k[0]); sgn = 1 if k[1] == "+" else -1
        Av, fc = A[k], Fc[k]; An = np.linalg.norm(Av, axis=-1)
        f = fc - cen
        v1 = np.einsum("...i,...i", Av, f) / (An * np.linalg.norm(f, axis=-1))
        nb = np.roll(cen, -sgn, axis=ax)
        cv = nb - cen
        edge = [slice(None)] * 3; edge[ax] = -1 if sgn > 0 else 0
        cv[tuple(edge)] = f[tuple(edge)]             # boundary face: use cell -> face vector
        v2 = np.einsum("...i,...i", Av, cv) / (An * np.linalg.norm(cv, axis=-1))
        q = np.minimum(q, np.minimum(v1, v2))
    return q, cen, V


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else C.REF
    R, _, _ = C.read_msh(path)
    R = R * (1e3 if np.ptp(R[:, 0]) < 0.1 else 1)
    G = R[C.ref_grid(R)]
    q, cen, V = oq(G)
    print(f"{path}\ncells {q.size}, negative volumes {(V <= 0).sum()}")
    print(f"orthogonal quality: min {q.min():.4f}  p01 {np.percentile(q, 1):.4f}  median {np.median(q):.4f}")
    for t in (0.65, 0.7, 0.8, 0.9):
        print(f"  cells < {t}: {(q < t).sum()}")
    idx = np.argsort(q.ravel())[:8]
    for i in idx:
        u = np.unravel_index(i, q.shape)
        print(f"  OQ {q[u]:.4f} at cell (x {u[0]}, layer {u[1]}, z {u[2]}) centroid {np.round(cen[u], 4)} mm")
