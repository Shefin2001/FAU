"""Load the per-cell geometry/quality cache written by burst_diag.py (rebuild it by running burst_diag.py)."""
import os, numpy as np
CACHE = r"C:/Users/Shefin/AppData/Local/Temp/claude/s/618997753097/scratchpad/g_v7burst.npz"


def load_cache():
    if not os.path.exists(CACHE):
        raise SystemExit("cache missing: run  python burst_diag.py > burst_diag.txt  first")
    return dict(np.load(CACHE))
