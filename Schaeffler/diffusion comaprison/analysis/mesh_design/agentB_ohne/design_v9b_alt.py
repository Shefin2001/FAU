"""ALTERNATIVE mesh-v7b (not the packaged one): design_v9 rules outside the box, but every column of the contact box (x >= 1.54, z <= 1.8; lattice i <= 3, j <= 4) keeps its mesh-v6 laws, so all 93,990 box cells are identical to v6. Cost: centre lane x 0.5-1.54 only 12-13 um (Sim2 8), flank z 1.8-2.5 at x 1.54-2.4 10-14 um (Sim2 8). usage: python design_v9b_alt.py"""
import sys, json, numpy as np
import design_v4 as D, design_v6 as D6, design_v7 as D7, sweep_v8 as W8, strip2 as T
import design_v9 as D9                     # applies v7 rules to D7 on import
S = W8.setup(W8.CFG["G4"]); print("U", S["U"], "W", S["W"], "iw", S["iw"], "NJ", S["NJ"])
def fk_v6(S, V):
    D7.HCAP = 0.02; D7.column_laws = D9._orig
    try: return D9.make_FK(S, V)
    finally: D7.HCAP = D9.CAP; D7.column_laws = D9.column_laws
def make_FK_B(S, V):
    FK = D9.make_FK(S, V); F6 = fk_v6(S, V)
    IB = [i for i, u in enumerate(S["U"]) if u <= 2.0 + 1e-9]; JB = [j for j, w in enumerate(S["W"]) if w <= 1.8 + 1e-9]
    for key in list(FK):
        if key[0] in IB and key[1] in JB: FK[key] = F6[key]
    return FK
def mesh_B(S, V):
    FK = make_FK_B(S, V); L = D.Lattice(V, S["alive"], S["FU"], S["FW"], FK, S["face_surf"]).build()
    X, H, tag = L.assemble(); return X, H, tag, L, FK
D7.make_FK = make_FK_B; D7.mesh = mesh_B; D.mesh = mesh_B
res, aux = T.evaluate(S, "B9b"); V, X, H, an, eq, q, vn = aux
print(json.dumps(res), flush=True); np.save("_v9b_X.npy", X); np.save("_v9b_H.npy", H)
D.DB.report(X, H, D.mesh(S, V)[2], S, "B9b", out="emulator_report_v9b.json")
