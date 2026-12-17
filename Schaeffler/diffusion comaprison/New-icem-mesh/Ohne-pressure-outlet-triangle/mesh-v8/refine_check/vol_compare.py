"""[OPUS] v8 (emulator) vs Sim2 cell volume at the same place, half model z >= 0. Ratio > 1: v8 cell larger (coarser)."""
import numpy as np, sys
from scipy.spatial import cKDTree
AG = r"D:/FAU/Schaeffler/diffusion comaprison/analysis/mesh_design/agentB_ohne/"
tag = sys.argv[1] if len(sys.argv) > 1 else '_v10'
X = np.load(AG + tag + '_X.npy'); H = np.load(AG + tag + '_H.npy')
P = X[H]; c = P.mean(1)
def hexvol(P):   # 6-tet decomposition (a,b,c,d,a2,b2,c2,d2)
    t = [(0,1,2,6),(0,2,3,6),(0,3,7,6),(0,7,4,6),(0,4,5,6),(0,5,1,6)]
    return np.abs(sum(np.einsum('ij,ij->i', P[:,b]-P[:,a], np.cross(P[:,cc]-P[:,a], P[:,d]-P[:,a]))/6 for a,b,cc,d in t))
v = hexvol(P)
S = np.load('sim2_cells.npz'); Vs, Cs = S['V'], S['cen']; h = Cs[:, 2] >= -1e-9
print(f'{tag}: {len(H)} half cells, volume {v.sum():.4f} mm3 | Sim2 half volume {Vs[h].sum():.4f} mm3, {h.sum()} cells')
tree = cKDTree(Cs[h]); _, i = tree.query(c); r = v / Vs[h][i]
box = (c[:, 0] >= 1.6135) & (c[:, 2] <= 1.9265)
regs = {'inside Sim2 gap box': box, 'feed x<1.6135, z<=1.9265': (c[:, 0] < 1.6135) & (c[:, 2] <= 1.9265), 'z>1.9265': c[:, 2] > 1.9265}
for k, m in regs.items():
    q = r[m]; print(f'  {k:28s} {m.sum():7d} cells  vol ratio v8/Sim2: median {np.median(q):.3f}  p90 {np.percentile(q,90):.2f}  max {q.max():.1f}  cells ratio>1: {(q>1).sum()} ({(q>1).mean()*100:.1f}%)')
np.savez(f'volratio{tag}.npz', c=c, r=r, v=v)
