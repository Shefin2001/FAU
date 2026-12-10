"""ICEM package for Flattened/Mesh1 = mesh-v7 (B9) blocking on the flattened geometry.
Writes into OUTDIR (the user's Flattened.tin / Flattened.prj are only read):
  Flattened_v7_sheet.tin  CAD copied line for line + helper family SHEET (surface SHEET, curves SHEET_Z0/_Z4/_X354),
                          helper curves BALL_Z0 / BALL_X354 (ball edge on the two symmetry planes, sphere + flat in one
                          curve) and the MISSING flat contact face FLAT (family BALL, bounded by EDGE41/EDGE35/EDGE42)
  Flattened_v7.prj        project pointing to that tin (project_bspline 1)
  build_FLAT1.rpl         replay script (generated from make_rpl_v9.py with the new names)
usage: python make_flat1_package.py OUTDIR [core]   (core: variant B, 12 um core over the flat patch)"""
import os, sys, re, json, numpy as np
import geom_flat as G
sys.modules["geom"] = G
OUT = sys.argv[1]
CORE = len(sys.argv) > 2 and sys.argv[2] == "core"
SRC = os.path.join(os.path.dirname(os.path.abspath(OUT)), "Mesh1")
SRC_TIN = os.path.join(SRC, "Flattened.tin"); SRC_PRJ = os.path.join(SRC, "Flattened.prj")
sys.argv = [sys.argv[0], OUT]                     # make_tin_v6 reads OUT from argv on import
import helpers4 as HP                              # noqa: E402  SHEET on the flattened geometry
import make_tin_v6 as MT                           # noqa: E402
import design_v4 as D, design_flat1 as DF, sweep_flat1 as SW   # noqa: E402

PART = "FFF-17-OHNE_PRESSURE_TRIANGLE-QUARTER_DOMAIN-FLATTENED_1/FFF-17-OHNE_PRESSURE_TRIANGLE-QUARTER_DOMAIN-FLATTENED_FLUID_1"
FAM = {"SYM-PLANE-YZ": "SYM-YZ", "BALL-FRONT-PERIODIC-FACE": "BALL-PERIODIC-FRONT-FACE"}
# v7 curve -> Flattened curve (matched by end points); the two ball curves split by the flat use helper curves
CURVE = {"EDGE28": "EDGE52", "EDGE26": "EDGE51", "EDGE27": "EDGE50", "EDGE29": "EDGE53", "EDGE32": "EDGE22",
         "EDGE31": "EDGE21", "EDGE21": "EDGE26", "EDGE30": "EDGE20", "EDGE18": "EDGE23", "EDGE19": "EDGE24",
         "EDGE20": "EDGE25", "EDGE33": "EDGE39", "EDGE39": "EDGE45", "EDGE34": "EDGE36", "EDGE40": "EDGE43",
         "EDGE41": "EDGE47", "EDGE42": "EDGE46", "EDGE36": "EDGE37", "EDGE37": "EDGE38",
         "EDGE38": "BALL_Z0", "EDGE35": "BALL_X354"}
PTS = {"VERT17": (3.54, 1.9, 0), "VERT8": (3.54, 1.902, 0), "VERT9": (3.54, 2.0, 1.8), "VERT18": (3.54, 2.0, 4),
       "VERT10": (3.54, 2.7809215246866, 4), "VERT12": (-0.46, 2.7809215246866, 0), "VERT11": (-0.46, 3.7620553562597, 4),
       "VERT14": (-0.46, 2.6, 0), "VERT5": (-0.46, 2.6, 4), "VERT13": (-6, 1.9, 0), "VERT4": (-6, 2.6, 0),
       "VERT6": (-6, 2.0, 1.8), "VERT7": (-6, 2.0, 4), "VERT15": (-6, 2.6, 4)}
mm = 1e-3


def flat_surface():
    """bilinear B-spline exactly over the flat patch: rows of constant z from the rim (x_e(z)) to x = 3.54;
    the last row (z = b) collapses to VERT16. y = yflat(z) does not depend on x, so linear in x is exact."""
    E = G.ellipse(81)                                    # x_e, y, z from z = 0 to z = b
    L = ["define_surface name FLAT family BALL tetra_size 1e+10", "bspline", "2,%d,2,2,0" % len(E),
         MT.fmt_list([0, 0, 1, 1]), MT.fmt_list(MT.knots(E[:, 2]))]
    for x, y, z in E:
        L.append("%.15g,%.15g,%.15g" % (x * mm, y * mm, z * mm))
        L.append("%.15g,%.15g,%.15g" % (G.CX * mm, y * mm, z * mm))
    return L, E


def ball_curves():
    e = G.ellipse(81)
    a = G.CX - e[0, 0]; b = e[-1, 2]
    # z = 0: x from -0.46 to the rim (dense near it), then flat to 3.54
    xs = np.unique(np.r_[G.XW + (G.CX - a - G.XW) * (1 - (1 - np.linspace(0, 1, 400)) ** 2), np.linspace(G.CX - a, G.CX, 30)])
    cz0 = np.c_[xs, G.yball(xs, 0 * xs), 0 * xs]
    zs = np.unique(np.r_[b * np.linspace(0, 1, 30), b + (G.ZMAX - b) * (1 - (1 - np.linspace(0, 1, 400)) ** 2)])
    cx = np.c_[0 * zs + G.CX, G.yball(0 * zs + G.CX, zs), zs]
    return MT.curve_txt("BALL_Z0", "SHEET", cz0) + MT.curve_txt("BALL_X354", "SHEET", cx)


def write_tin():
    raw = open(SRC_TIN, newline="").read(); eol = "\r\n" if "\r\n" in raw else "\n"; tin = raw
    last = list(re.finditer(r"^define_family [^\r\n]*", tin, re.M))[-1]
    tin = tin[:last.end()] + eol + "define_family SHEET color 12632256" + tin[last.end():]
    pu = MT.grow(0.0, 4.0, 0.004, 0.05); pw = MT.grow(0.0, 4.0, 0.004, 0.05); f = HP.S1_exact
    x = G.CX - pu
    C = MT.curve_txt("SHEET_Z0", "SHEET", np.c_[x, MT.ycl(f, x, 0 * x), 0 * x])
    C += MT.curve_txt("SHEET_Z4", "SHEET", np.c_[x, MT.ycl(f, x, 0 * x + 4.0), 0 * x + 4.0])
    C += MT.curve_txt("SHEET_X354", "SHEET", np.c_[0 * pw + G.CX, MT.ycl(f, 0 * pw + G.CX, pw), pw])
    C += ball_curves()
    FL, E = flat_surface()
    S = MT.surface_txt("SHEET", "SHEET", HP.S1_exact) + FL
    ci = tin.index(eol + "define_surface")
    tin = tin[:ci + len(eol)] + eol.join(C) + eol + tin[ci + len(eol):]
    m_ = re.search(re.escape(eol) + r"define_(shell|lump|solid|model)", tin)
    tin = tin[:m_.start() + len(eol)] + eol.join(S) + eol + tin[m_.start() + len(eol):]
    hdr, rest = tin.split(eol, 1)
    tin = hdr + eol + "// + helper SHEET (surface, curves), helper ball curves BALL_Z0/BALL_X354, flat contact face FLAT (family BALL); CAD part unchanged" + eol + rest
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "Flattened_v7_sheet.tin"), "w", newline="").write(tin)
    orig = raw.split(eol); new = tin.split(eol); it = iter(new)
    assert all(any(l == n for n in it) for l in orig), "CAD lines changed"
    prj = open(SRC_PRJ, newline="").read()
    prj = prj.replace("tetin Flattened.tin", "tetin Flattened_v7_sheet.tin").replace("settings Flattened.prj", "settings Flattened_v7.prj")
    prj = prj.replace("project_bspline 0", "project_bspline 1")
    open(os.path.join(OUT, "Flattened_v7.prj"), "w", newline="").write(prj)
    # checks: flat face edges vs the CAD curves
    print("tin + prj written (CAD lines unchanged). flat face: a = %.5f mm, b = %.5f mm, rim rows %d" % (G.CX - E[0, 0], E[-1, 2], len(E)))


def write_rpl():
    src = open("make_rpl_v9.py", encoding="utf-8").read()
    ns = {"__name__": "rplmod"}
    src = src.replace("import design_b as D, design_v9 as D2, geom", "import design_b as D, design_flat1 as D2, geom")
    exec(compile(src, "make_rpl_v9.py", "exec"), ns)
    if CORE:
        ns["D2"].setup = lambda: SW.setup(True)
    # point table and curve / family names for the flattened CAD
    main_src = src[src.index("def main("):src.index("def curve_of(")]
    main_src = re.sub(r"pts = \{.*?\}\n", "pts = PTS\n", main_src, flags=re.S)
    main_src = main_src.replace("assert d[v] < 1e-6", "assert d[v] < 1e-6")
    main_src = main_src.replace("cur = curve_of(s, V[v1], V[v2])", "cur = curve_of(s, V[v1], V[v2]); cur = CURVE.get(cur, cur)")
    main_src = main_src.replace("fam = S[\"face_surf\"](*fk)", "fam = S[\"face_surf\"](*fk); fam = FAM.get(fam, fam)")
    main_src = main_src.replace('"build_OHNE_B9.rpl"', '"build_FLAT1.rpl"')
    ns.update(PTS=PTS, CURVE=CURVE, FAM=FAM)
    exec(compile(main_src, "make_rpl_flat1", "exec"), ns)
    t = ns["TPL"]
    t = t.replace("set PART {FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_1/FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_FLUID_1}", "set PART {%s}" % PART)
    t = t.replace("build_OHNE_B9", "build_FLAT1").replace("OHNEB9", "FLAT1").replace("_ohneb9_state", "_flat1_state").replace("OHNE_B9.blk", "FLAT1.blk")
    t = t.replace("(agent B, mesh-v7 = v6 with 8 um wall cells), for ohne-pressure-outlet-triangle.prj",
                  "(mesh-v7 rules on the FLATTENED geometry%s), for Flattened_v7.prj" % (", 12 um core over the flat" if CORE else ""))
    t = t.replace("File > Open Project > ohne-pressure-outlet-triangle_v7.prj", "File > Open Project > Flattened_v7.prj")
    t = t.replace("associated to their families (interior level faces to the helper SHEET), edges on CAD / helper curves.",
                  "associated to their families (interior level faces to the helper SHEET), edges on CAD / helper curves.\n"
                  "# Flattened: ball faces project to family BALL = sphere FACE34 + flat face FLAT; ball edges on the symmetry\n"
                  "# planes go to the helper curves BALL_Z0 / BALL_X354 (sphere + flat in one curve).")
    ns["TPL"] = t
    r = ns["main"]("V_flat1%s.npy" % ("_core" if CORE else ""), OUT)
    rp = open(os.path.join(OUT, "build_FLAT1.rpl"), encoding="utf-8").read()
    assert PART in rp and "OHNE-PRESSURE-OUTLET" not in rp
    left = set(re.findall(r"\{\d+ \d+ \d+ \d+ \d+ \d+ (\S+)\}", rp))
    print("curves used:", sorted(left))
    fams = set(re.findall(r"^\{([A-Z][A-Z0-9_-]+) \d", rp, re.M)); print("families used:", sorted(fams))
    json.dump(r, open(os.path.join(OUT, "_rpl_stats.json"), "w"))
    return r


if __name__ == "__main__":
    if CORE:
        D.mesh = DF.mesh; S = SW.setup(True); V = D.vertices(S); np.save("V_flat1_core.npy", V)
    write_tin()
    print(write_rpl())
