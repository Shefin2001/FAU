"""[OPUS] v11 candidates: (1) no layer kink at the box: ring keeps the box fractions, the 16 -> 8 um change is spread from x 1.54 to
an extra lattice line at XT; (2) x size grows 25 -> DX and then stays DX to the front inlet.
usage: python scan_v13.py XT DX TAG      (mm, um)"""
import os, sys, json, numpy as np
XT, DX, TAG = float(sys.argv[1]), float(sys.argv[2]) / 1e3, sys.argv[3]
os.environ["V11_BUF"] = "copy"; os.environ["V11_TSTEP"] = "0.008"; os.environ["V11_UEXTRA"] = str(3.54 - XT)
import design_v11 as V
D, D7 = V.D, V.D7
def ramp(L, s1, s2, r=1.08):
    """cells growing s1 -> s2 at ratio r, then constant; returns fractions, n, last size"""
    d = [s1]
    while sum(d) < L: d.append(min(d[-1] * r, s2))
    d = np.array(d); 
    if len(d) > 1 and sum(d) - L > d[-1] / 2: d = d[:-1]
    d *= L / d.sum(); return np.r_[0, np.cumsum(d)] / L, len(d), d[-1]
V.UCFG = {2: (0.0245, 0.0245)}
_setup = V.setup
def setup():
    S = _setup(); U = S["U"]; last = 0.0245
    for s in range(3, len(S["nU"])):
        if s == S["iw"] - 1: S["FU"][s] = np.linspace(0, 1, 4); S["nU"][s] = 3; continue      # step block: 3 equal cells as before
        f, n, e = ramp(U[s + 1] - U[s], min(last * 1.08, DX), DX); S["FU"][s] = f; S["nU"][s] = n; last = e
    return S
V.setup = setup
if __name__ == "__main__":
    D.mesh = V.mesh; S = V.setup(); D.vertices = V.vertices; VV = V.vertices(S); X, H, tag, L, FK = V.mesh(S, VV)
    np.save(f"_{TAG}_X.npy", X); np.save(f"_{TAG}_H.npy", H); np.save(f"V_{TAG}.npy", VV)
    o = V.outside_mask(X, H); m, (q, an, eq, dr) = V.metrics(X, H, o)
    m.update(full=2 * len(H), lt60=int((an[o] < 60).sum()), lt75=int((an[o] < 75).sum()), vc3=int((q["vc"][o] > 3).sum()), nU=[int(n) for n in S["nU"]])
    json.dump(m, open(f"_{TAG}.json", "w")); print(TAG, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()})
