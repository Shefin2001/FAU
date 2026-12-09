"""Geometry cache for a Fluent cas.h5 (any polyhedral mesh), same keys as the earlier g_s2/g_v4 caches.
usage: python geom.py case.cas.h5 out.npz
Geometry (mm): track groove radius 16.25 about axis y=18.15 (z<=1.8), flat y=2.0 beyond; ball r 9.525 at (3.54, 11.427, 0).
"""
import h5py, numpy as np, sys
cas, out = sys.argv[1:3]
m = h5py.File(cas, "r")["meshes/1"]
X = m["nodes/coords"][list(m["nodes/coords"].keys())[0]][()]
nn = m["faces/nodes/1/nnodes"][()].astype(np.int64); nodes = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1
c0 = m["faces/c0/1"][()].astype(np.int64) - 1
c1 = np.full(c0.size, -1, np.int64); t = m["faces/c1/1"][()].astype(np.int64) - 1
_zt = m["faces/zoneTopology"]; _lo = _zt["minId"][()].astype(np.int64) - 1; _hi = _zt["maxId"][()].astype(np.int64)
_int = [(a, b) for a, b, ty in zip(_lo, _hi, _zt["zoneType"][()]) if ty == 2]
if sum(b - a for a, b in _int) == t.size and t.size < c0.size:  # c1 stored for interior zones only
    p = 0
    for a, b in _int: c1[a:b] = t[p:p + b - a]; p += b - a
else:
    c1[:t.size] = t
N = int(m["cells/zoneTopology/maxId"][()].max())
nf = nn.size; off = np.concatenate([[0], np.cumsum(nn)]); fid = np.repeat(np.arange(nf), nn); P = X[nodes]
ne = nn > 0
pc = np.zeros((nf, 3)); np.add.at(pc, fid, P); pc /= np.maximum(nn, 1)[:, None]
nxt = np.arange(len(nodes)) + 1; nxt[(off[1:] - 1)[ne]] = off[:-1][ne]
tA = 0.5 * np.cross(P - pc[fid], P[nxt] - pc[fid]); A = np.zeros((nf, 3)); np.add.at(A, fid, tA)
ta = np.linalg.norm(tA, axis=1); tc = (P + P[nxt] + pc[fid]) / 3
FC = np.zeros((nf, 3)); np.add.at(FC, fid, ta[:, None] * tc); sa = np.zeros(nf); np.add.at(sa, fid, ta); FC /= np.maximum(sa, 1e-300)[:, None]
V = np.zeros(N); w = (FC * A).sum(1); np.add.at(V, c0, w); k = c1 >= 0; np.add.at(V, c1[k], -w[k]); V /= 3
if np.median(V) < 0: V = -V
# volume centroid via pyramid decomposition about face centroids (approx: area-weighted face centroid mean)
cc = np.zeros((N, 3)); cn = np.zeros(N)
np.add.at(cc, c0, FC * sa[:, None]); np.add.at(cn, c0, sa); np.add.at(cc, c1[k], FC[k] * sa[k, None]); np.add.at(cn, c1[k], sa[k])
cc /= cn[:, None]
xm = cc * 1e3
rt = np.sqrt((xm[:, 1] - 18.15) ** 2 + xm[:, 2] ** 2)
d_track = np.where(xm[:, 2] <= 1.8, 16.25 - rt, xm[:, 1] - 2.0) * 1e-3
d_ball = (np.linalg.norm(xm - [3.54, 11.427, 0.0], axis=1) - 9.525) * 1e-3
z = np.minimum(xm[:, 2], 1.8)
yt = np.where(xm[:, 2] <= 1.8, 18.15 - np.sqrt(16.25 ** 2 - z ** 2), 2.0)
r2 = 9.525 ** 2 - (xm[:, 0] - 3.54) ** 2 - xm[:, 2] ** 2
yb = np.where(r2 > 0, 11.427 - np.sqrt(np.maximum(r2, 0)), np.inf)
h_gap = (yb - yt) * 1e-3
# zone names per face
zt = m["faces/zoneTopology"]; names = zt["name"][()][0].decode().split(";")
lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64)
def zf(nm): return np.concatenate([np.arange(lo[i], hi[i]) for i, n in enumerate(names) if n == nm])
bnd = np.where((c1 < 0) & ne & (c0 >= 0))[0]; F = FC[bnd] * 1e3
rtf = np.sqrt((F[:, 1] - 18.15) ** 2 + F[:, 2] ** 2)
dtf = np.where(F[:, 2] <= 1.8, 16.25 - rtf, F[:, 1] - 2.0); dbf = np.linalg.norm(F - [3.54, 11.427, 0.0], axis=1) - 9.525
nA = A[bnd] / np.maximum(np.linalg.norm(A[bnd], axis=1), 1e-300)[:, None]
rb = (F - [3.54, 11.427, 0.0]); rb /= np.linalg.norm(rb, axis=1)[:, None]
rg = np.c_[0 * F[:, 0], F[:, 1] - 18.15, F[:, 2]]; rg /= np.linalg.norm(rg, axis=1)[:, None]
rg[F[:, 2] > 1.8] = [0, 1, 0]
cb = np.abs((nA * rb).sum(1)) > 0.95; ct = np.abs((nA * rg).sum(1)) > 0.95
wt = bnd[(np.abs(dtf) < 5e-3) & ct & (np.abs(dtf) < np.abs(dbf))]
wb = bnd[(np.abs(dbf) < 5e-3) & cb & (np.abs(dbf) <= np.abs(dtf))]  # within 5 um of the analytic surface + normal check
print("wall faces track", wt.size, "ball", wb.size)
np.savez(out, vol=V, xc=cc.astype(np.float32), d_track=d_track.astype(np.float32), d_ball=d_ball.astype(np.float32),
         h_gap=h_gap.astype(np.float32), f_c0=c0.astype(np.int32), f_c1=c1.astype(np.int32), g_c0=c0.astype(np.int32),
         g_c1=c1.astype(np.int32), fA=A.astype(np.float32), fC=FC.astype(np.float32), wall_track=wt.astype(np.int32),
         wall_ball=wb.astype(np.int32), ncells=N)
print("cells", N, "faces", nf, "vol mm3", V.sum() * 1e9, "neg", (V <= 0).sum(), "bbox mm", xm.min(0), xm.max(0),
      "d_track min um", d_track.min() * 1e6, "d_ball min um", d_ball.min() * 1e6)

