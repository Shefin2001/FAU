"""[OPUS] Direction-aware refinement comparison against Sim2, cell by cell, over the whole half domain.
For every emulated cell (design module) and for the Sim2 cell that contains its centroid, the cell extent along x, y
and z is the max-min of its face centroids (same estimator for hex and poly). A v8/v7 cell 'misses refinement' in a
direction when its extent there is > 1.1 x Sim2's. Regions: by place (feed lane, gap box, flank/air, inlet strip) and
by wall distance (wall cell layer / near wall / bulk).
usage: python dir_compare.py design_v10 [design_v9 ...]"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_refine import emulate, locate, HERE
F = np.load(os.path.join(HERE, 'sim2_faces.npz')); FI, Gf = F['FI'], F['G']
def sim2_ext(idx):
    fi = FI[idx]; m = fi >= 0; g = Gf[np.where(m, fi, 0)]
    hi = np.where(m[..., None], g, -np.inf).max(1); lo = np.where(m[..., None], g, np.inf).min(1)
    return hi - lo                                                    # (n,3) mm
HF = [(0,3,7,4),(1,2,6,5),(0,1,5,4),(3,2,6,7),(0,1,2,3),(4,5,6,7)]
def walls(c):
    x, y, z = c.T; zz = np.minimum(z, 1.8)
    yt = np.where(z <= 1.8, 18.15 - np.sqrt(16.25**2 - zz**2), 2.0)
    dball = np.sqrt((x-3.54)**2 + (y-11.427)**2 + z**2) - 9.525
    return np.minimum(y - yt, np.abs(dball))                           # mm to nearest wall (track or ball)
def run(mod):
    X, H, tag, S = emulate(mod); P = X[H]; c = P.mean(1)
    fc = np.stack([P[:, list(f)].mean(1) for f in HF], 1); e8 = fc.max(1) - fc.min(1)
    idx, miss, VS = locate(c); es = sim2_ext(idx); ok = miss < 1e-3
    r = e8 / np.maximum(es, 1e-9); dw = walls(c)
    place = np.select([c[:, 0] < -0.46, (c[:, 0] >= 1.6135) & (c[:, 2] <= 1.9265), c[:, 2] <= 1.9265],
                      ['inlet strip x<-0.46', 'Sim2 gap box', 'feed lane x-0.46..1.61'], 'flank/air z>1.93')
    band = np.select([dw < 0.012, dw < 0.1], ['wall cell (<12 um)', 'near wall (12-100 um)'], 'bulk (>100 um)')
    print(f"\n######## {mod}: {len(H)} half cells, located in Sim2 {ok.mean()*100:.1f}%")
    print(f"{'place':26s} {'band':24s} {'cells':>7s} | {'coarser x':>10s} {'coarser y':>10s} {'coarser z':>10s} | worst x / y / z (v/Sim2)  | median ext v vs Sim2 x, y, z (um)")
    rows = []
    for pl in ['inlet strip x<-0.46', 'feed lane x-0.46..1.61', 'Sim2 gap box', 'flank/air z>1.93']:
        for bd in ['wall cell (<12 um)', 'near wall (12-100 um)', 'bulk (>100 um)']:
            m = ok & (place == pl) & (band == bd)
            if m.sum() < 20: continue
            f = [(r[m, k] > 1.1).mean()*100 for k in range(3)]; w = [r[m, k].max() for k in range(3)]
            med = [f"{np.median(e8[m,k])*1e3:.1f}/{np.median(es[m,k])*1e3:.1f}" for k in range(3)]
            print(f"{pl:26s} {bd:24s} {m.sum():7d} | {f[0]:9.1f}% {f[1]:9.1f}% {f[2]:9.1f}% | {w[0]:5.1f} {w[1]:5.1f} {w[2]:5.1f}       | {'  '.join(med)}")
    np.savez(os.path.join(HERE, f'dir_{mod}.npz'), c=c, e8=e8, es=es, ok=ok, dw=dw, place=place, band=band)
for mod in sys.argv[1:]: run(mod)
