"""[OPUS] Locate the non-overlapping interface faces of a Fluent case (default: Sim2).
Usage: python locate_nonoverlap.py [case.cas.h5] [gapgrid.npy]
Reads zones whose name contains 'non-overlapping', computes centroid/area of every face,
and places it on the gap box boundary (front x=1.6135, rear x=5.4665, side z=1.9265)
with s = fraction across the gap (0 = track, 1 = ball) taken from the Sim2 hexa grid."""
import sys, h5py, numpy as np
CASE = sys.argv[1] if len(sys.argv) > 1 else r"../Simulation 2/Mesh-Interface-created-6.cas.h5"
GRID = sys.argv[2] if len(sys.argv) > 2 else r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad/gapgrid.npy"
f = h5py.File(CASE, 'r'); m = f['meshes/1']; zt = m['faces/zoneTopology']
names = zt['name'][()][0].decode().split(';') if zt['name'][()].ndim else zt['name'][()].decode().split(';')
ids, lo, hi = zt['id'][()], zt['minId'][()], zt['maxId'][()]
X = m['nodes/coords/1'][()] * 1000.0                     # m -> mm
nn = m['faces/nodes/1/nnodes'][()].astype(np.int64); fnod = m['faces/nodes/1/nodes'][()].astype(np.int64)
off = np.concatenate([[0], np.cumsum(nn)])
G = np.load(GRID)                                        # (181 x, 103 z, 11 layers, 3) mm
x_ax, z_ax = G[:, 0, 0, 0], G[0, :, 0, 2]
def face_geom(fid):                                      # fid 1-based
    p = X[fnod[off[fid-1]:off[fid]] - 1]
    c = p.mean(0); a = 0.5*np.linalg.norm(sum(np.cross(p[i]-c, p[(i+1) % len(p)]-c) for i in range(len(p))))
    return c, a
def place(c):
    """patch, along-edge coordinate, s across gap"""
    d = {'front': abs(c[0]-x_ax[0]), 'rear': abs(c[0]-x_ax[-1]), 'side': abs(c[2]-z_ax[-1])}
    p = min(d, key=d.get)
    if p == 'side':
        i = np.clip(np.searchsorted(x_ax, c[0]), 1, len(x_ax)-1); t = (c[0]-x_ax[i-1])/(x_ax[i]-x_ax[i-1])
        yt = (1-t)*G[i-1, -1, 0, 1]+t*G[i, -1, 0, 1]; yb = (1-t)*G[i-1, -1, -1, 1]+t*G[i, -1, -1, 1]; u = c[0]
    else:
        ii = 0 if p == 'front' else -1
        j = np.clip(np.searchsorted(z_ax, c[2]), 1, len(z_ax)-1); t = (c[2]-z_ax[j-1])/(z_ax[j]-z_ax[j-1])
        yt = (1-t)*G[ii, j-1, 0, 1]+t*G[ii, j, 0, 1]; yb = (1-t)*G[ii, j-1, -1, 1]+t*G[ii, j, -1, 1]; u = c[2]
    return p, u, (c[1]-yt)/(yb-yt), d[p], (yb-yt)
# interface faces carry nnodes = 0; Fluent stores their centroid/area vector in faces/interface/<zone id>
rows = []
for k, nm in enumerate(names[:len(ids)]):
    if 'non-overlapping' not in nm: continue
    I = m['faces/interface/%d' % ids[k]]
    C = I['centroid'][()]*1000.0; Av = I['area'][()]*1e6; pf = I['pf0'][()]
    for fid, c, av, par in zip(range(lo[k], hi[k]+1), C, Av, pf):
        a = float(np.linalg.norm(av)); p, u, s, dn, h = place(c)
        rows.append((nm, fid, *c, a, p, u, s, dn, h, int(par)))
import collections
print(f"case: {CASE}")
for nm in sorted({r[0] for r in rows}):
    R = [r for r in rows if r[0] == nm]; A = sum(r[5] for r in R)
    print(f"\n== {nm}: {len(R)} faces, area {A:.5f} mm2 ({A*1e6:.0f} um2)")
    for p in ['front', 'rear', 'side']:
        Q = [r for r in R if r[6] == p]
        if not Q: continue
        s = np.array([r[8] for r in Q]); a = np.array([r[5] for r in Q]); u = np.array([r[7] for r in Q])
        bands = {'s<0 (beyond track)': s < 0, 'track edge 0-0.05': (s >= 0) & (s < .05), 'inside 0.05-0.95': (s >= .05) & (s <= .95),
                 'ball edge 0.95-1': (s > .95) & (s <= 1), 's>1 (beyond ball)': s > 1}
        print(f"  {p:5s}: {len(Q):4d} faces, {a.sum()*1e6:7.0f} um2, {'z' if p!='side' else 'x'} {u.min():.4f}-{u.max():.4f} mm, plane offset max {max(r[9] for r in Q)*1e3:.3f} um")
        for b, msk in bands.items():
            if msk.any(): print(f"      {b:22s} {msk.sum():4d} faces {a[msk].sum()*1e6:7.0f} um2   s {s[msk].min():+.3f}..{s[msk].max():+.3f}")
        # along-edge clustering
        hist, edges = np.histogram(u, bins=8); print("      along edge (count per bin):", dict(zip(np.round(edges[:-1], 3), hist)))
import csv
with open("nonoverlap_faces.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["zone", "face_id", "x_mm", "y_mm", "z_mm", "area_mm2", "patch", "along_mm", "s_across_gap", "plane_dist_mm", "gap_h_mm", "parent_face"]); w.writerows(rows)
