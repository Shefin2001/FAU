"""[OPUS] Sim2 cell volume and centroid for every cell (poly + hexa) from the case file -> sim2_cells.npz (mm, mm^3).
Divergence theorem over the original faces (interface child faces with nnodes = 0 are skipped)."""
import h5py, numpy as np, sys
CASE = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh/Combined MESH Results/Simulation 2/Mesh-Interface-created-6.cas.h5"
f = h5py.File(CASE, 'r'); m = f['meshes/1']
X = m['nodes/coords/1'][()]*1e3
nn = m['faces/nodes/1/nnodes'][()].astype(np.int64); nd = m['faces/nodes/1/nodes'][()].astype(np.int64) - 1
c0 = m['faces/c0/1'][()].astype(np.int64) - 1
c1 = np.full(len(c0), -1, np.int64)                   # c1 is stored per two-sided zone, in zone order
zt = m['faces/zoneTopology']; two = [i for i, v in enumerate(zt['c1'][()]) if v > 0 and zt['zoneType'][()][i] not in (8, 12)]   # periodic pairs carry no c1 here
for g, i in zip(sorted(m['faces/c1'].keys(), key=int), [i for i in two if zt['minId'][()][i] <= zt['maxId'][()][i]]):
    arr = m['faces/c1/' + g][()].astype(np.int64) - 1; lo = int(zt['minId'][()][i]) - 1
    if len(arr) != int(zt['maxId'][()][i]) - lo: raise SystemExit('c1 zone size mismatch %s' % g)
    c1[lo:lo + len(arr)] = arr
off = np.concatenate([[0], np.cumsum(nn)])
nc = int(m['cells/zoneTopology/maxId'][()].max())
A = np.zeros((len(nn), 3)); C = np.zeros((len(nn), 3))
for k in np.unique(nn[nn > 0]):                       # vectorised per polygon size
    idx = np.nonzero(nn == k)[0]
    P = X[nd[off[idx][:, None] + np.arange(k)]]       # (F, k, 3)
    g = P.mean(1)
    for a in range(k):
        p, q = P[:, a], P[:, (a+1) % k]
        tri = 0.5*np.cross(p-g, q-g); A[idx] += tri; C[idx] += np.linalg.norm(tri, axis=1)[:, None]*(p+q+g)/3
    C[idx] /= np.maximum(np.linalg.norm(A[idx], axis=1), 1e-30)[:, None] * 0 + np.maximum(
        np.array([np.linalg.norm(0.5*np.cross(P[:, a]-g, P[:, (a+1) % k]-g), axis=1) for a in range(k)]).sum(0), 1e-30)[:, None]
ok = nn > 0
d = (C*A).sum(1)/3.0
V = np.zeros(nc); S = np.zeros((nc, 3)); W = np.zeros(nc)
np.add.at(V, c0[ok], d[ok]); m1 = ok & (c1 >= 0); np.add.at(V, c1[m1], -d[m1])
aw = np.linalg.norm(A, axis=1)
np.add.at(S, c0[ok], C[ok]*aw[ok, None]); np.add.at(W, c0[ok], aw[ok]); np.add.at(S, c1[m1], C[m1]*aw[m1, None]); np.add.at(W, c1[m1], aw[m1])
V = np.abs(V); cen = S/W[:, None]
zt = m['cells/zoneTopology']; poly = np.zeros(nc, bool); poly[:int(zt['maxId'][()][list(zt['id'][()]).index(451)])] = True
print('cells', nc, 'poly', poly.sum(), 'vol poly %.5f hex %.5f mm3' % (V[poly].sum(), V[~poly].sum()), 'min vol', V.min())
np.savez('sim2_cells.npz', V=V, cen=cen, poly=poly)
