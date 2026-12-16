# [OPUS] Sim2 gap hexa vs mesh-v7 in the same box (2026-12-16)

Box = the Sim2 gap-region cell zone: x 1.6135-5.4665 mm, z 0-1.9265 mm, track to ball.
Inputs: `Mesh-Interface-created-6.cas.h5` (Sim2) and `mesh-v7/Pressure-burst/MESH-6-2.cas.h5` (v7, the only v7 case on disk).
Same reader for both (`hexcells.py`): true cell volume/centroid, grid directions from opposite faces, Fluent-type OQ.
Outputs: `meshcmp.txt` (bins), `columns.txt` (cell stacks), `datacmp.txt` (t = 0.4 s both, Sim2 1.0 s).

## Same in both
- In-plane x spacing upstream of the contact (x < 3.0): 24.85 um in both.
- Quality: v7 is at least as good (OQ min 0.869 vs 0.673 by this reader; AR max 72 vs 80).
- Wall-adjacent cells: v7 thinner (about 0.04-0.05 h vs 0.083 h).

## Different
| Item | Sim2 | v7 |
|---|---|---|
| Cells in box / columns / layers | 183,600 / 18,360 / 10 | 195,656 / 16,198 / 12 |
| Layer law across the gap | symmetric, 0.083 h at walls, 0.117 h in the middle | asymmetric, 0.040-0.047 h at walls, 0.134-0.141 h at y/h 0.45-0.72 |
| Neighbour size ratio across gap (median / p95 / max) | 1.008 / 1.097 / 1.100 | 1.140 / 1.371 / 1.622 |
| Thickest cell, meniscus columns (x 2.2-2.45, z 0.05) | 11.5 / 7.7 um | 12.9 / 8.4 um (+8-12 %) |
| z spacing Lz at z 0.5 / 1.0 / 1.6 / 1.85 mm | 14.0 / 20.2 / 29.4 / 31.6 um | 15.3 / 26.4 / 34.8 / 39.4 um (+9 to +31 %) |
| z spacing at z < 0.1 | 14.0 | 11.9 (finer) |
| x spacing at the contact | step 24.85 -> 13.8 at x 3.154 | graded 21.6 -> 15.8 -> 12.0 |
| Across-gap grid line vs y axis (inlet wedge) | 0.7-4.5 deg | 6-14 deg (follows wall normal) |
| Box connection | own cell zone, non-conformal interface on front/rear/side | conformal, same zone |

## Flow at the same time (t = 0.4 s, before the meniscus enters the inlet wedge in either run)
- v7 is not more diffuse at 0.4 s: D inlet gap 0.003 vs 0.013, contact 0.004 vs 0.022.
- Courant number along x: Sim2 median 0.90-0.99 (dt 2.5e-4), v7 0.30-0.43 (dt 1e-4).
- v7 data after 0.41 s are from the burst; no developed v7 meniscus is on disk, so the late-time diffusion the user sees cannot be read here.

## Solver settings in the v7 case on disk that differ from Sim2
dt 1e-4 vs 2.5e-4; VOF every iteration off vs on; time discretisation flag 1 vs 0; unsteady URF 0.75 vs 0.5; node-based LSQ gradient on vs off; oil density 882 vs 822.

## Open
Causality needs A/B runs: (1) v7 mesh with all Sim2 settings; (2) v7 with Sim2's across-gap law (10 layers, bigeometric 1.1, symmetric) and Sim2's Lz.
