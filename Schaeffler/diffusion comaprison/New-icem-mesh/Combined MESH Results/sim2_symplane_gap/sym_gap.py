"""[OPUS] Sim2: oil volume fraction in the gap-hexa cells of the first z-row (next to the symmetry plane z = 0).
Cells are mapped to the structured gap grid (180 x 102 x 10), so the plot shows x along the track and the 10 layers
across the gap (bottom = track, top = ball) at each saved time, plus the share of mixed cells (0.1 < alpha < 0.9).
usage: python sym_gap.py"""
import h5py, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
SP = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad"
D = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh/Combined MESH Results/Simulation 2/"
d = dict(np.load(f"{SP}/hx_s2.npz", allow_pickle=True)); c = d["cell"]; C = d["C"]
G = np.load(f"{SP}/gapgrid.npy")                       # (181, 103, 11, 3) nodes, mm
Gc = 0.125 * sum(G[i:i + 180, j:j + 102, k:k + 10] for i in (0, 1) for j in (0, 1) for k in (0, 1))  # cell centres
dist, idx = cKDTree(C).query(Gc.reshape(-1, 3)); idx = idx.reshape(180, 102, 10)
print("max centre mismatch (um):", 1e3 * dist.max())
J = 0                                                  # first z-row (symmetry plane)
xe = G[:, J, 0, 0]                                     # x of node lines on the track
times = ["0.500000", "0.600000", "0.700000", "0.800000", "0.900000", "1.000000"]
regs = [(1.6135, 2.6, "inlet wedge"), (2.6, 3.4, "inlet gap"), (3.4, 3.7, "contact"), (3.7, 5.4665, "outlet")]
fig, ax = plt.subplots(len(times), 1, figsize=(13, 1.9 * len(times)), sharex=True)
for a_, t in zip(ax, times):
    al = h5py.File(D + f"Mesh-Interface-created-6-{t}.dat.h5", "r")["results/1/phase-2/cells/SV_VOF/1"][()][c]
    A = al[idx[:, J, :]].astype(float)                 # (180, 10)
    pm = a_.pcolormesh(xe, np.arange(11), A.T, cmap="jet", vmin=0, vmax=1, shading="flat")
    xc = 0.5 * (xe[1:] + xe[:-1]); mix = (A > 0.1) & (A < 0.9)
    for lo_, hi_, nm in regs:
        m = (xc >= lo_) & (xc < hi_)
        a_.text((lo_ + hi_) / 2, 10.3, f"{nm}: {100 * mix[m].mean():.0f}% mixed", ha="center", fontsize=7)
    a_.axvline(3.54, color="w", lw=0.6, ls="--"); a_.set_ylim(0, 11.5); a_.set_ylabel(f"t {float(t):.1f} s\nlayer")
ax[-1].set_xlabel("x (mm)  (contact at 3.54, flow from left to right)")
fig.colorbar(pm, ax=ax, label="oil volume fraction", shrink=0.6)
fig.suptitle("Simulation 2, gap hexa, first cell row at the symmetry plane: 10 layers track (0) -> ball (10)", fontsize=10)
fig.savefig("sim2_symplane_gap.png", dpi=130, bbox_inches="tight"); print("saved")
