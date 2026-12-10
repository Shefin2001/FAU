"""Flattened geometry (Flattened/Mesh1/Flattened.tin), same API as geom.py (mm).
Read off the tin points (verified below):
  ball  FACE34: sphere R 9.525, centre lowered by DELTA = 1.68 um -> (3.54, 11.42532, 0)
  flat  (missing in the tin, bounded by EDGE41 / EDGE35 / EDGE42): the track groove offset by the 2 um film,
        cylinder axis // x, centre (y 18.15, z 0), radius 16.25 - 0.002 = 16.248  -> y = 1.902 at z = 0
        contact ellipse (sphere meets flat): a = 0.1789 mm along x, b = 0.2780 mm along z
  ball wall = max(sphere, flat); track and all planes unchanged from geom.py.
Use: import geom_flat; sys.modules['geom'] = geom_flat  BEFORE importing any design module."""
import numpy as np

R, CX = 9.525, 3.54
DELTA = 0.00168
YC = 11.427 - DELTA
RG, YGC, ZSH = 16.25, 18.15, 1.8
HF = 0.002                       # film on the flat patch
RF = RG - HF
XW, XIN, YST, ZMAX = -0.46, -6.0, 2.6, 4.0
CB = np.array([CX, YC, 0.0])


def ytrack(z):
    z = np.asarray(z, float)
    return np.where(z < ZSH, YGC - np.sqrt(np.maximum(RG * RG - z * z, 0)), 2.0)


def ysphere(x, z):
    return YC - np.sqrt(np.maximum(R * R - (np.asarray(x) - CX) ** 2 - np.asarray(z) ** 2, 0))


def yflat(z):
    z = np.asarray(z, float)
    return YGC - np.sqrt(np.maximum(RF * RF - z * z, 0))


def yball(x, z):
    return np.maximum(ysphere(x, z), yflat(z))


def p_ball(P):
    P = np.asarray(P, float)
    v = P - CB
    S = CB + v * (R / np.linalg.norm(v, axis=-1))[..., None]
    # flat patch: radial about the track axis to RF
    dy, dz = P[..., 1] - YGC, P[..., 2]
    rr = np.sqrt(dy * dy + dz * dz)
    F = P.copy(); F[..., 1] = YGC + dy * RF / rr; F[..., 2] = dz * RF / rr
    onflat = (yflat(F[..., 2]) >= ysphere(F[..., 0], F[..., 2])) & (F[..., 2] < ZSH)
    return np.where(onflat[..., None], F, S)


def p_track(P):
    P = np.array(P, float)
    z = P[..., 2]
    Q = P.copy()
    g = z < ZSH
    dy, dz = P[..., 1] - YGC, P[..., 2]
    rr = np.sqrt(dy * dy + dz * dz)
    Q[..., 1] = np.where(g, YGC + dy * RG / rr, 2.0)
    Q[..., 2] = np.where(g, dz * RG / rr, z)
    return Q


def p_plane(ax, val):
    def f(P):
        Q = np.array(P, float); Q[..., ax] = val; return Q
    return f


SURF = {"TRACK": p_track, "BALL": p_ball, "SYM-PLANE-YZ": p_plane(0, CX), "SYMMETRY-PLANE": p_plane(2, 0.0),
        "SIDE": p_plane(2, ZMAX), "BALL-FRONT-PERIODIC-FACE": p_plane(0, XW), "FRONT-TOP": p_plane(1, YST),
        "FRONT-INLET": p_plane(0, XIN)}


def project(P, surfs):
    surfs = list(surfs)
    if not surfs:
        return P
    if len(surfs) == 1:
        return SURF[surfs[0]](P)
    Q = np.array(P, float)
    for _ in range(60):
        for s in surfs:
            Q = SURF[s](Q)
    return Q


def crease_dist(P):
    P = np.asarray(P)
    d1 = np.hypot(np.abs(np.linalg.norm(P - CB, axis=-1) - R), P[..., 0] - XW)
    d2 = np.hypot(np.abs(np.linalg.norm(P - CB, axis=-1) - R), P[..., 2] - ZMAX)
    return np.minimum(d1, d2)


def ellipse(n=60):
    """sphere/flat intersection on the ball (x <= 3.54, z >= 0), mm."""
    from scipy.optimize import brentq
    z1 = brentq(lambda z: ysphere(CX, z) - yflat(z), 1e-6, 1.0)
    zs = z1 * np.sin(np.linspace(0, np.pi / 2, n))
    xs = np.array([CX - brentq(lambda d: ysphere(CX - d, z) - yflat(z), 0, 0.5) if z < z1 - 1e-12 else CX for z in zs])
    return np.c_[xs, yflat(zs), zs]


if __name__ == "__main__":
    pts = {"VERT11": (-0.46, 3.7620553562597, 4), "VERT12": (-0.46, 2.7809215246866, 0), "VERT10": (3.54, 2.7809215246866, 4),
           "VERT8": (3.54, 1.902, 0), "VERT19": (3.3611112703382, 1.902, 0), "VERT16": (3.54, 1.9043786754834, 0.27803110457944)}
    for k, (x, y, z) in pts.items():
        print("%-7s y_tin %.10f  y_model %.10f  diff %.2e mm" % (k, y, float(yball(x, z)), float(yball(x, z)) - y))
    E = ellipse(5); print("ellipse a = %.5f mm (x), b = %.5f mm (z)" % (CX - E[0, 0], E[-1, 2]))
