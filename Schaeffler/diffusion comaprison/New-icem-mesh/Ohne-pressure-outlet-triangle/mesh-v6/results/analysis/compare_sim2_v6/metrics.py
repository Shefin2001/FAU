"""Fischer-style metrics from the per-face column maps (GH = oil column thickness, um)."""
import numpy as np, os, glob, re
import oilmaps as om
D = os.path.dirname(os.path.abspath(__file__))
xm = 0.5 * (om.XE[1:] + om.XE[:-1]); zm = 0.5 * (om.ZE[1:] + om.ZE[:-1])
X, Z = np.meshgrid(xm, zm, indexing="ij")
yt = np.where(Z <= 1.8, 18.15 - np.sqrt(16.25**2 - np.minimum(Z, 1.8)**2), 2.0)
r2 = 9.525**2 - (X - 3.54)**2 - Z**2
yb = np.where(r2 > 0, 11.427 - np.sqrt(np.maximum(r2, 0)), np.inf)
hgap = (np.minimum(yb, 2.6 + 0 * yb) - yt) * 1e3  # um, capped where no ball
XC = 3.54
rows = []
for f in sorted(glob.glob(os.path.join(D, "map_*.npz"))):
    k, t = re.search(r"map_(\w\w)_([\d.]+)\.npz", f).groups(); t = float(t)
    d = np.load(f); H = d["GH"]; Wt = d["GWt"]
    fill = H / np.maximum(hgap, 1e-9)
    # meniscus: along |z|<0.1 mm, walk upstream from the contact while fill >= 0.5
    lane = zm < 0.1
    fz = fill[:, lane].mean(1)
    i0 = np.searchsorted(xm, XC); i = i0
    while i > 0 and fz[i - 1] >= 0.5: i -= 1
    men = XC - xm[i]
    # band centroids (distance from symmetry plane) behind (A, x in 6..12) and in front (B, x in -5..1)
    def cen(lo, hi):
        m = (xm > lo) & (xm < hi); Hs = H[m].sum(0)
        c = (Hs * zm).sum() / Hs.sum()
        cum = np.cumsum(Hs) / Hs.sum(); w10, w90 = zm[np.searchsorted(cum, 0.1)], zm[np.searchsorted(cum, 0.9)]
        wet = (Wt[m] > 0.5).mean(0); zw = zm[wet > 0.5]
        return c, w10, w90, (zw.min() if zw.size else np.nan), (zw.max() if zw.size else np.nan), Hs.max() / m.sum()
    A = cen(6, 12); B = cen(-5, 1)
    # edge waviness of outer band edge (H crosses 3 um, outermost) for x in -5..1 and 6..12
    def edge(lo, hi):
        m = np.where((xm > lo) & (xm < hi))[0]; e = []
        for ii in m:
            j = np.where(H[ii] > 3)[0]; e.append(zm[j.max()] if j.size else np.nan)
        e = np.array(e); e = e[np.isfinite(e)]
        if e.size < 8: return np.nan, np.nan
        s = e - e.mean(); P = np.abs(np.fft.rfft(s))**2; fq = np.fft.rfftfreq(s.size, om.BX)
        kk = 1 + np.argmax(P[1:]); return s.std() * 1e3, 1 / fq[kk]
    eA = edge(6, 12); eB = edge(-5, 1)
    # inner (lane-side) edge waviness
    rows.append((k, t, men, A, B, eA, eB))
    print(f"{k} t={t:4.2f} | meniscus {men:4.2f} mm | A(behind) centroid {A[0]:4.2f} mm, 10-90% z {A[1]:4.2f}-{A[2]:4.2f}, wet track z {A[3]:4.2f}-{A[4]:4.2f}, peak col {A[5]:5.1f} um"
          f" | B(front) centroid {B[0]:4.2f}, 10-90% {B[1]:4.2f}-{B[2]:4.2f}, wet {B[3]:4.2f}-{B[4]:4.2f}, peak {B[5]:5.1f} um"
          f" | outer edge waviness A rms {eA[0]:5.0f} um / lambda {eA[1]:4.2f} mm, B rms {eB[0]:5.0f} um / lambda {eB[1]:4.2f} mm")
