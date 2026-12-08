# mesh-v6 (dt 1e-3) vs Simulation 2: what still differs (2026-12-08)

Data: Sim2 `Mesh-Interface-created-6` (dt 2.5e-4), mesh-v4 `Mesh4-4` (1e-4) / `Mesh4-2` (1e-3), mesh-v6 `Mesh5-1` (1e-3, 0.02–1.2 s).
Scripts in this folder; numbers in `gapdiff.txt`, `meshcmp.txt`, `inletfilm.txt`, `wallcells.txt`, `metrics.txt`, `waves.txt`.

## 1. Mesh, region by region (meshcmp.txt, wallcells.txt)
| Region | Sim2 | v6 |
|---|---|---|
| Contact h<5 µm: dx / dz / layers | 13.8 / 14.0 µm / 10 | 12.0 / 12.3 µm / 12 |
| Gap 5–20 µm: dx / dz | 13.8 / 14.0 | 16.6 / 14.8 |
| Inlet meniscus 2<x<3: dx / dz / dy | 24.9 / 14.0 / 6.5 | 24.9 / 14.7 / 5.4 |
| Outlet fingers 4<x<6: dx / dz | 24.8 / 14.0 | 24.9 / 14.6 |
| Horseshoe rim: dx / dz | 24.8 / 25.8 | 24.6 / 34.2 |
| Far bands (x<1, x>6.5): in-plane dx / dz | 84 / 86 (poly) | 105 / 29 |
| Inlet / outlet ends: dx | 200 | 280 |
| **Wall-cell height, ball flank beside contact** | **8.0 µm** | **19.5 µm** |
| **Wall-cell height, ball band far** | **8.0** | **17.2** |
| **Wall-cell height, track band edge / lane far** | **8.0** | **20.0** |
| Wall-cell height in the gap/meniscus | 0.7–7.8 | 0.5–7.5 |
| OQ min / volume change max | 0.21 / 118 | 0.83 / 2.05 |

Around the contact v6 now equals Sim2. The x-coarsening toward inlet/outlet exists in Sim2 as well (200 µm), so it is not the difference.
The only systematic mesh difference left is the wall-cell height outside the gap (8 vs 17–20 µm).

## 2. Solver settings that differ (case files)
| Setting | Sim2 | v4 1e-4 | v6 run |
|---|---|---|---|
| Time step | **2.5e-4** | 1e-4 | **1e-3** |
| Solve VOF every iteration (`mp/every-iter?`) | **on** | off | **off** |
| Time discretisation method | 0 | 0 | **1** |
| Unsteady under-relaxation (p, mom, density, mp) | 0.5 | 0.75 | 0.75 |
| Gradient recon flags (`node-gradient-lsq?`) | #f | #t | #t |
| **Oil density** | **822** | 822 | **882 (typo)** |
| Viscosity, sigma, contact angle 169°, ball axis y 0.01125, velocity limit 0.5 | same | same | same |
| Domain top | y = 3.0 mm | 3.76 | 3.76 |

## 3. Gap diffusion (gapdiff.txt, gapmaps.png, inletfilm.txt)
- The air in the v6 contact enters as streaks along x from the inlet meniscus (x 2.2–2.6, gap 50–100 µm), not from the outlet.
- Inlet side h<20 µm, volume share with a<0.95: Sim2 2.0 % (0.6 s) / 1.9 % (1.0 s); v6 7.2 % / 10 %; v4 1e-4 9.2 %; v4 1e-3 18 % / 38 %.
- v6 is as sharp as Sim2 until 0.3 s (0.7 % vs 0.3 %); the rise starts after ~0.5 s, when the outlet air has gone once round the periodic loop (19.08 mm at 50 mm/s = 0.38 s).
- The film arriving on the track is 1–2 µm in every run, Sim2 included, so it is not the cause. The smeared oil at the meniscus is 0.2–0.4 µm in Sim2, 3–5 µm in v6 and 15 µm in v4 1e-4.
- Courant number in the contact: Sim2 p50 1.0; v6 p50 4.7, p99 11–23.
- The time-step effect on the same mesh (v4, 1e-4 → 1e-3) doubles the air in the contact.
- With the mesh now matched at the meniscus, the remaining causes are the 4× time step and the VOF solve that is not done every iteration; neither is a mesh issue.

## 4. Waves (waves.txt, planmaps.png, ballview.png)
- Track band body edge (film 20/50 µm): v6 rms 15–62 µm, Sim2 43–85 µm, v4 1e-3 82–126 µm. Fixed.
- The waves that remain are in the thin fringe (film < 20 µm), i.e. on the ball flank beside the contact (x 1.5–5.5, y 2.2–2.9) and at the outer track edge.
- That is where v6 wall cells are 17–20 µm against 8 µm in Sim2.
- A film thinner than the wall cell becomes a partly filled cell. The compressive scheme cannot keep it sharp, so it shows yellow/green fringes and fingers.
- Sim2's "spreading" and its sharp edges are the same effect, seen from two sides.

## 5. Fine strips (core x 3.48–3.60, z<0.12)
- Diffusion in the z-strip: v6 D 0.069–0.086, Sim2 0.065–0.078, so equal.
- Core strip: v6 D 0.07–0.12, Sim2 0.045. But Co there is 5–13 in v6 against 1.1 in Sim2, so this is the time step, not the strip.
- No wave or streak pattern lines up with the strip positions.

## Recommendation
1. Rerun v6 with exactly Sim2's numerics before touching the mesh again:
   - dt 2.5e-4;
   - Solve VOF Every Iteration on;
   - first-order implicit time (method 0);
   - under-relaxation 0.5;
   - oil density 822.
2. If the ball-flank fingers stay, the next mesh step is the wall-cell height: 8 µm first cell on the ball and track outside the gap (v7), accepting the Sim2-like wall display.
