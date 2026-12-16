"""[OPUS] Write build_SIM2GAP.rpl: rebuild the Sim2 gap hexa blocking from scratch in ICEM.

Sources (all read-only):
  input/Hexamesh-blocked_testttt.blk               original blocking (24 Nov 2026, 15:22:21)
  input/original_tin/Hexamesh-blocked_testttt.tin  its geometry (written 1 s before the blk)
  reference gap mesh (compare_sim2gap.REF)          Sim2 gap-region nodes

What the script rebuilds (half domain x 1.6135-3.54, mirrored later about x = 3.54):
  * 6 live blocks: x {1.6135 | 3.1539 (3.15 at z = 1.9265) | 3.54}, z {0 | 0.6023 | 1.8 | 1.9265}, 1 block in y
  * every vertex at its Sim2 position with the original association type:
      point (type 0) -> ic_hex_move_node V POINT
      curve (type 1) -> placed on the curve at the Sim2 node, ic_hex_move_node V CURVE
      surface (type 2, face-interior split vertices) -> stored pre-projection xyz from the blk
  * the 26 edge -> curve associations, the 6 ball faces -> GAP-BALL-FRONT
  * all 46 live edges with the original law code, spacings, ratios and node counts
The RPL saves its own blocking (build_SIM2GAP_state.blk); check_blk_sim2gap.py compares it with the original.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BLK = HERE / "input" / "Hexamesh-blocked_testttt.blk"
TIN = HERE / "input" / "original_tin" / "Hexamesh-blocked_testttt.tin"
sys.path.insert(0, str(HERE))
import compare_sim2gap as C  # noqa: E402

PART = "SOLID"                     # material of the live blocks in the original (FAMILIES #8)
BALL_FAMILY = "GAP-BALL-FRONT"     # family of the 6 projected faces (FAMILIES #2)
GI = {0: {1: 0, 2: 1, 3: 2}, 1: {1: 0, 2: 1}, 2: {1: 0, 2: 1, 3: 2, 4: 3}}   # blk grid index -> lattice index
REF_I = {0: 0, 1: 62, 2: 90}       # lattice -> Sim2 x-line
REF_K = {0: 0, 1: 43, 2: 98, 3: 102}
REF_J = {0: 0, 1: 10}


# ----------------------------------------------------------------------------------------------- blk
def block(lines, i):
    """lines of the braced section that starts at the '{' on line i+1"""
    depth, out = 0, []
    for k in range(i + 1, len(lines)):
        depth += lines[k].count("{") - lines[k].count("}")
        out.append(lines[k])
        if depth == 0:
            return out[1:-1], k
    raise ValueError("unclosed section")


def parse_blk(path):
    L = Path(path).read_text().splitlines()
    d = {"grid": {}, "nodes": {}, "blocks": [], "faces": [], "ecurves": {}, "ratios": {}}
    i = 0
    while i < len(L):
        s = L[i].strip()
        m = re.match(r"GRID (\d) \d+$", s)
        if m:
            body, i = block(L, i)
            d["grid"][int(m.group(1))] = [(float(a), int(b)) for a, b in (x.split() for x in body)]
        elif s.startswith("PREPOINTS"):
            body, i = block(L, i)
            d["points"] = {int(x.split()[0]): x.split()[4] for x in body}
        elif s.startswith("COMPOSITE_CURVES"):
            body, i = block(L, i)
            cc, k = {}, 0
            while k < len(body):
                t = body[k].split()
                cid, n = int(t[0]), int(t[1])
                cc[cid] = [body[k + 1 + q].strip() for q in range(n)]
                k += n + 2
            d["composites"] = cc
        elif s == "FAMILIES":
            body, i = block(L, i)
            d["families"] = [x.split()[0] for x in body]
        elif s == "NODES new_numbering":
            body, i = block(L, i)
            for x in body:
                m2 = re.match(r"(\S+) (\S+) (\S+) (\d+) (-?\d+) (\d+) x \d+ \{ (\d+) (\d+) (\d+) \}(?: - (.*))?", x)
                d["nodes"][int(m2.group(6))] = dict(
                    xyz=[float(m2.group(q)) for q in (1, 2, 3)], type=int(m2.group(4)), target=int(m2.group(5)),
                    ijk=[int(m2.group(q)) for q in (7, 8, 9)], param=m2.group(10))
        elif s == "SUPERBLOCKS":
            body, i = block(L, i)
            txt = " ".join(body)
            for m3 in re.finditer(r"\{ (\d+) 2 2 2 (-?\d+) \S+ \S+ \S+ \{ ([\d ]+)\}", txt):
                d["blocks"].append(dict(id=int(m3.group(1)), mat=int(m3.group(2)),
                                        verts=[int(v) for v in m3.group(3).split()]))
        elif s == "SUPERFACES":
            body, i = block(L, i)
            for m4 in re.finditer(r"\{ 2 2 (-?\d+)\s+([\d ]+)\}", " ".join(body)):
                d["faces"].append((int(m4.group(1)), [int(v) for v in m4.group(2).split()]))
        elif s.startswith("EDGE_CURVES"):
            body, i = block(L, i)
            k = 0
            while k < len(body):
                a, b, _ = body[k].split()
                d["ecurves"][(int(a), int(b))] = int(body[k + 2].split()[1])
                k += 4
        elif s.startswith("EDGE_RATIOS"):
            body, i = block(L, i)
            for x in body:
                t = x.split()
                d["ratios"][(int(t[0]), int(t[1]))] = [float(v) for v in t[2:9]]
        i += 1
    return d


# ----------------------------------------------------------------------------------------------- tin
def parse_tin(path):
    """points {name: xyz}, curves {name: (v1, v2, knots, ctrl[n,4], degree)}"""
    L = Path(path).read_text().splitlines()
    pts, crv = {}, {}
    i = 0
    while i < len(L):
        s = L[i]
        if s.startswith("prescribed_point"):
            t = s.split()
            pts[t[-1]] = np.array(t[1:4], float)
        elif s.startswith("define_curve"):
            t = s.split()
            name = t[t.index("name") + 1]
            v1, v2 = t[t.index("vertex1") + 1], t[t.index("vertex2") + 1]
            n, order, rat = (int(v) for v in L[i + 2].split(","))
            vals, k = [], i + 3
            while len(vals) < n + order:
                vals += [float(v) for v in L[k].replace(",", " ").split()]
                k += 1
            ctrl = []
            for q in range(n):
                c = [float(v) for v in L[k + q].split(",")]
                ctrl.append([c[0] / c[3], c[1] / c[3], c[2] / c[3], c[3]] if rat else c + [1.0])  # tin: homogeneous (x*w, w)
            crv[name] = (v1, v2, np.array(vals), np.array(ctrl), order - 1)
            i = k + n - 1
        i += 1
    return pts, crv


def nurbs(curve, u):
    _, _, U, P, p = curve
    u = np.clip(u, U[p], U[-p - 1] - 1e-15)
    k = np.searchsorted(U, u, side="right") - 1
    d = [P[j + k - p].copy() for j in range(p + 1)]
    for r in range(1, p + 1):
        for j in range(p, r - 1, -1):
            a = (u - U[j + k - p]) / (U[j + 1 + k - r] - U[j + k - p])
            dj = d[j - 1][:3] * d[j - 1][3] * (1 - a) + d[j][:3] * d[j][3] * a
            w = d[j - 1][3] * (1 - a) + d[j][3] * a
            d[j] = np.r_[dj / w, w]
    return d[p][:3]


def curve_dist(curve, x, n=2001):
    """true closest distance from x to the curve (coarse sampling, then bounded scalar refinement)"""
    from scipy.optimize import minimize_scalar
    _, _, U, _, p = curve
    us = np.linspace(U[p], U[-p - 1], n)
    s = np.array([nurbs(curve, u) for u in us])
    j = int(np.argmin(np.linalg.norm(s - x, axis=1)))
    lo, hi = us[max(j - 1, 0)], us[min(j + 1, n - 1)]
    r = minimize_scalar(lambda u: np.linalg.norm(nurbs(curve, u) - x), bounds=(lo, hi), method="bounded",
                        options={"xatol": 1e-14})
    return float(min(r.fun, np.linalg.norm(s[j] - x)))


# ----------------------------------------------------------------------------------------------- build
def main():
    B = parse_blk(BLK)
    pts, crv = parse_tin(TIN)
    Rn, _, _ = C.read_msh(C.REF)
    G = (Rn * 1e3)[C.ref_grid(Rn * 1e3)] * 1e-3            # [181,103,11,3] metres

    live = [b for b in B["blocks"] if b["mat"] != -1]
    assert len(live) == 6 and {b["mat"] for b in live} == {B["families"].index(PART) + 1}, live
    V = sorted({v for b in live for v in b["verts"]})
    lat = {v: tuple(GI[a][B["nodes"][v]["ijk"][a]] for a in range(3)) for v in V}
    assert len(V) == 24 and len(set(lat.values())) == 24

    # ---- vertices
    verts, report = [], []
    for v in V:
        n = B["nodes"][v]
        i, j, k = lat[v]
        ref = G[REF_I[i], REF_K[k], REF_J[j]]
        if n["type"] == 0:
            assoc, target = B["points"][n["target"]], ref
            assert np.linalg.norm(pts[assoc] - ref) < 5e-10, (v, assoc)          # float32 in ICEM
        elif n["type"] == 1:
            names = B["composites"][n["target"]]
            dist = {c: curve_dist(crv[c], ref) for c in names}
            assoc = min(dist, key=dist.get)
            target = ref
            assert dist[assoc] < 1e-6, (v, dist)          # faceted curve: chord offset only
        else:
            assoc, target = "", np.array(n["xyz"])
        dc = curve_dist(crv[assoc], ref) * 1e6 if n["type"] == 1 else float("nan")
        verts.append(dict(v=v, ijk=(i, j, k), type=n["type"], assoc=assoc, xyz=target.tolist(),
                          stored=n["xyz"], ref=ref.tolist()))
        report.append(f"vertex {v:3d} {lat[v]} type {n['type']} {assoc or '(surface, stored xyz)':12s} "
                      f"|stored-ref| {np.linalg.norm(np.array(n['xyz']) - ref) * 1e6:8.4f} um  Sim2 node off exact curve {dc:.4f} um")

    # ---- live edges (lattice neighbours inside a live block)
    E = set()
    for b in live:
        vs = b["verts"]
        for a, c in [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]:
            E.add(tuple(sorted((vs[a], vs[c]))))
    assert len(E) == 46, len(E)
    nodes_per = {a: [n for _, n in B["grid"][a]] for a in range(3)}

    def nnodes(a, b):
        ax = [q for q in range(3) if lat[a][q] != lat[b][q]][0]
        lo = min(B["nodes"][a]["ijk"][ax], B["nodes"][b]["ijk"][ax])
        return ax, nodes_per[ax][lo]

    edges = []
    for a, b in sorted(E):
        if (a, b) in B["ratios"]:
            r, (v1, v2) = B["ratios"][(a, b)], (a, b)
        elif (b, a) in B["ratios"]:
            r, (v1, v2) = B["ratios"][(b, a)], (b, a)
        else:
            raise KeyError((a, b))
        ax, nn = nnodes(v1, v2)
        sp1, r1, sp2, r2, _, law, lmax = r
        edges.append(dict(a=lat[v1], b=lat[v2], n=nn, h1=sp1, r1=r1, h2=sp2, r2=r2, law=int(law), lmax=lmax, axis="xyz"[ax]))

    # ---- edge -> curve
    ecurves = []
    for (a, b), cid in B["ecurves"].items():
        names = B["composites"][cid]
        mid = 0.5 * (np.array(verts[V.index(a)]["xyz"]) + np.array(verts[V.index(b)]["xyz"]))
        if lat[a][1] == lat[b][1]:     # edge on a wall: midpoint of the Sim2 wall line between the vertices
            ia, ib = sorted((lat[a], lat[b]))
            ax = [q for q in range(3) if ia[q] != ib[q]][0]
            I = [REF_I[ia[0]], REF_I[ib[0]]]
            K = [REF_K[ia[2]], REF_K[ib[2]]]
            line = G[I[0]:I[1] + 1, K[0]:K[1] + 1, REF_J[ia[1]]].reshape(-1, 3)
            mid = line[len(line) // 2]
        dist = {c: curve_dist(crv[c], mid) for c in names}
        c = min(dist, key=dist.get)
        ecurves.append(dict(a=lat[a], b=lat[b], curve=c, composite=names, d=dist[c]))
        report.append(f"edge {a:3d}-{b:3d} {lat[a]}-{lat[b]} -> {c} (composite {cid} {names}) d {dist[c]*1e6:.4f} um")

    # ---- projected faces
    faces = []
    for fam, vs in B["faces"]:
        if fam > 0 and all(v in lat for v in vs):
            faces.append(dict(family=B["families"][fam - 1], verts=[lat[v] for v in vs]))
    assert len(faces) == 6 and {f["family"] for f in faces} == {BALL_FAMILY}, faces

    # split fractions along the outline edges (vertices are re-placed afterwards anyway)
    xs, zs = G[[0, 62, 90], 0, 0, 0], G[0, [0, 43, 98, 102], 0, 2]
    spl = dict(fx=(xs[1] - xs[0]) / (xs[2] - xs[0]), fz1=(zs[1] - zs[0]) / (zs[3] - zs[0]),
               fz2=(zs[2] - zs[1]) / (zs[3] - zs[1]))

    # outline lines of the unsplit block: corners i in {0,2}, k in {0,3}; curve = the one of the longest sub-edge
    CORN = {0: (0, 2), 1: (0, 1), 2: (0, 3)}
    xyz = {lat[v]: np.array(verts[q]["xyz"]) for q, v in enumerate(V)}
    best = {}
    for e in ecurves:
        a, b = e["a"], e["b"]
        ax = [q for q in range(3) if a[q] != b[q]][0]
        if not all(a[q] in CORN[q] for q in range(3) if q != ax):
            continue                       # interior line (z = 1.8 shoulder edge): associated after the splits
        A, Bc = list(a), list(a)
        A[ax], Bc[ax] = CORN[ax]
        key = (tuple(A), tuple(Bc))
        L = float(np.linalg.norm(xyz[b] - xyz[a]))
        if key not in best or L > best[key][0]:
            best[key] = (L, e["curve"])
    outline = [dict(a=k[0], b=k[1], curve=best[k][1]) for k in sorted(best)]
    assert len(outline) == 12, outline
    data = dict(outline=outline, verts=verts, edges=edges, ecurves=ecurves, faces=faces, split=spl)
    (HERE / "_sim2gap_design.json").write_text(json.dumps(data, indent=1))
    (HERE / "_sim2gap_design_report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    write_rpl(data)


# ----------------------------------------------------------------------------------------------- rpl
def fmt(x):
    return f"{x:.12g}"


def write_rpl(D):
    vt = "\n".join("{%d %d %d %d {%s} %s %s %s}" % (*v["ijk"], v["type"], v["assoc"], *map(fmt, v["xyz"]))
                   for v in D["verts"])
    et = "\n".join("{%d %d %d %d %d %d %d %s %s %s %s %d %s}" % (*e["a"], *e["b"], e["n"], fmt(e["h1"]), fmt(e["r1"]),
                                                               fmt(e["h2"]), fmt(e["r2"]), e["law"], fmt(e["lmax"]))
                   for e in D["edges"])
    ct = "\n".join("{%d %d %d %d %d %d %s}" % (*c["a"], *c["b"], c["curve"]) for c in D["ecurves"])
    ft = "\n".join("{%s %s}" % (f["family"], " ".join("%d %d %d" % v for v in f["verts"])) for f in D["faces"])
    ot = "\n".join("{%d %d %d %d %d %d %s}" % (*o["a"], *o["b"], o["curve"]) for o in D["outline"])
    s = TPL
    for k, v in dict(OUTLINE=ot, VERTS=vt, EDGES=et, ECURVES=ct, BFACES=ft, PART=PART, FX=fmt(D["split"]["fx"]),
                     FZ1=fmt(D["split"]["fz1"]), FZ2=fmt(D["split"]["fz2"])).items():
        s = s.replace("@@%s@@" % k, v)
    (HERE / "build_SIM2GAP.rpl").write_text(s, newline="\n")
    print("wrote build_SIM2GAP.rpl")


TPL = r'''# =====================================================================================================
# build_SIM2GAP.rpl - ICEM CFD 2025 R2 replay script: the Simulation 2 gap hexa blocking, rebuilt from scratch
# Source: Hexamesh-blocked_testttt.blk + Hexamesh-blocked_testttt.tin (24 Nov 2026). Half domain x 1.6135-3.54 mm,
# mirrored later about x = 3.54. 6 blocks, 24 vertices, 46 edges, 26 edge->curve, 6 ball faces projected.
# Expected after Pre-Mesh: 91,800 hexa / 103,103 nodes (half); mirrored 183,600 hexa / 205,073 nodes.
# Run: File > Open Project > SIM2GAP.prj (loads Hexamesh-blocked_testttt.tin); File > Replay Scripts >
#      Run from script file > build_SIM2GAP.rpl. Log: build_SIM2GAP_log.txt, state: build_SIM2GAP_state.blk.
# =====================================================================================================
set ::SIM2GAP_SCRIPT [info script]
uplevel #0 {
set WD [file dirname $::SIM2GAP_SCRIPT]
if {$WD eq "" || $WD eq "."} { set WD [pwd] }
set PART @@PART@@
# vertices: {i j k type assoc x y z}  i: x 1.6135|3.1539|3.54, j: track|ball, k: z 0|0.6023|1.8|1.9265 (metres)
#   type 0 = on CAD point, 1 = on CAD curve, 2 = face vertex (projected to the surface at meshing)
set VERTS {
@@VERTS@@
}
# edges: {i1 j1 k1 i2 j2 k2 nodes h1 r1 h2 r2 lawcode lmax}  h1 at the first vertex; law codes as stored in the .blk
set EDGES {
@@EDGES@@
}
# edges on CAD curves: {i1 j1 k1 i2 j2 k2 CURVE}
set ECURVES {
@@ECURVES@@
}
# outline edges of the unsplit block -> curve (corners only, before splitting)
set OUTLINE {
@@OUTLINE@@
}
# projected faces: {FAMILY i1 j1 k1 ... i4 j4 k4}
set BFACES {
@@BFACES@@
}

set LOGF [open [file join $WD build_SIM2GAP_log.txt] w]
proc log {s} { global LOGF; puts $LOGF $s; flush $LOGF; catch {mess "$s\n"} }
proc run {cmd} {
    log "  > $cmd"
    if {[catch {uplevel #0 $cmd} res]} { log "  !! FAILED: $res"; error "step failed: $cmd -> $res" }
    return $res
}
proc tryc {cmd} {
    if {[catch {uplevel #0 $cmd} res]} { log "  !! $cmd -> $res"; return 0 }
    log "  > $cmd"; return 1
}
# ---- read the blocking state back from a saved .blk
proc state {{f ""}} {
    global WD VX VT LIVE FACES FAMS RAT EC
    if {$f eq ""} { set f [file join $WD _sim2gap_tmp.blk] }
    catch {file delete -force $f}
    uplevel #0 [list ic_hex_save_blocking $f]
    set fh [open $f r]; set t [read $fh]; close $fh
    catch {unset VX}; catch {unset VT}; array set VX {}; array set VT {}
    set i [string first "\nNODES" $t]; set j [string first "\nSUPERBLOCKS" $t]; set k [string first "\nSUPERFACES" $t]
    foreach line [split [string range $t $i $j] "\n"] {
        if {[regexp {^\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\d+)\s+x\s} $line -> x y z ty tg id]} {
            set VX($id) [list $x $y $z]; set VT($id) "$ty $tg"
        }
    }
    set LIVE {}
    foreach {all b mat vs} [regexp -all -inline {\{ (\d+) 2 2 2 (-?\d+) \S+ \S+ \S+ \{ ([\d\s]+)\}} [string range $t $j $k]] {
        if {$mat != -1} { foreach v [string trim $vs] { if {[lsearch -exact $LIVE $v] < 0} { lappend LIVE $v } } }
    }
    set FAMS {}
    set fi [string first "\nFAMILIES" $t]
    set fb [string first "\{" $t $fi]; set fe [string first "\}" $t $fb]
    foreach line [split [string range $t [expr {$fb+1}] [expr {$fe-1}]] "\n"] {
        set line [string trim $line]; if {$line ne ""} { lappend FAMS [lindex $line 0] }
    }
    set e [string first "\nEDGE_CURVES" $t]; if {$e < 0} { set e [string length $t] }
    set FACES {}
    foreach {all fam vs} [regexp -all -inline {\{ 2 2 (-?\d+)\s+([\d\s]+)\}} [string range $t $k $e]] {
        lappend FACES [list $fam [string trim $vs]]
    }
    catch {unset RAT}; array set RAT {}
    set r [string first "\nEDGE_RATIOS" $t]
    if {$r >= 0} {
        foreach line [lrange [split [string range $t $r end] "\n"] 2 end] {
            if {[string trim $line] eq "\}"} break
            if {[regexp {^\s*(\d+)\s+(\d+)((\s+\S+){7})} $line -> a b rest]} { set RAT($a,$b) [string trim $rest] }
        }
    }
    set EC [string range $t $e end]
    return $t
}
# vertex at lattice (i j k): the column nearest in (x, z), then track (j = 0, lower y) or ball (j = 1, higher y).
# Columns are >= 126 um apart in z and >= 386 um in x; track and ball can be only 2 um apart in y.
foreach r $VERTS { foreach {i j k ty as x y z} $r break; set P($i,$j,$k) [list $x $y $z]; set TY($i,$j,$k) $ty; set AS($i,$j,$k) $as }
proc pick {i j k} {
    global P ID VX LIVE
    foreach {x y z} $P($i,$j,$k) break
    set c {}
    foreach v $LIVE { foreach {a b cz} $VX($v) break; lappend c [list [expr {hypot($a-$x, $cz-$z)}] $b $v] }
    set c [lsort -real -index 0 $c]
    set two [lsort -real -index 1 [lrange $c 0 1]]
    if {[lindex $c 1 0] > 5e-5 || [lindex $c 2 0] < 5e-5} { log "  !! column ($i,$k) not clean: [lrange $c 0 2]" }
    set ID($i,$j,$k) [lindex $two $j 2]
    foreach {a b cz} $VX($ID($i,$j,$k)) break
    return [expr {sqrt(($a-$x)*($a-$x)+($b-$y)*($b-$y)+($cz-$z)*($cz-$z))}]
}

# ------------------------------------------------------------------- 1. one block on the part
log "=== 1. initialize the blocking (part $PART)"
run "ic_hex_initialize_mesh new_numbering new_blocking $PART"
state
log "  live vertices after initialize: [llength $LIVE]"
if {[llength $LIVE] != 8} { error "expected 8 live vertices after initialize, got [llength $LIVE]" }

# ------------------------------------------------------------------- 2. corners onto the domain
log "=== 2. the 8 block corners onto the domain corners"
set xs {}; set ys {}; set zs {}
foreach v $LIVE { foreach {a b c} $VX($v) break; lappend xs $a; lappend ys $b; lappend zs $c }
set xm [expr {([tcl::mathfunc::min {*}$xs]+[tcl::mathfunc::max {*}$xs])/2.0}]
set ym [expr {([tcl::mathfunc::min {*}$ys]+[tcl::mathfunc::max {*}$ys])/2.0}]
set zm [expr {([tcl::mathfunc::min {*}$zs]+[tcl::mathfunc::max {*}$zs])/2.0}]
foreach v $LIVE {
    foreach {a b c} $VX($v) break
    set i [expr {$a < $xm ? 0 : 2}]; set j [expr {$b < $ym ? 0 : 1}]; set k [expr {$c < $zm ? 0 : 3}]
    set ID($i,$j,$k) $v
    foreach {x y z} $P($i,$j,$k) break
    run "ic_hex_set_node_location x $x y $y z $z $v"
}
log "=== 2b. corners -> CAD points"
foreach i {0 2} { foreach j {0 1} { foreach k {0 3} { run "ic_hex_move_node $ID($i,$j,$k) $AS($i,$j,$k)" } } }

# ------------------------------------------------------------------- 3. outline edges -> curves (before splitting,
#                                                                       so split vertices land on the curves)
proc edge_curve_ok {a b} {
    global EC
    return [expr {[regexp "\n$a $b " $EC] || [regexp "\n$b $a " $EC]}]
}
set EC_FORM ""
proc assoc_edge {a b c} {
    global EC_FORM
    set forms [expr {$EC_FORM ne "" ? [list $EC_FORM] : {
        {ic_hex_set_edge_projection $a $b 0 1 $c}
        {ic_hex_set_edge_projection $a $b $c}
        {ic_hex_set_edge_projection [list $a $b] 0 1 $c}}}]
    foreach f $forms {
        set cmd [subst $f]
        if {[catch {uplevel #0 $cmd} res]} { log "    ($cmd failed: $res)"; continue }
        state
        if {[edge_curve_ok $a $b]} { if {$EC_FORM eq ""} { set EC_FORM $f; log "  edge->curve form: $f" }; log "  > $cmd"; return 1 }
        log "    ($cmd ran but the edge is not in EDGE_CURVES)"
    }
    log "  !! edge $a-$b -> $c not associated"; return 0
}
log "=== 3. outline edges -> curves"
foreach r $OUTLINE {
    foreach {i1 j1 k1 i2 j2 k2 c} $r break
    assoc_edge $ID($i1,$j1,$k1) $ID($i2,$j2,$k2) $c
}

# ------------------------------------------------------------------- 4. splits
log "=== 4. splits: x at 3.1539, z at 0.6023 and 1.8"
run "ic_hex_split_grid $ID(0,0,0) $ID(2,0,0) @@FX@@ m $PART VORFN"
state
run "ic_hex_split_grid $ID(0,0,0) $ID(0,0,3) @@FZ1@@ m $PART VORFN"
state
pick 0 0 1
run "ic_hex_split_grid $ID(0,0,1) $ID(0,0,3) @@FZ2@@ m $PART VORFN"
state
log "  live vertices: [llength $LIVE] (expected 24)"
if {[llength $LIVE] != 24} { error "expected 24 live vertices, got [llength $LIVE]" }

# ------------------------------------------------------------------- 5. identify, place and associate all vertices
log "=== 5. vertices: place at the Sim2 positions, associate"
set worst 0
foreach r $VERTS {
    foreach {i j k ty as x y z} $r break
    set d [pick $i $j $k]
    if {$d > $worst} { set worst $d }
}
log "  identification: worst distance [format %.3e $worst] m"
set ids {}; foreach r $VERTS { foreach {i j k} $r break; lappend ids $ID($i,$j,$k) }
if {[llength [lsort -unique $ids]] != 24} { error "vertex identification is not unique: $ids" }
foreach r $VERTS {
    foreach {i j k ty as x y z} $r break
    set v $ID($i,$j,$k)
    run "ic_hex_set_node_location x $x y $y z $z $v"
    if {$ty == 0} { run "ic_hex_move_node $v $as" } elseif {$ty == 1} { tryc "ic_hex_move_node $v $as" }
}

# ------------------------------------------------------------------- 6. remaining edge -> curve associations
log "=== 6. all 26 edges -> curves"
state
set nok 0
foreach r $ECURVES {
    foreach {i1 j1 k1 i2 j2 k2 c} $r break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    incr nok [assoc_edge $a $b $c]
}
log "  edges on curves: $nok / [llength $ECURVES]"
# vertices may be moved by the edge association: put them back and re-associate
foreach r $VERTS {
    foreach {i j k ty as x y z} $r break
    set v $ID($i,$j,$k)
    run "ic_hex_set_node_location x $x y $y z $z $v"
    if {$ty == 0} { run "ic_hex_move_node $v $as" } elseif {$ty == 1} { tryc "ic_hex_move_node $v $as" }
}

# ------------------------------------------------------------------- 7. ball faces -> GAP-BALL-FRONT
log "=== 7. ball faces -> family"
state
array set FKEY {}
foreach e $FACES { set FKEY([join [lsort -integer [lindex $e 1]] ,]) [lindex $e 1] }
set nf 0
foreach r $BFACES {
    set fam [lindex $r 0]
    set f {}
    foreach {i j k} [lrange $r 1 end] { lappend f $ID($i,$j,$k) }
    set fi [lsearch -exact $FAMS $fam]
    if {$fi < 0} { log "  !! family $fam not in FAMILIES ($FAMS)"; continue }
    set key [join [lsort -integer $f] ,]
    if {![info exists FKEY($key)]} { log "  !! face {$f} not in SUPERFACES"; continue }
    if {[tryc [list ic_hex_project_face node_numbers $FKEY($key) [expr {$fi+1}] $fam]]} { incr nf }
}
log "  ball faces projected: $nf / [llength $BFACES]"

# ------------------------------------------------------------------- 8. edge parameters
log "=== 8. edge parameters (46 edges)"
# law code (as stored in the .blk) -> Tcl law name; each name is confirmed by reading the code back
set LAWNAMES(0) {default bigeometric BiGeometric}
set LAWNAMES(1) {uniform Uniform}
set LAWNAMES(4) {geo1 Geometric1 exp1}
array set LAWOK {}
set NFAIL 0
foreach r $EDGES {
    foreach {i1 j1 k1 i2 j2 k2 n h1 r1 h2 r2 law lmax} $r break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    set names [expr {[info exists LAWOK($law)] ? [list $LAWOK($law)] : $LAWNAMES($law)}]
    set done 0
    foreach nm $names {
        set cmd "ic_hex_set_mesh $a $b n $n h1 $h1 h2 $h2 r1 $r1 r2 $r2 lmax 0 $nm unlocked"
        if {[catch {uplevel #0 $cmd} res]} { log "    ($cmd failed: $res)"; continue }
        if {[info exists LAWOK($law)]} { log "  > $cmd"; set done 1; break }
        state
        set got ""
        if {[info exists RAT($a,$b)]} { set got [lindex $RAT($a,$b) 5] } elseif {[info exists RAT($b,$a)]} { set got [lindex $RAT($b,$a) 5] }
        if {$got == $law} { set LAWOK($law) $nm; log "  > $cmd   (law $nm = code $law confirmed)"; set done 1; break }
        log "    ($nm gave law code '$got', want $law)"
    }
    if {!$done} { incr NFAIL; log "  !! edge $a-$b: no law name gives code $law" }
}
log "  edge parameter failures: $NFAIL"

# ------------------------------------------------------------------- 9. save the state for the offline check
set t [state [file join $WD build_SIM2GAP_state.blk]]
log "=== 9. saved build_SIM2GAP_state.blk"
set n0 0; set n1 0; set n2 0
foreach r $VERTS { foreach {i j k ty} $r break; set got [lindex $VT($ID($i,$j,$k)) 0]; if {$got == $ty} { incr n$ty } else { log "  !! vertex $ID($i,$j,$k) ($i $j $k) type $got, want $ty" } }
log "  vertex types as in the original: point $n0 / 10, curve $n1 / 11, surface $n2 / 3"
log "  laws: [array get LAWOK]"
log "Done. Next: Blocking > Pre-Mesh (Project faces on). Expect 91,800 hexa. Send build_SIM2GAP_state.blk + this log."
close $LOGF
}
'''

if __name__ == "__main__":
    main()
