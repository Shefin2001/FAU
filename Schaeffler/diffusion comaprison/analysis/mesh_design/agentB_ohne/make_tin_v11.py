"""[OPUS] mesh-v9 geometry: ohne-pressure-outlet-triangle.tin (CAD, unchanged) + helper SHEET at mid-gap (F_IN = 0.5,
design_v11) + the Simulation 2 box geometry from the 24 Nov tin (SIM2GAP.tin): its ball surface FACE18, its track
surfaces FACE19/FACE20, its 15 curves and 10 points, renamed with prefix S2_ (families S2-BALL, S2-TRACK, S2-CURVES)
so nothing clashes with the CAD names. The Sim2 entities are copied byte for byte apart from the names and the
dscell ids. The .prj is v8's with tetin -> the new tin and project_bspline 0 (Sim2's setting: its box nodes sit on
the triangulated surfaces, tolerance 0.001 in both tins).
usage: python make_tin_v11.py OUTDIR"""
import os, re, sys
import design_v11                       # noqa: F401  (patches helpers4 to F_IN = 0.5 before the SHEET is written)
import geom, helpers4 as HP
import numpy as np

sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else "."]
import make_tin_v6 as T6

SRC = T6.SRC; NAME = T6.NAME
S2TIN = "../../../New-icem-mesh/Sim2-gap-hexa/SIM2GAP.tin"
OUTNAME = NAME + "_v9"
KEEP_SURF = {"FACE18": "S2-BALL", "FACE19": "S2-TRACK", "FACE20": "S2-TRACK"}


def chunks(txt, eol):
    """split a tin into top-level entities (a new entity starts at define_* / prescribed_point / affix / return)."""
    out, cur = [], []
    for line in txt.split(eol):
        if re.match(r"^(define_|prescribed_point|affix|return|set_triangulation|//|#)", line) and cur:
            out.append(cur); cur = []
        cur.append(line)
    if cur: out.append(cur)
    return out


def sim2_entities(eol):
    raw = open(S2TIN, newline="").read()
    e2 = "\r\n" if "\r\n" in raw else "\n"
    pts, crv, srf = [], [], []
    ren = lambda s: re.sub(r"\b(VERT\d+|EDGE\d+|FACE\d+)\b", r"S2_\1", s)
    for ch in chunks(raw, e2):
        h = ch[0]
        if h.startswith("prescribed_point"):
            pts.append(ren(re.sub(r"family \S+", "family S2-CURVES", h)))
        elif h.startswith("define_curve"):
            crv.append([ren(re.sub(r"family \S+", "family S2-CURVES", h))] + ch[1:])
        elif h.startswith("define_surface"):
            nm = re.search(r"name (\S+)", h).group(1)
            if nm in KEEP_SURF:
                srf.append([ren(re.sub(r"family \S+", "family " + KEEP_SURF[nm], h))] + [ren(l) for l in ch[1:]])
    return pts, crv, srf


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    raw = open(os.path.join(SRC, NAME + ".tin"), newline="").read()
    eol = "\r\n" if "\r\n" in raw else "\n"
    tin = raw
    last = list(re.finditer(r"^define_family [^\r\n]*", tin, re.M))[-1]
    fams = ["define_family SHEET color 12632256", "define_family S2-BALL color 14718771",
            "define_family S2-TRACK color 16663101", "define_family S2-CURVES color 3389127"]
    tin = tin[:last.end()] + eol + eol.join(fams) + tin[last.end():]
    # SHEET helper curves + surface (mid-gap SHEET of design_v11)
    pu = T6.grow(0.0, 4.0, 0.004, 0.05); pw = T6.grow(0.0, 4.0, 0.004, 0.05)
    C = []
    x = geom.CX - pu; f = HP.S1_exact
    C += T6.curve_txt("SHEET_Z0", "SHEET", np.c_[x, T6.ycl(f, x, 0 * x), 0 * x])
    C += T6.curve_txt("SHEET_Z4", "SHEET", np.c_[x, T6.ycl(f, x, 0 * x + 4.0), 0 * x + 4.0])
    C += T6.curve_txt("SHEET_X354", "SHEET", np.c_[0 * pw + geom.CX, T6.ycl(f, 0 * pw + geom.CX, pw), pw])
    S = T6.surface_txt("SHEET", "SHEET", f)
    # Sim2 entities, with unique dscell ids (curves 1073741xxx, surfaces 2147483xxx as in the CAD)
    pts, crv, srf = sim2_entities(eol)
    ids = [int(v) for v in re.findall(r"dscell_id (\d+)", tin)]
    cmax = max([v for v in ids if v < 2 ** 31] + [1073741824]); smax = max([v for v in ids if v >= 2 ** 31] + [2147483648])
    for k, c in enumerate(crv): c[0] = re.sub(r"dscell_id \d+", "dscell_id %d" % (cmax + 1 + k), c[0])
    for k, s_ in enumerate(srf): s_[0] = re.sub(r"dscell_id \d+", "dscell_id %d" % (smax + 1 + k), s_[0])
    lp = list(re.finditer(r"^prescribed_point [^\r\n]*", tin, re.M))[-1]
    tin = tin[:lp.end()] + eol + eol.join(pts) + tin[lp.end():]
    ci = tin.index(eol + "define_surface")
    tin = tin[:ci + len(eol)] + eol.join(C + [l for c in crv for l in c]) + eol + tin[ci + len(eol):]
    m_ = re.search(re.escape(eol) + r"define_(shell|lump|solid|model)", tin)
    tin = tin[:m_.start() + len(eol)] + eol.join(S + [l for s_ in srf for l in s_]) + eol + tin[m_.start() + len(eol):]
    hdr = tin.split(eol, 1)[0]
    tin = (hdr + eol + "// + SHEET at mid-gap and the Simulation 2 box geometry (S2_*), mesh-v9; CAD part unchanged" + eol
           + tin.split(eol, 1)[1])
    open(os.path.join(out, OUTNAME + ".tin"), "w", newline="").write(tin)
    orig = raw.split(eol); new = tin.split(eol); it = iter(new)
    assert all(any(l == n for n in it) for l in orig), "CAD lines changed"
    prj = open(os.path.join(SRC, NAME + ".prj"), newline="").read()
    prj = prj.replace("tetin %s.tin" % NAME, "tetin %s.tin" % OUTNAME).replace("settings %s.prj" % NAME, "settings %s.prj" % OUTNAME)
    prj = prj.replace("project_bspline 1", "project_bspline 0")
    assert "project_bspline 0" in prj and ("tetin %s.tin" % OUTNAME) in prj
    open(os.path.join(out, OUTNAME + ".prj"), "w", newline="").write(prj)
    print("tin: %d Sim2 points, %d curves, %d surfaces added; CAD lines verified unchanged" % (len(pts), len(crv), len(srf)))
    print("surface names:", [s_[0].split()[2] for s_ in srf])


if __name__ == "__main__":
    main()
