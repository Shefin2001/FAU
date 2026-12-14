"""ICEM replay + checkpoint counts for the mesh-v7 sensitivity meshes (half / quarter), from design_v9s.
usage: python make_rpl_v9s.py half|quarter OUTDIR
Reuses make_rpl_v9.main (same verified ICEM commands) with the coarse configuration; renames B9 -> B9H / B9Q."""
import sys, os, json, shutil, types, numpy as np
import design_v9s as M, design_v4 as D, design_v7 as D7
import make_rpl_v9 as R

nm, out = sys.argv[1], sys.argv[2]
sfx = sys.argv[3] if len(sys.argv) > 3 else ""
P = json.load(open("v9s_%s%s_params.json" % (nm, sfx)))
M.RING_LAYER_SCALE = P.get("ring", False); M.JUNCTION = P.get("junction", False)
tag = {"half": "B9H", "quarter": "B9Q"}[nm]
S0 = M.configure(P["r"], tuple(P["nk"]), P["core"], m_wall=P.get("m_wall", 2))
R.D2 = types.SimpleNamespace(setup=lambda: M.configure(P["r"], tuple(P["nk"]), P["core"], m_wall=P.get("m_wall", 2)), make_FK=D7.make_FK, mesh=D7.mesh)
tmp = os.path.join(out, "_tmp"); stats = R.main("V_v9s_%s%s.npy" % (nm, sfx), tmp)
t = open(os.path.join(tmp, "build_OHNE_B9.rpl")).read()
t = t.replace("mesh-v7 = v6 with 8 um wall cells", "mesh-v7 %s-count sensitivity mesh, r %.2f, %d/%d layers" % (nm, P["r"], *P["nk"]))
t = t.replace("ohne-pressure-outlet-triangle_v7.prj", "ohne-pressure-outlet-triangle_v7%s.prj" % tag[-1].lower())
t = t.replace("B9", tag).replace("ohneb9", "ohneb9" + tag[-1].lower())
open(os.path.join(out, "build_OHNE_%s.rpl" % tag), "w", newline="\n").write(t)
shutil.rmtree(tmp)

# checkpoint counts for MIRROR_AND_EXPORT (closed forms; they reproduce every v7 number)
iw = S0["iw"]; nU, nW = S0["nU"], S0["nW"]; n0, n1 = P["nk"]; su, sui, sw = sum(nU), sum(nU[:iw]), sum(nW)
nodes = (su + 1) * (sw + 1) * (n0 + 1) + (sui + 1) * (sw + 1) * n1
plane = (sw + 1) * (n0 + n1 + 1)
C = dict(cells_half=sui * sw * (n0 + n1) + (su - sui) * sw * n0, nodes_half=nodes, sheet_quads=sui * sw, sym_yz_quads=sw * (n0 + n1),
         merged=plane, nodes_full=2 * nodes - plane, track=su * sw, ball=sui * sw, symmetry=sui * (n0 + n1) + (su - sui) * n0,
         front_top=(su - sui) * sw, front_inlet=sw * n0, ball_periodic=sw * n1)
C["cells_full"] = 2 * C["cells_half"]; C["side"] = C["symmetry"]
assert C["cells_half"] == stats["cells"], (C["cells_half"], stats["cells"])
json.dump(dict(stats=stats, counts=C, params=P), open(os.path.join(out, "_rpl_stats.json"), "w"), indent=1)
print(json.dumps(C))
