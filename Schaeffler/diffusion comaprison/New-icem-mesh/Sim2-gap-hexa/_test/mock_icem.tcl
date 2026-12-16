# [OPUS] Minimal stand-in for the ICEM hexa Tcl commands used by build_SIM2GAP.rpl (dry run of the script logic).
# Structured lattice model: one vertex per lattice index (i j k); splits insert a lattice plane with straight-line
# interpolation; edge->curve associations are inherited by sub-edges and by split vertices (type 1).
# usage: tclsh mock_icem.tcl ../build_SIM2GAP.rpl
set NX {0 1}; set NY {0 1}; set NZ {0 1}         ;# lattice plane labels (ordered)
array set VID {}; array set XYZ {}; array set TYP {}; array set TGT {}
array set ECV {}; array set FPROJ {}; array set RAT {}
set NEXT 0
set FAMILIES {GAP-FRONT GAP-BALL-FRONT GAP-SYMPLANE-FRONT GAP-SIDE-FRONT GAP-TRACK-FRONT ORFN GAP-HEXAMESH_1/GAP-HEXAMESH_HEXAMESH-GAP1_1 SOLID}
set LAWCODE [dict create default 0 bigeometric 0 uniform 1 hyperbolic 2 poisson 3 geo1 4 geo2 5 exp1 6 exp2 7]
proc mess {s} {}
proc newv {i j k x y z} {
    global VID XYZ TYP TGT NEXT
    set VID($i,$j,$k) $NEXT; set XYZ($NEXT) [list $x $y $z]; set TYP($NEXT) 3; set TGT($NEXT) 0; incr NEXT
}
proc ic_hex_initialize_mesh {args} {
    # geometry box + 0.2 mm (the real initial block comes from the untrimmed spline extents)
    foreach i {0 1} x {0.0014 0.0037} { foreach j {0 1} y {0.00185 0.00235} { foreach k {0 1} z {-0.0002 0.0021} { newv $i $j $k $x $y $z } } }
}
proc lat {v} { global VID; foreach k [array names VID] { if {$VID($k) == $v} { return [split $k ,] } }; error "no vertex $v" }
proc ic_hex_set_node_location {xk x yk y zk z v} { global XYZ; set XYZ($v) [list $x $y $z] }
proc ic_hex_move_node {v name} {
    global TYP TGT
    if {[string match VERT* $name]} { set TYP($v) 0 } elseif {[string match EDGE* $name]} { set TYP($v) 1 } else { error "cannot find point $name" }
    set TGT($v) $name
}
proc ekey {a b} { return [join [lsort -integer [list $a $b]] ,] }
proc ic_hex_set_edge_projection {a b z o c} {
    global ECV
    set la [lat $a]; set lb [lat $b]; set d 0
    foreach p $la q $lb { if {$p != $q} { incr d } }
    if {$d != 1} { error "no such edge $a $b" }
    set ECV([ekey $a $b]) $c
}
proc ic_hex_project_face {kw verts famno fam} { global FPROJ; set FPROJ([join [lsort -integer $verts] ,]) $famno }
proc ic_hex_set_mesh {a b args} {
    global RAT LAWCODE
    array set o {}
    set law [lindex $args end-1]
    foreach {k v} [lrange $args 0 end-2] { set o($k) $v }
    if {![dict exists $LAWCODE $law]} { error "unknown law $law" }
    set RAT($a,$b) [list $o(h1) $o(r1) $o(h2) $o(r2) 0 [dict get $LAWCODE $law] $o(lmax) $o(n)]
}
proc ic_hex_split_grid {a b frac m part vorfn} {
    global VID XYZ TYP TGT ECV NX NY NZ
    set la [lat $a]; set lb [lat $b]
    set ax -1
    foreach p $la q $lb n {0 1 2} { if {$p != $q} { if {$ax >= 0} { error "not an edge" }; set ax $n } }
    if {$ax < 0} { error "not an edge" }
    set L [lindex {NX NY NZ} $ax]
    upvar #0 $L planes
    set p0 [lindex $la $ax]; set p1 [lindex $lb $ax]
    if {$p0 > $p1} { foreach {p0 p1} [list $p1 $p0] break; set frac [expr {1.0-$frac}] }
    if {[expr {[lsearch $planes $p1] - [lsearch $planes $p0]}] != 1} { error "not adjacent" }
    set pn [expr {($p0+$p1)/2.0}]
    set planes [lsort -real [concat $planes $pn]]
    # new vertices of the plane: interpolate along each lattice line
    set others {}
    foreach n {0 1 2} { if {$n != $ax} { lappend others [set [lindex {NX NY NZ} $n]] } }
    foreach u [lindex $others 0] {
        foreach w [lindex $others 1] {
            set i0 [list $u $w]; set i0 [linsert $i0 $ax $p0]; set i1 [lreplace $i0 $ax $ax $p1]; set inew [lreplace $i0 $ax $ax $pn]
            set v0 $VID([join $i0 ,]); set v1 $VID([join $i1 ,])
            foreach {x0 y0 z0} $XYZ($v0) break; foreach {x1 y1 z1} $XYZ($v1) break
            set f $frac
            newv {*}$inew [expr {$x0+$f*($x1-$x0)}] [expr {$y0+$f*($y1-$y0)}] [expr {$z0+$f*($z1-$z0)}]
            set vn $VID([join $inew ,])
            set k [ekey $v0 $v1]
            if {[info exists ECV($k)]} {
                set ECV([ekey $v0 $vn]) $ECV($k); set ECV([ekey $vn $v1]) $ECV($k); unset ECV($k)
                set TYP($vn) 1; set TGT($vn) $ECV([ekey $v0 $vn])
            } elseif {[lsearch {0 1} [lindex $inew 1]] >= 0 && $ax != 1} {
                set TYP($vn) 2
            }
        }
    }
}
proc ic_hex_save_blocking {f} {
    global VID XYZ TYP ECV FPROJ RAT NX NY NZ FAMILIES
    set o [open $f w]
    puts $o "FAMILIES\n\{"; foreach fm $FAMILIES { puts $o "$fm 1" }; puts $o "\}"
    puts $o "NODES new_numbering\n\{"
    foreach k [lsort [array names VID]] { set v $VID($k); foreach {x y z} $XYZ($v) break; puts $o "$x $y $z $TYP($v) 0 $v x 0 \{ [split $k ,] \}" }
    puts $o "\}\nSUPERBLOCKS\n\{"
    set bid 0
    foreach i [lrange $NX 0 end-1] i2 [lrange $NX 1 end] {
      foreach j [lrange $NY 0 end-1] j2 [lrange $NY 1 end] {
        foreach k [lrange $NZ 0 end-1] k2 [lrange $NZ 1 end] {
            set vs {}
            foreach c [list "$i,$j,$k" "$i2,$j,$k" "$i,$j2,$k" "$i2,$j2,$k" "$i,$j,$k2" "$i2,$j,$k2" "$i,$j2,$k2" "$i2,$j2,$k2"] { lappend vs $VID($c) }
            puts $o "\{ $bid 2 2 2 8 0:0:0 1:0:0 2:0:0 \{ $vs \} $bid 0 0 \}"; incr bid
      } } }
    puts $o "\}\nSUPERFACES\n\{"
    # boundary faces normal to y (ball/track) and all others with family 0
    foreach i [lrange $NX 0 end-1] i2 [lrange $NX 1 end] {
        foreach k [lrange $NZ 0 end-1] k2 [lrange $NZ 1 end] {
            foreach j [list [lindex $NY 0] [lindex $NY end]] {
                set vs [list $VID($i,$j,$k) $VID($i,$j,$k2) $VID($i2,$j,$k) $VID($i2,$j,$k2)]
                set key [join [lsort -integer $vs] ,]
                set fm [expr {[info exists FPROJ($key)] ? $FPROJ($key) : 0}]
                puts $o "\{ 2 2 $fm\n $vs \}"
    } } }
    puts $o "\}\nEDGE_CURVES no_interpolate node_nums\n\{"
    foreach k [array names ECV] { foreach {a b} [split $k ,] break; puts $o "$a $b 0\n\{\n1 0 0 1\n\}" }
    puts $o "\}\nDEFAULT_BUNCHING_LAW default 2\nEDGE_RATIOS node_nums\n\{"
    foreach k [array names RAT] { foreach {a b} [split $k ,] break; puts $o "$a $b [lrange $RAT($k) 0 6]" }
    puts $o "\}\nreturn"
    close $o
}
# ---- run the replay script the way ICEM does (inside a proc)
proc runit {f} { source $f }
runit [lindex $argv 0]
# ---- dump the final model for the Python cross-check
set o [open [file join [file dirname [lindex $argv 0]] _test mock_result.txt] w]
foreach k [lsort [array names VID]] { set v $VID($k); puts $o "V $v $k $XYZ($v) $TYP($v) $TGT($v)" }
foreach k [array names ECV] { puts $o "C $k $ECV($k)" }
foreach k [array names RAT] { puts $o "R $k $RAT($k)" }
foreach k [array names FPROJ] { puts $o "F $k $FPROJ($k)" }
puts $o "PLANES $NX | $NY | $NZ"
close $o
puts "mock run finished"
