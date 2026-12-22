"""[OPUS] scan: first cell at the step column (TS), at the inlet buffer column (TI) and at the side buffer column (TZ), um. 'copy' = v9."""
import os, sys, json, numpy as np
os.environ["V11_BUF"] = "copy"; os.environ["V11_TSTEP"] = "0.008"
import design_v11 as V
D, D6, D7 = V.D, V.D6, V.D7
base = V.make_FK
CFG = {}
def make_FK(S, VV):
    V.T_STEP = CFG["TS"] / 1e3; FK = base(S, VV); n0, n1 = D.NKC
    for i, j, key in [(V.IBUF, j, "TI") for j in range(V.JBUF + 1)] + [(i, V.JBUF, "TZ") for i in range(V.IBUF)]:
        t = CFG[key]; t = t[j] if isinstance(t, tuple) else t
        if t == "copy": continue
        if i == V.IBUF and j == V.JBUF and CFG["TZ"] == "copy": continue
        L = [np.linalg.norm(VV[i, j, k + 1] - VV[i, j, k]) for k in range(2)]; H = L[0] + L[1]; h = min(t / 1e3, .082 * H)
        c, f0, f1, hs = D7._fit(L, h, h, n0, n1, lambda a, b: np.geomspace(min(a, b) * .5, max(L[0] / n0, L[1] / n1) * 3, 200)); FK[(i, j, 0)], FK[(i, j, 1)] = f0, f1
    return FK
V.make_FK = make_FK
def build(cfg):
    CFG.update(cfg); D.mesh = V.mesh; S = V.setup(); D.vertices = V.vertices; VV = V.vertices(S); X, H, tag, L, FK = V.mesh(S, VV); return S, VV, X, H, tag, FK
if __name__ == "__main__":
    import ast
    for ts, ti, tz in ast.literal_eval(sys.argv[1]):
        S, VV, X, H, tag, FK = build(dict(TS=ts, TI=ti, TZ=tz)); o = V.outside_mask(X, H); m, (q, an, eq, dr) = V.metrics(X, H, o); C = X[H].mean(1)
        a = np.where(o, an, 180); w = a.argmin(); g = np.where(o, q["vc"], 0); v = g.argmax(); ring = o & (C[:, 0] > 1.54) & (C[:, 2] < 2.0)
        film = o & (C[:, 1] < 2.6)
        tn = str(ti).replace(" ", "").replace("'", "").replace("(", "").replace(")", "").replace(",", "-").replace("copy", "c"); print(f"TS{ts} TI{ti} TZ{tz}: ang {m['ang_min']:.1f} @({C[w][0]:.2f},{C[w][1]:.2f},{C[w][2]:.2f}) <60: {(a<60).sum()} <75: {(a<75).sum()} | VC {m['vc_max']:.2f} @({C[v][0]:.2f},{C[v][1]:.2f},{C[v][2]:.2f}) >3: {(g>3).sum()} | AR {m['ar_max']:.0f} OQ {m['oq_min']:.3f} | film VC {g[film].max():.2f}, ring ang {an[ring].min():.1f}", flush=True)
        np.save(f"_s_{ts}_{tn}_{tz}_X.npy", X); np.save(f"_s_{ts}_{tn}_{tz}_H.npy", H)
