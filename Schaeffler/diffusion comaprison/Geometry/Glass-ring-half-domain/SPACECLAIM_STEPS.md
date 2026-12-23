# Ball in the grooved glass ring: half fluid domain in SpaceClaim

Pictures: `1_reading_the_drawing.png`, `2_sketch.png`, `3_domain.png`.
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
x = rolling direction, y = up from the groove bottom, z = across the ring. Origin = lowest point of the groove. The ring is turned upside down, so the track is below, as in the current domain.
- Ring axis: parallel to z through (0, 67.7).
- Groove centre: y = 13.2. Ball centre: y = 12.702 (12.7 + 0.002 gap).

## Choices that are ours, not from the drawing
| Choice | Value | Reason |
|---|---|---|
| Minimum gap | 2 µm, rigid ball | as Sim2 |
| Film height | 0.7 mm above the track | as now (2.6 − 1.9) |
| Length | ±15° = 35.4 mm along the track | 12 balls would fit round the ring; below 26.7° in total, neighbouring balls would overlap (the current 19.08 mm is one ball diameter, 19.05) |
| Block under the ball | ±4.5° | there the ball is 0.23–3.9 mm above the film top, so it never cuts the film top (now 0.18 mm at z = 0) |
| End faces | planes through the ring axis | needed for rotational periodic boundaries |
| Side | z = 10 | real end of the ring |

## Steps
0. New design, units mm, at least 4 decimals. Reference-check every typed length.
1. **Sketch plane:** Sketch mode, Select New Sketch Plane, plane x = 0 (horizontal z, vertical y), Plan View.
2. **Lines** (space bar to type a length, Enter):
   - a. Origin O straight up 13.2 → end C (groove centre).
   - b. C straight up 54.5 → end A.
   - c. A horizontally in +z, 10 long: the ring axis.
   - d. O horizontally in +z, 10 long (helper).
   - e. From its end straight up: 1.7, then 0.7, then 4.6.
   - f. From (10, 1.7) and from (10, 2.4) horizontally back towards the groove, 5 long each. From (10, 7) back 10 long to the vertical line.
3. **Circles** round C: diameter 26.4 and 25.0.
4. **Trim Away** until only `2_sketch.png` (right) and the ring axis are left. Two closed regions.
5. **Revolve region 1 (film):** Pull, select region 1, Alt+click the ring axis, drag towards −x, type 15, Enter.
6. **Revolve region 2 (block):** same axis, same direction, 4.5. It merges with the film into one solid.
7. **Ball centre:** new sketch on x = 0, line from A straight down, 54.998 long. Its end is the ball centre (y = 12.702).
8. **Cut the ball:** Design > Body > Sphere, option **Cut**, click the ball centre, size for radius 12.7 (diameter 25.4). Measure the ball face: radius 12.7.
   - Fallback: Sphere with No Merge, then Combine (target fluid, cutter sphere) and delete the piece inside the ball.
9. Delete leftover curves. **Check the quarter**, then save it as the ICEM quarter file.
10. Name the faces (Ctrl+G).
11. **Mirror** at the face x = 0, Merge mirrored objects on, Create mirror relationships off. Save as the half domain. Name the rear faces.

## Checks
| | Quarter | Half |
|---|---|---|
| Solids | 1 | 1 |
| Volume (mm³) | 132.141 | 264.283 |
| x (mm) | −17.522 … 0 | −17.522 … 17.522 |
| y, z (mm) | 0 … 6.528, 0 … 10 | same |
| Ball to track | 0.002 | 0.002 |

## Face names
TRACK (groove + shoulder), BALL, SYMMETRY-PLANE (z = 0), SIDE (z = 10), FRONT-TOP (2 faces), FRONT-INLET (−15°), BALL-FRONT-PERIODIC-FACE (−4.5°), SYM-PLANE-YZ (x = 0, quarter only). Half: also REAR-TOP, REAR-OUTLET (+15°), BALL-REAR-PERIODIC-FACE (+4.5°).

## What changes in Fluent
- Periodic pairs are **rotational** about the ring axis (0, 0.0677, 0) m, direction z: 30° for inlet/outlet, 9° for the ball pair. Two pairs with different angles in one zone: not tested yet.
- Track wall: rotating about the ring axis, 0.05 m/s = 0.7386 rad/s. Ball: about (0, 0.012702, 0), 3.937 rad/s, same sense.
- If gravity is on: it points in +y here, because the contact sits at the top of the ring in the rig.

## Gap compared with the current domain (µm, at x = 0)
| z (mm) | 0 | 1 | 1.8 | 3 | 4 | 6.48 |
|---|---|---|---|---|---|---|
| current | 2 | 24 | 74 | 387 | 783 | – |
| glass ring | 2 | 3.5 | 6.9 | 16 | 28 | 80 |

The narrow gap reaches 6.5 mm sideways instead of about 1.8 mm, so the fine contact mesh must be about 3.6 times wider. The current blocking cannot simply be reused, and 400,000 cells may not be enough.
