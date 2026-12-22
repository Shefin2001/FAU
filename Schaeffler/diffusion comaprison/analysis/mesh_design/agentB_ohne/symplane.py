"""[OPUS] symmetry-plane (z = 0) grid of an emulated mesh: list of quads, layer lines, and the bend angle of the layer lines."""
import numpy as np
from collections import defaultdict
F = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def quads(t):
    X = np.load(f"_{t}_X.npy"); H = np.load(f"_{t}_H.npy"); on = np.abs(X[:, 2]) < 1e-9
    Q = np.concatenate([H[:, f][on[H[:, f]].all(1)] for f in F]); return X[:, :2], Q
def lines(t):
    P, Q = quads(t); hor = set(); ver = set()
    for q in Q:
        e = [(q[i], q[(i + 1) % 4]) for i in range(4)]; up = [abs(P[b][1]-P[a][1]) / (np.hypot(*(P[b]-P[a])) + 1e-30) for a, b in e]
        v = {0, 2} if up[0] + up[2] > up[1] + up[3] else {1, 3}
        for i, (a, b) in enumerate(e): (ver if i in v else hor).add((min(a, b), max(a, b)))
    return P, hor, ver
def bend(t, x0=-.2, x1=1.9):
    P, hor, ver = lines(t); nb = defaultdict(list)
    for a, b in hor: nb[a].append(b); nb[b].append(a)
    out = []
    for n, v in nb.items():
        if len(v) == 2 and x0 < P[n][0] < x1:
            a, b = sorted(v, key=lambda i: P[i][0]); u, w = P[n]-P[a], P[b]-P[n]; out.append((abs(np.degrees(np.arctan2(w[1], w[0]) - np.arctan2(u[1], u[0]))), *P[n]))
    return np.array(out)
if __name__ == "__main__":
    import sys
    for t in sys.argv[1:]:
        b = bend(t); i = b[:, 0].argmax(); s = np.sort(b[:, 0]); print(f"{t}: largest bend of a layer line {b[i,0]:.1f} deg at x {b[i,1]:.3f} y {b[i,2]:.3f}; bends > 5 deg: {(s>5).sum()}, > 2 deg: {(s>2).sum()}")
