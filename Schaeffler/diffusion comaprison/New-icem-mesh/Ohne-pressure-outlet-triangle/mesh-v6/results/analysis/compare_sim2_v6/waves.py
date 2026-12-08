"""Band outer-edge waviness at several column-thickness thresholds (20, 50 um) in the far bands (behind x 7.6-13, in front x -6..-0.5).
rms of the edge position z_edge(x) about its mean and the dominant wavelength."""
import numpy as np, os, glob, re
import oilmaps as om
D = os.path.dirname(os.path.abspath(__file__)); xm = 0.5 * (om.XE[1:] + om.XE[:-1]); zm = 0.5 * (om.ZE[1:] + om.ZE[:-1])
def edge(H, lo, hi, thr):
    idx = np.where((xm > lo) & (xm < hi))[0]; e = []
    for i in idx:
        j = np.where(H[i] > thr)[0]; e.append(zm[j.max()] if j.size else np.nan)
    e = np.array(e); ok = np.isfinite(e); e = e[ok]
    if e.size < 10: return np.nan, np.nan, np.nan
    s = e - e.mean(); P = np.abs(np.fft.rfft(s)) ** 2; f = np.fft.rfftfreq(s.size, om.BX); k = 1 + np.argmax(P[1:])
    return e.mean(), s.std() * 1e3, 1 / f[k]
for f in sorted(glob.glob(os.path.join(D, "map_*.npz"))):
    k, t = re.search(r"map_(\w\w)_([\d.]+)\.npz", f).groups(); H = np.load(f)["GH"]
    out = []
    for thr in (20, 50):
        for nm, lo, hi in (("behind", 7.6, 13.0), ("front", -6.0, -0.5)):
            m, r, lam = edge(H, lo, hi, thr); out.append(f"{nm}@{thr}um: z {m:4.2f} rms {r:4.0f} um lam {lam:4.2f}")
    print(f"{k} t={float(t):4.2f} | " + " | ".join(out))
