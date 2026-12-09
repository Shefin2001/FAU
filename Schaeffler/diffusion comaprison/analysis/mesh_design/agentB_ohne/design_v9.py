"""mesh-v7 candidate (B9) = mesh-v6 (B8) with ONE change: the first cell on TRACK and BALL is capped at 8 um
instead of 20 um (realised first cell min(H/12, 8 um)), i.e. Sim2's 8 um wall layer outside the gap box.
Blocking, vertices, associations, in-plane edges, 12 layers (7 below SHEET, 5 above) unchanged.
usage: python design_v9.py [cap_mm]   (default 0.008)"""
import json, sys, numpy as np
import design_v4 as D, design_v7 as D7, sweep_v8 as W8
CAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.008
D7.HCAP = CAP
setup = lambda: W8.setup(W8.CFG["G4"])
if __name__ == "__main__":
    import strip2 as T
    D.mesh = D7.mesh; S = setup()
    res, aux = T.evaluate(S, f"B9 cap {CAP*1000:.0f} um"); V, X, H, an, eq, q, vn = aux
    print(json.dumps(res), flush=True)
    tag = f"{CAP*1000:.0f}um"
    np.save(f"_v9_{tag}_X.npy", X); np.save(f"_v9_{tag}_H.npy", H)
    D.DB.report(X, H, D.mesh(S, V)[2], S, f"mesh-v7 candidate (first cell {CAP*1000:.0f} um)", out=f"emulator_report_v9_{tag}.json")
