# Flattened Mesh1 (mesh-v7 rules): mirror, clean-up and Fluent export in ICEM

This is the procedure that gave a clean mirror for MESH1 (0 uncovered faces, 0 single or multiple edges), with the numbers for this mesh. The blocking topology and all counts are the same as mesh-v7; only the geometry (flattened contact) and the part names differ. The expected counts come from the blocking tables in `build_FLAT1.rpl`.

**Selection:**
- **v** selects all *visible* items. Don't use **a**.
- **Middle-click** confirms; right-click cancels.
- After each selection, compare the "Selecting … N elements" message with the expected N.

## Part 1: Half mesh
1. Open `Flattened_v7.prj`, replay `build_FLAT1.rpl`, then Pre-Mesh. Expect **197,532** cells.
2. Right-click Pre-Mesh → **Convert to Unstruct Mesh**.
3. Mesh Info should show **HEXA_8 197,532** and **218,841 nodes**. Save the result as `half_raw.uns`.

## Part 2: Delete the helper elements (before mirroring)
4. **SHEET quads:**
   - Parts → Hide All, then tick **SHEET** only. Mesh: Shells ✅, Lines ❌, Volumes ❌.
   - Edit Mesh → **Delete Elements** → **v** → middle-click. Expect **14,396**. Apply.
5. **All lines:**
   - Parts → Show All, then untick VORFN. Mesh: **Lines ✅ only**.
   - Delete Elements → **v** → middle-click → Apply. BAR_2 must then be 0.
   - If the mesh has NODE (point) elements, delete them the same way.
6. **SYM-YZ quads** (on the mirror plane x = 3.54):
   - Hide All, then tick **SYM-YZ** only. Shells ✅.
   - Delete Elements → **v** → middle-click. Expect **1,416**. Apply.
7. Show All (VORFN off). Mesh Info should show BAR_2 **0** and HEXA_8 **197,532**. Save as `half_clean.uns`.

Don't snap the plane nodes with Move Nodes; it wasn't needed for MESH1.

7b. **Un-project the nodes (needed, as for mesh-v4):** Edit Mesh → Move Nodes → **Un-project Nodes** → **v** → middle-click → Apply. Save as `half_clean_unproj.uns`.
   - Without this step, the 5 plane vertices tied to CAD points (VERT17, 9, 8, 10, 18 in this geometry) are not merged in Part 5.
   - On 2026-12-06 that gave 1,308 merged instead of 1,313, plus 12 uncovered faces and 20 single edges.

## Part 3: Mirror
8. Mesh: **Shells ✅, Volumes ✅, Lines ❌**. All parts on, VORFN off.
9. Edit Mesh → **Transform Mesh** → **Mirror**:
   - **Select:** **v** → middle-click (all hexas and quads).
   - **Copy** ✅.
   - **Increment Parts** ✅. In its part selector, tick **every part including the fluid part**: expand `FFF-17-OHNE_PRESSURE_TRIANGLE-QUARTER_DOMAIN-FLATTENED_1` → `FFF-17-OHNE_PRESSURE_TRIANGLE-QUARTER_DOMAIN-FLATTENED_FLUID_1`. The log must report the FLUID part being incremented to `…_0`.
   - **Merge nodes** ❌, **Delete duplicate elements** ❌.
   - **Plane normal X**, **plane point Origin (0 0 0)**. Apply.
10. Mesh Info should show HEXA_8 **395,064**. The copy now lies at x −3.54 … +6 mm; that is expected.

## Part 4: Shift the copy into place
11. Parts → Hide All, then tick **only the `_0` parts, including the fluid `_0`**. Shells ✅, Volumes ✅.
12. Transform Mesh → **Translate**. Use the plain arrow icon, not "3 points".
    - **Copy ❌**, **X offset 0.00708**, Y 0, Z 0.
    - **v** → middle-click → Apply.
13. Show All → Fit Window. The log bounding box should read x **−0.006 … 0.01308**.

## Part 5: Merge the plane nodes
14. Edit Mesh → **Merge Nodes** → **tolerance 5e-8** → **v** → Apply.
15. The log must report **1,547 merged nodes**. Mesh Info should then show **436,135 nodes**.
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
| Fluid `…_FLUID_1` | fluid `_0` (**Volumes on**) | 197,532 |
| TRACK | TRACK_0 | 17,936 |
| BALL (sphere + the flat face FLAT) | BALL_0 | 14,396 |
| SYMMETRY-PLANE (z = 0) | SYMMETRY-PLANE_0 | 1,674 |
| SIDE (z = 4) | SIDE_0 | 1,674 |
| FRONT-TOP (y = 2.6 inlet top) | FRONT-TOP_0 | 3,540 |
| **FRONT-INLET / FRONT-INLET_0** | **keep separate** | 826 each: the inlet/outlet periodic pair |
| **BALL-PERIODIC-FRONT-FACE / _0** | **keep separate** | 590 each: the ball periodic pair |

18. Right-click Parts → **Delete Empty Parts**. Optionally rename:
    - FRONT-INLET_0 → OUTLET;
    - BALL-PERIODIC-FRONT-FACE_0 → BALL-REAR-PERIODIC-FACE.
19. Check Mesh again; everything must be 0. Save as `full_final.uns`.

## Part 8: Export to Fluent
20. Output → **Select Solver: Ansys Fluent**.
21. Output → Boundary Conditions: check the types. **No SHEET or SYM-YZ part may be left.**
22. Output → **Write Input** → Fluent 3D → `.msh`. Expected: **395,064 cells**.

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
    - Ball rotating at 5.25 rad/s about the z axis through **(3.54, 11.25, 0) mm**, as in Simulation 2 and the v4/v6/v7 runs, so the runs stay comparable (CAD centre of the flattened ball: 11.42532 mm; change it only in every run you compare).
    - Outlet backflow and numerics as in Simulation 2: velocity limit **0.5 m/s**, **dt 1e-4 s**, implicit VOF.
    - **Under-relaxation 0.5** for pressure, momentum, density, body forces and volume fraction (v6 used 0.75).
    - **Oil density 822 kg/m³** (v6 had the typo 882).
    - Enough iterations per step that continuity falls below about 1e-3 every step; raise the limit above 20 if needed.
    - Watch the console count of velocity-limited cells: Sim2 had 0. Stop and check if it rises past about 100.
    - Run to **at least 1.2 s** (two periodic cycles, as Fischer evaluates), save data every 0.05 s.
27. Re-assign the fluid zone in the report definitions. Add min/max static pressure monitors.
28. Save, then re-open with all processes. Initialise, patch the oil, and run 0.01–0.02 s.
    - Pass: pressure flat at the 1e5 Pa level, no ± pockets growing in the gap, no cells at the velocity limiter.

If a checkpoint number doesn't match, stop at that step and send the message-window text.
