"""[OPUS] Per-cell geometry of every hex cell inside the Sim2 gap region, read directly from a Fluent cas.h5.
Same code for Sim2 and v7, so the comparison is like for like.
For each hex: true volume + volume centroid, the 3 opposite-face pairs (grid directions), their lengths and unit
vectors, Fluent orthogonal quality, and which faces lie on the track / ball walls.
usage: python hexcells.py case.cas.h5 out.npz
Region (mm): x 1.6135..5.4665, z 0..1.9265, between track and ball (= Sim2 gap-region cell zone extents)."""
import h5py, numpy as np, sys
cas, out = sys.argv[1:3]
XLO, XHI, ZLO, ZHI = 1.6135, 5.4665, 0.0, 1.9265
f = h5py.File(cas, "r"); m = f["meshes/1"]
X = np.concatenate([m["nodes/coords"][k][()] for k in sorted(m["nodes/coords"].keys(), key=int)]) * 1e3  # mm
nn = m["faces/nodes/1/nnodes"][()].astype(np.int64); nodes = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1
nf = nn.size; off = np.concatenate([[0], np.cumsum(nn)])
c0 = m["faces/c0/1"][()].astype(np.int64) - 1
zt = m["faces/zoneTopology"]; names = zt["name"][()][0].decode().split(";")
lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64); ty = zt["zoneType"][()]
c1 = np.full(nf, -1, np.int64)
c1k = sorted(m["faces/c1"].keys(), key=int); t = np.concatenate([m["faces/c1/" + k][()] for k in c1k]).astype(np.int64) - 1
# c1 groups are stored for the zones that have a c1 (zoneTopology c1 != 0), in zone order of minId
for allowed in ((2,), (2, 12, 8)):
    has = sorted((a, b) for a, b, cc, tt in zip(lo, hi, zt["c1"][()], ty) if cc != 0 and tt in allowed)
    if sum(b - a for a, b in has) == t.size: break
if sum(b - a for a, b in has) == t.size:
    p = 0
    for a, b in has: c1[a:b] = t[p:p + b - a]; p += b - a
else:
    raise SystemExit(f"c1 layout not understood: {t.size} vs {sum(b-a for a,b in has)}")
fzone = np.empty(nf, object); ftype = np.zeros(nf, int)
for i, nm in enumerate(names): fzone[lo[i]:hi[i]] = nm; ftype[lo[i]:hi[i]] = ty[i]
quad = nn == 4
# face centroid / area vector (triangle fan about the node mean; exact for planar, consistent otherwise)
fid = np.repeat(np.arange(nf), nn); P = X[nodes]
pc = np.zeros((nf, 3)); np.add.at(pc, fid, P); pc /= np.maximum(nn, 1)[:, None]
nxt = np.arange(len(nodes)) + 1; ne = nn > 0; nxt[(off[1:] - 1)[ne]] = off[:-1][ne]
tA = 0.5 * np.cross(P - pc[fid], P[nxt] - pc[fid]); A = np.zeros((nf, 3)); np.add.at(A, fid, tA)
ta = np.linalg.norm(tA, axis=1); tc = (P + P[nxt] + pc[fid]) / 3
FC = np.zeros((nf, 3)); sa = np.zeros(nf); np.add.at(FC, fid, ta[:, None] * tc); np.add.at(sa, fid, ta)
FC /= np.maximum(sa, 1e-300)[:, None]
# cells: list faces per cell
N = int(m["cells/zoneTopology/maxId"][()].max())
cz = m["cells/zoneTopology"]; cnames = cz["name"][()][0].decode().split(";")
cell_zone = np.empty(N, object)
for i, nm in enumerate(cnames): cell_zone[cz["minId"][()][i] - 1:cz["maxId"][()][i]] = nm
inc = np.concatenate([c0, c1[c1 >= 0]]); incf = np.concatenate([np.arange(nf), np.where(c1 >= 0)[0]])
# interface (non-conformal) parent faces belong to cells too; the solver-created intersection faces (zones whose
# c0 is also a real cell but that duplicate parents) must not be counted twice: keep only faces with 3+ nodes of the
# original mesh, i.e. skip zones named like 'polymesh-hexamesh-interface:..' / '*-non-overlapping'
skipz = np.array([(":" in (fzone[i] or "")) or ("non-overlapping" in (fzone[i] or "")) for i in incf])
inc, incf = inc[~skipz], incf[~skipz]
order = np.argsort(inc, kind="stable"); inc, incf = inc[order], incf[order]
cnt = np.bincount(inc, minlength=N); start = np.concatenate([[0], np.cumsum(cnt)])
# approx centroid = mean of face centroids, then region preselect
cap = np.zeros((N, 3)); np.add.at(cap, inc, FC[incf]); cap /= np.maximum(cnt, 1)[:, None]
reg = (cap[:, 0] > XLO) & (cap[:, 0] < XHI) & (cap[:, 2] > ZLO) & (cap[:, 2] < ZHI) & (cap[:, 1] < 2.6)
# 'between track and ball': below the ball and above the track (analytic geometry, same as earlier scripts)
xm = cap
z_ = np.minimum(xm[:, 2], 1.8); yt = np.where(xm[:, 2] <= 1.8, 18.15 - np.sqrt(16.25 ** 2 - z_ ** 2), 2.0)
r2 = 9.525 ** 2 - (xm[:, 0] - 3.54) ** 2 - xm[:, 2] ** 2; yb = np.where(r2 > 0, 11.427 - np.sqrt(np.maximum(r2, 0)), np.inf)
reg &= (xm[:, 1] > yt - 0.002) & (xm[:, 1] < yb + 0.002)
cells = np.where(reg)[0]
hexok = cnt[cells] == 6
print("region cells", cells.size, "of which 6-faced", hexok.sum(), "| zones", {z: int((cell_zone[cells] == z).sum()) for z in set(cell_zone[cells])})
cells = cells[hexok]
Fi = incf[start[cells][:, None] + np.arange(6)]
assert quad[Fi].all(), "non-quad face in region"
# node sets per face -> opposite pairs share no node
fn = nodes[off[Fi][..., None] + np.arange(4)]          # (M,6,4)
share = (fn[:, :, None, :, None] == fn[:, None, :, None, :]).any(-1).any(-1)  # (M,6,6)
M = cells.size
opp = np.argmax(~share & ~np.eye(6, dtype=bool)[None], axis=2)  # opposite of each face
assert ((~share).sum(2) == 1).all(), "face pairing not unique"
# pair 0 = (0, opp0); pair1 = first face not in pair0 and its opp; pair2 = rest
a0 = np.zeros(M, np.int64); b0 = opp[:, 0]
rest = np.ones((M, 6), bool); rest[np.arange(M), a0] = False; rest[np.arange(M), b0] = False
a1 = np.argmax(rest, 1); b1 = opp[np.arange(M), a1]
rest[np.arange(M), a1] = False; rest[np.arange(M), b1] = False
a2 = np.argmax(rest, 1); b2 = opp[np.arange(M), a2]
PA = np.stack([a0, a1, a2], 1); PB = np.stack([b0, b1, b2], 1)
fa = Fi[np.arange(M)[:, None], PA]; fb = Fi[np.arange(M)[:, None], PB]
D = FC[fb] - FC[fa]                                  # (M,3,3) direction vectors between opposite faces
L = np.linalg.norm(D, axis=2); U = D / L[..., None]
# assign grid directions: across-gap = largest |y|, then x-dir = largest |x| of the remaining
iy = np.argmax(np.abs(U[:, :, 1]), 1)
ux = np.abs(U[:, :, 0]).copy(); ux[np.arange(M), iy] = -1; ix = np.argmax(ux, 1); iz = 3 - ix - iy
g = lambda arr, idx: arr[np.arange(M), idx]
# true volume + centroid: tetra decomposition (face fan triangles + approx centroid apex)
Vc = np.zeros(M); Cc = np.zeros((M, 3)); apex = cap[cells]
for j in range(6):
    fj = Fi[:, j]; sgn = np.where(c0[fj] == cells, 1.0, -1.0)
    for q in range(4):
        p0 = X[nodes[off[fj] + q]]; p1 = X[nodes[off[fj] + (q + 1) % 4]]; pcj = pc[fj]
        v = np.einsum("ij,ij->i", np.cross(p0 - pcj, p1 - pcj), apex - pcj) / 6.0 * -sgn
        Vc += v; Cc += v[:, None] * (p0 + p1 + pcj + apex) / 4
Cc /= Vc[:, None]
if Vc.sum() < 0: Vc = -Vc; A = -A   # node ordering gives inward normals for c0 in this file
assert (Vc > 0).all(), 'non-positive cell volume'
# Fluent orthogonal quality: min over faces of A.f/|A||f| and A.c/|A||c| (c = neighbour centroid, boundary: skip c)
OQ = np.ones(M); idx = np.full(N, -1); idx[cells] = np.arange(M)
nb_c = np.where(c0[Fi] == cells[:, None], c1[Fi], c0[Fi])
full_cap = cap  # neighbour centroid approx (mean face centroid) for cells outside the set
for j in range(6):
    fj = Fi[:, j]; Aj = A[fj] * np.where(c0[fj] == cells, 1.0, -1.0)[:, None]
    fvec = FC[fj] - Cc
    q1 = np.einsum("ij,ij->i", Aj, fvec) / (np.linalg.norm(Aj, axis=1) * np.linalg.norm(fvec, axis=1))
    nb = nb_c[:, j]; ok = nb >= 0
    nc = np.where((idx[np.maximum(nb, 0)] >= 0)[:, None], Cc[np.maximum(idx[np.maximum(nb, 0)], 0)], full_cap[np.maximum(nb, 0)])
    cvec = nc - Cc
    q2 = np.einsum("ij,ij->i", Aj, cvec) / (np.linalg.norm(Aj, axis=1) * np.linalg.norm(cvec, axis=1) + 1e-300)
    OQ = np.minimum(OQ, np.where(ok, np.minimum(q1, q2), q1))
wall_t = np.array([[("track" in (fzone[x] or "")) for x in row] for row in Fi]).any(1)
wall_b = np.array([[("ball" in (fzone[x] or "")) and ("periodic" not in (fzone[x] or "")) for x in row] for row in Fi]).any(1)
other_zone_faces = {}
for row in Fi:
    for x in row:
        z = fzone[x]
        if ftype[x] != 2: other_zone_faces[z] = other_zone_faces.get(z, 0) + 1
print("boundary faces by zone in region:", other_zone_faces)
np.savez(out, cell=cells, zone=np.array([str(z) for z in cell_zone[cells]]), C=Cc, V=Vc, Lx=g(L, ix), Ly=g(L, iy), Lz=g(L, iz),
         Ux=U[np.arange(M), ix], Uy=U[np.arange(M), iy], Uz=U[np.arange(M), iz],
         OQ=OQ, wall_t=wall_t, wall_b=wall_b, nb=nb_c)
print("saved", out, "cells", M, "OQ min", OQ.min(), "V sum mm3", Vc.sum())
