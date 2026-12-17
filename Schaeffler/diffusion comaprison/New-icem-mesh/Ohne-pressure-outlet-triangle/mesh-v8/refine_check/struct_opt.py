"""[OPUS] Exact optimum of the structured estimate (convex in a = log p, b = log q):
min sum_ij nl_ij exp(a_i + b_j)  s.t.  a_i + b_j >= log R_ij (outside), a_i >= log bx_i, b_j >= log bz_j (box)."""
import sys, numpy as np
from scipy.optimize import minimize, LinearConstraint, Bounds
from scipy.sparse import coo_matrix
mod = sys.argv[1] if len(sys.argv) > 1 else 'design_v10'
cap = float(sys.argv[2]) if len(sys.argv) > 2 else None        # optional: ignore columns with ratio above cap
d = np.load(f'struct_{mod}.npz'); R, nl, bx, bz = d['R'], d['nl'], d['bx'], d['bz']
NI, NJ = R.shape
ii, jj = np.nonzero((R > 0) & (nl > 0))
L = np.log(R[ii, jj])
if cap: keep = R[ii, jj] <= cap; print('ignored columns (ratio > %.1f): %d' % (cap, (~keep).sum())); ii, jj, L = ii[keep], jj[keep], L[keep]
A = coo_matrix((np.ones(2*len(ii)), (np.r_[np.arange(len(ii)), np.arange(len(ii))], np.r_[ii, NI + jj])), shape=(len(ii), NI+NJ)).tocsr()
lo = np.r_[np.where(bx > 0, np.log(np.maximum(bx, 1e-9)), -np.inf), np.where(bz > 0, np.log(np.maximum(bz, 1e-9)), -np.inf)]
lo = np.maximum(lo, np.log(1e-3))
def f(v):
    a, b = v[:NI], v[NI:]; E = nl*np.exp(a[:, None] + b[None, :]); return E.sum(), np.r_[E.sum(1), E.sum(0)]
x0 = np.r_[np.log(np.maximum((R.max(1)), 1)), np.zeros(NJ)]; x0 = np.maximum(x0, lo)
res = minimize(f, x0, jac=True, method='trust-constr', constraints=[LinearConstraint(A, L, np.inf)],
               bounds=Bounds(lo, np.full(NI+NJ, np.inf)), options=dict(maxiter=3000, verbose=0, gtol=1e-6))
a, b = res.x[:NI], res.x[NI:]; viol = (L - (a[ii]+b[jj])).max()
print(f'{mod}: optimum half {res.fun:.0f}  full {2*res.fun:.0f}   (status {res.status}, max constraint violation {viol:.2e})')
print(f'  x-columns {NI} -> {np.exp(a).sum():.0f}, z-rows {NJ} -> {np.exp(b).sum():.0f}')
