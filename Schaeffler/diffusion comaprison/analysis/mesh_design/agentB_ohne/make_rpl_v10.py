"""Write the ICEM replay script for the agent-B lattice blocking (ohne-pressure-outlet-triangle.prj).
usage: python make_rpl_b.py V.npy OUTDIR
Only verified ICEM forms (ICEM_TCL_SYNTAX.md): initialize_mesh, split_grid, mark_blocks/change_element_id VORFN,
set_node_location x y z ID, move_node ID POINT, set_mesh, project_face (family no. = 1-based FAMILIES position,
stored vertex order), edge->curve via ic_hex_set_edge_projection with fallbacks verified in the saved .blk."""


def tclrows(R):
    """each row as a braced Tcl sub-list: a plain block of lines reads as ONE flat list in Tcl"""
    return chr(10).join("{%s}" % r.strip() for r in R)

import sys, os, json, numpy as np
import design_b as D, design_v10 as D2, geom   # design_v10 = mesh-v8 (Sim2 layer law + z spacing in the Sim2 gap box)

TPL = r'''# =====================================================================================================
# build_OHNE_B10.rpl - ICEM CFD 2025 R2 replay script (agent B, mesh-v8 = v7 with the Sim2 layer law and z spacing in the gap box), for ohne-pressure-outlet-triangle.prj
# Builds the lattice H-grid blocking from scratch: splits, inlet blocks above y = 2.6 deleted, every vertex moved
# to its designed position, vertices on CAD points associated (move_node), edge node counts / laws, boundary faces
# associated to their families (interior level faces to the helper SHEET), edges on CAD / helper curves.
# Expected cells: @@NCELLS@@ half (@@NCELLS2@@ mirrored about x = 3.54).
# Run: File > Open Project > ohne-pressure-outlet-triangle_v8.prj; File > Replay Scripts > Run from script file >
#      build_OHNE_B10.rpl (run the whole file). Log: build_OHNE_B10_log.txt next to this script.
# =====================================================================================================
set ::OHNEB10_SCRIPT [info script]
uplevel #0 {
set WD [file dirname $::OHNEB10_SCRIPT]
if {$WD eq "" || $WD eq "."} { set WD [pwd] }
set PART {FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_1/FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_FLUID_1}
set XSPLIT {@@XSPLIT@@}
set ZSPLIT {@@ZSPLIT@@}
set YSPLIT {@@YSPLIT@@}
set YTOP @@YTOP@@
# lattice index -> split coordinates
set XL {@@XL@@}
set YL {@@YL@@}
set ZL {@@ZL@@}
# vertices: {i j k x y z} [m]
set VERTS {
@@VERTS@@
}
# vertices on CAD points: {i j k POINT}
set VPOINTS {
@@VPOINTS@@
}
# edges: {i1 j1 k1 i2 j2 k2 nodes law h1 r1 h2}  (h1 at the first vertex, metres)
set EDGES {
@@EDGES@@
}
# boundary faces: {FAMILY i1 j1 k1 i2 j2 k2 i3 j3 k3 i4 j4 k4}
set BFACES {
@@BFACES@@
}
# boundary edges on CAD curves: {i1 j1 k1 i2 j2 k2 CURVE}
set ECURVES {
@@ECURVES@@
}

set LOGF [open [file join $WD build_OHNE_B10_log.txt] w]
proc log {s} { global LOGF; puts $LOGF $s; flush $LOGF; catch {mess "$s\n"} }
proc run {cmd} {
    log "  > $cmd"
    if {[catch {uplevel #0 $cmd} res]} { log "  !! FAILED: $res"; error "step failed: $cmd -> $res" }
    return $res
}
proc state {} {
    global WD VX BLK FACES FAMS LV EDG
    set f [file join $WD _ohneb10_state.blk]
    catch {file delete -force $f}
    uplevel #0 [list ic_hex_save_blocking $f]
    set fh [open $f r]; set t [read $fh]; close $fh
    catch {unset VX}; array set VX {}
    set i [string first "\nNODES" $t]; set j [string first "\nSUPERBLOCKS" $t]; set k [string first "\nSUPERFACES" $t]
    set e [string first "\nEDGE_CURVES" $t]; if {$e < 0} { set e [string length $t] }
    foreach line [split [string range $t $i $j] "\n"] {
        if {[regexp {^\s*(\S+)\s+(\S+)\s+(\S+)\s+\S+\s+\S+\s+(\d+)\s+x\s} $line -> x y z id]} { set VX($id) [list $x $y $z] }
    }
    set BLK {}
    foreach {all b mat vs} [regexp -all -inline {\{ (\d+) 2 2 2 (-?\d+) \S+ \S+ \S+ \{ ([\d\s]+)\}} [string range $t $j $k]] {
        lappend BLK [list $b $mat [string trim $vs]]
    }
    set FAMS {}
    set fi [string first "\nFAMILIES" $t]
    if {$fi >= 0} {
        set fb [string first "\{" $t $fi]; set fe [string first "\}" $t $fb]
        foreach line [split [string range $t [expr {$fb+1}] [expr {$fe-1}]] "\n"] {
            set line [string trim $line]; if {$line ne ""} { lappend FAMS [lindex $line 0] }
        }
    }
    set FACES {}
    foreach {all fam vs} [regexp -all -inline {\{ 2 2 (-?\d+)\s+([\d\s]+)\}} [string range $t $k $e]] {
        lappend FACES [list $fam [string trim $vs]]
    }
    catch {unset LV}; array set LV {}
    catch {unset EDG}; array set EDG {}
    global DEADMAT
    foreach b $BLK {
        foreach {id mat vs} $b break
        if {$mat == -1 || [lsearch -exact $DEADMAT $mat] >= 0} continue
        foreach v $vs { if {[info exists VX($v)]} { set LV($v) 1 } }
        foreach {i j} {0 1 2 3 4 5 6 7 0 2 1 3 4 6 5 7 0 4 1 5 2 6 3 7} {
            set a [lindex $vs $i]; set c [lindex $vs $j]
            if {$a != $c} { set EDG($a,$c) 1; set EDG($c,$a) 1 }
        }
    }
    return $t
}
proc bcent {vs} {
    global VX
    set sx 0; set sy 0; set sz 0
    foreach v $vs { foreach {a b c} $VX($v) break; set sx [expr {$sx+$a}]; set sy [expr {$sy+$b}]; set sz [expr {$sz+$c}] }
    return [list [expr {$sx/8.0}] [expr {$sy/8.0}] [expr {$sz/8.0}]]
}
set DEADMAT {}
proc kill {pred} {
    global BLK DEADMAT
    state
    set ids {}
    foreach b $BLK {
        foreach {id mat vs} $b break
        if {$mat == -1 || [lsearch -exact $DEADMAT $mat] >= 0} continue
        foreach {cx cy cz} [bcent $vs] break
        if {[expr $pred]} { lappend ids $id }
    }
    if {[llength $ids] == 0} { log "  (no blocks to delete for $pred)"; return }
    run "ic_hex_mark_blocks unmark"
    foreach id $ids { run "ic_hex_mark_blocks superblock $id" }
    run "ic_hex_change_element_id VORFN"
    run "ic_hex_mark_blocks unmark"
    state
    foreach b $BLK { foreach {id mat vs} $b break; if {[lsearch -exact $ids $id] >= 0 && [lsearch -exact $DEADMAT $mat] < 0} { lappend DEADMAT $mat } }
    log "  deleted [llength $ids] blocks (dead material ids: $DEADMAT)"
}
proc split_at {axis val} {
    global VX PART EDG
    state
    set ax [lsearch {x y z} $axis]
    set o1 [expr {($ax+1)%3}]; set o2 [expr {($ax+2)%3}]
    set best ""
    foreach key [array names EDG] {
        foreach {a b} [split $key ,] break
        set pa $VX($a); set pb $VX($b)
        if {abs([lindex $pa $o1]-[lindex $pb $o1]) > 1e-9 || abs([lindex $pa $o2]-[lindex $pb $o2]) > 1e-9} continue
        set ca [lindex $pa $ax]; set cb [lindex $pb $ax]
        if {$ca < $val && $cb > $val} { set best [list $a $b $ca $cb]; break }
    }
    if {$best eq ""} { error "no edge crosses $axis = $val" }
    foreach {a b ca cb} $best break
    run "ic_hex_split_grid $a $b [expr {($val-$ca)/($cb-$ca)}] m {$PART} VORFN"
}

# ------------------------------------------------------------------------------- 1. initial block on the box
log "=== 1. initialize blocking on part $PART"
run "ic_hex_initialize_mesh new_numbering new_blocking {$PART}"
catch {run "ic_hex_unblank_blocks"}
state
set xs {}; set ys {}; set zs {}
foreach id [array names LV] { foreach {a b c} $VX($id) break; lappend xs $a; lappend ys $b; lappend zs $c }
set xs [lsort -real $xs]; set ys [lsort -real $ys]; set zs [lsort -real $zs]
set xlo [lindex $xs 0]; set xhi [lindex $xs end]; set ylo [lindex $ys 0]; set yhi [lindex $ys end]
set zlo [lindex $zs 0]; set zhi [lindex $zs end]
foreach id [array names LV] {
    foreach {a b c} $VX($id) break
    set nx [expr {abs($a-$xlo) < abs($a-$xhi) ? -0.006 : 0.00354}]
    set ny [expr {abs($b-$ylo) < abs($b-$yhi) ? 0.0019 : $YTOP}]
    set nz [expr {abs($c-$zlo) < abs($c-$zhi) ? 0.0 : 0.004}]
    run "ic_hex_set_node_location x $nx y $ny z $nz $id"
}
log "=== 2. splits x = -0.46, y = 2.6; delete the inlet blocks above y = 2.6; lattice splits"
split_at x -0.00046
split_at y 0.0026
kill {$cx < -0.00046 && $cy > 0.0026}
foreach x $XSPLIT { split_at x $x }
foreach z $ZSPLIT { split_at z $z }
foreach y $YSPLIT { split_at y $y }

# ------------------------------------------------------------------- 3. lattice index -> vertex id
log "=== 3. identify the lattice vertices"
state
array set KEY {}
foreach id [array names LV] {
    foreach {a b c} $VX($id) break
    set KEY([expr {round($a*1e6)}],[expr {round($b*1e6)}],[expr {round($c*1e6)}]) $id
}
array set ID {}
set nmiss 0
foreach r $VERTS {
    foreach {i j k} $r break
    set k0 [expr {round([lindex $XL $i]*1e6)}],[expr {round([lindex $YL $k]*1e6)}],[expr {round([lindex $ZL $j]*1e6)}]
    if {[info exists KEY($k0)]} { set ID($i,$j,$k) $KEY($k0) } else { incr nmiss; log "  !! no vertex at lattice $i $j $k ($k0)" }
}
log "  live vertices [array size LV] (expected @@NVERT@@), identified [array size ID], missing $nmiss"
if {$nmiss > 0 || [array size LV] != @@NVERT@@} { error "lattice vertices do not match the design" }

# ------------------------------------------------------------------- 4. move the vertices
log "=== 4. move [llength $VERTS] vertices to their designed positions"
foreach r $VERTS {
    foreach {i j k x y z} $r break
    if {[catch {uplevel #0 "ic_hex_set_node_location x $x y $y z $z $ID($i,$j,$k)"} res]} { log "  !! move $i $j $k: $res" }
}
log "=== 4b. vertices on CAD points (ic_hex_move_node ID POINT)"
foreach r $VPOINTS {
    foreach {i j k p} $r break
    if {[catch {uplevel #0 "ic_hex_move_node $ID($i,$j,$k) $p"} res]} { log "  !! move_node $i $j $k -> $p: $res" } else { log "  vertex $ID($i,$j,$k) -> point $p" }
}

# ------------------------------------------------------------------- 5. edge parameters
log "=== 5. edge parameters ([llength $EDGES] edges)"
set NFAIL 0
foreach e $EDGES {
    foreach {i1 j1 k1 i2 j2 k2 n law h1 r1 h2} $e break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    if {$law eq "uniform"} { set rest "n $n h1 0.0 h2 0.0 r1 2 r2 2 lmax 0 uniform unlocked" } else {
        set rest "n $n h1 $h1 h2 $h2 r1 2 r2 2 lmax 0 hyperbolic unlocked" }
    if {[catch {uplevel #0 "ic_hex_set_mesh $a $b $rest"} res]} { incr NFAIL; log "  !! set_mesh $a $b: $res" }
}
log "  edge parameter failures: $NFAIL"

# ------------------------------------------------------------------- 6. boundary faces -> families
log "=== 6. boundary faces -> families"
set t [state]
log "  blocking families: $FAMS"
array set FKEY {}
foreach e $FACES { set FKEY([join [lsort -integer [lindex $e 1]] ,]) [lindex $e 1] }
proc stored_order {f} {
    global FKEY
    set k [join [lsort -integer $f] ,]
    if {[info exists FKEY($k)]} { return $FKEY($k) }
    return ""
}
array set NOK {}; array set NTOT {}
foreach r $BFACES {
    set fam [lindex $r 0]
    set f {}
    foreach {i j k} [lrange $r 1 end] { lappend f $ID($i,$j,$k) }
    set fi [lsearch -exact $FAMS $fam]
    if {$fi < 0} { log "  !! family $fam not in the blocking FAMILIES list"; continue }
    set o [stored_order $f]
    if {$o eq ""} { log "  !! face {$f} not found in SUPERFACES"; continue }
    if {![info exists NTOT($fam)]} { set NTOT($fam) 0; set NOK($fam) 0 }
    incr NTOT($fam)
    if {[catch {uplevel #0 [list ic_hex_project_face node_numbers $o [expr {$fi+1}] $fam]} res]} { log "  !! project_face {$o} $fam: $res" } else { incr NOK($fam) }
}
foreach fam [array names NTOT] { log "  $fam: $NOK($fam) / $NTOT($fam) faces associated" }

# ------------------------------------------------------------------- 7. boundary edges -> CAD curves
log "=== 7. boundary edges -> CAD curves"
proc edge_curve_ok {t a b} {
    set i [string first "\nEDGE_CURVES" $t]; set j [string first "\nDEFAULT_BUNCHING" $t]
    if {$i < 0} { return 0 }
    if {$j < 0} { set j [string length $t] }
    set sec [string range $t $i $j]
    return [expr {[regexp "\n$a $b " $sec] || [regexp "\n$b $a " $sec]}]
}
set EC_FORM ""
set ecforms {
    {ic_hex_set_edge_projection $a $b 0 1 $c}
    {ic_hex_set_edge_projection $a $b $c}
    {ic_hex_set_edge_projection [list $a $b] 0 1 $c}
}
set nok 0; set ntot 0
foreach r $ECURVES {
    foreach {i1 j1 k1 i2 j2 k2 c} $r break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    incr ntot
    set forms [expr {$EC_FORM ne "" ? [list $EC_FORM] : $ecforms}]
    foreach f $forms {
        set cmd [subst $f]
        if {[catch {uplevel #0 $cmd} res]} { log "    ($cmd failed: $res)"; continue }
        if {$EC_FORM eq ""} {
            set t [state]
            if {![edge_curve_ok $t $a $b]} { log "    ($cmd ran, but the edge shows no curve)"; continue }
            set EC_FORM $f; log "  edge association form: $f"
        }
        incr nok; break
    }
}
set t [state]
set nver 0
foreach r $ECURVES { foreach {i1 j1 k1 i2 j2 k2 c} $r break; if {[edge_curve_ok $t $ID($i1,$j1,$k1) $ID($i2,$j2,$k2)]} { incr nver } }
log "  edges associated to curves: $nver / $ntot (verified in the blocking file)"

# ------------------------------------------------------------------- 8. finish
log "=== 8. association audit (saved blocking)"
set t [state]
array set FCNT {}
foreach e $FACES { set fc [lindex $e 0]; if {$fc > 0} { set fn [lindex $FAMS [expr {$fc-1}]]; if {![info exists FCNT($fn)]} { set FCNT($fn) 0 }; incr FCNT($fn) } }
foreach fam [array names NTOT] { set c 0; if {[info exists FCNT($fam)]} { set c $FCNT($fam) }; log "  faces $fam: $c / $NTOT($fam) in SUPERFACES" }
set nfree 0
foreach e $FACES { if {[lindex $e 0] > 0} { set fn [lindex $FAMS [expr {[lindex $e 0]-1}]]; if {![info exists NTOT($fn)]} { incr nfree } } }
log "  faces carrying a family not in the design (should be 0): $nfree"
log "  edges on curves: $nver / $ntot"
set npt 0
array set VTYPE {}
foreach line [split $t "
"] {
    if {[regexp {^\s*\S+\s+\S+\s+\S+\s+(\S+)\s+(\S+)\s+(\d+)\s+x\s} $line -> ty tg id]} { set VTYPE($id) [list $ty $tg] }
}
foreach r $VPOINTS {
    foreach {i j k p} $r break
    set id $ID($i,$j,$k)
    if {[info exists VTYPE($id)]} { log "  vertex $id ($p): projection type/target $VTYPE($id)"; if {[lindex $VTYPE($id) 0] eq "0"} { incr npt } }
}
log "  vertices on points (type 0): $npt / [llength $VPOINTS]"
catch {run "ic_hex_save_blocking [file join $WD OHNE_B10.blk]"}
log "=== done. Blocking saved as OHNE_B10.blk."
log "    Next: Blocking > Pre-Mesh (Recompute). Expected cells (half): @@NCELLS@@."
catch {file delete -force [file join $WD _ohneb10_state.blk]}
close $LOGF
}
'''


def main(Vfile, out):
    S = D2.setup(); V = np.load(Vfile)
    U, W, iw, NI, NJ, NK = S["U"], S["W"], S["iw"], S["NI"], S["NJ"], S["NK"]
    YB = [1.9, 2.6, 3.764]        # box levels of the y splits (lattice index k)
    XL = [geom.CX - u for u in U]
    m = 1e-3
    # live vertices
    live = set()
    for (i, j, k) in zip(*np.nonzero(S["alive"])):
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): live.add((i + a, j + b, k + c))
    verts = sorted(live)
    VR = ["%d %d %d %.10g %.10g %.10g" % (i, j, k, *(V[i, j, k] * m)) for (i, j, k) in verts]
    # points
    pts = {"VERT9": (3.54, 1.9, 0), "VERT15": (3.54, 1.902, 0), "VERT10": (3.54, 2.0, 1.8), "VERT17": (3.54, 2.0, 4),
           "VERT16": (3.54, 2.7826015246866, 4), "VERT8": (-0.46, 2.7826015246866, 0), "VERT12": (-0.46, 3.7637353562597, 4),
           "VERT13": (-0.46, 2.6, 0), "VERT14": (-0.46, 2.6, 4), "VERT11": (-6, 1.9, 0), "VERT7": (-6, 2.6, 0),
           "VERT4": (-6, 2.0, 1.8), "VERT5": (-6, 2.0, 4), "VERT6": (-6, 2.6, 4)}
    VP = []
    for nm, p in pts.items():
        d = {v: np.linalg.norm(V[v] - np.array(p)) for v in verts}
        v = min(d, key=d.get)
        assert d[v] < 1e-6, (nm, p, v, d[v])
        VP.append("%d %d %d %s" % (*v, nm))
    # edges with laws
    from emu4 import Lattice
    FK = D2.make_FK(S, V)
    L = Lattice(V, S["alive"], S["FU"], S["FW"], FK, S["face_surf"])
    ER, EC, seen = [], [], set()
    for (i, j, k) in zip(*np.nonzero(S["alive"])):
        for kind, a, b, c in (("i", 0, 0, 0), ("i", 0, 1, 0), ("i", 0, 0, 1), ("i", 0, 1, 1),
                              ("j", 0, 0, 0), ("j", 1, 0, 0), ("j", 0, 0, 1), ("j", 1, 0, 1),
                              ("k", 0, 0, 0), ("k", 1, 0, 0), ("k", 0, 1, 0), ("k", 1, 1, 0)):
            key = (kind, i + a, j + b, k + c)
            if key in seen: continue
            seen.add(key)
            v1 = key[1:]; v2 = (v1[0] + (kind == "i"), v1[1] + (kind == "j"), v1[2] + (kind == "k"))
            f = L.efrac(*key); n = len(f) - 1
            Le = float(np.linalg.norm(V[v2] - V[v1])) * m
            d = np.diff(f)
            if n == 1 or np.ptp(d) < 1e-6 * d.mean():
                ER.append("%d %d %d %d %d %d %d uniform 0 2 0" % (*v1, *v2, n + 1))
            else:
                ER.append("%d %d %d %d %d %d %d hyperbolic %.6e 2 %.6e" % (*v1, *v2, n + 1, d[0] * Le, d[-1] * Le))
            s = L.edge_surfs(*key)
            cur = curve_of(s, V[v1], V[v2])
            if cur: EC.append("%d %d %d %d %d %d %s" % (*v1, *v2, cur))
    # boundary faces
    BF = []; seenf = set()
    for (i, j, k) in zip(*np.nonzero(S["alive"])):
        for kind, a, b, c in (("i", 0, 0, 0), ("i", 1, 0, 0), ("j", 0, 0, 0), ("j", 0, 1, 0), ("k", 0, 0, 0), ("k", 0, 0, 1)):
            fk = (kind, i + a, j + b, k + c)
            if fk in seenf: continue
            seenf.add(fk)
            fam = S["face_surf"](*fk)
            if not fam: continue
            ii, jj, kk = fk[1:]
            if kind == "i": cs = [(ii, jj, kk), (ii, jj + 1, kk), (ii, jj, kk + 1), (ii, jj + 1, kk + 1)]
            elif kind == "j": cs = [(ii, jj, kk), (ii + 1, jj, kk), (ii, jj, kk + 1), (ii + 1, jj, kk + 1)]
            else: cs = [(ii, jj, kk), (ii + 1, jj, kk), (ii, jj + 1, kk), (ii + 1, jj + 1, kk)]
            BF.append(fam + " " + " ".join("%d %d %d" % c for c in cs))
    X, H, tag, _, _ = D2.mesh(S, V)
    xs = sorted(set(round(geom.CX - u, 9) for u in U) - {round(geom.CX, 9), -6.0, -0.46})
    zs = sorted(set(round(w, 9) for w in W) - {0.0, 4.0})
    rep = {"@@XSPLIT@@": " ".join("%.9g" % (x * m) for x in xs), "@@ZSPLIT@@": " ".join("%.9g" % (z * m) for z in zs),
           "@@YSPLIT@@": "", "@@YTOP@@": "%.9g" % (YB[-1] * m),
           "@@XL@@": " ".join("%.10g" % (x * m) for x in XL), "@@YL@@": " ".join("%.10g" % (y * m) for y in YB),
           "@@ZL@@": " ".join("%.10g" % (w * m) for w in W),
           "@@VERTS@@": tclrows(VR), "@@VPOINTS@@": tclrows(VP), "@@EDGES@@": tclrows(ER), "@@BFACES@@": tclrows(BF),
           "@@ECURVES@@": tclrows(EC), "@@NVERT@@": str(len(verts)), "@@NCELLS@@": str(len(H)), "@@NCELLS2@@": str(2 * len(H))}
    t = TPL
    for k_, v_ in rep.items(): t = t.replace(k_, v_)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "build_OHNE_B10.rpl"), "w", newline="\n").write(t)
    print("vertices", len(verts), "edges", len(ER), "faces", len(BF), "curve edges", len(EC), "cells", len(H))
    return dict(nvert=len(verts), nedges=len(ER), nfaces=len(BF), ncurve=len(EC), cells=len(H))


def curve_of(s, A, B):
    """CAD curve name for an edge lying on two surfaces (by location)."""
    s = set(s)
    if s == {"TRACK"} and abs(A[2] - 1.8) < 1e-9 and abs(B[2] - 1.8) < 1e-9: return "EDGE40"
    if len(s) < 2: return None
    if {"FRONT-TOP", "BALL-FRONT-PERIODIC-FACE"} <= s: return "EDGE29"
    for hp, nm in (("SHEET", "SHEET"), ("SHEET_TOP", "SHEETTOP")):
        if hp in s and len(s) == 2:
            o = (s - {hp}).pop()
            return {"SYM-PLANE-YZ": nm + "_X354", "SYMMETRY-PLANE": nm + "_Z0", "SIDE": nm + "_Z4",
                    "BALL-FRONT-PERIODIC-FACE": ("EDGE29" if hp == "SHEET" else "SHEETTOP_XW")}.get(o)
    mid = 0.5 * (A + B); x, y, z = mid
    ex = lambda v: abs(x - v) < 1e-6
    ez = lambda v: abs(z - v) < 1e-6
    if s == {"BALL", "SYM-PLANE-YZ"}: return "EDGE35"
    if s == {"BALL", "SYMMETRY-PLANE"}: return "EDGE38"
    if s == {"BALL", "BALL-FRONT-PERIODIC-FACE"}: return "EDGE26"
    if s == {"BALL", "SIDE"}: return "EDGE41"
    if s == {"TRACK", "SYM-PLANE-YZ"}: return "EDGE34" if z < 1.8 - 1e-9 else "EDGE37"
    if s == {"TRACK", "SYMMETRY-PLANE"}: return "EDGE39"
    if s == {"TRACK", "SIDE"}: return "EDGE42"
    if s == {"TRACK", "FRONT-INLET"}: return "EDGE18" if z < 1.8 - 1e-9 else "EDGE19"
    if s == {"FRONT-TOP", "FRONT-INLET"}: return "EDGE21"
    if s == {"FRONT-TOP", "SIDE"}: return "EDGE32"
    if s == {"FRONT-TOP", "SYMMETRY-PLANE"}: return "EDGE31"
    if s == {"FRONT-TOP", "BALL-FRONT-PERIODIC-FACE"}: return "EDGE29"
    if s == {"BALL-FRONT-PERIODIC-FACE", "SIDE"}: return "EDGE28"
    if s == {"BALL-FRONT-PERIODIC-FACE", "SYMMETRY-PLANE"}: return "EDGE27"
    if s == {"SYM-PLANE-YZ", "SIDE"}: return "EDGE36"
    if s == {"SYM-PLANE-YZ", "SYMMETRY-PLANE"}: return "EDGE33"
    if s == {"FRONT-INLET", "SIDE"}: return "EDGE20"
    if s == {"FRONT-INLET", "SYMMETRY-PLANE"}: return "EDGE30"
    return None


if __name__ == "__main__":
    r = main(sys.argv[1], sys.argv[2])
    json.dump(r, open(os.path.join(sys.argv[2], "_rpl_stats.json"), "w"))
