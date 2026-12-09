"""Diagnose the 'explosion' snapshot of mesh-v6 dt 1e-4 (Mesh5-4-0.980000-explosion) against the last good
snapshot (Mesh5-4-0.960000). Prints: settings differences vs Mesh5-3, data-header times, field extremes and where
they sit (region labels from the cached v6 geometry), and the worst cells.
usage: python explosion_diag.py > explosion_diag.txt"""
import h5py, re, numpy as np
import sys, io; _o = sys.stdout; sys.stdout = io.StringIO()
from settings import entries
sys.stdout = _o
from runs import V6, OLD

EXP = V6 + "/1e-4/explosion/Mesh5-4-0.980000-explosion"
GOOD = V6 + "/1e-4/Mesh5-4-0.960000.dat.h5"
G = np.load(OLD + "/g_v6.npz")
xc, vol = G["xc"] * 1e3, G["vol"]; hg, dT, dB = G["h_gap"] * 1e6, G["d_track"] * 1e6, G["d_ball"] * 1e6  # mm, um
N = len(vol)

# ---------- settings ----------
a, b = entries(V6 + "/1e-4/Mesh5-3.cas.h5"), entries(EXP + ".cas.h5")
print("# settings that differ: Mesh5-3 (good run) -> explosion case")
for n in sorted(set(a) | set(b)):
    if a.get(n) != b.get(n):
        print(f"  {n:50s} {str(a.get(n))[:60]:60s} -> {str(b.get(n))[:60]}")

# ---------- header ----------
def header(p):
    f = h5py.File(p, "r")
    s = f["settings/Rampant Variables"][()] if "settings/Rampant Variables" in f else b""
    if not isinstance(s, (bytes, str)): s = s[0]
    s = s.decode("latin1") if isinstance(s, bytes) else str(s)
    out = {}
    for k in ("flow-time", "time-step", "physical-time-step", "number-of-time-steps", "iteration"):
        m = re.search(r"\(" + re.escape(k) + r" ([^()\s]+)\)", s)
        if m: out[k] = m.group(1)
    return out

print("\n# data headers")
print("  good 0.96:", header(GOOD))
print("  explosion:", header(EXP + ".dat.h5"))

# ---------- fields ----------
def load(p):
    r = h5py.File(p, "r")["results/1"]
    g = lambda ph, q: r[f"{ph}/cells/{q}/1"][()] if f"{ph}/cells/{q}/1" in r else None
    F = {q: g("phase-1", q) for q in ("SV_P", "SV_U", "SV_V", "SV_W", "SV_DENSITY", "SV_MU_LAM")}
    F["VOF"] = g("phase-2", "SV_VOF")
    return F

def region(i):
    x, y, z = xc[i]
    if hg[i] < 5: r = "contact h<5um"
    elif hg[i] < 20: r = "gap h<20um"
    elif hg[i] < 100: r = "wedge h<100um"
    else: r = "open"
    side = "inlet" if x < 3.54 else "outlet"
    return f"x={x:7.3f} y={y:6.3f} z={z:6.3f} h={hg[i]:8.2f}um dTrack={dT[i]:7.2f}um dBall={dB[i]:7.2f}um vol={vol[i]:.2e} [{r}, {side}]"

for name, p in (("GOOD 0.96", GOOD), ("EXPLOSION 0.98", EXP + ".dat.h5")):
    F = load(p)
    if len(F["SV_P"]) != N: print(name, "cell count", len(F["SV_P"]), "!= geometry", N); continue
    U = np.sqrt(F["SV_U"] ** 2 + F["SV_V"] ** 2 + F["SV_W"] ** 2)
    a = F["VOF"]
    print(f"\n# {name}")
    print(f"  |U| max {U.max():.4g} m/s, p99.99 {np.percentile(U, 99.99):.4g}, median {np.median(U):.4g}; cells |U|>1: {(U>1).sum()}, >10: {(U>10).sum()}, >100: {(U>100).sum()}")
    print(f"  p min {F['SV_P'].min():.4g} Pa, max {F['SV_P'].max():.4g} Pa; NaN p: {np.isnan(F['SV_P']).sum()}, NaN U: {np.isnan(U).sum()}")
    print(f"  VOF min {np.nanmin(a):.4g} max {np.nanmax(a):.4g}; cells <-1e-6: {(a<-1e-6).sum()}, >1+1e-6: {(a>1+1e-6).sum()}; oil volume {np.sum(a*vol):.5g}")
    print(f"  density min {F['SV_DENSITY'].min():.4g} max {F['SV_DENSITY'].max():.4g}")
    print("  worst |U| cells:")
    for i in np.argsort(U)[::-1][:12]:
        print(f"    |U|={U[i]:10.4g} p={F['SV_P'][i]:11.4g} a={a[i]:.3f} " + region(i))
    print("  extreme p cells:")
    for i in list(np.argsort(F["SV_P"])[:5]) + list(np.argsort(F["SV_P"])[::-1][:5]):
        print(f"    p={F['SV_P'][i]:11.4g} |U|={U[i]:9.4g} a={a[i]:.3f} " + region(i))
    bad = U > 1
    if bad.any():
        xs = xc[bad]
        print(f"  cells |U|>1: x {xs[:,0].min():.3f}..{xs[:,0].max():.3f}, y {xs[:,1].min():.3f}..{xs[:,1].max():.3f}, z {xs[:,2].min():.3f}..{xs[:,2].max():.3f}; mean VOF {a[bad].mean():.3f}; mean h {hg[bad].mean():.1f}um")
    np.save(OLD + f"/expl_U_{name.split()[0]}.npy", U)

    P = np.abs(F["SV_P"])
    hot = P > 1e7
    print(f"  cells |p|>1e7 Pa: {hot.sum()}" + (f"; x {xc[hot,0].min():.3f}..{xc[hot,0].max():.3f} mm, y {xc[hot,1].min():.3f}..{xc[hot,1].max():.3f}, z {xc[hot,2].min():.3f}..{xc[hot,2].max():.3f}, h {hg[hot].min():.1f}..{hg[hot].max():.1f} um, VOF mean {a[hot].mean():.2f}" if hot.any() else ""))
    for lo, hi in ((0, 5), (5, 20), (20, 100), (100, 1e9)):
        m = (hg >= lo) & (hg < hi)
        print(f"   h {lo:>4}-{hi:<10g}um: cells {m.sum():7d}  |p| p99 {np.percentile(P[m],99):10.3g}  max {P[m].max():10.3g}  |U|=0.5 (at limit): {(U[m]>=0.4999).sum():6d}  mean VOF {np.average(a[m],weights=vol[m]):.3f}")
    print(f"  cells at velocity limit (|U|>=0.4999): {(U>=0.4999).sum()}  of {N}")