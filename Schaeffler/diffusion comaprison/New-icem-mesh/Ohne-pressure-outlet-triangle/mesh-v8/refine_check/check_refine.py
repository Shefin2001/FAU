"""[OPUS] Strict refinement check of an emulated v8-family mesh against Sim2 (half model x <= 3.54).
  Inside the Sim2 gap box (x >= 1.6135, z <= 1.9265): every cell must be <= Sim2 in x length, z length and across-gap
  thickness, where the bound is the SMALLEST Sim2 cell the v8 cell overlaps (x-range, z-range, s-range).
  Outside the box: v8 cell volume <= volume of the Sim2 cell that contains the v8 cell centroid.
Usage: python check_refine.py design_v10 [margin]      (margin: required relative slack, default 0)"""
import sys, os, importlib, json, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__))
AG = r"D:/FAU/Schaeffler/diffusion comaprison/analysis/mesh_design/agentB_ohne"
SG2 = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh/Sim2-gap-hexa"
X0, XC, Z1 = 1.6135, 3.54, 1.9265

def emulate(modname):
    cwd = os.getcwd(); os.chdir(AG); sys.path.insert(0, AG)
    import design_v4 as D; mod = importlib.import_module(modname)
    D.mesh = mod.mesh; S = mod.setup(); V = D.vertices(S); X, H, tag, L, FK = mod.mesh(S, V)
    os.chdir(cwd); return X, H, tag, S

def sim2_grid():
    sys.path.insert(0, SG2); import compare_sim2gap as CS
    R, _, _ = CS.read_msh(CS.REF); R = R*1e3; return R[CS.ref_grid(R)]      # (181,103,11,3)

def hexvol(P):
    t = [(0,1,2,6),(0,2,3,6),(0,3,7,6),(0,7,4,6),(0,4,5,6),(0,5,1,6)]
    return np.abs(sum(np.einsum('ij,ij->i', P[:,b]-P[:,a], np.cross(P[:,c]-P[:,a], P[:,d]-P[:,a]))/6 for a,b,c,d in t))

def locate(pts, cand_k=24):
    S = np.load(os.path.join(HERE, 'sim2_cells.npz')); F = np.load(os.path.join(HERE, 'sim2_faces.npz'))
    cen, V = S['cen'], S['V']; FI, SGN, G, A = F['FI'], F['SG'].astype(float), F['G'], F['A']
    tree = cKDTree(cen); _, cand = tree.query(pts, k=cand_k)
    out = np.full(len(pts), -1); best = np.full(len(pts), np.inf)
    for r in range(cand_k):
        c = cand[:, r]; fi = FI[c]; m = fi >= 0
        g = G[np.where(m, fi, 0)]; n = A[np.where(m, fi, 0)]*SGN[c][..., None]
        s = np.einsum('nfk,nfk->nf', pts[:, None, :]-g, n) / np.maximum(np.linalg.norm(n, axis=-1), 1e-30)
        viol = np.where(m, np.maximum(s, 0), 0).max(1)                     # 0 = inside (convex test)
        upd = viol < best; best[upd] = viol[upd]; out[upd] = c[upd]
    return out, best, V

def main(modname, margin=0.0):
    X, H, tag, S = emulate(modname)
    P = X[H]; c = P.mean(1); vol = hexvol(P)
    inbox = (c[:, 0] >= X0) & (c[:, 2] <= Z1)
    G = sim2_grid(); res = {'design': modname, 'cells_half': int(len(H)), 'cells_full_est': None}
    # ---- Sim2 cell sizes on its structured grid (i x, j z, k layer)
    LxS = 0.5*(np.linalg.norm(G[1:, :, :, :] - G[:-1, :, :, :], axis=-1)[:, 1:] + np.linalg.norm(G[1:, :, :, :] - G[:-1, :, :, :], axis=-1)[:, :-1])
    LxS = 0.5*(LxS[..., 1:] + LxS[..., :-1])                                  # (180,102,10)
    LzS = 0.5*(np.linalg.norm(G[:, 1:] - G[:, :-1], axis=-1)[1:] + np.linalg.norm(G[:, 1:] - G[:, :-1], axis=-1)[:-1])
    LzS = 0.5*(LzS[..., 1:] + LzS[..., :-1])
    T = np.linalg.norm(np.diff(G, axis=2), axis=-1); TS = 0.25*(T[1:, 1:] + T[:-1, 1:] + T[1:, :-1] + T[:-1, :-1])
    hS = TS.sum(-1); sS = np.concatenate([np.zeros(TS.shape[:2] + (1,)), np.cumsum(TS, -1)], -1) / hS[..., None]
    xa = G[:, :, 0, 0].mean(1); za = G[:, :, 0, 2].mean(0)                     # node lines
    # ---- v8 columns in the box
    key = {}
    for n in np.nonzero(inbox)[0]:
        b0, b1, b2, li, lj, lk = tag[n]; key.setdefault((b0, b1, li, lj), []).append((b2, lk, n))
    rows = []
    for v in key.values():
        v.sort(); cells = np.array([n for _, _, n in v]); Q = P[cells]
        bot, top = Q[:, :4].mean(1), Q[:, 4:].mean(1); t = np.linalg.norm(top - bot, axis=-1); h = t.sum()
        s_edges = np.concatenate([[0], np.cumsum(t)]) / h
        for q, n in enumerate(cells):
            pp = P[n]; xs, zs = pp[:, 0], pp[:, 2]
            lx = 0.25*sum(np.linalg.norm(pp[b]-pp[a]) for a, b in [(0,1),(3,2),(4,5),(7,6)])
            lz = 0.25*sum(np.linalg.norm(pp[b]-pp[a]) for a, b in [(0,3),(1,2),(4,7),(5,6)])
            i0, i1 = np.searchsorted(xa, xs.min()+1e-7) - 1, np.searchsorted(xa, xs.max()-1e-7)
            j0, j1 = np.searchsorted(za, zs.min()+1e-7) - 1, np.searchsorted(za, zs.max()-1e-7)
            i0, j0 = max(i0, 0), max(j0, 0); i1, j1 = min(max(i1, i0+1), 180), min(max(j1, j0+1), 102)
            ic, jc = np.clip(np.searchsorted(xa, c[n, 0]) - 1, 0, 179), np.clip(np.searchsorted(za, c[n, 2]) - 1, 0, 101)
            ss = sS[ic, jc]; k0 = max(np.searchsorted(ss, s_edges[q]+1e-7) - 1, 0); k1 = max(np.searchsorted(ss, s_edges[q+1]-1e-7), k0+1)
            bx = LxS[i0:i1, jc, :].min(); bz = LzS[ic, j0:j1, :].min(); bt = TS[ic, jc, k0:k1].min()
            rows.append((n, c[n, 0], c[n, 2], q, lx, bx, lz, bz, t[q], bt, h))
    R = np.array(rows)
    out = {}
    for nm, a, b in [('x', 4, 5), ('z', 6, 7), ('layer', 8, 9)]:
        r = R[:, a] / R[:, b]; bad = r > 1 - margin
        w = np.argmax(r)
        out[nm] = dict(cells=int(len(r)), violations=int(bad.sum()), worst_ratio=round(float(r.max()), 4),
                       worst_at=dict(x=round(R[w, 1], 4), z=round(R[w, 2], 4), layer=int(R[w, 3]), v8_um=round(R[w, a]*1e3, 3), sim2_um=round(R[w, b]*1e3, 3)),
                       median_ratio=round(float(np.median(r)), 3))
    res['box'] = out
    # ---- outside: volume vs containing Sim2 cell
    o = np.nonzero(~inbox)[0]; idx, miss, VS = locate(c[o])
    r = vol[o] / VS[idx]; bad = r > 1 - margin
    reg = {'feed x<1.6135 z<=1.9265': (c[o, 0] < X0) & (c[o, 2] <= Z1), 'flank/air z>1.9265': c[o, 2] > Z1}
    res['outside'] = {k: dict(cells=int(m.sum()), violations=int((bad & m).sum()), worst_ratio=round(float(r[m].max()), 3),
                              median_ratio=round(float(np.median(r[m])), 3), p99=round(float(np.percentile(r[m], 99)), 3)) for k, m in reg.items()}
    res['outside_locate_miss_um_max'] = round(float(miss.max()*1e3), 3); res['outside_locate_miss_gt1um'] = int((miss > 1e-3).sum())
    print(json.dumps(res, indent=1))
    np.savez(os.path.join(HERE, f'check_{modname}.npz'), box=R, oc=c[o], ovol=vol[o], oref=VS[idx], omiss=miss)
    return res

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'design_v10', float(sys.argv[2]) if len(sys.argv) > 2 else 0.0)
