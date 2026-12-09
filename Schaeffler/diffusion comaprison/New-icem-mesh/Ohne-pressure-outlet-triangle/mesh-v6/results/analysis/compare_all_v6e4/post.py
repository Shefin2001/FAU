"""Post-processing of hist_*.csv + cached maps:
 - high-pass band-edge waviness (wavelengths < 1.5 mm) of the track bands at 20 um column (behind / in front)
 - ball-flank wet-edge high-pass waviness
 - window averages: early (t<=0.3), mid (0.3<t<0.6), late (t>=0.6), after two cycles (t>=0.76)
usage: python post.py > post.txt ; writes hist2_<key>.csv"""
import numpy as np, pandas as pd, os, glob
from runs import ORDER, CACHE, HERE
import history as hs
xm, zm, BX = hs.xm, hs.zm, hs.BX


def hp_edge(H, lo, hi, thr, lam=1.5):
    idx = np.where((xm > lo) & (xm < hi))[0]; e = np.full(idx.size, np.nan)
    for n, i in enumerate(idx):
        j = np.where(H[i] > thr)[0]
        if j.size: e[n] = zm[j.max()]
    ok = np.isfinite(e)
    if ok.sum() < 0.8 * e.size: return np.nan, np.nan, np.nan
    e = np.interp(np.arange(e.size), np.where(ok)[0], e[ok])
    s = e - np.polyval(np.polyfit(np.arange(e.size), e, 1), np.arange(e.size))
    F = np.fft.rfft(s); f = np.fft.rfftfreq(s.size, BX); F[f < 1 / lam] = 0
    r = np.fft.irfft(F, s.size); P = np.abs(F) ** 2
    k = np.argmax(P) if P.max() > 0 else 0
    return r.std() * 1e3, (np.percentile(r, 98) - np.percentile(r, 2)) * 1e3, (1 / f[k] if f[k] > 0 else np.nan)


fl = (xm > 1.5) & (xm < 5.5); fz = (zm > 0.8) & (zm < 3.0)
out = {}
for k in ORDER:
    d = pd.read_csv(os.path.join(HERE, f"hist_{k}.csv"))
    add = []
    for t in d["t"]:
        f = os.path.join(CACHE, "maps", f"{k}_{t:.3f}.npz")
        M = np.load(f); H = M["GH"]; Wb = M["GWb"]
        r = {}
        for nm, lo, hi in (("B", 7.6, 13.0), ("F", -6.0, -0.5)):
            r["hp20" + nm], r["hpp20" + nm], r["hl20" + nm] = hp_edge(H, lo, hi, 20)
        # ball flank wet edge (a>0.5) high-pass
        W = Wb[np.ix_(fl, fz)]; e = np.full(W.shape[0], np.nan)
        for i in range(W.shape[0]):
            j = np.where(W[i] > 0.5)[0]
            if j.size: e[i] = zm[fz][j.max()]
        ok = np.isfinite(e)
        if ok.sum() > 0.8 * e.size:
            e = np.interp(np.arange(e.size), np.where(ok)[0], e[ok]); s = e - np.polyval(np.polyfit(np.arange(e.size), e, 1), np.arange(e.size))
            F = np.fft.rfft(s); ff = np.fft.rfftfreq(s.size, BX); F[ff < 1 / 1.0] = 0; r["hpBall"] = np.fft.irfft(F, s.size).std() * 1e3
        else:
            r["hpBall"] = np.nan
        add.append(r)
    d = pd.concat([d, pd.DataFrame(add)], axis=1); d.to_csv(os.path.join(HERE, f"hist2_{k}.csv"), index=False); out[k] = d

COLS = ["oil", "D_contact", "A95_contact", "D_inlet", "A95_inlet", "D_outlet", "A95_outlet", "D_core", "D_zstrip", "D_meniscus",
        "Co50_contact", "Co99_contact", "Co50_meniscus", "men", "menD", "menW", "hp20B", "hpp20B", "hp20F", "hpp20F", "e20B", "cenA", "cenB",
        "ballFr", "hpBall", "ballEdge", "smear"]
pd.set_option("display.width", 400); pd.set_option("display.max_columns", 60)
for nm, lo, hi in (("early t<=0.3", 0, 0.3), ("mid 0.3<t<0.6", 0.3001, 0.5999), ("late t>=0.6", 0.6, 9), ("2 cycles t>=0.76", 0.76, 9)):
    rows = {}
    for k, d in out.items():
        m = (d["t"] >= lo) & (d["t"] <= hi)
        if m.sum(): rows[k] = d.loc[m, [c for c in COLS if c in d]].mean()
    print(f"\n### window {nm} (means)"); print(pd.DataFrame(rows).round(4).to_string())
