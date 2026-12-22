"""[OPUS] Same gap metrics for every run, only inside the Sim2 hexa box, inlet half, per cell from true geometry.

hexbox(cas): box hexes with 6 ordered neighbours (x-,x+,y-,y+,z-,z+), centroid, volume, L per grid direction.
Per snapshot and zone:
  D    = sum 4a(1-a)V / sum V                    (0 = sharp)
  air  = share of volume with a < 0.95
  Nx/Ny/Nz = front thickness in cells: 1/|da/di| of cells 0.25<a<0.75 along the grid direction with the largest jump
  w    = front thickness in um = 1/|grad a|      (a: 0 -> 1 at the centre slope)
  Co_d = |U.e_d| dt / L_d of mixed cells (0.05<a<0.95)
usage: python gapmetrics.py <key> [<key>..]  -> out/gm_<key>.npz (cells) + out/gm.csv
"""
import h5py, numpy as np, os, re, sys, glob, csv
from colstack import gap_walls
R = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh/"; O = R + "Ohne-pressure-outlet-triangle/"; S = R + "Combined MESH Results/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
RUNS = {
 "s1":  (S+"Simulation 1/Simulation 1.cas.h5", S+"Simulation 1/*-5-*.dat.h5", 1e-3, "sim2"),
 "s2":  (S+"Simulation 2/Mesh-Interface-created-6.cas.h5", S+"Simulation 2/Mesh-Interface-created-6-*.dat.h5", 2.5e-4, "sim2"),
 "v4e3":(O+"mesh-v4/results/1e-3/Mesh4-2.cas.h5", O+"mesh-v4/results/1e-3/Mesh4-2-*.dat.h5", 1e-3, "v4"),
 "v4e4":(O+"mesh-v4/results/1e-4/Mesh4-4.cas.h5", O+"mesh-v4/results/1e-4/Mesh4-4-*.dat.h5", 1e-4, "v4"),
 "v6e3":(O+"mesh-v6/results/1e-3/Mesh5-1.cas.h5", O+"mesh-v6/results/1e-3/Mesh5-1-*.dat.h5", 1e-3, "v6"),
 "v6e4":(O+"mesh-v6/results/1e-4/Mesh5-3.cas.h5", O+"mesh-v6/results/1e-4/Mesh5-*.h5", 1e-4, "v6"),
 "v7":  (O+"mesh-v7/Pressure-burst/MESH-6-2.cas.h5", O+"mesh-v7/Pressure-burst/MESH-6-2-0.4[01]0000.dat.h5", 1e-4, "v7"),
}
XLO, XHI, ZHI = 1.6135, 5.4665, 1.9265

def hexbox(cas, tag):
    p = os.path.join(OUT, f"hb_{tag}.npz")
    if os.path.exists(p): return dict(np.load(p))
    m = h5py.File(cas, "r")["meshes/1"]
    X = np.concatenate([m["nodes/coords"][k][()] for k in sorted(m["nodes/coords"], key=int)]) * 1e3
    nn = m["faces/nodes/1/nnodes"][()].astype(np.int64); nodes = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1
    nf = nn.size; off = np.r_[0, np.cumsum(nn)]; c0 = m["faces/c0/1"][()].astype(np.int64) - 1
    zt = m["faces/zoneTopology"]; names = zt["name"][()][0].decode().split(";"); lo = zt["minId"][()].astype(int) - 1; hi = zt["maxId"][()].astype(int); ty = zt["zoneType"][()]
    t = np.concatenate([m["faces/c1/" + k][()] for k in sorted(m["faces/c1"], key=int)]).astype(np.int64) - 1
    for al in ((2,), (2, 12, 8)):
        has = sorted((a, b) for a, b, c, q in zip(lo, hi, zt["c1"][()], ty) if c != 0 and q in al)
        if sum(b - a for a, b in has) == t.size: break
    c1 = np.full(nf, -1); q = 0
    for a, b in has: c1[a:b] = t[q:q + b - a]; q += b - a
    keep = np.ones(nf, bool)
    for i, n in enumerate(names):
        if ":" in n or "non-overlapping" in n: keep[lo[i]:hi[i]] = False
    fid = np.repeat(np.arange(nf), nn); FC = np.stack([np.bincount(fid, X[nodes, d], nf) for d in range(3)], 1) / np.maximum(nn, 1)[:, None]
    N = int(m["cells/zoneTopology/maxId"][()].max())
    inc = np.r_[c0[keep], c1[keep & (c1 >= 0)]]; incf = np.r_[np.where(keep)[0], np.where(keep & (c1 >= 0))[0]]
    o = np.argsort(inc, kind="stable"); inc, incf = inc[o], incf[o]; cnt = np.bincount(inc, minlength=N); st = np.r_[0, np.cumsum(cnt)]
    C = np.stack([np.bincount(inc, FC[incf, d], N) for d in range(3)], 1) / np.maximum(cnt, 1)[:, None]
    yt, yb = gap_walls(C[:, 0], C[:, 2])
    cells = np.where((C[:, 0] > XLO) & (C[:, 0] < XHI) & (C[:, 2] < ZHI) & (C[:, 1] > yt - .002) & (C[:, 1] < yb + .002) & (cnt == 6))[0]
    F = incf[st[cells][:, None] + np.arange(6)]; g = (nn[F] == 4).all(1); cells, F = cells[g], F[g]
    fn = nodes[off[F][..., None] + np.arange(4)]; sh = (fn[:, :, None, :, None] == fn[:, None, :, None, :]).any(-1).any(-1)
    M = cells.size; opp = np.argmax(~sh, 2); r = np.arange(M)
    D = FC[F] - C[cells][:, None]                       # direction of each face from the centre
    used = np.zeros((M, 6), bool); ordf = np.zeros((M, 6), int)
    for ax, slot in ((1, 2), (0, 0), (2, 4)):           # y first, then x, then z
        e = FC[F[r[:, None], opp]] - FC[F]; u = np.abs(e[:, :, ax]) / np.linalg.norm(e, axis=2); u[used] = -1
        i = np.argmax(u, 1); j = opp[r, i]; a = np.where(D[r, i, ax] < D[r, j, ax], i, j); b = np.where(a == i, j, i)
        ordf[:, slot], ordf[:, slot + 1] = a, b; used[r, i] = used[r, j] = True
    Fo = F[r[:, None], ordf]; nb = np.where(c0[Fo] == cells[:, None], c1[Fo], c0[Fo])
    E = np.stack([FC[Fo[:, 2 * d + 1]] - FC[Fo[:, 2 * d]] for d in range(3)], 1); L = np.linalg.norm(E, axis=2)
    V = np.abs(np.linalg.det(E))
    loc = np.full(N + 1, -1); loc[cells] = r; nbl = np.where(nb >= 0, loc[nb], -1)
    d = dict(cells=cells, C=C[cells], V=V, L=L, E=E / L[..., None], nb=nbl, N=np.array(N)); np.savez(p, **d); return d

def main():
    rows = []
    for key in sys.argv[1:]:
        cas, pat, dt, tag = RUNS[key]; g = hexbox(cas, tag); C, V, L, E, nb = g["C"], g["V"], g["L"], g["E"], g["nb"]; cid = g["cells"]
        yt, yb = gap_walls(C[:, 0], C[:, 2]); h = (yb - yt) * 1e3
        inl = C[:, 0] < 3.54
        Z = {"contact h<5 in": inl & (h < 5), "inlet h5-20": inl & (h >= 5) & (h < 20), "wedge h20-60": inl & (h >= 20) & (h < 60),
             "centre z<.06 h<20 in": inl & (h < 20) & (C[:, 2] < .06), "meniscus x1.8-3 z<.5": (C[:, 0] > 1.8) & (C[:, 0] < 3) & (C[:, 2] < .5), "outlet h<20": ~inl & (h < 20)}
        keep = []
        for f in sorted(glob.glob(pat)):
            if f.endswith(".cas.h5"): continue
            q = re.search(r"-(\d+\.\d+)\.dat", os.path.basename(f)); t = float(q.group(1)); r = h5py.File(f, "r")["results/1"]
            a = r["phase-2/cells/SV_VOF/1"][()].astype(float)[:int(g["N"])]
            if np.median(r["phase-2/cells/SV_DENSITY/1"][:1000]) < 100: a = 1 - a      # phase-2 must be the oil
            a = a[cid]; U = np.stack([r[f"phase-1/cells/SV_{c}/1"][()][cid] for c in "UVW"], 1).astype(float)
            Co = np.abs(np.einsum("nd,nkd->nk", U, E)) * dt / (L * 1e-3)
            da = np.zeros((a.size, 3))                      # d(alpha) per cell along grid directions (central; one sided at ends)
            for d in range(3):
                m_, p_ = nb[:, 2 * d], nb[:, 2 * d + 1]; am = np.where(m_ >= 0, a[m_], a); ap = np.where(p_ >= 0, a[p_], a)
                da[:, d] = (ap - am) / np.maximum((m_ >= 0).astype(int) + (p_ >= 0), 1)
            grad = np.linalg.solve(E, (da / L)[..., None])[..., 0]; gm = np.linalg.norm(grad, axis=1)   # 1/mm
            core = (a > .25) & (a < .75); mix = (a > .05) & (a < .95); nmax = np.abs(da).max(1)
            keep.append(dict(t=t, a=a.astype(np.float32), da=da.astype(np.float32), grad=grad.astype(np.float32), Co=Co.astype(np.float32)))
            for zn, zm in Z.items():
                c = zm & core; x = zm & mix; v = V[zm]; az = a[zm]
                q50 = lambda s, p=50: float(np.percentile(s, p)) if s.size > 5 else np.nan
                rows.append(dict(run=key, t=t, zone=zn, D=(4*az*(1-az)*v).sum()/v.sum(), air=v[az < .95].sum()/v.sum(), dry=v[az < .5].sum()/v.sum(),
                    n=int(c.sum()), Ncell=q50(1/np.maximum(nmax[c], 1e-3)), w_um=q50(1e3/np.maximum(gm[c], 1e-6)),
                    Cox=q50(Co[zm, 0]), Cox95=q50(Co[zm, 0], 95), Coy95=q50(Co[zm, 1], 95), Coz95=q50(Co[zm, 2], 95)))
        np.savez(os.path.join(OUT, f"gm_{key}.npz"), t=[k["t"] for k in keep], a=np.stack([k["a"] for k in keep]),
                 **({} if len(keep) > 25 else dict(da=np.stack([k["da"] for k in keep]), Co=np.stack([k["Co"] for k in keep]))))
        print(key, "done", len(keep), flush=True)
    p = os.path.join(OUT, "gm_" + "_".join(sys.argv[1:]) + ".csv")
    with open(p, "w", newline="") as fh: w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)

if __name__ == "__main__": main()
