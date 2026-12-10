"""Flattened/Mesh1 = mesh-v7 (B9) blocking, node counts, laws and wall-cell rules re-evaluated on the flattened
geometry (geom_flat: ball lowered 1.68 um, 2 um flat contact patch 0.179 x 0.278 mm).
Nothing in the design is changed; only the geometry module is swapped before the design modules are imported.
usage: python design_flat1.py   (emulator check; writes V_flat1.npy, _flat1_X.npy, _flat1_H.npy, emulator_report_flat1.json)"""
import sys, json, numpy as np
import geom_flat
sys.modules["geom"] = geom_flat
import design_v4 as D, design_v9 as D9          # noqa: E402  (design_v9 applies the v7 rules on import)

setup = D9.setup; make_FK = D9.make_FK; mesh = D9.mesh

if __name__ == "__main__":
    import strip2 as T
    D.mesh = mesh; S = setup()
    V = D.vertices(S)
    V7 = np.load("V_v8.npy")
    d = np.abs(V - V7); print("vertex shift vs v7 [um]: max %.3f" % (1e3 * np.nanmax(d)), flush=True)
    res, aux = T.evaluate(S, "FLAT1"); V, X, H, an, eq, q, vn = aux
    np.save("V_flat1.npy", V); np.save("_flat1_X.npy", X); np.save("_flat1_H.npy", H)
    print(json.dumps(res), flush=True)
    D.DB.report(X, H, D.mesh(S, V)[2], S, "Flattened Mesh1 (v7 rules)", out="emulator_report_flat1.json")
