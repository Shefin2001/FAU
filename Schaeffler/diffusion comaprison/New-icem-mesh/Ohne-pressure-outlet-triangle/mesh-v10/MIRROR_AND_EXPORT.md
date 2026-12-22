# mesh-v10 (B12): build, mirror and export in ICEM

These are the v8 steps (`../mesh-v8/MIRROR_AND_EXPORT.md`) with the v10 numbers (identical to v9: only edge laws changed), plus one step to merge Sim2's box walls into BALL and TRACK. All expected counts come from the emulator.

**Selection:**
- **v** selects everything visible.
- **Middle-click** confirms; right-click cancels.
- After each selection, compare "Selecting … N elements" with the expected N.

## Part 0: Stage 1 first (recommended)
Run the stage 1 test (`../../mesh-v9-stage1/RUN_STAGE0_1.md`) first. If it fails, v10 fails at the same point (step 4 of the log).

## Part 1: Build the half mesh
1. **Open the project:** File → Open Project → `ohne-pressure-outlet-triangle_v10.prj`. The tin loads with `project_bspline 0`.
2. **Replay the script:** File → Replay Scripts → Run from script file → `build_OHNE_B12.rpl`.
   - It writes `build_OHNE_B12_log.txt` and saves the blocking as `OHNE_B12.blk`.
   - Before Pre-Mesh, check these lines in the log:

   | Log line | Expected |
   |---|---|
   | live vertices after the x / z splits | 98 (expected 98) |
   | GAPBOX blocks | 12 (expected 12) |
   | live vertices 98 -> 135 | +37 |
   | vertices at y = 2.6 | outside columns 37, on box columns 0 (if the script stops here, send me the log) |
   | largest distance lattice position - vertex | well below 1 µm |
   | live vertices | 128 (expected 128), missing 0 |
   | edges on curves | 94 / 94 (box 26 / 26) |
   | box edge failures | 0; laws: 0 default, 1 uniform, 4 geo1 |
   | other edge failures | 0 |
   | S2-BALL / S2-TRACK | 6 / 6 faces each |
   | box vertex types | point 10 / 10, curve 11 / 11, surface 3 / 3 |

   Any other `!!` line: send me the log before going on.
3. **Pre-Mesh:** Blocking → Pre-Mesh, with Project faces on. Expect **182,160** cells.
4. **Convert:** right-click Pre-Mesh → Convert to Unstruct Mesh.
   - Mesh Info should show **HEXA_8 182,160** and **205,352 nodes**.
   - Save as `half_raw.uns`.

## Part 2: Clean up the half mesh
5. **SHEET quads:** Hide All, then SHEET only, Shells ✅ → Edit Mesh → Delete Elements → v → middle-click. Expect **6,564**. Apply.
6. **All lines:**
   - Show All (VORFN off), Lines ✅ only → Delete Elements → v → Apply.
   - BAR_2 must then be 0. Delete NODE elements too if there are any.
7. **SYM-PLANE-YZ quads (x = 3.54):** Hide All, then SYM-PLANE-YZ only, Shells ✅ → Delete Elements → v → middle-click. Expect **1,320**. Apply.
8. **Merge Sim2's box walls into BALL and TRACK** (as in v9):
   - Right-click part **BALL** → Add to Part → Add Mesh Elements.
   - Hide All, then **S2-BALL** only (Shells ✅) → v → middle-click. Expect **9,180**. Apply.
   - Do the same with **TRACK** and **S2-TRACK** (**9,180**).
   - S2-BALL and S2-TRACK are then empty.
9. Show All (VORFN off). Mesh Info should show BAR_2 **0** and HEXA_8 **182,160**. Save as `half_clean.uns`.
10. **Un-project the nodes:** Edit Mesh → Move Nodes → Un-project Nodes → v → Apply. Save as `half_clean_unproj.uns`.
    - Without this step, the plane vertices on CAD points are not merged in Part 5 (this happened with v4).

**Box check of the half mesh (optional but quick):**
- Export a Fluent `.msh` of `half_clean_unproj.uns` (see step 19).
- Run `python box_check_v10.py <file>.msh`. It must report **PASS**: every Sim2 node within 0.01 µm, and inside the box v10 has 100,920 nodes, the same as Sim2.

## Part 3: Mirror
11. Mesh: Shells ✅, Volumes ✅, Lines ❌; all parts on, VORFN off.
12. Edit Mesh → Transform Mesh → **Mirror**:
    - Select: v → middle-click.
    - **Copy ✅**.
    - **Increment Parts ✅**, with every part ticked, including `…FLUID_1`.
    - Merge nodes ❌, Delete duplicate elements ❌.
    - Plane normal **X**, plane point **Origin**. Apply.
13. Mesh Info: HEXA_8 **364,320**.

## Part 4: Shift the copy into place
14. Hide All, then only the `_0` parts (including the fluid `_0`) → Transform Mesh → **Translate**:
    - Copy ❌, **X offset 0.00708**.
    - v → middle-click → Apply.
15. Show All → Fit. The bounding box should read x **−0.006 … 0.01308**.

## Part 5: Merge the plane nodes
16. Edit Mesh → Merge Nodes → **tolerance 5e-8** → v → Apply.
    - Expect **1,463 merged nodes**.
    - Mesh Info should then show **409,241 nodes**.
    - If the merged count is off, stop and send me the message-window text.
17. **Merge the `_0` parts into their originals** (Add to Part, as in step 8):
    - every `X_0` into `X`, including the fluid `_0` into the fluid part;
    - then delete the empty parts (`_0`, S2-BALL, S2-TRACK, GAPBOX, S2-CURVES).

## Part 6: Check Mesh
18. Edit Mesh → Check Mesh, all errors and possible problems ticked. Expect **0** for:
    - duplicates, uncovered faces, single edges, multiple edges, non-manifold vertices, unconnected vertices.
    - Uncovered faces or single edges along x 1.54–1.6135 or z 1.9265–2.0 mean the buffer faces were not joined. Send me the counts with screenshots.
    - If a dialog opens, press **Ignore**.

## Part 7: Export and check
19. **Export:** Output → Solver **ANSYS Fluent** → Write input → `MESH-v10.msh`, 3D, scaling off.
20. **Checks:**
    ```
    python box_check_v10.py MESH-v10.msh
    ```
    - Must say **BOX RESULT: PASS**: max offset < 0.01 µm over all 205,073 Sim2 box nodes, and 200,838 nodes inside the box, as in Sim2.
    - Send me the `.msh` if it fails, together with `build_OHNE_B12_log.txt` and `OHNE_B12.blk`.
21. **Fluent:** expect **364,320** cells and **409,241** nodes. Mesh → Check, then Mesh → Quality.
    - Use **Sim2's solver settings** for the first run, so the mesh is the only difference.
