"""[OPUS] Forensics of the mesh-v7 pressure burst (run MESH-6-2, dt 1e-4, burst between 0.41 and 0.42 s).
Reads only the case/data files. Phase groups: phase-1 = mixture (p, U, VFLUX), phase-2 = oil (882), phase-3 = air.
Every .dat also stores the two previous time levels (_M1, _M2), so each file gives 3 consecutive steps.

Per cell it computes: volume, centroid, gap height h, wall distances, Fluent-style orthogonal quality,
max face non-orthogonality, max neighbour volume ratio, aspect ratio (bbox), layer index k (0 = track cell,
11 = ball cell; SHEET = boundary k6|k7), face-flux Courant number Co = dt*sum|Vflux|/(2V), and a pressure
checkerboard indicator.
usage: python burst_diag.py > burst_diag.txt      (writes cache npz to SCR)"""
import h5py, glob, re, os, sys, numpy as np

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
CAS = D + "/MESH-6-2.cas.h5"
SCR = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/618997753097/scratchpad"
CACHE = SCR + "/g_v7burst.npz"
DT = 1e-4
files = sorted(glob.glob(D + "/MESH-6-2-*.dat.h5"))
tt = lambda f: float(re.search(r"-(\d+\.\d+)\.dat", f.replace("\\", "/")).group(1))

# ---------------------------------------------------------------- geometry + quality
if os.path.exists(CACHE):
    G = dict(np.load(CACHE))
else:
    m = h5py.File(CAS, "r")["meshes/1"]
    X = m["nodes/coords"][list(m["nodes/coords"].keys())[0]][()]
    nn = m["faces/nodes/1/nnodes"][()].astype(np.int64); nodes = m["faces/nodes/1/nodes"][()].astype(np.int64) - 1
    c0 = m["faces/c0/1"][()].astype(np.int64) - 1; t = m["faces/c1/1"][()].astype(np.int64) - 1
    zt = m["faces/zoneTopology"]; names = zt["name"][()][0].decode().split(";")
    lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64); ty = zt["zoneType"][()]
    nf = nn.size; c1 = np.full(nf, -1, np.int64)
    ints = [(a, b) for a, b, y in zip(lo, hi, ty) if y == 2]
    if sum(b - a for a, b in ints) == t.size and t.size < nf:
        p = 0
        for a, b in ints: c1[a:b] = t[p:p + b - a]; p += b - a
    else: c1[:t.size] = t
    zone = np.zeros(nf, np.int16)
    for i, (a, b) in enumerate(zip(lo, hi)): zone[a:b] = i
    N = int(m["cells/zoneTopology/maxId"][()].max())
    off = np.concatenate([[0], np.cumsum(nn)]); fid = np.repeat(np.arange(nf), nn); P = X[nodes]
    pc = np.zeros((nf, 3)); np.add.at(pc, fid, P); pc /= nn[:, None]
    nxt = np.arange(len(nodes)) + 1; nxt[off[1:] - 1] = off[:-1]
    tA = 0.5 * np.cross(P - pc[fid], P[nxt] - pc[fid]); A = np.zeros((nf, 3)); np.add.at(A, fid, tA)
    ta = np.linalg.norm(tA, axis=1); tc = (P + P[nxt] + pc[fid]) / 3
    FC = np.zeros((nf, 3)); np.add.at(FC, fid, ta[:, None] * tc); sa = np.zeros(nf); np.add.at(sa, fid, ta); FC /= sa[:, None]
    V = np.zeros(N); w = (FC * A).sum(1); np.add.at(V, c0, w); k = c1 >= 0; np.add.at(V, c1[k], -w[k]); V /= 3
    if np.median(V) < 0: V = -V
    # volume centroid by pyramid decomposition (apex = face-centroid mean)
    cg = np.zeros((N, 3)); cn = np.zeros(N); np.add.at(cg, c0, FC); np.add.at(cn, c0, 1); np.add.at(cg, c1[k], FC[k]); np.add.at(cn, c1[k], 1); cg /= cn[:, None]
    pv0 = np.abs(((FC - cg[c0]) * A).sum(1)) / 3; ce = np.zeros((N, 3)); vs = np.zeros(N)
    np.add.at(ce, c0, pv0[:, None] * (0.75 * FC + 0.25 * cg[c0])); np.add.at(vs, c0, pv0)
    pv1 = np.abs(((FC[k] - cg[c1[k]]) * A[k]).sum(1)) / 3
    np.add.at(ce, c1[k], pv1[:, None] * (0.75 * FC[k] + 0.25 * cg[c1[k]])); np.add.at(vs, c1[k], pv1); cc = ce / vs[:, None]
    # orthogonal quality (Fluent definition) + non-orthogonality angle
    An = A / np.linalg.norm(A, axis=1)[:, None]
    fv = FC - cc[c0]; oq_f = np.abs((An * fv).sum(1)) / np.linalg.norm(fv, axis=1)
    OQ = np.ones(N); np.minimum.at(OQ, c0, oq_f)
    fv1 = FC[k] - cc[c1[k]]; np.minimum.at(OQ, c1[k], np.abs((An[k] * fv1).sum(1)) / np.linalg.norm(fv1, axis=1))
    d01 = cc[c1[k]] - cc[c0[k]]; cosn = np.abs((An[k] * d01).sum(1)) / np.linalg.norm(d01, axis=1)
    np.minimum.at(OQ, c0[k], cosn); np.minimum.at(OQ, c1[k], cosn)
    NO = np.zeros(N); ang = np.degrees(np.arccos(np.clip(cosn, 0, 1))); np.maximum.at(NO, c0[k], ang); np.maximum.at(NO, c1[k], ang)
    VR = np.ones(N); r = np.maximum(V[c0[k]], V[c1[k]]) / np.minimum(V[c0[k]], V[c1[k]]); np.maximum.at(VR, c0[k], r); np.maximum.at(VR, c1[k], r)
    # aspect ratio: max/min face-centroid-to-centroid distance x2 (hex proxy)
    dmax = np.zeros(N); dmin = np.full(N, np.inf); dd = np.linalg.norm(FC - cc[c0], axis=1)
    np.maximum.at(dmax, c0, dd); np.minimum.at(dmin, c0, dd); dd1 = np.linalg.norm(FC[k] - cc[c1[k]], axis=1)
    np.maximum.at(dmax, c1[k], dd1); np.minimum.at(dmin, c1[k], dd1); AR = dmax / dmin
    # analytic geometry (mm)
    xm = cc * 1e3
    rt = np.sqrt((xm[:, 1] - 18.15) ** 2 + xm[:, 2] ** 2); inG = np.abs(xm[:, 2]) <= 1.8
    dT = np.where(inG, 16.25 - rt, xm[:, 1] - 2.0) * 1e3                      # um
    dB = (np.linalg.norm(xm - [3.54, 11.427, 0.0], axis=1) - 9.525) * 1e3       # um
    z = np.minimum(np.abs(xm[:, 2]), 1.8); yt = np.where(inG, 18.15 - np.sqrt(16.25 ** 2 - z ** 2), 2.0)
    r2 = 9.525 ** 2 - (xm[:, 0] - 3.54) ** 2 - xm[:, 2] ** 2
    yb = np.where(r2 > 0, 11.427 - np.sqrt(np.maximum(r2, 0)), np.inf); h = (yb - yt) * 1e3
    # layer index k from the track: BFS upward (direction of increasing dT)
    L = np.full(N, -1, np.int16)
    tr = np.where(zone == names.index("track"))[0]; L[c0[tr]] = 0
    ic0, ic1 = c0[k], c1[k]
    front = np.unique(c0[tr]); lvl = 0
    while front.size and lvl < 11:
        # candidate up-neighbours of front cells
        mA = np.isin(ic0, front); mB = np.isin(ic1, front)
        src = np.concatenate([ic0[mA], ic1[mB]]); dst = np.concatenate([ic1[mA], ic0[mB]])
        gain = dT[dst] - dT[src]
        # per source pick the neighbour with the largest dT gain
        o = np.lexsort((-gain, src)); src, dst, gain = src[o], dst[o], gain[o]
        first = np.r_[True, src[1:] != src[:-1]]
        dst = dst[first][gain[first] > 0]
        dst = np.unique(dst[L[dst] < 0]); lvl += 1; L[dst] = lvl; front = dst
    G = dict(vol=V, cc=xm.astype(np.float32), h=h.astype(np.float32), dT=dT.astype(np.float32), dB=dB.astype(np.float32),
             OQ=OQ, NO=NO, VR=VR, AR=AR, L=L, c0=c0.astype(np.int32), c1=c1.astype(np.int32), zone=zone,
             names=np.array(names), An=An.astype(np.float32), Aabs=np.linalg.norm(A, axis=1))
    np.savez(CACHE, **G)

xc, vol, h, dT, dB = G["cc"], G["vol"], G["h"], G["dT"], G["dB"]
OQ, NO, VR, AR, L = G["OQ"], G["NO"], G["VR"], G["AR"], G["L"]
c0, c1 = G["c0"].astype(np.int64), G["c1"].astype(np.int64); N = vol.size; k = c1 >= 0
print(f"# mesh: {N} cells, vol {vol.sum()*1e9:.4f} mm3, neg vol {(vol<=0).sum()}; OQ min {OQ.min():.3f}; max non-orth {NO.max():.1f} deg; "
      f"max nb vol ratio {VR.max():.2f}; AR max {AR.max():.1f}")
print(f"# layer index k: assigned {np.sum(L>=0)} cells; histogram {np.bincount(L[L>=0]).tolist()}")

def region(i):
    r = "contact h<5" if h[i] < 5 else "gap h<20" if h[i] < 20 else "wedge h<100" if h[i] < 100 else "open"
    return (f"x={xc[i,0]:6.3f} y={xc[i,1]:6.3f} z={xc[i,2]:6.3f} h={h[i]:7.1f} dT={dT[i]:6.1f} dB={dB[i]:6.1f} k={L[i]:2d} "
            f"OQ={OQ[i]:.3f} NO={NO[i]:4.1f} VR={VR[i]:4.2f} AR={AR[i]:5.1f} [{r},{'inlet' if xc[i,0]<3.54 else 'outlet'}]")

# ---------------------------------------------------------------- fields
def load(f, lev=""):
    r = h5py.File(f, "r")["results/1"]; g = lambda ph, q: r[f"{ph}/cells/{q}{lev}/1"][()]
    p = g("phase-1", "SV_P"); U = np.sqrt(g("phase-1", "SV_U") ** 2 + g("phase-1", "SV_V") ** 2 + g("phase-1", "SV_W") ** 2)
    a = g("phase-2", "SV_VOF")
    vf = r[f"phase-1/faces/SV_VFLUX{lev}/1"][()] if f"phase-1/faces/SV_VFLUX{lev}/1" in r else None
    return p, U, a, vf

def courant(vf):
    s = np.zeros(N); np.add.at(s, c0, np.abs(vf)); np.add.at(s, c1[k], np.abs(vf[k])); return DT * s / (2 * vol)

def checker(p):
    """|p - mean of face neighbours| / (local p range + 1 Pa)"""
    sm = np.zeros(N); n = np.zeros(N); np.add.at(sm, c0[k], p[c1[k]]); np.add.at(n, c0[k], 1); np.add.at(sm, c1[k], p[c0[k]]); np.add.at(n, c1[k], 1)
    return np.abs(p - sm / np.maximum(n, 1))

print("\n# per snapshot and stored previous levels (M1 = t-dt, M2 = t-2dt)")
print(f"{'t':>8} {'lev':>3} {'pmin':>10} {'pmax':>10} {'n|p|>1e6':>9} {'nLim':>6} {'nU>.25':>7} {'Co max':>8} {'Co p99.9':>8} {'nCo>1':>6} {'a<0':>5} {'a>1':>5} {'oil mm3':>9}")
T = {}
for f in files:
    for lev in ("_M2", "_M1", ""):
        p, U, a, vf = load(f, lev)
        Co = courant(vf) if vf is not None else np.full(N, np.nan)
        oil = np.sum(a * vol) * 1e9
        print(f"{tt(f):8.4f} {lev or 'n':>3} {p.min():10.3g} {p.max():10.3g} {(np.abs(p)>1e6).sum():9d} {(U>=0.4999).sum():6d} {(U>0.25).sum():7d} "
              f"{np.nanmax(Co):8.3g} {np.nanpercentile(Co,99.9):8.3g} {(Co>1).sum():6d} {(a<-1e-6).sum():5d} {(a>1+1e-6).sum():5d} {oil:9.5f}")
        if lev == "": T[tt(f)] = (p, U, a, Co)

# ---------------------------------------------------------------- precursors at the last clean levels
for t0 in (0.40, 0.41):
    p, U, a, Co = T[t0]
    cb = checker(p)
    print(f"\n# precursors at t={t0}")
    for lab, arr in (("Courant", Co), ("|U|", U), ("p checkerboard |p - nb mean| Pa", cb)):
        print(f"  top cells by {lab}:")
        for i in np.argsort(arr)[::-1][:8]:
            print(f"    {lab.split()[0]}={arr[i]:9.3g} |U|={U[i]:.3f} p={p[i]:9.3g} a={a[i]:.2f} " + region(i))
    # Courant by region
    for nm, msk in (("contact h<5", h < 5), ("gap 5-20", (h >= 5) & (h < 20)), ("wedge 20-100", (h >= 20) & (h < 100)), ("open", h >= 100)):
        print(f"  {nm:12s}: Co p99 {np.percentile(Co[msk],99):.3g} max {Co[msk].max():.3g}; interface cells (0.05<a<0.95) {((a>0.05)&(a<0.95)&msk).sum()}")

# ---------------------------------------------------------------- burst field
p42, U42, a42, Co42 = T[0.42]
lp = np.log10(np.abs(p42) + 1)
print("\n# 0.42 s burst field")
hot = np.abs(p42) > 1e7
print(f"  |p|>1e7: {hot.sum()} cells; x {xc[hot,0].min():.3f}..{xc[hot,0].max():.3f}, z {xc[hot,2].min():.3f}..{xc[hot,2].max():.3f}, h {h[hot].min():.0f}..{h[hot].max():.0f} um")
for thr in (1e11, 1e10, 1e9, 1e8):
    s = np.abs(p42) > thr
    if s.any():
        w = vol[s]; cen = (xc[s] * w[:, None]).sum(0) / w.sum()
        print(f"  |p|>{thr:.0e}: {s.sum():6d} cells, volume-weighted centre {cen.round(3)}, median h {np.median(h[s]):.0f} um, mean oil a {a42[s].mean():.2f}, k-hist {np.bincount(L[s][L[s]>=0], minlength=12).tolist()}")
print("  top-10 |p| cells:")
for i in np.argsort(np.abs(p42))[::-1][:10]:
    print(f"    p={p42[i]:10.3g} a={a42[i]:.2f} " + region(i))
# what was there at 0.41 (the cells that are hottest at 0.42)
p41, U41, a41, Co41 = T[0.41]
top = np.argsort(np.abs(p42))[::-1][:200]
print(f"  same 200 hottest cells at 0.41: |U| max {U41[top].max():.3f}, Co max {Co41[top].max():.3g}, oil a range {a41[top].min():.2f}..{a41[top].max():.2f}, "
      f"interface cells {((a41[top]>0.05)&(a41[top]<0.95)).sum()}, OQ min {OQ[top].min():.3f}, VR max {VR[top].max():.2f}, AR max {AR[top].max():.1f}")

# ---------------------------------------------------------------- SHEET test
print("\n# SHEET (k6|k7 boundary) test")
inner = k & (L[c0] >= 0) & (L[c1] >= 0) & (np.abs(L[c0].astype(int) - L[c1].astype(int)) == 1)
lowk = np.minimum(L[c0], L[c1])
r = np.maximum(vol[c0], vol[np.maximum(c1, 0)]) / np.minimum(vol[c0], vol[np.maximum(c1, 0)])
for kk in range(11):
    s = inner & (lowk == kk)
    if s.any():
        print(f"  faces between layer {kk:2d}|{kk+1:2d}: n {s.sum():6d}  vol ratio median {np.median(r[s]):.2f} p99 {np.percentile(r[s],99):.2f} max {r[s].max():.2f}"
              + ("   <-- SHEET" if kk == 6 else ""))
for kk in range(12):
    s = L == kk
    print(f"  layer {kk:2d}: cells {s.sum():6d}  OQ min {OQ[s].min():.3f}  NO max {NO[s].max():5.1f}  share of 0.42 hot (|p|>1e7) {hot[s].sum()/max(hot.sum(),1):.3f}  share of 0.41 Co top-1000 {np.isin(np.where(s)[0], np.argsort(Co41)[::-1][:1000]).sum()/1000:.3f}")
print(f"  cells with no layer index (off-column): {(L<0).sum()}, hot share {hot[L<0].sum()/max(hot.sum(),1):.3f}")
# boundary faces that lie inside the fluid (hidden walls from an unmerged sheet)
names = list(G["names"]); zone = G["zone"]
bnd = ~k
for zi, zn in enumerate(names):
    s = bnd & (zone == zi)
    if s.any() and zn in ("track", "ball"):
        cc0 = xc[c0[s]]; d = dT[c0[s]] if zn == "track" else dB[c0[s]]
        print(f"  wall zone {zn}: {s.sum()} faces, adjacent-cell wall distance max {d.max():.1f} um (a face far from the wall would be a hidden internal wall)")
