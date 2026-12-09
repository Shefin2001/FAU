import h5py, numpy as np


def wall(cas, names):
    """face indices (0-based) of the named face zones"""
    m = h5py.File(cas, "r")["meshes/1"]; zt = m["faces/zoneTopology"]
    nm = zt["name"][()][0].decode().split(";"); lo = zt["minId"][()].astype(np.int64) - 1; hi = zt["maxId"][()].astype(np.int64)
    return np.concatenate([np.arange(lo[i], hi[i]) for i, n in enumerate(nm) if n in names])
