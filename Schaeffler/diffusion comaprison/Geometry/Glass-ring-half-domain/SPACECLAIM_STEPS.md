# Ball in the grooved glass ring: half fluid domain in SpaceClaim

Start with `0_which_view.png`: the drawing is a side view of the ring cut through its axis (full section). It gives the width (z), but not the length along the track (x).
Pictures: `1_reading_the_drawing.png` and one picture per step, `step1_ball.png` to `step10_mirror.png`.
Method: solids first (ball, glass track), then the fluid is pulled into the gap and the ball is cut out of it. `check_ball_track_fluid.step` holds the three finished solids.
The clicks come from the Ansys help (2024 R2) and forum answers and have not been tried in SpaceClaim.
Reference models to compare with: `check_quarter.step`, `check_half.step` (built by `check_build.py` with the same steps in another CAD kernel, not in SpaceClaim).

## Numbers taken from the drawing
| Drawing | Meaning | Radius from the ring axis (mm) |
|---|---|---|
| Ø142 | outside of the ring | 71 |
| Ø109 | circle on which the groove centre lies | 54.5 |
| R13.2 | groove radius; bottom = 54.5 + 13.2 (= Ø135.4) | 67.7 |
| Ø132 | right shoulder | 66 (groove depth 1.7) |
| Ø124 H5 | left shoulder, mounting seat | 62 |
| 10 | groove middle to right end face | – |

Groove edge (calculated): z = sqrt(13.2² − 11.5²) = 6.480 mm.

## Model coordinates
**Origin = ball centre.** x = rolling direction, y = up, z = across the ring. The ring is turned upside down, so the track is below, as in the current domain.
| | y (mm) |
|---|---|
| Ring axis (parallel to z) | 54.998 |
| Groove centre | 0.498 |
| **Ball centre** | **0** |
| Film top at the groove middle | -12.002 |
| Groove bottom | -12.702 (= 12.7 + 0.002 gap) |
| Right shoulder | -11.002 |

## Choices that are ours, not from the drawing
| Choice | Value | Reason |
|---|---|---|
| Minimum gap | 2 µm, rigid ball | as Sim2 |
| Film height | 0.7 mm above the track | as now (2.6 − 1.9) |
| Length | ±15° = 35.4 mm along the track | 12 balls would fit round the ring; below 26.7° in total, neighbouring balls would overlap (the current 19.08 mm is one ball diameter, 19.05) |
| Block under the ball | ±4.5° | there the ball is 0.23–3.9 mm above the film top, so it never cuts the film top (now 0.18 mm at z = 0) |
| End faces | planes through the ring axis | needed for rotational periodic boundaries |
| Side | z = 10 | real end of the ring |

## Steps (sketch coordinates are z, y in mm)
**Option No Merge in every Sphere and Pull step.** Film and glass touch, so they could otherwise become one solid.

0. New design, units mm, at least 4 decimals. World origin visible.
1. **Ball** (`step1_ball.png`): Design > Sphere, No Merge, centre = origin, diameter 25.4. Measure: radius 12.7. Rename it BALL and hide it.
2. **Plane** (`step2_plane.png`): Sketch mode, Select New Sketch Plane, click the red **X axis** at the origin (plane x = 0), Plan View. y up, z right.
3. **13 lines** (`step3_lines.png`). Click the start, move in the direction, space bar, length, Enter. Esc ends a chain.

   | No. | Start | Direction | Length | End |
   |---|---|---|---|---|
   | 1 | O (0, 0) | up | 0.498 | C (0, 0.498) = groove centre |
   | 2 | C | up | 54.5 | A (0, 54.998) |
   | 3 | A | right | 10 | (10, 54.998): **ring axis** |
   | 4 | O | down | 5.702 | D (0, -5.702) |
   | 5 | D | right | 10 | E (10, -5.702) |
   | 6 | E | down | 4.6 | F (10, -10.302) |
   | 7 | F | down | 0.7 | G (10, -11.002) |
   | 8 | D | down | 7 | B (0, -12.702) = groove bottom |
   | 9 | F | left | 5 | (5, -10.302) |
   | 10 | G | left | 5 | (5, -11.002) |
   | 11 | B | down | 3.3 | H (0, -16.002) = outside of the glass |
   | 12 | H | right | 10 | I (10, -16.002) |
   | 13 | I | up | 5 | G |
4. **2 circles, 9 trims** (`step4_circles_trim.png`): both round **C, not O**; large one from C to B (diameter 26.4), small one diameter 25.0. Trim Away at the 9 red crosses.
5. **Check** (`step5_regions.png`): exactly three closed regions: 1 film, 2 block, 3 glass. Leave the sketch (3D Mode).
6. **Track** (`step6_track.png`): Pull, No Merge, click region 3, Alt+click the ring axis, drag towards **-x**, type 15, Enter. Rename it TRACK_GLASS.
7. **Gap** (`step7_gap.png`): the same with region 1 (15) and region 2 (4.5), both No Merge. Now 4 solids: ball, track, film, block.
8. **Cut the ball out** (`step8_cut_ball.png`): Combine: click film, Ctrl+click block (merge). Esc, Combine again with Keep cutter on: click the fluid, click the ball, click the red piece inside the ball. Rename the result FLUID: 1 solid, 132.141 mm3.
9. **Names** (`step9_names.png`): hide ball and track, select the fluid faces, Ctrl+G. Save the quarter for ICEM with the FLUID solid only.
10. **Mirror** (`step10_mirror.png`): Mirror, click the fluid face x = 0, Mirror Body, click the fluid. Merge mirrored objects on, Create mirror relationships off. Name REAR-TOP, REAR-OUTLET, BALL-REAR-PERIODIC-FACE.

Why not a straight extrude: the ring is curved and rises 2.3 mm over the 17.5 mm from the contact to the inlet, so the gap must be pulled round the ring axis.

## Checks
| | Quarter | Half |
|---|---|---|
| Solids | 1 | 1 |
| Volume (mm³) | 132.141 | 264.283 |
| x (mm) | −17.522 … 0 | −17.522 … 17.522 |
| y (mm) | −12.702 … −6.174 | same |
| z (mm) | 0 … 10 | same |
| Ball to track | 0.002 | 0.002 |

Glass track, quarter: 766.706 mm³. Ball: 8580.25 mm³. No overlap between fluid, ball and track.

## Face names
TRACK (groove + shoulder), BALL, SYMMETRY-PLANE (z = 0), SIDE (z = 10), FRONT-TOP (2 faces), FRONT-INLET (−15°), BALL-FRONT-PERIODIC-FACE (−4.5°), SYM-PLANE-YZ (x = 0, quarter only). Half: also REAR-TOP, REAR-OUTLET (+15°), BALL-REAR-PERIODIC-FACE (+4.5°).

## Shorter track, origin on the shoulder line (user, 2026-12-23) - replaces the 15 deg per side above
- `curved_track.png`. y values = the ones above + 11.002: ring axis 66, groove centre 11.5, ball centre 11.002, shoulder 0, groove bottom -1.7.
- 20 mm along the groove bottom = 16.93 deg, so 8.5 deg per side (20.09 mm). 15 deg in total would be 7.5 deg per side (17.72 mm). User to decide which one counts.
- Block under the ball stays 4.5 deg. Quarter fluid volume: 77.857 mm3 (8.5 deg) or 69.506 mm3 (7.5 deg).

## Full geometry first, then cut (user's choice, origin on the shoulder line) - current route
Picture `fluid_full_then_cut.png`, check `check_fluid_full.py`.
1. Sketch on x = 0: O up 0.7 (guide), right 10, down 3.7, left 20, up 3.7, right 10. Delete the 0.7 guide line.
2. Pull, No Merge, around the ring axis: rectangle towards -x, then the block's x = 0 face towards +x, each with the track angle per side.
3. Combine with Keep cutter: cut with the track, then with the ball. Save the full model. Click by click: `step3_cut_details.png` ("glass" and "track" are the same part). Block volume before / after track cut / after ball cut: 1474.36 / 567.27 / 331.481 (8.5 deg), 1300.91 / 500.53 / 264.743 (7.5 deg).
4. Plane tool: click the X and Y axes of the origin (plane z = 0). Combine, Keep cutter off: fluid, plane, click the z < 0 piece. Save the half.
5. Plane from the Y and Z axes (plane x = 0). Combine: fluid, plane, click the x > 0 piece. Save the quarter for ICEM.

| Fluid volume (mm3) | full | half | quarter |
|---|---|---|---|
| 8.5 deg per side | 331.481 | 165.741 | 82.871 |
| 7.5 deg per side | 264.743 | 132.372 | 66.186 |

## Simplest fluid: one rectangle, one pull, two cuts (origin on the shoulder line)
Picture `fluid_simple.png`, check `check_fluid_simple.py`.
1. Sketch on x = 0: O up 0.7, right 10, down 3.7, left 10, up 3.
2. Pull, No Merge, around the ring axis towards -x, track angle per side.
3. Combine with Keep cutter: cut with the track, then with the ball.
- One solid, 8 faces, no step. Quarter 82.871 mm3 / half 165.741 mm3 (8.5 deg), or 66.186 / 132.372 mm3 (7.5 deg).
- Difference to the version below: the top is level across the track (0.7 above the shoulder, 2.4 above the groove bottom) and the ball sticks out through it (at x = 8.08, z = 0). No block, so no BALL-*-PERIODIC faces.

## Fluid from the finished track and ball (origin on the shoulder line) - current route
Picture `fluid_from_solids.png`, check `check_fluid.py`.
1. Hide track and ball. Sketch on x = 0, y up, z right. Lines: O up 5.3 (D), up 6.2 (C), D right 10 (E), down 4.6 (F), down 3.7 (G), left 10 (H), up 3 (O); F left 6.
2. Circle round C, diameter 25.0. Trim 3 pieces. Two closed regions are left.
3. Pull, No Merge, around the ring axis (y = 66) towards -x: film region with the track angle per side, block region 4.5.
4. Combine: merge film + block. Combine with Keep cutter: cut with the track (delete the piece in the glass), then with the ball (delete the piece in the ball).
5. Quarter 77.857 mm3 / half 155.714 mm3 (8.5 deg), or 69.506 / 139.012 mm3 (7.5 deg).

## The rig has only ONE ball (user, 2026-12-23)
- Geometry unchanged: +-15 deg.
- A periodic inlet/outlet would act like 12 balls: at 0.05 m/s the oil returns after 0.71 s, in the rig only after one revolution (425.4 mm, 8.5 s).
- Preferred: **no periodic pairs**. Inlet with a prescribed oil film (thickness still needed from the experiment), outlet as pressure outlet, the +-4.5 deg block faces as air pressure outlets.
- Periodic boundaries (next section) only if a multi-ball bearing is wanted.

## What changes in Fluent
- Periodic pairs are **rotational** about the ring axis (0, 0.054998, 0) m, direction z: 30° for inlet/outlet, 9° for the ball pair. Two pairs with different angles in one zone: not tested yet.
- Track wall: rotating about the ring axis, 0.05 m/s = 0.7386 rad/s. Ball: about the origin (0, 0, 0), 3.937 rad/s, same sense.
- If gravity is on: it points in +y here, because the contact sits at the top of the ring in the rig.

## Gap compared with the current domain (µm, at x = 0)
| z (mm) | 0 | 1 | 1.8 | 3 | 4 | 6.48 |
|---|---|---|---|---|---|---|
| current | 2 | 24 | 74 | 387 | 783 | – |
| glass ring | 2 | 3.5 | 6.9 | 16 | 28 | 80 |

The narrow gap reaches 6.5 mm sideways instead of about 1.8 mm, so the fine contact mesh must be about 3.6 times wider. The current blocking cannot simply be reused, and 400,000 cells may not be enough.
