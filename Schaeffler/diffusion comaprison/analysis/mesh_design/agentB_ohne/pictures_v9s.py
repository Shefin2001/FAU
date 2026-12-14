"""Side-by-side mesh pictures: mesh-v7 | 1/2-count | 1/4-count (emulated, same blocking).
One mesh is built at a time and only the boundary faces needed for the views are kept (memory)."""
import gc, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import design_v9s as M, design_v4 as D, design_v9 as V9
from pictures import boundary_faces, classify_q

OUT = "../../../New-icem-mesh/Ohne-pressure-outlet-triangle/mesh-v7-sensitivity/pictures/"
CASES = [("mesh-v7", dict(r=1.0, nk=(7, 5), core=None, m_wall=3, ring=False)),
         ("1/2 count", json.load(open("v9s_half_params.json"))),
         ("1/4 count", json.load(open("v9s_quarter_C_params.json")))]
KEEP = ("TRACK", "SYMMETRY-PLANE (z = 0)")
FACES = {}
for name, P in CASES:
    M.RING_LAYER_SCALE = P.get("ring", False); M.JUNCTION = P.get("junction", False)
    S = M.configure(P["r"], tuple(P["nk"]), P["core"], m_wall=P.get("m_wall", 2)); D.mesh = V9.mesh
    V = D.vertices(S); X, H, tag, L, FK = D.mesh(S, V)
    quads, cells, q = boundary_faces(X, H); Pq = X[quads]; fam = classify_q(Pq)
    FACES[name] = {k: Pq[fam == k] for k in KEEP}; FACES[name]["n"] = 2 * len(H)
    print(name, 2 * len(H), {k: len(v) for k, v in FACES[name].items() if k != "n"}, flush=True)
    del X, H, tag, L, FK, quads, cells, q, Pq, fam; gc.collect()

VIEWS = [("track_full", "TRACK", 0, 2, None, True, "Track surface, top view (x-z), whole half model"),
         ("track_contact", "TRACK", 0, 2, ((2.4, 3.54), (0, 0.9)), True, "Track, contact and meniscus zone (x-z)"),
         ("side_wedge", "SYMMETRY-PLANE (z = 0)", 0, 1, ((1.0, 3.54), (1.895, 2.15)), False, "Symmetry plane z = 0: inlet wedge (y stretched)"),
         ("side_contact", "SYMMETRY-PLANE (z = 0)", 0, 1, ((3.2, 3.54), (1.8995, 1.9075)), False, "Symmetry plane z = 0: contact gap (y stretched ~40x)"),
         ("side_full", "SYMMETRY-PLANE (z = 0)", 0, 1, ((-6, 3.54), (1.88, 3.8)), True, "Symmetry plane z = 0: whole side view")]
for fn, fam, a, b, lim, eqa, title in VIEWS:
    fig, axs = plt.subplots(1, 3, figsize=(19, 6.2), sharex=True, sharey=True)
    for ax, (name, _) in zip(axs, CASES):
        P = FACES[name][fam]
        if lim:                                                      # draw only faces near the window
            c = P.mean(1); m = (c[:, a] > lim[0][0] - 0.3) & (c[:, a] < lim[0][1] + 0.3) & (c[:, b] > lim[1][0] - 0.5) & (c[:, b] < lim[1][1] + 0.5)
            P = P[m]
        ax.add_collection(PolyCollection(P[:, :, [a, b]], facecolors="white", edgecolors="#1f2328", linewidths=0.18))
        ax.autoscale()
        if lim: ax.set_xlim(lim[0]); ax.set_ylim(lim[1])
        ax.set_aspect("equal" if eqa else "auto")
        ax.set_title("%s  (%s cells mirrored)" % (name, format(FACES[name]["n"], ",")), loc="left", fontsize=11)
        ax.set_xlabel("xyz"[a] + " [mm]")
    axs[0].set_ylabel("xyz"[b] + " [mm]")
    fig.suptitle(title, x=0.01, ha="left", fontsize=13)
    fig.tight_layout(); fig.savefig(OUT + fn + ".png", dpi=130); plt.close(fig)
    print("wrote", fn, flush=True)
