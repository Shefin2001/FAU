"""[OPUS] Structured (tensor-product) estimate of the smallest v8-family mesh meeting rule 1.
Each lattice x-column i is refined by p_i and each z-row j by q_j (p, q < 1 = coarsened). Constraints:
  outside the box  p_i*q_j >= mean_k(V_v8/V_Sim2) of column (i,j)  (layers redistributed optimally, same 12 layers)
  inside the box   p_i >= max x-ratio, q_j >= max z-ratio (strict Sim2 x/z bounds)
Minimise cells = sum_alive nl_ij * p_i * q_j by alternating updates. Ignores ICEM law smoothness -> optimistic."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_refine as CR
mod = sys.argv[1] if len(sys.argv) > 1 else 'design_v10'
X, H, tag, S = CR.emulate(mod); c = X[H].mean(1)
d = np.load(f'check_{mod}.npz'); inbox = (c[:, 0] >= CR.X0) & (c[:, 2] <= CR.Z1)
nU, nW = S['nU'], S['nW']; ou = np.concatenate([[0], np.cumsum(nU)]); ow = np.concatenate([[0], np.cumsum(nW)])
gi = ou[tag[:, 0]] + tag[:, 3]; gj = ow[tag[:, 1]] + tag[:, 4]
NI, NJ = ou[-1], ow[-1]
nl = np.zeros((NI, NJ)); np.add.at(nl, (gi, gj), 1)
R = np.zeros((NI, NJ)); cnt = np.zeros((NI, NJ))
o = np.nonzero(~inbox)[0]; r = d['ovol']/d['oref']; r[d['omiss'] > 1e-3] = 0
np.add.at(R, (gi[o], gj[o]), r); np.add.at(cnt, (gi[o], gj[o]), 1); R = np.where(cnt > 0, R/np.maximum(cnt, 1), 0)
B = d['box']; n = B[:, 0].astype(int)
bx = np.zeros(NI); bz = np.zeros(NJ)
np.maximum.at(bx, gi[n], B[:, 4]/B[:, 5]); np.maximum.at(bz, gj[n], B[:, 6]/B[:, 7])
p = np.maximum(bx, 1e-3); q = np.maximum(bz, 1e-3)
p[bx == 0] = 1; q[bz == 0] = 1
for it in range(200):
    p = np.maximum(bx, (R/q[None, :]).max(1)); p = np.maximum(p, 1e-3)
    q = np.maximum(bz, (R/p[:, None]).max(0)); q = np.maximum(q, 1e-3)
cells = (nl*p[:, None]*q[None, :]).sum()
print(f'{mod}: current half {int(nl.sum())}; structured estimate half {cells:.0f}  full {2*cells:.0f}')
print(f'  x-columns {NI} -> {p.sum():.0f}, z-rows {NJ} -> {q.sum():.0f}')
np.savez(f'struct_{mod}.npz', p=p, q=q, R=R, nl=nl, bx=bx, bz=bz)
