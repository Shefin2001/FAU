"""[OPUS] Sim2 per-cell face planes for point location -> sim2_faces.npz (padded cell->face table, outward normals)."""
import h5py, numpy as np
CASE = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh/Combined MESH Results/Simulation 2/Mesh-Interface-created-6.cas.h5"
f = h5py.File(CASE, 'r'); m = f['meshes/1']
X = m['nodes/coords/1'][()]*1e3
nn = m['faces/nodes/1/nnodes'][()].astype(np.int64); nd = m['faces/nodes/1/nodes'][()].astype(np.int64) - 1
c0 = m['faces/c0/1'][()].astype(np.int64) - 1
c1 = np.full(len(c0), -1, np.int64); zt = m['faces/zoneTopology']
two = [i for i, v in enumerate(zt['c1'][()]) if v > 0 and zt['zoneType'][()][i] not in (8, 12)]
for g, i in zip(sorted(m['faces/c1'].keys(), key=int), two):
    a = m['faces/c1/' + g][()].astype(np.int64) - 1; lo = int(zt['minId'][()][i]) - 1; c1[lo:lo+len(a)] = a
off = np.concatenate([[0], np.cumsum(nn)])
A = np.zeros((len(nn), 3)); G = np.zeros((len(nn), 3))
for k in np.unique(nn[nn > 0]):
    idx = np.nonzero(nn == k)[0]; P = X[nd[off[idx][:, None] + np.arange(k)]]; g = P.mean(1); G[idx] = g
    for a in range(k): A[idx] += 0.5*np.cross(P[:, a]-g, P[:, (a+1) % k]-g)
ok = nn > 0
nc = int(m['cells/zoneTopology/maxId'][()].max())
cf = np.concatenate([np.stack([c0[ok], np.nonzero(ok)[0], np.ones(ok.sum(), int)], 1),
                     np.stack([c1[ok & (c1 >= 0)], np.nonzero(ok & (c1 >= 0))[0], -np.ones((ok & (c1 >= 0)).sum(), int)], 1)])
cf = cf[np.argsort(cf[:, 0], kind='stable')]
cnt = np.bincount(cf[:, 0], minlength=nc); mf = cnt.max(); start = np.concatenate([[0], np.cumsum(cnt)])
pos = np.arange(len(cf)) - start[cf[:, 0]]
FI = -np.ones((nc, mf), np.int64); SG = np.zeros((nc, mf), np.int8)
FI[cf[:, 0], pos] = cf[:, 1]; SG[cf[:, 0], pos] = cf[:, 2]
S = np.load('sim2_cells.npz'); cen = S['cen']
# orient: outward normal for each (cell, face) must satisfy (cen - G).n < 0 for the majority
d = np.einsum('ij,ij->i', cen[cf[:, 0]] - G[cf[:, 1]], A[cf[:, 1]]*cf[:, 2:3])
flip = -1 if np.mean(d > 0) > 0.5 else 1
print('cells', nc, 'max faces/cell', mf, 'orientation', 'c0-outward' if flip == 1 else 'c0-inward', 'consistency %.4f' % max(np.mean(d > 0), np.mean(d < 0)))
np.savez('sim2_faces.npz', FI=FI, SG=(SG*flip).astype(np.int8), G=G, A=A)
