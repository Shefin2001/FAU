# [OPUS] mesh-v9 feasibility: stage 0 and stage 1 in ICEM

Both stages use the Sim2 gap project in `..\Sim2-gap-hexa\` (`SIM2GAP.prj`, which loads the original 24 Nov tin).
Only the half mesh is needed: no mirroring, no clean-up.

## Stage 0: can ICEM reproduce Sim2's gap box at all?
1. Start ICEM fresh. File → Open Project → `..\Sim2-gap-hexa\SIM2GAP.prj`.
2. File → Replay Scripts → Run from script file → `..\Sim2-gap-hexa\build_SIM2GAP.rpl`.
3. `build_SIM2GAP_log.txt` must show `edges on curves: 26 / 26`, `ball faces projected: 6 / 6`, `edge parameter failures: 0`, and no `!!` line.
4. Blocking tree → tick **Pre-Mesh** → Yes (Project faces on, no smoothing). Expect **91,800** hexa.
5. Right-click Pre-Mesh → **Convert to Unstruct Mesh**. Mesh info: **91,800** HEXA_8, **103,103** nodes.
6. Output → Select Solver → Ansys Fluent. Output → **Write Input** → Fluent 3D → save as `S0_half.msh` in this folder.

## Stage 1: does a SHEET split restricted to the outside blocks leave the box unchanged?
7. Close ICEM (do not save), start fresh, open `..\Sim2-gap-hexa\SIM2GAP.prj` again.
8. Replay `build_STAGE1.rpl` from **this** folder. It builds the Sim2 blocking (steps 1-8), then:
   - step 9: splits the contact column at x = 3.3056 mm (on a Sim2 node line) into a buffer and an "outside" part;
   - step 11: moves the box (x 1.6135-3.1539) and buffer blocks to a new part **GAPBOX**;
   - step 12: splits across the gap with only part SOLID listed, so only the outside blocks should be cut.
9. Check `build_STAGE1_log.txt`:
   - step 9: `live vertices 24 -> 32 (expected +8)`;
   - step 11: `blocks to GAPBOX: ... (expected 6)` with six block ids, and those six blocks listed as GAPBOX;
   - step 12: `+8`. **If it says +16 or shows `!!`, the split went through the box: stop and send the log**;
   - step 14: `Live vertices 40`.
10. Pre-Mesh → Yes. Expect **91,800** hexa (same as stage 0: the splits only re-group nodes).
11. Convert to Unstruct Mesh (both parts GAPBOX and SOLID visible). Mesh info: 91,800 HEXA_8, **103,103** nodes.
12. Write Input → Fluent 3D → `S1_half.msh` in this folder.

## Check
```
python stage1_compare.py S0_half.msh
python stage1_compare.py S1_half.msh
```
- **Stage 0 PASS:** all three regions < 0.01 um. ICEM reproduces Sim2 from the blocking.
- **Stage 1 PASS:** region `box (i <= 62)` < 0.01 um. The restricted split and the neighbouring blocks do not change the box.
  The buffer and outside regions are informational (their new edge laws are not Sim2's).
- Or send me the two .msh files, `build_STAGE1_log.txt` and `build_STAGE1_state.blk`.

Dry run: `tclsh _test/mock_stage1.tcl build_STAGE1.rpl` (Tcl stand-in for ICEM): 32 → 40 vertices, 6 blocks to GAPBOX, +8 on the restricted split, no `!!`.
