import h5py, numpy as np
R = r"D:/FAU/Schaeffler/diffusion comaprison/New-icem-mesh"
CAS = {"g_s2.npz": (R + "/Combined MESH Results/Simulation 2/Mesh-Interface-created-6.cas.h5", ["track", "gap-track"], ["ball", "gap-ball"]),
       "g_v4.npz": (R + "/Ohne-pressure-outlet-triangle/mesh-v4/results/1e-4/Mesh4-4.cas.h5", ["track"], ["ball"]),
       "g_v6.npz": (R + "/Ohne-pressure-outlet-triangle/mesh-v6/results/1e-3/Mesh5-1.cas.h5", ["track"], ["ball"])}
def wall(gn, wn):
    cas, tn, bn = CAS[gn]; names = tn if wn == "track" else bn
    m = h5py.File(cas, "r")["meshes/1"]; zt = m["faces/zoneTopology"]
    nm = zt["name"][()][0].decode().split(";"); lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64)
    return np.concatenate([np.arange(lo[i], hi[i]) for i, n in enumerate(nm) if n in names])
