# mesh-v9 (B11): v8's H-grid outside, Simulation 2's gap hexa inside, one conformal mesh

[OPUS] Built by `analysis/mesh_design/agentB_ohne/design_v11.py` (design and emulator), `make_tin_v11.py` (geometry) and `make_rpl_v11.py` (replay script).

## What is inside the Sim2 box (x 1.6135–5.4665, z 0–1.9265, track to ball)
The box is Simulation 2's gap blocking, copied exactly:
- **Blocking:** 2 × 3 blocks in the half model, one block across the gap, no SHEET level.
- **Vertices:** the coordinates from Sim2's `.blk`.
  - 10 vertices sit on Sim2's points (S2_VERT…), 11 on its curves (S2_EDGE…), 3 on its surfaces.
  - The x line bends to 3.15 at z = 1.9265.
- **Edges:** all 46 of Sim2's edge laws (bigeometric / uniform / geo1, node counts, spacings, ratios), plus its 26 edge-to-curve associations.
- **Faces:** the box ball faces are projected to Sim2's ball surface (S2-BALL), the track faces to Sim2's track (S2-TRACK).
- **Projection settings:** `project_bspline 0` and triangulation tolerance 0.001, as in Sim2. Sim2's ball nodes lie on the faceted ball, and this reproduces that.
- **Size:** 90 x-cells (28 + 62), 102 z-cells (43 + 55 + 4), 10 layers. In the mirrored mesh: 183,600 hexa and 205,073 nodes, as in Sim2.

## What is outside (v8's H-grid)
- **Layers:** 10 everywhere (5 below the SHEET, 5 above) instead of v8's 12. A conformal mesh needs the same count as the box.
- **First cell:** 8 µm on track and ball, as in v8. The one exception is the step / inlet-strip area at x < −0.2, where the first track cell is 20 µm (see the trade-off below).
- **Buffer ring:** a ring 73 µm wide (x 1.54–1.6135, and z 1.9265–2.0) carries no SHEET. Its outer columns copy the layer law of the box column next to them. This keeps the SHEET split off the box faces.
- **Lattice lines:** the box lines x 1.6135 / 3.1539 / 3.54 and z 0.6023 / 1.8 / 1.9265 run through the whole domain. v8's lines at x 2.94 / 3.42 and z 0.12 / 0.6 / 1.2 are gone.

## Emulator results (v9 vs v8)
**Cells:** 182,160 in the half, **364,320 mirrored** (v8: 448,632; Sim2: 321,318).

Worst values outside the box (the 1 % rule):

| | v8 | v9 | |
|---|---|---|---|
| min angle | 62.93° | 62.93° | equal |
| max aspect ratio | 37.4 | 21.7 | better |
| max volume change | 2.820 | 2.803 | better |
| min determinant (2×2×2) | 0.530 | 0.537 | better |
| min orthogonal quality | 0.839 | 0.840 | equal |
| min equiangle skewness quality | 0.699 | 0.699 | equal |

**Worst values per region outside the box (v8 → v9):**

| Region | min angle | cells < 80° | cells < 75° |
|---|---|---|---|
| film (y < 2.6) | 75.0 → 73.4 | 458 → 6,185 | 2 → 48 |
| air (y > 2.6) | 63.2 → 63.3 | 4,443 → 10,258 | 2,525 → 2,549 |
| inlet strip | 79.9 → 83.7 | 180 → 0 | 0 → 0 |
| crease | 62.9 → 62.9 | 255 → 254 | 255 → 254 |

The worst values hold. Below the worst value, more cells sit between 75° and 80°. These are the columns that turn from Sim2's vertical columns to v8's tilted ones around the box.

**First track cell along the feed lane at z ≈ 0 (v8 → v9), in µm:**

| x (mm) | −0.4 | −0.3 | −0.1 | 0.1 | 0.3 | 0.6 | 1.0 | 1.3 | 1.5 |
|---|---|---|---|---|---|---|---|---|---|
| v8 | 8.0 | 7.2 | 6.9 | 6.9 | 6.8 | 6.5 | 7.2 | 8.7 | 10.4 |
| v9 | 20.0 | 17.8 | 16.4 | 15.6 | 14.5 | 12.9 | 12.4 | 14.6 | 17.6 |

**Trade-off:** with 5 lower layers, an 8 µm first cell over the 0.7 mm step column needs a volume change of 3.74, which is 33 % worse than v8. A 20 µm first cell keeps the 1 % rule. The thicker first cells along the feed lane come from that choice and from 5 instead of 7 lower layers.

## Not yet proven in ICEM
1. **The restricted SHEET split** (step 4 of the script) must leave the box whole.
   - First ICEM run (20 Dec 2026): ICEM split all 37 outside columns and left the 6 inner box columns whole. It writes each box block as one superblock `2 3 2` with virtual middle vertices; the old block reader missed these, so the log showed +13.
   - The same run also split ICEM's outer frame blocks (VORFN was listed), which put a real vertex on 6 box edges at z = 0 and x = 3.54. Step 4 now lists only the fluid part.
   - The log now checks every node at y = 2.6: 37 outside columns, 0 on box columns, and stops otherwise.
2. **The buffer faces:** a full-height buffer face meets two half-height outside faces. ICEM must join them node for node (10 = 5 + 5). Check Mesh (Part 6) shows it: uncovered faces and single edges must be 0.
3. **`project_bspline 0` outside the box:** this is needed for the box to match Sim2. Outside, ICEM then projects onto the triangulated surfaces. The tin tolerance is 0.001 mm, the same as v8.

## Checks already done
- `tclsh` parse: complete.
- Dry run in the Tcl stand-in (`mesh-v9-stage1/_test/mock_stage1.tcl`, extended for v9):
  - 98 → 135 vertices (+37, restricted), 128 live vertices identified;
  - 94 / 94 edges on curves (box 26 / 26);
  - 0 edge failures;
  - box laws confirmed by their stored codes;
  - all ball and track faces associated (box S2 6 / 6 each);
  - box vertex types as in Sim2: 10 / 11 / 3.
  - The stand-in doesn't model side, symmetry or SHEET faces. v8 associated those with the same code in ICEM.
- `box_check_v9.py --selftest` on Sim2 itself: PASS (0.0000 µm).

Run steps: `MIRROR_AND_EXPORT.md`.
