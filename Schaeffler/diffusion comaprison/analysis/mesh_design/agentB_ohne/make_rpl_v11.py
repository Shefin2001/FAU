"""[OPUS] Write the ICEM replay script for mesh-v9 (design_v11): v8's H-grid outside, Simulation 2's gap box inside.
usage: python make_rpl_v11.py V.npy OUTDIR
Box (x 1.6135-3.54, z 0-1.9265): Sim2's vertices (exact .blk coordinates), its point/curve associations, its 26
edge->curve associations and its 46 edge laws (law names confirmed by reading the stored law code back, as in
build_SIM2GAP.rpl), its ball faces on S2-BALL; the box track faces on S2-TRACK (Sim2 left them on the default
nearest-surface projection; in v9 the CAD TRACK lies on top of them, so they are named explicitly).
Box + buffer ring (x 1.54-1.6135, z 1.9265-2.0) form part GAPBOX while the y = 2.6 (SHEET) split runs, which lists
only the fluid part; GAPBOX is merged back into the fluid part at the end. Everything else follows make_rpl_v10."""
import sys, os, json, numpy as np
import design_v11 as D2, geom
from emu4 import Lattice
from make_rpl_v10 import curve_of, tclrows

SIM2 = "../../../New-icem-mesh/Sim2-gap-hexa/_sim2gap_design.json"
IB, JB = D2.IBOX, D2.JBOX


def s2v(ijk):                      # Sim2 (i: x 1.6135|3.1539|3.54, j: track|ball, k: z line) -> v9 lattice (i, j, k)
    i, j, k = ijk; return (2 - i, k, 2 * j)


def gapbox(bi, bj): return bi <= IB and bj <= JB
def boxblk(bi, bj): return bi < IB and bj < JB


TPL = r'''# =====================================================================================================
# build_OHNE_B11.rpl - ICEM CFD 2025 R2 replay script (agent B, mesh-v9 = v8 H-grid + the Simulation 2 gap box)
# for ohne-pressure-outlet-triangle_v9.prj (tin: CAD + mid-gap SHEET + Sim2 box geometry S2_*; project_bspline 0).
# Box x 1.6135-3.54, z 0-1.9265: Sim2's blocking, vertices, associations and edge laws, 10 layers, no SHEET.
# Expected cells: @@NCELLS@@ half (@@NCELLS2@@ mirrored about x = 3.54).
# Run: File > Open Project > ohne-pressure-outlet-triangle_v9.prj; File > Replay Scripts > Run from script file >
#      build_OHNE_B11.rpl. Log: build_OHNE_B11_log.txt next to this script.
# =====================================================================================================
set ::OHNEB11_SCRIPT [info script]
uplevel #0 {
set WD [file dirname $::OHNEB11_SCRIPT]
if {$WD eq "" || $WD eq "."} { set WD [pwd] }
set PART {FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_1/FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_FLUID_1}
set XSPLIT {@@XSPLIT@@}
set ZSPLIT {@@ZSPLIT@@}
set YTOP @@YTOP@@
set XL {@@XL@@}
set YL {@@YL@@}
set ZL {@@ZL@@}
set XBUF @@XBUF@@
set ZBUF @@ZBUF@@
# vertices: {i j k x y z} [m]
set VERTS {
@@VERTS@@
}
# box vertices (Sim2): {i j k type assoc}  type 0 = CAD point, 1 = CAD curve, 2 = surface (left to ICEM)
set VBOX {
@@VBOX@@
}
# other vertices on CAD points: {i j k POINT}
set VPOINTS {
@@VPOINTS@@
}
# box edges (Sim2 laws as stored in its .blk): {i1 j1 k1 i2 j2 k2 nodes h1 r1 h2 r2 lawcode}
set EBOX {
@@EBOX@@
}
# other edges: {i1 j1 k1 i2 j2 k2 nodes law h1 r1 h2}
set EDGES {
@@EDGES@@
}
# boundary faces: {FAMILY i1 j1 k1 i2 j2 k2 i3 j3 k3 i4 j4 k4}
set BFACES {
@@BFACES@@
}
# edges on curves: {i1 j1 k1 i2 j2 k2 CURVE}
set ECURVES {
@@ECURVES@@
}

set LOGF [open [file join $WD build_OHNE_B11_log.txt] w]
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
proc state {{f ""}} {
    global WD VX VT BLK BFULL FACES FAMS LV EDG RAT ECT DEADMAT
    if {$f eq ""} { set f [file join $WD _ohneb11_state.blk] }
    catch {file delete -force $f}
    uplevel #0 [list ic_hex_save_blocking $f]
    set fh [open $f r]; set t [read $fh]; close $fh
    catch {unset VX}; array set VX {}; catch {unset VT}; array set VT {}
    set i [string first "\nNODES" $t]; set j [string first "\nSUPERBLOCKS" $t]; set k [string first "\nSUPERFACES" $t]
    set e [string first "\nEDGE_CURVES" $t]; if {$e < 0} { set e [string length $t] }
    foreach line [split [string range $t $i $j] "\n"] {
        if {[regexp {^\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\d+)\s+x\s} $line -> x y z ty tg id]} { set VX($id) [list $x $y $z]; set VT($id) "$ty $tg" }
    }
    # superblocks: "{ id ni nj nk mat <index ranges> { ni*nj*nk vertex ids, i fastest } ... }".
    # A block that a part-restricted split left whole is written by ICEM as e.g. 2 3 2 with 12 ids;
    # its middle ids that no other block uses are virtual (not in NODES). BLK keeps the 8 corners.
    set BLK {}; catch {unset BFULL}; array set BFULL {}
    foreach {all b ni nj nk mat rng vs} [regexp -all -inline {\{ (\d+) (\d+) (\d+) (\d+) (-?\d+)\s+((?:\d+:\d+:\d+\s+)+)\{([\d\s]+)\}} [string range $t $j $k]] {
        set vs [string trim $vs]
        if {[llength $vs] != $ni*$nj*$nk} { log "  !! superblock $b: [llength $vs] ids for $ni x $nj x $nk"; continue }
        set cs {}
        foreach kk [list 0 [expr {$nk-1}]] { foreach jj [list 0 [expr {$nj-1}]] { foreach ii [list 0 [expr {$ni-1}]] {
            lappend cs [lindex $vs [expr {$ii + $ni*($jj + $nj*$kk)}]] } } }
        lappend BLK [list $b $mat $cs]
        set BFULL($b) [list $ni $nj $nk $vs]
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
    catch {unset RAT}; array set RAT {}
    set r [string first "\nEDGE_RATIOS" $t]
    if {$r >= 0} {
        foreach line [lrange [split [string range $t $r end] "\n"] 2 end] {
            if {[string trim $line] eq "\}"} break
            if {[regexp {^\s*(\d+)\s+(\d+)((\s+\S+){7})} $line -> a b rest]} { set RAT($a,$b) [string trim $rest] }
        }
    }
    set ECT [string range $t $e end]
    catch {unset LV}; array set LV {}
    catch {unset EDG}; array set EDG {}
    foreach b $BLK {
        foreach {id mat vs} $b break
        if {$mat == -1 || [lsearch -exact $DEADMAT $mat] >= 0} continue
        foreach {ni nj nk all} $BFULL($id) break
        foreach v $all { if {[info exists VX($v)]} { set LV($v) 1 } }
        # edges: along every index line of the superblock, between consecutive real vertices
        foreach {d n1 n2 n3} [list 0 $ni $nj $nk 1 $nj $ni $nk 2 $nk $ni $nj] {
            for {set p 0} {$p < $n2} {incr p} { for {set q 0} {$q < $n3} {incr q} {
                set line {}
                for {set r 0} {$r < $n1} {incr r} {
                    if {$d == 0} { set ix [expr {$r + $ni*($p + $nj*$q)}] } elseif {$d == 1} { set ix [expr {$p + $ni*($r + $nj*$q)}] } else { set ix [expr {$p + $ni*($q + $nj*$r)}] }
                    set v [lindex $all $ix]; if {[info exists VX($v)]} { lappend line $v }
                }
                if {!(($p == 0 || $p == $n2-1) && ($q == 0 || $q == $n3-1))} continue
                foreach a [lrange $line 0 end-1] c [lrange $line 1 end] { if {$a != $c} { set EDG($a,$c) 1; set EDG($c,$a) 1 } }
            } }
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
proc blocks_where {pred} {
    global BLK DEADMAT
    state
    set ids {}
    foreach b $BLK {
        foreach {id mat vs} $b break
        if {$mat == -1 || [lsearch -exact $DEADMAT $mat] >= 0} continue
        foreach {cx cy cz} [bcent $vs] break
        if {[expr $pred]} { lappend ids $id }
    }
    return $ids
}
proc to_part {ids part} {
    if {[llength $ids] == 0} { return }
    run "ic_hex_mark_blocks unmark"
    foreach id $ids { run "ic_hex_mark_blocks superblock $id" }
    run "ic_hex_change_element_id {$part}"
    run "ic_hex_mark_blocks unmark"
}
proc kill {pred} {
    global BLK DEADMAT
    set ids [blocks_where $pred]
    if {[llength $ids] == 0} { log "  (no blocks to delete for $pred)"; return }
    to_part $ids VORFN
    state
    foreach b $BLK { foreach {id mat vs} $b break; if {[lsearch -exact $ids $id] >= 0 && [lsearch -exact $DEADMAT $mat] < 0} { lappend DEADMAT $mat } }
    log "  deleted [llength $ids] blocks (dead material ids: $DEADMAT)"
}
# split along an axis at val, through an edge whose midpoint satisfies the optional predicate (mx my mz)
proc split_at {axis val {pred 1} {parts ""}} {
    global VX PART EDG
    if {$parts eq ""} { set parts "{$PART} VORFN" }
    state
    set ax [lsearch {x y z} $axis]
    set o1 [expr {($ax+1)%3}]; set o2 [expr {($ax+2)%3}]
    set best ""
    foreach key [lsort [array names EDG]] {
        foreach {a b} [split $key ,] break
        set pa $VX($a); set pb $VX($b)
        if {abs([lindex $pa $o1]-[lindex $pb $o1]) > 1e-9 || abs([lindex $pa $o2]-[lindex $pb $o2]) > 1e-9} continue
        set ca [lindex $pa $ax]; set cb [lindex $pb $ax]
        if {!($ca < $val && $cb > $val)} continue
        set mx [expr {([lindex $pa 0]+[lindex $pb 0])/2.0}]; set my [expr {([lindex $pa 1]+[lindex $pb 1])/2.0}]
        set mz [expr {([lindex $pa 2]+[lindex $pb 2])/2.0}]
        if {![expr $pred]} continue
        set best [list $a $b $ca $cb]; break
    }
    if {$best eq ""} { error "no edge crosses $axis = $val (predicate $pred)" }
    foreach {a b ca cb} $best break
    run "ic_hex_split_grid $a $b [expr {($val-$ca)/($cb-$ca)}] m $parts"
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
log "=== 2. splits x = -0.46 and the lattice x / z lines (full height, no y split yet)"
split_at x -0.00046
foreach x $XSPLIT { split_at x $x }
foreach z $ZSPLIT { split_at z $z }
state
set NV0 [array size LV]
log "  live vertices after the x / z splits: $NV0 (expected @@NV0@@)"

log "=== 3. box + buffer ring (x > [expr {$XBUF*1e3}] mm, z < [expr {$ZBUF*1e3}] mm) -> part GAPBOX"
catch {ic_geo_new_family GAPBOX}
set gb [blocks_where "\$cx > $XBUF && \$cz < $ZBUF"]
log "  GAPBOX blocks: [llength $gb] (expected @@NGB@@)"
if {[llength $gb] != @@NGB@@} { error "GAPBOX selection does not match the design" }
to_part $gb GAPBOX

log "=== 4. SHEET split y = 2.6 listing only the fluid part (GAPBOX must stay whole), inlet blocks above y = 2.6 deleted"
# only the fluid part: listing VORFN too splits ICEM's outer frame blocks next to the box (z < 0, x > 3.54)
# and puts a real vertex on the box's own edges on the symmetry and mirror planes (run of 20 Dec 2026)
split_at y 0.0026 {$mx < -0.00046} "{$PART}"
state
set NV1 [array size LV]
log "  live vertices $NV0 -> $NV1: +[expr {$NV1-$NV0}] (restricted split: +@@DSPLIT@@; through GAPBOX too: +@@DSPLITALL@@)"
# column check on every node ICEM wrote at y = 2.6 (live or not)
set nbox 0; set nout 0; set badc {}
array set SEEN {}
foreach id [array names VX] {
    foreach {a b c} $VX($id) break
    if {abs($b-0.0026) > 1e-8} continue
    if {$a < -0.006 - 1e-8 || $a > 0.00354 + 1e-8 || $c < -1e-8 || $c > 0.004 + 1e-8} continue   ;# ICEM's outer frame
    set inbox [expr {$a > $XBUF + 1e-8 && $c < $ZBUF - 1e-8}]
    if {$inbox} { incr nbox; lappend badc "$id ([format %.6f $a], [format %.6f $c])" } else { set SEEN([expr {round($a*1e7)}],[expr {round($c*1e7)}]) 1 }
}
set nout [array size SEEN]
log "  vertices at y = 2.6: outside columns [set nout] (expected @@DSPLIT@@), on box columns $nbox (expected 0)"
if {$nbox > 0} { log "  !! split vertices on box columns: $badc"; log "  !! the box edges would be cut: Stop and send this log."; error "split reached the box" }
if {$nout != @@DSPLIT@@ || $NV1 - $NV0 != @@DSPLIT@@} { log "  !! the y split did not reach every outside column. Stop and send this log."; error "split incomplete" }
kill {$cx < -0.00046 && $cy > 0.0026}

# ------------------------------------------------------------------- 5. lattice index -> vertex id
log "=== 5. identify the lattice vertices"
state
# nearest vertex within 2 um of each lattice position (lattice lines are >= 73 um apart). No rounding: x 1613.5 um and
# z 1926.5 um sit on a rounding edge, and ICEM stores them a hair lower (run of 23 Dec 2026: 17 vertices "missing")
array set ID {}; array set USED {}
set nmiss 0; set dmax 0.0
foreach r $VERTS {
    foreach {i j k} $r break
    set x0 [lindex $XL $i]; set y0 [lindex $YL $k]; set z0 [lindex $ZL $j]; set best ""; set bd 1e9
    foreach id [array names LV] {
        foreach {a b c} $VX($id) break
        set d [expr {sqrt(($a-$x0)*($a-$x0)+($b-$y0)*($b-$y0)+($c-$z0)*($c-$z0))}]
        if {$d < $bd} { set bd $d; set best $id }
    }
    if {$bd < 2e-6 && ![info exists USED($best)]} {
        set ID($i,$j,$k) $best; set USED($best) 1; if {$bd > $dmax} { set dmax $bd }
    } else { incr nmiss; log "  !! no vertex at lattice $i $j $k ($x0 $y0 $z0): nearest is $best at $VX($best), [format %.3f [expr {$bd*1e6}]] um away" }
}
log "  largest distance lattice position - vertex: [format %.6f [expr {$dmax*1e6}]] um"
log "  live vertices [array size LV] (expected @@NVERT@@), identified [array size ID], missing $nmiss"
if {$nmiss > 0 || [array size LV] != @@NVERT@@} { error "lattice vertices do not match the design" }

# ------------------------------------------------------------------- 6. vertices
log "=== 6. move [llength $VERTS] vertices to their designed positions (box: Sim2's .blk coordinates)"
foreach r $VERTS {
    foreach {i j k x y z} $r break
    if {[catch {uplevel #0 "ic_hex_set_node_location x $x y $y z $z $ID($i,$j,$k)"} res]} { log "  !! move $i $j $k: $res" }
}
proc place_box {} {
    global VBOX VERTS ID
    foreach r $VERTS { foreach {i j k x y z} $r break; set P($i,$j,$k) [list $x $y $z] }
    foreach r $VBOX {
        foreach {i j k ty as} $r break
        set v $ID($i,$j,$k); foreach {x y z} $P($i,$j,$k) break
        run "ic_hex_set_node_location x $x y $y z $z $v"
        if {$ty == 0} { run "ic_hex_move_node $v $as" } elseif {$ty == 1} { tryc "ic_hex_move_node $v $as" }
    }
}
log "=== 6b. box vertices -> Sim2 points / curves"
place_box
log "=== 6c. other vertices on CAD points"
foreach r $VPOINTS {
    foreach {i j k p} $r break
    if {[catch {uplevel #0 "ic_hex_move_node $ID($i,$j,$k) $p"} res]} { log "  !! move_node $i $j $k -> $p: $res" } else { log "  vertex $ID($i,$j,$k) -> point $p" }
}

# ------------------------------------------------------------------- 7. edges -> curves
log "=== 7. edges -> curves"
proc edge_curve_ok {a b} {
    global ECT
    return [expr {[regexp "\n$a $b " $ECT] || [regexp "\n$b $a " $ECT]}]
}
set EC_FORM ""
set ecforms {
    {ic_hex_set_edge_projection $a $b 0 1 $c}
    {ic_hex_set_edge_projection $a $b $c}
    {ic_hex_set_edge_projection [list $a $b] 0 1 $c}
}
set ntot 0
foreach r $ECURVES {
    foreach {i1 j1 k1 i2 j2 k2 c} $r break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    incr ntot
    set forms [expr {$EC_FORM ne "" ? [list $EC_FORM] : $ecforms}]
    foreach f $forms {
        set cmd [subst $f]
        if {[catch {uplevel #0 $cmd} res]} { log "    ($cmd failed: $res)"; continue }
        if {$EC_FORM eq ""} {
            state
            if {![edge_curve_ok $a $b]} { log "    ($cmd ran, but the edge shows no curve)"; continue }
            set EC_FORM $f; log "  edge association form: $f"
        }
        break
    }
}
state
set nver 0; set nbox 0; set nboxok 0
foreach r $ECURVES {
    foreach {i1 j1 k1 i2 j2 k2 c} $r break
    set ok [edge_curve_ok $ID($i1,$j1,$k1) $ID($i2,$j2,$k2)]; incr nver $ok
    if {[string match S2_* $c]} { incr nbox; incr nboxok $ok }
}
log "  edges on curves: $nver / $ntot (box: $nboxok / $nbox, expected @@NECBOX@@)"
log "=== 7b. box vertices back to their Sim2 positions after the edge association"
place_box

# ------------------------------------------------------------------- 8. faces -> families
log "=== 8. boundary faces -> families"
state
array set FKEY {}
foreach e $FACES { set FKEY([join [lsort -integer [lindex $e 1]] ,]) [lindex $e 1] }
array set NOK {}; array set NTOT {}
foreach r $BFACES {
    set fam [lindex $r 0]
    set f {}
    foreach {i j k} [lrange $r 1 end] { lappend f $ID($i,$j,$k) }
    set fi [lsearch -exact $FAMS $fam]
    if {![info exists NTOT($fam)]} { set NTOT($fam) 0; set NOK($fam) 0 }
    incr NTOT($fam)
    if {$fi < 0} { log "  !! family $fam not in the blocking FAMILIES list"; continue }
    set key [join [lsort -integer $f] ,]
    if {![info exists FKEY($key)]} { log "  !! face {$f} ($fam) not found in SUPERFACES"; continue }
    if {[catch {uplevel #0 [list ic_hex_project_face node_numbers $FKEY($key) [expr {$fi+1}] $fam]} res]} { log "  !! project_face {$f} $fam: $res" } else { incr NOK($fam) }
}
foreach fam [lsort [array names NTOT]] { log "  $fam: $NOK($fam) / $NTOT($fam) faces associated" }

# ------------------------------------------------------------------- 9. edge parameters
log "=== 9. box edges: Sim2 laws ([llength $EBOX] edges)"
set LAWNAMES(0) {default bigeometric BiGeometric}
set LAWNAMES(1) {uniform Uniform}
set LAWNAMES(4) {geo1 Geometric1 exp1}
array set LAWOK {}
set NFAIL 0
foreach r $EBOX {
    foreach {i1 j1 k1 i2 j2 k2 n h1 r1 h2 r2 law} $r break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    set names [expr {[info exists LAWOK($law)] ? [list $LAWOK($law)] : $LAWNAMES($law)}]
    set done 0
    foreach nm $names {
        set cmd "ic_hex_set_mesh $a $b n $n h1 $h1 h2 $h2 r1 $r1 r2 $r2 lmax 0 $nm unlocked"
        if {[catch {uplevel #0 $cmd} res]} { log "    ($cmd failed: $res)"; continue }
        if {[info exists LAWOK($law)]} { set done 1; break }
        state
        set got ""
        if {[info exists RAT($a,$b)]} { set got [lindex $RAT($a,$b) 5] } elseif {[info exists RAT($b,$a)]} { set got [lindex $RAT($b,$a) 5] }
        if {$got == $law} { set LAWOK($law) $nm; log "  > $cmd   (law $nm = code $law confirmed)"; set done 1; break }
        log "    ($nm gave law code '$got', want $law)"
    }
    if {!$done} { incr NFAIL; log "  !! box edge $a-$b: no law name gives code $law" }
}
log "  box edge failures: $NFAIL; laws: [array get LAWOK]"
log "=== 9b. other edges ([llength $EDGES])"
set NFAIL2 0
foreach e $EDGES {
    foreach {i1 j1 k1 i2 j2 k2 n law h1 r1 h2} $e break
    set a $ID($i1,$j1,$k1); set b $ID($i2,$j2,$k2)
    if {$law eq "uniform"} { set rest "n $n h1 0.0 h2 0.0 r1 2 r2 2 lmax 0 uniform unlocked" } else {
        set rest "n $n h1 $h1 h2 $h2 r1 2 r2 2 lmax 0 hyperbolic unlocked" }
    if {[catch {uplevel #0 "ic_hex_set_mesh $a $b $rest"} res]} { incr NFAIL2; log "  !! set_mesh $a $b: $res" }
}
log "  other edge failures: $NFAIL2"
log "=== 9c. box edges once more (a node count set on a parallel edge must not have changed a box law)"
foreach r $EBOX {
    foreach {i1 j1 k1 i2 j2 k2 n h1 r1 h2 r2 law} $r break
    if {![info exists LAWOK($law)]} continue
    tryc "ic_hex_set_mesh $ID($i1,$j1,$k1) $ID($i2,$j2,$k2) n $n h1 $h1 h2 $h2 r1 $r1 r2 $r2 lmax 0 $LAWOK($law) unlocked"
}

# ------------------------------------------------------------------- 10. GAPBOX back into the fluid part, audit
log "=== 10. GAPBOX blocks back into the fluid part"
set gb [blocks_where "\$cx > $XBUF && \$cz < $ZBUF"]
to_part $gb $PART
set t [state [file join $WD OHNE_B11.blk]]
set nty(0) 0; set nty(1) 0; set nty(2) 0
foreach r $VBOX {
    foreach {i j k ty} $r break
    set got [lindex $VT($ID($i,$j,$k)) 0]
    if {$got == $ty} { incr nty($ty) } else { log "  !! box vertex $ID($i,$j,$k) ($i $j $k) type $got, want $ty" }
}
log "  box vertex types as in Sim2: point $nty(0) / 10, curve $nty(1) / 11, surface $nty(2) / 3"
log "=== done. Blocking saved as OHNE_B11.blk."
log "    Next: Blocking > Pre-Mesh (Project faces on). Expected cells (half): @@NCELLS@@. Then MIRROR_AND_EXPORT.md."
catch {file delete -force [file join $WD _ohneb11_state.blk]}
close $LOGF
}
'''


def main(Vfile, out):
    D2.D.mesh = D2.mesh
    S = D2.setup(); V = np.load(Vfile)
    U, W, iw, NI, NJ, NK = S["U"], S["W"], S["iw"], S["NI"], S["NJ"], S["NK"]
    YB = [1.9, 2.6, 3.764]
    XL = [geom.CX - u for u in U]
    m = 1e-3
    s2 = json.load(open(SIM2))
    # ---- ICEM blocks: GAPBOX blocks are one block across the gap (k 0 -> 2)
    blocks = []
    for (bi, bj, bk) in zip(*np.nonzero(S["alive"])):
        if gapbox(bi, bj):
            if bk == 0: blocks.append((bi, bj, None))
        else:
            blocks.append((bi, bj, bk))
    def corners(b):
        bi, bj, bk = b
        ks = (0, 2) if bk is None else (bk, bk + 1)
        return [(bi + a, bj + c, k) for k in ks for c in (0, 1) for a in (0, 1)]
    live = sorted({v for b in blocks for v in corners(b)})
    hascol1 = {(i, j) for (i, j, k) in live if k == 1}
    # ---- vertices (box: Sim2 .blk coordinates)
    VB, VBOX = {}, []
    for r in s2["verts"]:
        v9 = s2v(r["ijk"]); VB[v9] = np.array(r["xyz"])
        VBOX.append("%d %d %d %d %s" % (*v9, r["type"], ("S2_" + r["assoc"]) if r["assoc"] else "{}"))
    assert set(VB) <= set(live)
    VR = ["%d %d %d %.12g %.12g %.12g" % (i, j, k, *(VB[(i, j, k)] if (i, j, k) in VB else V[i, j, k] * m)) for (i, j, k) in live]
    pts = {"VERT9": (3.54, 1.9, 0), "VERT15": (3.54, 1.902, 0), "VERT10": (3.54, 2.0, 1.8), "VERT17": (3.54, 2.0, 4),
           "VERT16": (3.54, 2.7826015246866, 4), "VERT8": (-0.46, 2.7826015246866, 0), "VERT12": (-0.46, 3.7637353562597, 4),
           "VERT13": (-0.46, 2.6, 0), "VERT14": (-0.46, 2.6, 4), "VERT11": (-6, 1.9, 0), "VERT7": (-6, 2.6, 0),
           "VERT4": (-6, 2.0, 1.8), "VERT5": (-6, 2.0, 4), "VERT6": (-6, 2.6, 4)}
    VP = []
    for nm, p in pts.items():
        d = {v: np.linalg.norm(V[v] - np.array(p)) for v in live}
        v = min(d, key=d.get); assert d[v] < 1e-6, (nm, p, v, d[v])
        if v in VB: continue                        # the box corner uses Sim2's point
        VP.append("%d %d %d %s" % (*v, nm))
    # ---- edges
    FK = D2.make_FK(S, V)
    L = Lattice(V, S["alive"], S["FU"], S["FW"], FK, S["face_surf"])
    s2e = {}
    for e in s2["edges"]:
        a, b = s2v(e["a"]), s2v(e["b"]); s2e[(a, b)] = e
    s2c = {}
    for e in s2["ecurves"]:
        a, b = s2v(e["a"]), s2v(e["b"]); s2c[frozenset((a, b))] = "S2_" + e["curve"]
    EB, ER, EC, seen = [], [], [], set()
    for b in blocks:
        bi, bj, bk = b
        ks = (0, 2) if bk is None else (bk, bk + 1)
        cand = []
        for k in ks:
            for c in (0, 1): cand.append((("i", bi, bj + c, k), (bi, bj + c, k), (bi + 1, bj + c, k)))
            for a in (0, 1): cand.append((("j", bi + a, bj, k), (bi + a, bj, k), (bi + a, bj + 1, k)))
        for a in (0, 1):
            for c in (0, 1):
                col = (bi + a, bj + c)
                if bk is None:
                    if col in hascol1: continue          # split column: its two halves come from the outer blocks
                    cand.append((("K", *col, 0), (*col, 0), (*col, 2)))
                else:
                    cand.append((("k", *col, bk), (*col, bk), (*col, bk + 1)))
        for key, v1, v2 in cand:
            if frozenset((v1, v2)) in seen: continue
            seen.add(frozenset((v1, v2)))
            if (v1, v2) in s2e or (v2, v1) in s2e:
                e = s2e.get((v1, v2)); a, b2 = v1, v2
                if e is None: e = s2e[(v2, v1)]; a, b2 = v2, v1
                EB.append("%d %d %d %d %d %d %d %g %g %g %g %d" % (*a, *b2, e["n"], e["h1"], e["r1"], e["h2"], e["r2"], e["law"]))
                if frozenset((v1, v2)) in s2c: EC.append("%d %d %d %d %d %d %s" % (*a, *b2, s2c[frozenset((v1, v2))]))
                continue
            assert key[0] != "K", ("unsplit gap column outside the Sim2 table", key)
            f = L.efrac(*key); n = len(f) - 1
            Le = float(np.linalg.norm(V[v2] - V[v1])) * m; d = np.diff(f)
            if n == 1 or np.ptp(d) < 1e-6 * d.mean():
                ER.append("%d %d %d %d %d %d %d uniform 0 2 0" % (*v1, *v2, n + 1))
            else:
                ER.append("%d %d %d %d %d %d %d hyperbolic %.6e 2 %.6e" % (*v1, *v2, n + 1, d[0] * Le, d[-1] * Le))
            cur = curve_of(L.edge_surfs(*key), V[v1], V[v2])
            if cur: EC.append("%d %d %d %d %d %d %s" % (*v1, *v2, cur))
    assert len(EB) == 46, len(EB)
    # ---- boundary faces
    BF, seenf = [], set()
    for b in blocks:
        bi, bj, bk = b
        kk = 0 if bk is None else bk; k0, k1 = (0, 2) if bk is None else (bk, bk + 1)
        for kind, a in (("i", 0), ("i", 1), ("j", 0), ("j", 1), ("k", 0), ("k", 1)):
            if kind == "i":
                ii = bi + a; fam = S["face_surf"]("i", ii, bj, kk)
                cs = [(ii, bj, k0), (ii, bj + 1, k0), (ii, bj, k1), (ii, bj + 1, k1)]
            elif kind == "j":
                jj = bj + a; fam = S["face_surf"]("j", bi, jj, kk)
                cs = [(bi, jj, k0), (bi + 1, jj, k0), (bi, jj, k1), (bi + 1, jj, k1)]
            else:
                lev = (k0, k1)[a]
                fam = S["face_surf"]("k", bi, bj, lev if bk is not None else (0 if a == 0 else 2))
                if bk is None and boxblk(bi, bj): fam = "S2-TRACK" if a == 0 else "S2-BALL"
                cs = [(bi, bj, lev), (bi + 1, bj, lev), (bi, bj + 1, lev), (bi + 1, bj + 1, lev)]
            key = frozenset(cs)
            if key in seenf or not fam or fam == "MIDGAP": continue
            seenf.add(key)
            BF.append(fam + " " + " ".join("%d %d %d" % c for c in cs))
    # ---- counts
    X, H, tag, _, _ = D2.mesh(S, V)
    ngb = sum(1 for b in blocks if b[2] is None)
    cols = {(i, j) for (i, j, k) in live}
    nv0 = len({(i, j, k) for (i, j) in cols for k in (0, 2)}) + 0
    # vertices before the y split: every lattice column has track + top vertex (inlet top at y = YTOP too)
    nv0 = len({(i, j) for i in range(NI) for j in range(NJ)}) * 2
    dsplit = len(hascol1); dall = NI * NJ
    xs = sorted(set(round(geom.CX - u, 9) for u in U) - {round(geom.CX, 9), -6.0, -0.46})
    zs = sorted(set(round(w, 9) for w in W) - {0.0, 4.0})
    rep = {"@@XSPLIT@@": " ".join("%.9g" % (x * m) for x in xs), "@@ZSPLIT@@": " ".join("%.9g" % (z * m) for z in zs),
           "@@YTOP@@": "%.9g" % (YB[-1] * m),
           "@@XL@@": " ".join("%.10g" % (x * m) for x in XL), "@@YL@@": " ".join("%.10g" % (y * m) for y in YB),
           "@@ZL@@": " ".join("%.10g" % (w * m) for w in W),
           "@@XBUF@@": "%.9g" % ((geom.CX - U[D2.IBUF]) * m), "@@ZBUF@@": "%.9g" % (W[D2.JBUF] * m),
           "@@VERTS@@": tclrows(VR), "@@VBOX@@": tclrows(VBOX), "@@VPOINTS@@": tclrows(VP), "@@EBOX@@": tclrows(EB),
           "@@EDGES@@": tclrows(ER), "@@BFACES@@": tclrows(BF), "@@ECURVES@@": tclrows(EC),
           "@@NVERT@@": str(len(live)), "@@NV0@@": str(nv0), "@@NGB@@": str(ngb), "@@DSPLIT@@": str(dsplit),
           "@@DSPLITALL@@": str(dall), "@@NECBOX@@": str(sum(1 for e in EC if " S2_" in e)),
           "@@NCELLS@@": str(len(H)), "@@NCELLS2@@": str(2 * len(H))}
    t = TPL
    for k_, v_ in rep.items(): t = t.replace(k_, v_)
    assert "@@" not in t
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "build_OHNE_B11.rpl"), "w", newline="\n").write(t)
    # export bookkeeping for the mirror guide
    nU, nW = S["nU"], S["nW"]; NL = sum(D2.D.NKC)
    sheet = sum(nU[bi] * nW[bj] for (bi, bj, bk) in blocks if bk == 0 and bi < iw)
    sym = sum(nW[bj] * (NL if bj <= JB else NL) for bj in range(NJ - 1))
    plane_nodes = (sum(nW) + 1) * (NL + 1)
    st = dict(vertices=len(live), blocks=len(blocks), gapbox_blocks=ngb, box_edges=len(EB), other_edges=len(ER),
              faces=len(BF), curve_edges=len(EC), box_curve_edges=sum(1 for e in EC if " S2_" in e),
              cells_half=int(len(H)), nodes_half=int(len(X)), sheet_quads=int(sheet), sym_quads=int(sym),
              s2_ball_quads=int(sum(nU[:IB]) * sum(nW[:JB])), s2_track_quads=int(sum(nU[:IB]) * sum(nW[:JB])),
              plane_nodes=int(plane_nodes), nodes_mirrored=int(2 * len(X) - plane_nodes), cells_mirrored=int(2 * len(H)),
              nv_before_y=nv0, y_split_new=dsplit)
    json.dump(st, open(os.path.join(out, "_rpl_stats.json"), "w"), indent=1)
    print(json.dumps(st))
    return st


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
