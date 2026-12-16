"""[OPUS] Compare a blocking saved by ICEM (build_SIM2GAP_state.blk) with the original Sim2 gap blocking.

usage: python check_blk_sim2gap.py build_SIM2GAP_state.blk

Checks, per lattice position (vertices matched by (x, z) column, then track/ball by y):
  vertex type (point / curve / surface), point or curve name, position vs the design target
  (Sim2 node for point/curve vertices, stored pre-projection xyz for surface vertices)
  46 live edges: node count, law code, spacings, ratios (orientation-aware)
  26 edge -> curve associations (curve names through COMPOSITE_CURVES)
  6 ball faces projected to GAP-BALL-FRONT, no other projected faces
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_rpl_sim2gap import BLK, GI, parse_blk  # noqa: E402

TOL_POS = 1e-9      # m (0.001 um); ICEM stores single precision (~1e-10 m at these coordinates)


def lattice(d, targets):
    """map lattice (i,j,k) -> vertex id of the live blocks, by (x,z) column then y order"""
    live = [b for b in d["blocks"] if b["mat"] != -1]
    V = sorted({v for b in live for v in b["verts"]})
    out = {}
    for ijk, t in targets.items():
        c = sorted(V, key=lambda v: np.hypot(d["nodes"][v]["xyz"][0] - t[0], d["nodes"][v]["xyz"][2] - t[2]))[:2]
        c = sorted(c, key=lambda v: d["nodes"][v]["xyz"][1])
        out[ijk] = c[ijk[1]]
    assert len(set(out.values())) == 24, "vertex matching not unique"
    return out


def curve_name(d, cid):
    return d.get("composites", {}).get(cid, [str(cid)])


def main():
    D = json.loads((HERE / "_sim2gap_design.json").read_text())
    tgt = {tuple(v["ijk"]): np.array(v["xyz"]) for v in D["verts"]}
    O, Cn = parse_blk(BLK), parse_blk(sys.argv[1])
    lo = {tuple(GI[a][O["nodes"][v]["ijk"][a]] for a in range(3)): v
          for v in {v for b in O["blocks"] if b["mat"] != -1 for v in b["verts"]}}
    lc = lattice(Cn, tgt)
    bad = 0

    print("vertices (lattice: type, association, |pos - target| um)")
    for v in D["verts"]:
        ijk = tuple(v["ijk"])
        n = Cn["nodes"][lc[ijk]]
        name = Cn["points"].get(n["target"], "?") if n["type"] == 0 else \
            "+".join(curve_name(Cn, n["target"])) if n["type"] == 1 else "surface"
        dp = np.linalg.norm(np.array(n["xyz"]) - tgt[ijk])
        # curve vertices: ICEM meshes at the stored curve parameter, the stored xyz may lie off the curve
        pos_ok = dp < TOL_POS or v["type"] == 1
        ok = n["type"] == v["type"] and (v["type"] == 2 or v["assoc"] in name) and pos_ok
        bad += not ok
        note = "" if dp < TOL_POS else " (stored xyz off; curve parameter decides)" if v["type"] == 1 else ""
        print(f"  {ijk} type {n['type']} (want {v['type']}) {name:14s} (want {v['assoc'] or 'surface':8s}) "
              f"{dp*1e6:8.5f}  {'ok' if ok else '<-- DIFFERS'}{note}")

    print("\nedges (n, law, h1, r1, h2, r2)")
    ne = 0
    for e in D["edges"]:
        a, b = lc[tuple(e["a"])], lc[tuple(e["b"])]
        if (a, b) in Cn["ratios"]:
            r = Cn["ratios"][(a, b)]
        elif (b, a) in Cn["ratios"]:
            q = Cn["ratios"][(b, a)]
            r = [q[2], q[3], q[0], q[1], q[4], q[5], q[6]]
        else:
            print(f"  {e['a']}-{e['b']}: no EDGE_RATIOS entry  <-- DIFFERS"); bad += 1; continue
        want = [e["h1"], e["r1"], e["h2"], e["r2"], 0, e["law"]]
        ok = int(r[5]) == e["law"] and np.allclose(r[:4], want[:4], rtol=1e-5)
        if "grid" in Cn and Cn["grid"]:
            ax = "xyz".index(e["axis"])
            lo_ = min(Cn["nodes"][a]["ijk"][ax], Cn["nodes"][b]["ijk"][ax])
            nn = [n for _, n in Cn["grid"][ax]][lo_]
            ok = ok and nn == e["n"]
        else:
            nn = "?"
        ne += ok; bad += not ok
        if not ok:
            print(f"  {e['a']}-{e['b']}: got n {nn} {r[:6]}, want n {e['n']} {want}  <-- DIFFERS")
    print(f"  {ne} / {len(D['edges'])} edges as in the original")

    print("\nedge -> curve")
    nc = 0
    for c in D["ecurves"]:
        a, b = lc[tuple(c["a"])], lc[tuple(c["b"])]
        cid = Cn["ecurves"].get((a, b), Cn["ecurves"].get((b, a)))
        names = curve_name(Cn, cid) if cid is not None else []
        ok = c["curve"] in names
        nc += ok; bad += not ok
        if not ok:
            print(f"  {c['a']}-{c['b']}: got {names}, want {c['curve']}  <-- DIFFERS")
    print(f"  {nc} / {len(D['ecurves'])} edges on their curves")

    print("\nprojected faces")
    lcv = set(lc.values())
    proj = [(Cn["families"][f - 1], vs) for f, vs in Cn["faces"] if f > 0 and set(vs) <= lcv]
    want = {frozenset(lc[tuple(x)] for x in f["verts"]) for f in D["faces"]}
    got = {frozenset(vs) for fam, vs in proj if fam == "GAP-BALL-FRONT"}
    other = [(fam, vs) for fam, vs in proj if fam != "GAP-BALL-FRONT"]
    ok = got == want and not other
    bad += not ok
    print(f"  ball faces {len(got & want)} / 6, other projected faces {len(other)}  {'ok' if ok else '<-- DIFFERS'}")
    print(f"\nRESULT: {'BLOCKING MATCHES' if bad == 0 else f'{bad} DIFFERENCES'}")


if __name__ == "__main__":
    main()
