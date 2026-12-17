# mesh-v8 (B10): mirror, clean-up and Fluent export in ICEM

This is the procedure that gave a clean mirror for MESH1 (0 uncovered faces, 0 single or multiple edges), with the numbers updated for mesh-v8. The expected counts come from the ICEM emulator (`gap_compare_v8.py` checks; the same method reproduces every mesh-v7 count exactly).

**Selection:**
- **v** selects all *visible* items. Don't use **a**.
- **Middle-click** confirms; right-click cancels.
- After each selection, compare the "Selecting … N elements" message with the expected N.

## Part 1: Half mesh
1. Open `ohne-pressure-outlet-triangle_v8.prj`, replay `build_OHNE_B10.rpl`, then Pre-Mesh. Expect **224,316** cells.
2. Right-click Pre-Mesh → **Convert to Unstruct Mesh**.
3. Mesh Info should show **HEXA_8 224,316** and **248,265 nodes**. Save the result as `half_raw.uns`.

## Part 2: Delete the helper elements (before mirroring)
4. **SHEET quads:**
   - Parts → Hide All, then tick **SHEET** only. Mesh: Shells ✅, Lines ❌, Volumes ❌.
   - Edit Mesh → **Delete Elements** → **v** → middle-click. Expect **16,348**. Apply.
5. **All lines:**
   - Parts → Show All, then untick VORFN. Mesh: **Lines ✅ only**.
   - Delete Elements → **v** → middle-click → Apply. BAR_2 must then be 0.
   - If the mesh has NODE (point) elements, delete them the same way.
6. **SYM-PLANE-YZ quads** (on the mirror plane x = 3.54):
   - Hide All, then tick **SYM-PLANE-YZ** only. Shells ✅.
   - Delete Elements → **v** → middle-click. Expect **1,608**. Apply.
7. Show All (VORFN off). Mesh Info should show BAR_2 **0** and HEXA_8 **224,316**. Save as `half_clean.uns`.

Don't snap the plane nodes with Move Nodes; it wasn't needed for MESH1.

7b. **Un-project the nodes (needed, as for mesh-v4):** Edit Mesh → Move Nodes → **Un-project Nodes** → **v** → middle-click → Apply. Save as `half_clean_unproj.uns`.
   - Without this step, the 5 plane vertices tied to CAD points (VERT9, 10, 15, 16, 17) are not merged in Part 5.
   - On 2026-12-06 that gave 1,308 merged instead of 1,313, plus 12 uncovered faces and 20 single edges.

## Part 3: Mirror
8. Mesh: **Shells ✅, Volumes ✅, Lines ❌**. All parts on, VORFN off.
9. Edit Mesh → **Transform Mesh** → **Mirror**:
   - **Select:** **v** → middle-click (all hexas and quads).
   - **Copy** ✅.
   - **Increment Parts** ✅. In its part selector, tick **every part including the fluid part**: expand `FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_1` → `FFF-17-OHNE-PRESSURE-OUTLET-TRIANGLE_FLUID_1`. The log must report the FLUID part being incremented to `…_0`.
   - **Merge nodes** ❌, **Delete duplicate elements** ❌.
   - **Plane normal X**, **plane point Origin (0 0 0)**. Apply.
10. Mesh Info should show HEXA_8 **448,632**. The copy now lies at x −3.54 … +6 mm; that is expected.

## Part 4: Shift the copy into place
11. Parts → Hide All, then tick **only the `_0` parts, including the fluid `_0`**. Shells ✅, Volumes ✅.
12. Transform Mesh → **Translate**. Use the plain arrow icon, not "3 points".
    - **Copy ❌**, **X offset 0.00708**, Y 0, Z 0.
    - **v** → middle-click → Apply.
13. Show All → Fit Window. The log bounding box should read x **−0.006 … 0.01308**.

## Part 5: Merge the plane nodes
14. Edit Mesh → **Merge Nodes** → **tolerance 5e-8** → **v** → Apply.
15. The log must report **1,755 merged nodes**. Mesh Info should then show **494,775 nodes**.
    - If the merged count is far off, stop and send the message-window text. Don't change the tolerance.
    - The smallest gap cell is 0.167 µm (1.67e-7 m), so 5e-8 is still safe.

## Part 6: Check Mesh
16. Edit Mesh → **Check Mesh**: tick all errors and possible problems, mode "Check/fix each", Apply.
    - Expected 0 for: duplicates, uncovered faces, single edges, multiple edges, non-manifold vertices, unconnected vertices.
    - If a dialog opens, press **Ignore** (never Fix or Delete) and note the count.
17. Save as `full_mirrored.uns`.

## Part 7: Combine the parts
For each target part: right-click the target → **Add to Part** → **Mesh Elements** → Hide All, show only the `_0` source → **v** → Apply.

| Target | Add from | Expected count |
|---|---|---|
| Fluid `…_FLUID_1` | fluid `_0` (**Volumes on**) | 224,316 |
| TRACK | TRACK_0 | 20,368 |
| BALL | BALL_0 | 16,348 |
| SYMMETRY-PLANE (z = 0) | SYMMETRY-PLANE_0 | 1,674 |
| SIDE (z = 4) | SIDE_0 | 1,674 |
| FRONT-TOP (y = 2.6 inlet top) | FRONT-TOP_0 | 4,020 |
| **FRONT-INLET / FRONT-INLET_0** | **keep separate** | 938 each: the inlet/outlet periodic pair |
| **BALL-FRONT-PERIODIC-FACE / _0** | **keep separate** | 670 each: the ball periodic pair |

18. Right-click Parts → **Delete Empty Parts**. Optionally rename:
    - FRONT-INLET_0 → OUTLET;
    - BALL-FRONT-PERIODIC-FACE_0 → BALL-REAR-PERIODIC-FACE.
19. Check Mesh again; everything must be 0. Save as `full_final.uns`.

## Part 8: Export to Fluent
20. Output → **Select Solver: Ansys Fluent**.
21. Output → Boundary Conditions: check the types. **No SHEET or SYM-PLANE-YZ part may be left.**
22. Output → **Write Input** → Fluent 3D → `.msh`. Expected: **448,632 cells**.

## Part 9: Fluent (avoid the broken Replace Mesh)
23. Before Replace Mesh in the old case:
    - remove the cell zone from the report definitions *velocity* and *max-courant*, or delete them;
    - unload the UDF and set the function hooks to none.
24. **Mesh → Replace.** It must finish without a red error. Then delete the deactivated old zones and every `…-to-be-deleted` zone.
25. Periodics:
    - ball periodic pair: offset **8.0 mm** (x −0.46 ↔ 7.54);
    - inlet/outlet pair: offset **19.08 mm** (x −6 ↔ 13.08).
    - Both should be reported as conformal.
26. Boundary conditions and solver settings:
    - Track moving at 0.05 m/s in +x.
    - Ball rotating at 5.25 rad/s about the z axis through **(3.54, 11.25, 0) mm**, as in Simulation 2 and the mesh-v4 runs (true CAD centre 11.427 mm; change it only in every run you compare).
    - Outlet backflow and numerics as in Simulation 2: velocity limit **0.5 m/s**, **dt 1e-4 s**, implicit VOF.
    - **Under-relaxation 0.5** for pressure, momentum, density, body forces and volume fraction (v6 used 0.75).
    - **Oil density 822 kg/m³** (v6 had the typo 882).
    - Enough iterations per step that continuity falls below about 1e-3 every step; raise the limit above 20 if needed.
    - Watch the console count of velocity-limited cells: Sim2 had 0. Stop and check if it rises past about 100.
    - Run to **at least 1.2 s** (two periodic cycles, as Fischer evaluates), save data every 0.05 s.
    - **For the mesh-only test against Simulation 2** (the purpose of mesh-v8), copy every solver setting from the Sim2 case instead of the v7 ones above. These Sim2 case variables differ from the v7 run `MESH-6-2` on disk:

      | Case variable | Sim2 | v7 MESH-6-2 |
      |---|---|---|
      | time step | **2.5e-4 s** | 1e-4 s |
      | `mp/every-iter?` (VOF solved every iteration) | **#t** | #f |
      | `time/discretization-method` | **0** | 1 |
      | `relax-unsteady` | **0.5** | 0.75 |
      | `recon/node-gradient-lsq?` | **#f** | #t |
      | oil density | **822** | 882 |
27. Re-assign the fluid zone in the report definitions. Add min/max static pressure monitors.
28. Save, then re-open with all processes. Initialise, patch the oil, and run 0.01–0.02 s.
    - Pass: pressure flat at the 1e5 Pa level, no ± pockets growing in the gap, no cells at the velocity limiter.

If a checkpoint number doesn't match, stop at that step and send the message-window text.
