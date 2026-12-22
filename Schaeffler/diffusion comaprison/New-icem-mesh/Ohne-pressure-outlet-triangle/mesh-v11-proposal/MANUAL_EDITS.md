# Option A by hand in ICEM, starting from the built mesh-v10 blocking

[OPUS] Edge positions: `edge_map.png`. Positions in mm; ICEM spacings in **metres** (project unit).

## 1. Six vertical edges at x = 1.54 (Hyperbolic, 6 nodes unchanged, Copy Parameters off)
| z | edge (y from - to) | spacing at the wall | spacing at the middle vertex |
|---|---|---|---|
| 0 | lower, 1.900 - 2.014 | 1.865e-05 (track) | 2.717e-05 |
| 0 | upper, 2.014 - 2.114 | 1.650e-05 (ball) | 2.403e-05 |
| 0.602 | lower, 1.911 - 2.029 | 2.148e-05 (track) | 2.420e-05 |
| 0.602 | upper, 2.029 - 2.134 | 1.916e-05 (ball) | 2.158e-05 |
| 1.8 | lower, 2.000 - 2.148 | 2.534e-05 (track) | 3.215e-05 |
| 1.8 | upper, 2.148 - 2.291 | 2.436e-05 (ball) | 3.091e-05 |

## 2. Inlet block, x = -0.46 to -6: 31 -> 58 nodes, Uniform, copied to all parallel edges

## Expected counts (replace the v10 numbers in ../mesh-v10/MIRROR_AND_EXPORT.md)
| | v10 | now |
|---|---|---|
| half: hexa / nodes | 182,160 / 205,352 | 199,980 / 226,898 |
| mirrored: hexa / nodes | 364,320 / 409,241 | 399,960 / 452,333 |
SHEET 6,564, SYM-PLANE-YZ 1,320, S2-BALL / S2-TRACK 9,180 each and 1,463 merged nodes stay the same.

Emulated: min angle 62.9, max AR 22.9, max volume change 3.74, 4 layer-line bends above 5 deg (v10: 17).
