"""[OPUS] Lower bound on cells for 'v8 cell volume <= Sim2 cell volume' outside the box, keeping v8's 12 layers and
layer laws. For each v8 plan column (12 cells stacked track->ball/top) r_col = max over its layers of V_v8/V_Sim2.
A column could be re-gridded laterally into r_col pieces at best, so N_plan_outside >= sum(r_col) (free, unstructured
lateral refinement; a structured lattice needs more)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_refine as CR
mod = sys.argv[1] if len(sys.argv) > 1 else 'design_v10'
X, H, tag, S = CR.emulate(mod)
d = np.load(f'check_{mod}.npz'); c = X[H].mean(1); inbox = (c[:, 0] >= CR.X0) & (c[:, 2] <= CR.Z1)
o = np.nonzero(~inbox)[0]; r = d['ovol']/d['oref']; r[d['omiss'] > 1e-3] = 0
col = {}
for n, rr in zip(o, r):
    b0, b1, b2, li, lj, lk = tag[n]; col.setdefault((b0, b1, li, lj), []).append(rr)
rc = np.array([max(v) for v in col.values()]); nl = np.array([len(v) for v in col.values()])
print('outside plan columns', len(rc), 'layers/col', np.unique(nl, return_counts=True))
print('sum r_col (lower bound of outside plan cells) %.0f   current %d' % (rc.sum(), len(rc)))
print('fraction of columns with r_col>1: %.3f, sum over those %.0f' % ((rc > 1).mean(), rc[rc > 1].sum()))
nbox_plan = 95*108
for nb in [nbox_plan]:
    lb = 12*(nb + rc.sum()); print(f'box plan {nb} + outside LB -> half {lb:.0f}, full {2*lb:.0f}')
    lb2 = 12*(nb + np.maximum(rc, 1).sum()); print(f'  if outside columns are never merged (only split): half {lb2:.0f}, full {2*lb2:.0f}')
# refined bound: layers may be redistributed in each column (same count), so a column needs mean_k(r_k) lateral pieces
rm = np.array([np.mean(v) for v in col.values()])
lb_free = 12*nbox_plan + (nl*rm).sum(); lb_split = 12*nbox_plan + (nl*np.maximum(rm, 1)).sum()
print(f'with optimal layer redistribution: outside cells >= {(nl*rm).sum():.0f} -> half {lb_free:.0f}, full {2*lb_free:.0f}')
print(f'  same but outside columns never merged: half {lb_split:.0f}, full {2*lb_split:.0f}')
print(f'box alone (12 layers, 95 x 108): half {12*nbox_plan}, full {24*nbox_plan}')
