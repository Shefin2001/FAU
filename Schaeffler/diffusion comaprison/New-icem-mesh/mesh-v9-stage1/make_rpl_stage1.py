"""[OPUS] Stage 1 test for mesh-v9: does a part-restricted split leave Sim2's box blocks node-for-node unchanged?
Builds build_STAGE1.rpl = build_SIM2GAP.rpl (Sim2 gap blocking, steps 1-8) + test steps 9-14:
  9  split the rear column (x 3.1539-3.54) at Sim2 node line i = 73 (x 3.3056): buffer x 3.1539-3.3056, outside 3.3056-3.54
 10  place the new vertices exactly on Sim2 nodes, edge parameters (x sub-edges uniform 12 / 18 nodes = Sim2's rear law)
 11  move the 'box' (front, x 1.6135-3.1539) and buffer blocks into part GAPBOX
 12  split the across-gap (SHEET) level with 'm SOLID VORFN' only -> only the outside blocks should be split
 13  place the 8 mid vertices on Sim2's 5th layer nodes, edge parameters of all new sub-edges
 14  save the state
Pass: the box nodes (Sim2 grid i <= 62, every z and layer) stay within 0.01 um of Sim2 (stage1_compare.py).
usage: python make_rpl_stage1.py"""
import numpy as np, pathlib, re
HERE = pathlib.Path(__file__).parent
SRC = HERE.parent / "Sim2-gap-hexa" / "build_SIM2GAP.rpl"
G = np.load(r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad/gapgrid.npy") * 1e-3   # m
I_BUF, I_OUT = 62, 73            # x node lines: box/buffer, buffer/outside
JZ = [0, 43, 98, 102]            # z node lines of the lattice k = 0..3
f = lambda p: " ".join(f"{v:.12g}" for v in p)
src = SRC.read_text(encoding="utf-8").replace("\r\n", "\n")
src = src.replace("build_SIM2GAP_log.txt", "build_STAGE1_log.txt").replace("build_SIM2GAP_state.blk", "build_STAGE1_sim2part_state.blk")
src = src.replace("::SIM2GAP_SCRIPT", "::STAGE1_SCRIPT").replace("_sim2gap_tmp.blk", "_stage1_tmp.blk")
# drop the closing of the original (log close + brace) so the test steps run in the same uplevel block
i_done = src.rfind('log "Done. Next:'); assert i_done > 0 and src[i_done:].rstrip().endswith("close $LOGF\n}"), "unexpected end of build_SIM2GAP.rpl"
src = src[:i_done]
# keep block ids in state(): extend the SUPERBLOCKS parse
old = """    set LIVE {}
    foreach {all b mat vs} [regexp -all -inline {\\{ (\\d+) 2 2 2 (-?\\d+) \\S+ \\S+ \\S+ \\{ ([\\d\\s]+)\\}} [string range $t $j $k]] {
        if {$mat != -1} { foreach v [string trim $vs] { if {[lsearch -exact $LIVE $v] < 0} { lappend LIVE $v } } }
    }"""
new = """    set LIVE {}; global BLK BMAT; catch {unset BLK}; catch {unset BMAT}; array set BLK {}; array set BMAT {}
    foreach {all b mat vs} [regexp -all -inline {\\{ (\\d+) 2 2 2 (-?\\d+) \\S+ \\S+ \\S+ \\{ ([\\d\\s]+)\\}} [string range $t $j $k]] {
        if {$mat != -1} { set BLK($b) [string trim $vs]; set BMAT($b) $mat; foreach v [string trim $vs] { if {[lsearch -exact $LIVE $v] < 0} { lappend LIVE $v } } }
    }"""
assert old in src, "state() block parse not found"
src = src.replace(old, new)
src = src.replace("global WD VX VT LIVE FACES FAMS RAT EC", "global WD VX VT LIVE FACES FAMS RAT EC BLK BMAT")

# targets
T9 = []      # new vertices of the x split at i = 73: (tag j k, xyz)  j 0 track / 1 ball
for k, jz in enumerate(JZ):
    for j, kk in ((0, 0), (1, 10)):
        T9.append((f"3 {j} {k}", G[I_OUT, jz, kk]))
T13 = []     # mid vertices (layer node 5) at i = 73 (lattice 3) and i = 90 (lattice 2)
for li, gi in ((3, I_OUT), (2, 90)):
    for k, jz in enumerate(JZ):
        T13.append((f"{li} m {k}", G[gi, jz, 5]))
def first_layer(gi, jz):
    P = G[gi, jz]; d = np.linalg.norm(np.diff(P, axis=0), axis=1); return d[0], d[4], d.sum()

lines = []
A = lines.append
A("\n# =============================== STAGE 1 TEST STEPS (mesh-v9 feasibility) ===============================")
A("set T9 {"); [A(f"{{{t} {f(p)}}}") for t, p in T9]; A("}")
A("set T13 {"); [A(f"{{{t} {f(p)}}}") for t, p in T13]; A("}")
A(r'''proc newverts {known} {
    global LIVE; set out {}
    foreach v $LIVE { if {[lsearch -exact $known $v] < 0} { lappend out $v } }
    return $out
}
proc assign {targets known} {
    # each target -> nearest NEW live vertex; returns list of {tag id dist}
    global VX; set nv [newverts $known]; set res {}; set used {}
    foreach r $targets {
        set tag [lrange $r 0 2]; foreach {x y z} [lrange $r 3 5] break
        set best ""; set bd 1e9
        foreach v $nv { if {[lsearch -exact $used $v] >= 0} continue
            foreach {a b c} $VX($v) break; set d [expr {sqrt(($a-$x)**2+($b-$y)**2+($c-$z)**2)}]
            if {$d < $bd} { set bd $d; set best $v } }
        lappend used $best; lappend res [list $tag $best $bd]
    }
    return $res
}
set KNOWN {}; foreach r $VERTS { foreach {i j k} $r break; lappend KNOWN $ID($i,$j,$k) }

log "=== 9. split the rear column at Sim2 x node line 73 (x 3.3056 mm)"
state; set n0 [llength $LIVE]
run "ic_hex_split_grid $ID(1,0,0) $ID(2,0,0) [expr {11.0/28.0}] m $PART VORFN"
state; log "  live vertices $n0 -> [llength $LIVE] (expected +8)"
if {[llength $LIVE] != $n0 + 8} { error "x split gave [expr {[llength $LIVE]-$n0}] new vertices, expected 8" }
foreach r [assign $T9 $KNOWN] { foreach {tag v d} $r break; foreach {i j k} $tag break; set ID($i,$j,$k) $v
    log "  vertex ($tag) = $v, [format %.3e $d] m from its Sim2 node"; lappend KNOWN $v }
log "=== 10. place the new vertices on the Sim2 nodes; edge parameters"
foreach r $T9 { set tag [lrange $r 0 2]; foreach {i j k} $tag break; foreach {x y z} [lrange $r 3 5] break
    run "ic_hex_set_node_location x $x y $y z $z $ID($i,$j,$k)" }
# curve of each new vertex = curve of the rear x edge it sits on
foreach {j k c} {0 0 EDGE28  1 0 EDGE27  0 3 EDGE26  1 3 EDGE25  0 2 EDGE29} { tryc "ic_hex_move_node $ID(3,$j,$k) $c" }
proc setm {a b n h1 h2 r law} { global LAWOK
    set nm $LAWOK($law)
    if {[catch {uplevel #0 "ic_hex_set_mesh $a $b n $n h1 $h1 h2 $h2 r1 $r r2 $r lmax 0 $nm unlocked"} res]} { log "  !! set_mesh $a $b: $res"; return 0 }
    log "  > ic_hex_set_mesh $a $b n $n h1 $h1 h2 $h2 r1 $r r2 $r lmax 0 $nm unlocked"; return 1 }
foreach k {0 1 2 3} { foreach j {0 1} {
    setm $ID(1,$j,$k) $ID(3,$j,$k) 12 0 0 2 1
    setm $ID(3,$j,$k) $ID(2,$j,$k) 18 0 0 2 1 } }
''')
# buffer column x73 vertical edges: bigeometric with Sim2's first layer (buffer is informational)
for k, jz in enumerate(JZ):
    h1, hm, H = first_layer(I_OUT, jz)
    A(f"setm $ID(3,0,{k}) $ID(3,1,{k}) 11 {h1:.6g} {h1:.6g} 1.1 0")
# z edges at x73: same counts/laws as the x = 3.54 column (lattice 2)
A(r'''foreach {k1 k2 n law h1 h2} {0 1 44 1 1.38975e-05 1.38975e-05  1 2 56 4 1.4e-05 3.2e-05  2 3 5 1 3.14362e-05 3.14362e-05} {
    foreach j {0 1} { setm $ID(3,$j,$k1) $ID(3,$j,$k2) $n $h1 $h2 2 $law } }

log "=== 11. box (x 1.6135-3.1539) and buffer (3.1539-3.3056) blocks -> part GAPBOX"
catch {ic_geo_new_family GAPBOX}
state
set xo [lindex $VX($ID(3,0,0)) 0]; set mark {}
# a block is box or buffer when its centroid lies upstream of the x = 3.3056 node line (vertices on the tilted
# columns differ by up to 0.2 um in x, so a vertex-wise test is not robust)
foreach b [array names BLK] { set sx 0.0
    foreach v $BLK($b) { set sx [expr {$sx + [lindex $VX($v) 0]}] }
    if {$sx / [llength $BLK($b)] < $xo} { lappend mark $b } }
log "  blocks to GAPBOX: $mark (expected 6)"
run "ic_hex_mark_blocks unmark"
foreach b $mark { run "ic_hex_mark_blocks superblock $b" }
run "ic_hex_change_element_id GAPBOX"
state
set gi [expr {[lsearch -exact $FAMS GAPBOX]}]; set si [expr {[lsearch -exact $FAMS $PART]}]
foreach b [lsort -integer [array names BLK]] { log "  block $b material index $BMAT($b) ([lindex $FAMS [expr {$BMAT($b)-1}]])" }

log "=== 12. across-gap split with m $PART VORFN only (GAPBOX not listed)"
set n0 [llength $LIVE]
run "ic_hex_split_grid $ID(2,0,0) $ID(2,1,0) 0.5 m $PART VORFN"
state; set dn [expr {[llength $LIVE]-$n0}]
log "  live vertices $n0 -> [llength $LIVE]: +$dn (restricted split: +8; split through the box too: +16)"
if {$dn != 8} { log "  !! the split was NOT restricted to the outside blocks (+$dn). Stop here and send this log." }
foreach r [assign $T13 $KNOWN] { foreach {tag v d} $r break; set ID([join $tag ,]) $v
    log "  mid vertex ($tag) = $v, [format %.3e $d] m from its Sim2 node"; lappend KNOWN $v }

log "=== 13. mid vertices on Sim2 layer-5 nodes; sub-edge parameters"
foreach r $T13 { set tag [lrange $r 0 2]; foreach {x y z} [lrange $r 3 5] break
    run "ic_hex_set_node_location x $x y $y z $z $ID([join $tag ,])" }
''')
for li, gi in ((3, I_OUT), (2, 90)):
    for k, jz in enumerate(JZ):
        P = G[gi, jz]; d = np.linalg.norm(np.diff(P, axis=0), axis=1)
        A(f"setm $ID({li},0,{k}) $ID({li},m,{k}) 6 {d[0]:.6g} {d[4]:.6g} 1.1 0")
        A(f"setm $ID({li},m,{k}) $ID({li},1,{k}) 6 {d[5]:.6g} {d[9]:.6g} 1.1 0")
A(r'''foreach k {0 1 2 3} { setm $ID(3,m,$k) $ID(2,m,$k) 18 0 0 2 1 }
foreach li {3 2} { foreach {k1 k2 n law h1 h2} {0 1 44 1 1.38975e-05 1.38975e-05  1 2 56 4 1.4e-05 3.2e-05  2 3 5 1 3.14362e-05 3.14362e-05} {
    setm $ID($li,m,$k1) $ID($li,m,$k2) $n $h1 $h2 2 $law } }

state [file join $WD build_STAGE1_state.blk]
log "=== 14. saved build_STAGE1_state.blk. Live vertices [llength $LIVE] (expected 24 + 8 + 8 = 40)"
log "Done. Next: Pre-Mesh (Project faces on), expect 91,800 hexa and 103,103 nodes; export the HALF mesh (no mirror) to Fluent as STAGE1_half.msh"
close $LOGF
}''')
out = src.rstrip() + "\n" + "\n".join(lines) + "\n"
(HERE / "build_STAGE1.rpl").write_text(out, encoding="utf-8")
print("written build_STAGE1.rpl", len(out.splitlines()), "lines")
