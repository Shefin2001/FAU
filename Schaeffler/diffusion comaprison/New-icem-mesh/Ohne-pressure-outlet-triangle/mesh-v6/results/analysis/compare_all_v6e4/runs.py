"""Run registry for the 7-run comparison (2026-12-09).
key: (label, case file, data glob, dt, geometry-cache name, track zone names, ball zone names)
"""
import os, re, glob
R = r"D:/FAU/Schaeffler/diffusion comaprison"
N = R + "/New-icem-mesh"
V6 = N + "/Ohne-pressure-outlet-triangle/mesh-v6/results"
V4 = N + "/Ohne-pressure-outlet-triangle/mesh-v4/results"
CACHE = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/344249983146/scratchpad/cache"
OLD = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/192594149942/scratchpad"
HERE = os.path.dirname(os.path.abspath(__file__))

RUNS = {
    "s2":   ("Sim2 success (poly+hexa)", N + "/Combined MESH Results/Simulation 2/Mesh-Interface-created-6.cas.h5",
             N + "/Combined MESH Results/Simulation 2/Mesh-Interface-created-6-*.dat.h5", 2.5e-4, "g_s2.npz",
             ["track", "gap-track"], ["ball", "gap-ball"]),
    "v6e4": ("mesh-v6 dt 1e-4", V6 + "/1e-4/Mesh5-3.cas.h5", V6 + "/1e-4/Mesh5-*.h5", 1e-4, "g_v6.npz", ["track"], ["ball"]),
    "v6e3": ("mesh-v6 dt 1e-3", V6 + "/1e-3/Mesh5-1.cas.h5", V6 + "/1e-3/Mesh5-1-*.dat.h5", 1e-3, "g_v6.npz", ["track"], ["ball"]),
    "v4e4": ("ICEM mesh-v4 dt 1e-4", V4 + "/1e-4/Mesh4-4.cas.h5", V4 + "/1e-4/Mesh4-4-*.dat.h5", 1e-4, "g_v4.npz", ["track"], ["ball"]),
    "v4e3": ("ICEM mesh-v4 dt 1e-3", V4 + "/1e-3/Mesh4-2.cas.h5", V4 + "/1e-3/Mesh4-2-*.dat.h5", 1e-3, "g_v4.npz", ["track"], ["ball"]),
    "icem": ("own ICEM mesh w/ inflation", N + "/02-11-2026/MESH-ICEM-WITH-INFLATION.cas.h5",
             N + "/02-11-2026/MESH-ICEM-WITH-INFLATION.dat.h5", None, "g_icem.npz", None, None),
    "k230": ("230k poly mesh", R + "/230000cells/230000cells.cas.h5", R + "/230000cells/230000cells.dat.h5", 1e-3,
             "g_k230.npz", None, None),
}
ORDER = ["s2", "v6e4", "v6e3", "v4e4", "v4e3", "icem", "k230"]
COLORS = {"s2": "#1f77b4", "v6e4": "#2ca02c", "v6e3": "#98df8a", "v4e4": "#ff7f0e", "v4e3": "#ffbb78", "icem": "#9467bd", "k230": "#7f7f7f"}


def datafiles(key):
    """sorted list of (time, path); time parsed from '-<t>.dat' in the name, else None."""
    out = []
    for f in glob.glob(RUNS[key][2]):
        if f.endswith(".cas.h5"): continue
        m = re.search(r"-(\d+\.\d+)\.dat", os.path.basename(f))
        out.append((float(m.group(1)) if m else None, f.replace("\\", "/")))
    return sorted(out, key=lambda p: (p[0] is None, p[0] or 0))


def geom(key):
    p = os.path.join(CACHE, RUNS[key][4])
    return p if os.path.exists(p) else os.path.join(OLD, RUNS[key][4])
