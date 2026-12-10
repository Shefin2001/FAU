# Flattened Mesh1: mesh-v7 blocking on the flattened geometry

Your files `Flattened.tin` and `Flattened.prj` are unchanged; everything below was added next to them.

| File | What it is |
|---|---|
| `Flattened_v7.prj` | Project to open in ICEM (points to the tin below) |
| `Flattened_v7_sheet.tin` | Your geometry, every CAD line unchanged, **plus**: the helper SHEET (surface and curves, as in v7), two helper ball curves and the **missing flat contact face** (see below) |
| `build_FLAT1.rpl` | Replay script: the v7 blocking, rebuilt on this geometry |
| `MIRROR_AND_EXPORT.md` | The v7 mirror and export procedure, with this geometry's part names |

## What is different from v7's geometry
- **The ball is lowered by 1.68 µm** (centre y 11.427 → 11.42532 mm).
- **Inside the contact it is cut flat**, to a constant 2 µm film above the track. The flat follows the track groove, a cylinder of radius 16.248 mm.
- **The flat patch is an ellipse** with half-axes **0.179 mm along x** (rolling direction) and **0.278 mm along z**. At its rim the surface bends by about **1.1°** from the flat into the sphere.
- **Part names changed:** `SYM-PLANE-YZ` is now `SYM-YZ`, `BALL-FRONT-PERIODIC-FACE` is now `BALL-PERIODIC-FRONT-FACE`, and the fluid part is now `FFF-17-OHNE_PRESSURE_TRIANGLE-QUARTER_DOMAIN-FLATTENED_1/…_FLUID_1`. The curve and point numbers changed too. The script uses all the new names.

## Problem found in the CAD: the flat face is missing
In `Flattened.tin`, the ball face (FACE34) stops at the ellipse (curve EDGE42). The symmetry planes stop at EDGE41 and EDGE35. **No surface covers the flat patch itself**, so the mesh would have had a hole in the ball wall there.

**Fix:** I added a face **FLAT, in family BALL**, bounded exactly by EDGE41, EDGE35 and EDGE42 (it matches them to within 25 nm). Ball wall faces then project onto the sphere or the flat, whichever is closer. In Fluent, the flat is simply part of the BALL wall.

If you'd rather build that face yourself in ICEM: Geometry → Create/Modify Surface → **Surface from curves** → EDGE41, EDGE35, EDGE42, in part BALL. Then delete FLAT.

**The two ball curves on the symmetry planes are now split at the flat:** EDGE54 + EDGE41 on z = 0, and EDGE40 + EDGE35 on x = 3.54. So the blocking edges along them use helper curves `BALL_Z0` and `BALL_X354`, each covering the sphere and the flat as one curve. They are in the SHEET family, so they are removed with the helpers.

## How to run
1. Open `Flattened_v7.prj`.
2. Use File → Replay Scripts → Run from script file → `build_FLAT1.rpl`. The log is written to `build_FLAT1_log.txt`.
3. Run Pre-Mesh. **Expect 197,532 cells (395,064 after mirroring).**
4. Follow `MIRROR_AND_EXPORT.md`. All counts are the same as for v7.

## What is the same as v7 (checked)
- **Blocking:** the same 140 vertices, 330 edges and node counts, and the same boundary-face pattern (148 faces) and 90 curve edges.
- **Wall cells:** the same rules, with the 8 µm wall cap outside the contact box and 12 layers across the gap (7 below the SHEET, 5 above).
- **Vertex positions:** they move by at most 1.69 µm, because the ball is lower.
- **Spacing:** 30 graded edges change their first spacing, all of them in the contact. Where the gap stays 2 µm, the first gap cells are 0.167 µm instead of about 0.23–0.26 µm.
- **Geometry fit:** all 14 point vertices sit on their CAD points within 1 nm. The edge ends lie on their curves within 50 nm, and the ball and track face vertices lie on their surfaces.

## Emulated quality, and the trade-offs to decide
Replicating v7 exactly works everywhere except in a **ring around the flat patch**.
- The ball bends there by 1.1°, which is sudden for cells 0.17 µm tall and 12 µm wide.
- Also, the 2 µm gap now extends over the whole patch, so the 12–14 µm cells near its rim reach AR 84.

| Option | Cells (mirrored) | OQ below 0.75 | Min OQ | Max AR | Change needed |
|---|---|---|---|---|---|
| v7 on the old geometry (reference) | 395,064 | 0 | 0.87 (gap) | 72 | none |
| **A** v7 exactly (this package) | 395,064 | 1,673 (ring around the flat) | **0.41** | **84** | none |
| **B** 12 µm uniform core stretched over the flat (x 3.34–3.54, z 0–0.30) | 410,400 (+3.9 %) | 619 | 0.50 | **74.8** | lattice split moves; I regenerate the script |
| **C** A + rim rounded in CAD (blend of about 0.3 µm) | 395,064 | 1,107 | 0.62 | 78 | **fillet in SpaceClaim**: gap at the rim 2.21 µm instead of 2.00 |
| **B + C** | 410,400 | 24 | **0.74** | **72** | both |

- **All options stay within your quality bar** (AR < 200, minimum angle ≥ 60°; gap minimum angle 86°). Fluent accepts OQ 0.41 easily.
- **The bad cells sit in the flooded contact**, not at the meniscus about 1 mm upstream. So their effect on the VOF result should be small.
- **B** brings AR back below 75 and halves the bad-OQ cells, at 4 % more cells.
- **C** changes the geometry, so it's a physics decision (does the flattening have a rounded edge?), not a mesh one.

## Meniscus monitor on this geometry
The `s-gap` field function assumes the old ball. In this geometry the ball is the higher of the sphere and the flat, so use this line instead. Put it in a one-line journal file, never paste it into the console:
```
/define/custom-field-functions/define "s-gap" "(y_coordinate - (0.0019 + z_coordinate ^ 2 / 0.0325)) / (((0.01142532 - sqrt(abs(0.000090725625 - (x_coordinate - 0.00354) ^ 2 - z_coordinate ^ 2))) + (0.001902 + z_coordinate ^ 2 / 0.0325) + abs((0.01142532 - sqrt(abs(0.000090725625 - (x_coordinate - 0.00354) ^ 2 - z_coordinate ^ 2))) - (0.001902 + z_coordinate ^ 2 / 0.0325))) / 2 - (0.0019 + z_coordinate ^ 2 / 0.0325))"
```
The midgap surface, the clips and the reports stay as before. The meniscus distance is still measured from x = 3.54 mm.

Generated by `analysis/mesh_design/agentB_ohne/make_flat1_package.py`. The geometry model is in `geom_flat.py`, the checks in `check_flat1_package.py`, and the trade-off emulation in `sweep_flat1.py`.
