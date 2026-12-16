# [OPUS] Sim2 gap hexamesh: rebuild as RPL, node-by-node match (< 0.01 um)

Reference: `Hybrid-Mesh-ohne interface/Unconfirmed 724911.crdownload` = gap-region zone of Sim2
`Mesh-Interface-created-6.cas.h5` (205,073 nodes, 183,600 hex, identical to 0.0 um).
Checker: `python compare_sim2gap.py <candidate.msh>`.

## Inputs received 2026-12-16 (`input/`)
- `Hexamesh-blocked_testttt.blk` (24 Nov, used; `_test.blk` 23 Nov differs only in shoulder associations)
- `Gap-Hexamesh-version3.prj/.tin/.fbc/.atr` (saved 16 Dec)

## Findings
- Blocking: front half only (x 1.6135-3.54, mirrored about x = 3.54), 2 x 3 live blocks:
  x 1.6135 | 3.1539 (3.15 at z = 1.9265) | 3.54, z 0 | 0.6023 | 1.8 | 1.9265, one block in y (10 layers).
  Counts 62+28 (x), 43+55+4 (z), 10 (y). Ball faces projected (family 2), track faces not.
- All 12 blk corner vertices on CAD points coincide with Sim2 nodes (0.00000 um). The blocking is the right one.
- The measured mesh features follow from the blk:
  - The uniform 0.1h columns at x = 3.1539 and x = 3.54 (z ~ 0.6) come from requested BiGeometric spacings that cannot fit the edge (ICEM falls back to uniform).
  - The x-bend at z > 1.8 comes from the vertex at x = 3.15 on z = 1.9265.
  - The ball z-shift comes from the ball face projection.
- **The version3 tin is not the Sim2 geometry.** Its points are at x 1.61353 / z 1.92647 (Sim2: 1.6135 / 1.9265), 0.030-0.044 um off. Its names also differ: faces FACE25-31 and families BALL-GAP etc., while the blk uses FACE32, FACE15-20 and GAP-BALL-FRONT etc.
- **Sim2 ball nodes lie up to 0.73 um inside the exact sphere (R 9.525)**, from projection onto the triangulated ball (project_bspline 0, tri tolerance 0.001). Only the original tin reproduces these facets, so the 0.01 um criterion needs it: `Gap.tin` (Poly-HexaMesh backup, 23/24 Nov).

## Original tin received (16 Dec, `input/original_tin/`)
- `Hexamesh-blocked_testttt.tin` was written 1 s before `Hexamesh-blocked_testttt.blk`, so the two form a pair. `Gap-HexaMesh-version1.tin` has the same geometry (no SOLID family).
- All 10 points equal the blk PREPOINTS and the Sim2 nodes to float32 precision (< 0.0005 um).
- The tin control points of rational curves are homogeneous (x*w, w).
- The Sim2 on-curve vertices lie 0-0.28 um inside the exact arcs, on the faceted curves (project_bspline 0). The RPL places each vertex at its Sim2 node before associating it, so the projection is the identity.

## Package
| File | Purpose |
|---|---|
| `SIM2GAP.prj/.tin/.fbc/.atr` | Project. The tin is a byte copy of `Hexamesh-blocked_testttt.tin`; the hex options are from the user's prj. |
| `build_SIM2GAP.rpl` | Blocking from scratch: corners → points, 12 outline edges → curves, splits, 24 vertices at their Sim2 positions with the original association types, 26 edge → curve, 6 ball faces → GAP-BALL-FRONT, and 46 edge parameters (law codes 0/1/4 confirmed by read-back). Saves `build_SIM2GAP_state.blk`. |
| `RUN_AND_EXPORT.md` | Pre-mesh, clean-up, mirror, merge (1,133 nodes), export, check. |
| `make_rpl_sim2gap.py` | Generator: original blk + tin + Sim2 nodes → RPL and `_sim2gap_design.json`. |
| `check_blk_sim2gap.py` | Saved ICEM blocking vs the original: types, curves, 46 edges, faces. Self-test on the original: BLOCKING MATCHES. |
| `compare_sim2gap.py` | Final node-by-node check of the exported .msh (pass < 0.01 um). |
| `_test/mock_icem.tcl` | Tcl stand-in for the ICEM hexa commands. It dry-runs the RPL logic: 24 vertices, 26/26 curves, 6/6 faces, 0 edge failures, all types as the original. |

Edge law codes, read from the Sim2 nodes:
- 0 = BiGeometric. Where the requested spacing does not fit the edge, ICEM falls back to uniform; this gives the 0.1h columns.
- 1 = Uniform in arc length.
- 4 = geometric from end 1. In z, 14.000 um then x1.0155. The x-edges with a requested 40 um come out uniform at 24.8458 um.
