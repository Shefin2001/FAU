"""[OPUS] First cell height on track / ball along the feed lane and beside the gap for emulated half meshes, plus Sim2 reference (8 um)."""
import sys, numpy as np
from colstack import gap_walls, HEX_FACES, HEX_OPP
E = r"D:/FAU/Schaeffler/diffusion comaprison/analysis/mesh_design/agentB_ohne/"
REG = [("inlet x-5..-1 z<.3", -5, -1, 0, .3), ("step x-.4..0", -.4, 0, 0, .3), ("x0..1", 0, 1, 0, .3), ("x1..1.54", 1, 1.54, 0, .3), ("x1.54..1.61", 1.54, 1.6135, 0, .3), ("side z1.93-2.6 x1.6-3.5", 1.62, 3.5, 1.93, 2.6), ("lane z.3-1.5 x0..1.5", 0, 1.5, .3, 1.5)]
for t in sys.argv[1:]:
    X = np.load(E + f"_{t}_X.npy"); H = np.load(E + f"_{t}_H.npy"); C = X[H].mean(1); FC = np.stack([X[H[:, list(f)]].mean(1) for f in HEX_FACES], 1)
    P = np.stack([FC[:, b] - FC[:, a] for a, b in HEX_OPP], 1); L = np.linalg.norm(P, axis=2); iy = np.argmax(np.abs(P[:, :, 1]) / L, 1); r = np.arange(len(H)); ly = L[r, iy] * 1e3
    fa = np.array([a for a, b in HEX_OPP])[iy]; fb = np.array([b for a, b in HEX_OPP])[iy]; y1, y2 = FC[r, fa], FC[r, fb]; lo = np.where((y1[:, 1] < y2[:, 1])[:, None], y1, y2); hi = np.where((y1[:, 1] < y2[:, 1])[:, None], y2, y1)
    yt = gap_walls(lo[:, 0], lo[:, 2])[0]; yb = gap_walls(hi[:, 0], hi[:, 2])[1]
    print(t, "| " + " | ".join(f"{n}: track {np.median(ly[(abs(lo[:,1]-yt)<4e-4)&m]):.1f} ball " + (f"{np.median(ly[(abs(hi[:,1]-yb)<4e-4)&m]):.1f}" if ((abs(hi[:,1]-yb)<4e-4)&m).any() else "-") for n, a, b, c, d in REG for m in [(C[:,0]>a)&(C[:,0]<b)&(C[:,2]>c)&(C[:,2]<d)]))
