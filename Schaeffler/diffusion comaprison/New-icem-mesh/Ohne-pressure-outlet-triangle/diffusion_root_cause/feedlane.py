"""[OPUS] Oil film arriving at the inlet meniscus along the lane, and how many cells it gets.
Whole-mesh volumes by the divergence theorem. For x-bins and z-bands: film thickness on track and on ball
(sum aV / wall area, cells closer to that wall, h>100um or within the gap split at mid gap), first wall cell height (2V/A approx
V/A of wall cells), wall cell oil fraction, share of wall area whose film is thinner than its first cell.
usage: python feedlane.py <key> [..]"""
import h5py, numpy as np, os, re, sys, glob, csv
from gapmetrics import RUNS, OUT
from colstack import gap_walls

def geom(cas, tag):
    p = os.path.join(OUT, f"gw_{tag}.npz")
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
    fid = np.repeat(np.arange(nf), nn); P = X[nodes]; pc = np.stack([np.bincount(fid, P[:, d], nf) for d in range(3)], 1) / np.maximum(nn, 1)[:, None]
    nxt = np.arange(nodes.size) + 1; ne = nn > 0; nxt[off[1:][ne] - 1] = off[:-1][ne]
    tA = .5 * np.cross(P - pc[fid], X[nodes[nxt]] - pc[fid]); A = np.stack([np.bincount(fid, tA[:, d], nf) for d in range(3)], 1)
    N = int(m["cells/zoneTopology/maxId"][()].max()); keep = np.ones(nf, bool)
    for i, n in enumerate(names):
        if ":" in n or "non-overlapping" in n: keep[lo[i]:hi[i]] = False
    k0 = np.where(keep & (c0 >= 0))[0]; k1 = np.where(keep & (c1 >= 0))[0]
    cnt = np.bincount(c0[k0], minlength=N) + np.bincount(c1[k1], minlength=N)
    C = np.stack([np.bincount(c0[k0], pc[k0, d], N) + np.bincount(c1[k1], pc[k1, d], N) for d in range(3)], 1) / cnt[:, None]
    fl = np.einsum("ij,ij->i", A[k0], pc[k0] - C[c0[k0]]); V = np.bincount(c0[k0], fl, N)
    fl = np.einsum("ij,ij->i", A[k1], pc[k1] - C[c1[k1]]); V -= np.bincount(c1[k1], fl, N); V = np.abs(V) / 3
    w = {}
    for s, nm in (("t", "track"), ("b", "ball")):
        ids = np.concatenate([np.arange(lo[i], hi[i]) for i, n in enumerate(names) if ty[i] == 3 and nm in n and not (nm == "ball" and "track" in n)] )
        w[s + "c"] = c0[ids]; w[s + "A"] = np.linalg.norm(A[ids], axis=1); w[s + "x"] = pc[ids]
    print(tag, "V total", V.sum(), "walls", [n for i, n in enumerate(names) if ty[i] == 3], flush=True)
    d = dict(C=C.astype(np.float32), V=V, **w); np.savez(p, **d); return d

BINS = [(-3, -1.5), (-1.5, -.5), (-.4, .4), (.4, 1.0), (1.0, 1.6), (1.6, 2.2)]
BANDS = [(0, .06), (.06, .3), (.3, .8)]
def main():
    from scipy.spatial import cKDTree
    for key in sys.argv[1:]:
        cas, pat, dt, tag = RUNS[key]; g = geom(cas, tag); C, V = g["C"].astype(float), g["V"]; x, y, z = C.T
        yt, yb = gap_walls(x, z); dt_, db_ = y - yt, np.where(np.isfinite(yb), yb - y, 9.)
        near_t = (dt_ < db_) & (dt_ < .15); near_b = (db_ < dt_) & (db_ < .15)
        rows = []
        for f in sorted(glob.glob(pat)):
            if f.endswith(".cas.h5"): continue
            t = float(re.search(r"-(\d+\.\d+)\.dat", os.path.basename(f)).group(1)); r = h5py.File(f, "r")["results/1"]
            a = r["phase-2/cells/SV_VOF/1"][()].astype(float)[:V.size]
            for (x0, x1) in BINS:
                for (z0, z1) in BANDS:
                    for s, near in (("track", near_t), ("ball", near_b)):
                        q = s[0]; wx = g[q + "x"]; wm = (wx[:, 0] > x0) & (wx[:, 0] < x1) & (wx[:, 2] >= z0) & (wx[:, 2] < z1) & (wx[:, 1] < 3)
                        if s == "ball" and x1 < -.6: continue
                        if not wm.any(): continue
                        Ar = g[q + "A"][wm]; cm = (x > x0) & (x < x1) & (z >= z0) & (z < z1) & near
                        wc = g[q + "c"][wm]; h1 = V[wc] / Ar * 1e3; aw = a[wc]
                        rows.append(dict(run=key, t=t, wall=s, x=f"{x0}..{x1}", z=f"{z0}..{z1}", film=(a[cm] * V[cm]).sum() / Ar.sum() * 1e3, h1=float(np.median(h1)),
                                         aw=(aw * Ar).sum() / Ar.sum(), dry=Ar[aw < .5].sum() / Ar.sum(), partial=Ar[(aw > .05) & (aw < .95)].sum() / Ar.sum()))
        with open(os.path.join(OUT, f"fl_{key}.csv"), "w", newline="") as fh: w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
        print(key, "ok", flush=True)
if __name__ == "__main__": main()
