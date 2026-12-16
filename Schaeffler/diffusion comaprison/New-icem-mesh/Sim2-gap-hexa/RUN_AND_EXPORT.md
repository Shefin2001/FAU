# [OPUS] SIM2GAP: build, pre-mesh, mirror and export in ICEM

Goal: rebuild the Simulation 2 gap hexamesh so that every node is within 0.01 µm of the Sim2 gap mesh.

Files in this folder:

| File | What it is |
|---|---|
| `SIM2GAP.prj`, `SIM2GAP.tin`, `SIM2GAP.fbc`, `SIM2GAP.atr` | The project. The tin is `Hexamesh-blocked_testttt.tin`, the original geometry of 24 Nov, byte-identical. The hex options are as in your prj: `project_bspline 0`, `trfDeg 1`. |
| `build_SIM2GAP.rpl` | Rebuilds the blocking from scratch: 6 blocks, 24 vertices, 26 edge → curve associations, 6 ball faces, 46 edge parameters. |

Selection reminders:
* **v** = all visible.
* **Middle-click** confirms.
* Compare every "Selecting … N" message with the number given here.

## Part 1: Blocking (script)
1. Start ICEM fresh, then File → Open Project → `SIM2GAP.prj`.
2. File → Replay Scripts → Run from script file → `build_SIM2GAP.rpl`.
3. Open `build_SIM2GAP_log.txt`. It must end with:
   * `edges on curves: 26 / 26`
   * `ball faces projected: 6 / 6`
   * `edge parameter failures: 0`
   * `vertex types as in the original: point 10 / 10, curve 11 / 11, surface 3 / 3`
   * Any line with `!!` means stop. Send me the log and `build_SIM2GAP_state.blk`.

## Part 2: Pre-mesh (half)
4. Blocking tree → tick **Pre-Mesh**. Answer **Yes** to recompute.
   * Leave the Pre-Mesh Params at their defaults: **Project faces on**, no smoothing.
   * Expect **91,800** hexa cells.
5. Right-click Pre-Mesh → **Convert to Unstruct Mesh**.
   * Mesh Info: **HEXA_8 91,800**, **103,103 nodes**.
   * Quads: GAP-BALL-FRONT **9,180**, GAP-TRACK-FRONT **9,180**, GAP-FRONT **1,020**, GAP-SYMPLANE-FRONT **900**, GAP-SIDE-FRONT **900**.
6. Save as `SIM2GAP_half.uns`.

## Part 3: Clean up before mirroring
7. **Delete the quads on the mirror plane x = 3.54** (1,020 quads, in whichever part holds them, e.g. SOLID or ORFN). The Sim2 mesh has no zone there.
   * Hide all parts except the one that holds them. Mesh: Shells ✅ only.
   * Edit Mesh → Delete Elements, then select them.
8. **Delete all lines** (BAR_2) and point elements: Mesh: Lines ✅ only → Delete Elements → **v**.
9. Edit Mesh → Move Nodes → **Un-project Nodes** → **v** → Apply.
   * The plane vertices tied to the points VERT11, VERT9, VERT6, VERT10 and VERT5 would otherwise not merge in step 13. This is the same reason as for mesh-v4/v7.
10. Save as `SIM2GAP_half_clean.uns`.

## Part 4: Mirror (the same recipe as mesh-v7)
11. Mesh: Shells ✅, Volumes ✅, Lines ❌. All parts on.
    * Edit Mesh → Transform Mesh → **Mirror**.
    * Select **v**, **Copy ✅**, **Increment Parts ✅**, and tick every part including SOLID.
    * Merge nodes ❌.
    * Plane normal **X**, plane point **Origin**. Apply.
    * HEXA_8 is now **183,600**.
12. Show only the `_0` parts, including SOLID_0. Transform Mesh → **Translate**, Copy ❌, **X offset 0.00708** → **v** → Apply.
    * Show All. The bounding box is now x 0.0016135 … 0.0054665.
13. Edit Mesh → **Merge Nodes**, tolerance **5e-8** → **v** → Apply.
    * Expect **1,133 merged**, so **205,073 nodes**.
    * The thinnest layer is 0.164 µm (1.64e-7 m), so 5e-8 is safe.
14. Check Mesh (all checks; press Ignore in any dialog).
    * Expect 0 for: duplicates, uncovered faces, single edges, multiple edges, non-manifold, unconnected.

## Part 5: Parts (names only; the node check does not depend on them)
15. Add SOLID_0 → **SOLID** (Volumes on, 91,800).
16. Rename the copies to the Sim2 names:
    * GAP-BALL-FRONT_0 → GAP-BALL_REAR
    * GAP-FRONT_0 → GAP-REAR
    * GAP-SIDE-FRONT_0 → GAP-SIDE_REAR
    * GAP-SYMPLANE-FRONT_0 → GAP-SYMPLANE_REAR
    * GAP-TRACK-FRONT_0 → GAP-TRACK_REAR
    * If the `_REAR` parts already exist, use Add to Part instead.
17. Delete Empty Parts. Save as `SIM2GAP_full.uns`.

17b. Zone type: Output → Boundary Conditions → Volumes → SOLID → **Fluid**. Without this, SOLID is written as a *solid* cell zone, as in the Sim2 gap file. If it still arrives as solid, change it in Fluent: Cell Zone Conditions → SOLID → Type fluid.

## Part 6: Export and check
18. Output → Select solver **ANSYS Fluent** → Write input.
    * 3D, scale 1, file `SIM2GAP_full.msh`.
19. Run `python compare_sim2gap.py SIM2GAP_full.msh` and `python oq_structured.py SIM2GAP_full.msh` (or send me the file).
    * Sim2 orthogonal quality, Fluent definition: min 0.7705 (4 contact cells < 0.8), median 0.989.
    * Pass: max node offset **< 0.01 µm**, 183,600 hexa, 205,073 nodes.
    * Sim2 zones for reference: 1,020 / 9,180 / 900 / 900 / 9,180 faces for FRONT / BALL / SYMPLANE / SIDE / TRACK on each side.
