# Ball in the grooved glass ring: half fluid domain in SpaceClaim

Start with `0_which_view.png`: the drawing is a side view of the ring cut through its axis (full section). It gives the width (z), but not the length along the track (x).
Pictures: `1_reading_the_drawing.png` and one picture per step, `step1_plane.png` to `step8_mirror.png`.
The SpaceClaim clicks come from the help pages and forum answers and have not been tried in SpaceClaim.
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
0. New design, units mm, at least 4 decimals. World origin visible.
1. **Plane** (`step1_plane.png`): Sketch mode, Select New Sketch Plane, hover over the origin and click the red **X axis** (plane x = 0). Plan View. y must point up and z right, so you look from -x towards +x.
2. **10 lines** (`step2_lines.png`). Click the start, move in the direction, space bar, length, Enter. Esc ends a chain.

   | No. | Start | Direction | Length | End |
   |---|---|---|---|---|
   | 1 | O (0, 0) | up (+y) | 0.498 | C (0, 0.498) = groove centre |
   | 2 | C | up (+y) | 54.5 | A (0, 54.998) |
   | 3 | A | right (+z) | 10 | (10, 54.998): **ring axis** |
   | 4 | O | down (-y) | 5.702 | D (0, -5.702) |
   | 5 | D | right (+z) | 10 | E (10, -5.702) |
   | 6 | E | down (-y) | 4.6 | F (10, -10.302) |
   | 7 | F | down (-y) | 0.7 | G (10, -11.002) |
   | 8 | D | down (-y) | 7 | B (0, -12.702) = groove bottom |
   | 9 | F | left (-z) | 5 | (5, -10.302) |
   | 10 | G | left (-z) | 5 | (5, -11.002) |
3. **2 circles, 9 trims** (`step3_circles_trim.png`). Both circles round **C, not O**: the large one from C to B (diameter 26.4), the small one with diameter 25.0. Trim Away at the 9 red crosses.
4. **Check** (`step4_regions.png`): exactly two closed regions. The guide lines O-C-A, O-D and the ring axis stay. Leave the sketch (3D Mode).
5. **Revolve** (`step5_pull.png`): turn the view so that -x is visible. Pull, click region 1, Alt+click the ring axis, drag towards **-x**, type 15, Enter. Region 2 the same way with 4.5. Result: one solid.
6. **Cut the ball** (`step6_ball.png`): Design > Sphere, option Cut, click the origin, radius 12.7 (diameter 25.4). Measure the ball face: radius 12.7. Check the quarter and save it for ICEM.
   - Fallback: Sphere with No Merge, then Combine (target fluid, cutter sphere) and delete the piece inside the ball.
7. **Names** (`step7_names.png`): select the face, Ctrl+G.
8. **Mirror** (`step8_mirror.png`) at the face x = 0, copy goes to +x. Merge mirrored objects on, Create mirror relationships off. Name REAR-TOP, REAR-OUTLET, BALL-REAR-PERIODIC-FACE and save the half domain.

## Checks
| | Quarter | Half |
|---|---|---|
| Solids | 1 | 1 |
| Volume (mm³) | 132.141 | 264.283 |
| x (mm) | −17.522 … 0 | −17.522 … 17.522 |
| y (mm) | −12.702 … −6.174 | same |
| z (mm) | 0 … 10 | same |
| Ball to track | 0.002 | 0.002 |

## Face names
TRACK (groove + shoulder), BALL, SYMMETRY-PLANE (z = 0), SIDE (z = 10), FRONT-TOP (2 faces), FRONT-INLET (−15°), BALL-FRONT-PERIODIC-FACE (−4.5°), SYM-PLANE-YZ (x = 0, quarter only). Half: also REAR-TOP, REAR-OUTLET (+15°), BALL-REAR-PERIODIC-FACE (+4.5°).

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
