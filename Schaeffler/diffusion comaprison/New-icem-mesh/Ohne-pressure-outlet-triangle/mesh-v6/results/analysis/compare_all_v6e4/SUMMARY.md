# mesh-v6 at dt 1e-4: what improved, why, and what is left (2026-12-09)

Runs compared:
- Sim2 success: poly + hexa, dt 2.5e-4, 10 snapshots;
- mesh-v6 at dt 1e-4: 47 snapshots, 0.02–0.96 s;
- mesh-v6 at dt 1e-3: 57 snapshots;
- ICEM mesh-v4 at dt 1e-4 (15 snapshots) and at dt 1e-3 (21 snapshots);
- your own ICEM mesh with inflation and the 230k poly mesh: one snapshot each at 1.0 s.

The 0.84 s file of the v6 1e-4 run is missing, and 0.82 s is saved as `…0.820000.dat (1).h5`. All 47 files have the v6 mesh (395,064 cells). Only `Mesh5-3.cas.h5` is present; the data from 0.86 s on come from segment Mesh5-4, whose case file is not in the folder.

Scripts: `settings.py`, `geom.py`, `casq.py`, `meshfactors.py`, `history.py`, `post.py`, `figs.py`.
Numbers: `settings.txt`, `meshfactors.txt/.csv`, `hist_*.csv` / `hist2_*.csv` (one row per snapshot), `post.txt` (window means).

## 0. Settings audit (`settings.txt`)
- **v6 1e-3 and v6 1e-4 differ only in the time step.** Every other solver variable is identical. So this pair isolates the time-step effect.
- **The oil density is still 882 kg/m³ in both v6 runs.** Sim2, v4, 230k and ICEM+inflation use 822.

| Setting | Sim2 | v6 1e-4 | v6 1e-3 | v4 1e-4 | v4 1e-3 | ICEM+inflation | 230k |
|---|---|---|---|---|---|---|---|
| dt [s] | 2.5e-4 | 1e-4 | 1e-3 | 1e-4 | 1e-3 | 1e-3 | 1e-3 |
| Solve VOF every iteration (`mp/every-iter?`) | **on** | off | off | off | off | off | off |
| Time-discretisation flag | 0 | **1** | **1** | 0 | 1 | 0 | 0 |
| Unsteady under-relaxation | 0.5 | 0.75 | 0.75 | 0.75 | 0.75 | 0.5 | 0.5 |
| Velocity limit [m/s] | 0.5 | 0.5 | 0.5 | 0.5 | 0.5 | **0.05** | **0.05** |
| VOF anti-diffusion | on | on | on | on | on | **off** | **off** |
| Oil density [kg/m³] | 822 | **882** | **882** | 822 | 822 | 822 | 822 |

## 1. Did it improve? (late window t ≥ 0.6 s, means; `post.txt`)

| Metric | Sim2 | **v6 1e-4** | v6 1e-3 | v4 1e-4 | v4 1e-3 | ICEM+infl | 230k |
|---|---|---|---|---|---|---|---|
| Contact (h<5 µm): diffusion D | 0.023 | **0.040** | 0.068 | 0.057 | 0.110 | 0.61 | 0.13 |
| Contact: air share (cells a<0.95) | 3.3 % | **6.4 %** | 10.9 % | 8.9 % | 18.7 % | 99.8 % | 22 % |
| Inlet gap (h<20 µm): air share | 1.8 % | **4.1 %** | 8.7 % | 8.7 % | 25 % | 81 % | 66 % |
| Courant number in contact, median / p99 | 1.0 / 1.6 | **0.47 / 0.84** | 4.8 / 19 | 0.84 / 1.9 | 8.7 / 31 | – | 97 / 314 |
| Smeared oil at meniscus [µm] | 12.4 | **13.3** | 17.7 | 19.9 | 24.1 | – | 22.8 |
| Meniscus interface width [mm] | 0.20 | **0.24** | 0.35 | 0.31 | 0.47 | – | 0.88 |
| Meniscus distance [mm] (Fischer 1.34–1.41) | 1.13 | **1.09** | 1.08 | 0.89 | 0.87 | none (contact dry) | 0.77 |
| Track band edge ripple λ<1.5 mm, rms / p-p [µm] | 29 / 133 | **12 / 57** | 61 / 281 | 42 / 164 | 73 / 297 | 33 / 114 | 42 / 125 |
| Ball-flank wet-edge ripple λ<1 mm, rms [µm] | 18 | **98** | 226 | 89 | 139 | 31 | 63 |
| Ball flank: diffuse share of wetted wall | 0.13 | **0.26** | 0.36 | 0.32 | 0.33 | 0.22 | 0.72 |
| Oil lost over the run | −6.9 % | **−0.4 %** | −5.4 % | −1.1 % | −7.1 % | – | – |

Answers:
- **Gap diffusion halved** against v6 at 1e-3: contact D 0.068 → 0.040 and inlet-gap air 8.7 → 4.1 %. It is still about 2× Sim2.
- **Up to 0.5 s the v6 1e-4 inlet gap is as clean as Sim2**, at 0.1–0.5 % air. It rises once, when the oil that left the outlet comes back through the periodic boundary (about 0.5 s). It then stays flat at 3–5 % up to 0.96 s, whereas v6 at 1e-3 keeps climbing to 10–13 %.
- **The waves on the track bands are now smaller than Sim2's**: ripple rms 12 µm against 29 µm, and 5× smaller than v6 at 1e-3.
- **The waves on the ball flank are 2.3× smaller than at 1e-3**, but still about 5× Sim2's. They start at about 0.52 s, again when the recirculated oil arrives, and then hold at about 100 µm rms (`fig1`, `fig4`).
- **The meniscus is now as sharp as Sim2's**: 13.3 µm of smeared oil against 12.4 µm. Its distance (1.09 mm) also matches Sim2's (1.13 mm). Both are still short of Fischer's 1.34–1.41 mm.
- **Oil is conserved best in v6 1e-4**, with 0.4 % lost over the run against 6.9 % in Sim2.

## 2. Improvement factors (`fig5_factors.png`)

| Metric | dt 1e-3 → 1e-4 (same mesh v6) | mesh v4 → v6 (both dt 1e-4) | v6 1e-4 against Sim2 (>1 = still worse) |
|---|---|---|---|
| Contact diffusion | 1.7× | 1.4× | 1.8 |
| Inlet-gap air | 2.1× | 2.1× | 2.3 |
| Meniscus smear | 1.3× | 1.5× | 1.1 |
| Track band ripple (rms) | **5.2×** | 3.6× | **0.4** (better than Sim2) |
| Ball-flank ripple | 2.3× | 0.9× (no gain) | **5.5** |
| Ball-flank diffuse share | 1.3× | 1.2× | 2.1 |

### Why the time step helped (v6 1e-3 → 1e-4: same mesh, same settings)
- **The Courant number at the interface fell 10×.** In the contact the median went from 4.8 to 0.47 and the p99 from 19 to 0.84. At the meniscus it went from 1.7 to 0.16.
- **The compressive VOF scheme only stays sharp at a Courant number of about 1 or below.** At 1e-3 every contact cell was advected across several cells per time step, which smeared the interface.

### Why the mesh helped (v4 → v6 at the same dt)

Region-by-region cell sizes (`meshfactors.txt`):

| Region | v4 | v6 | Sim2 |
|---|---|---|---|
| Inlet meniscus, x / z [µm] | 68 / 12 | **25 / 15** | 25 / 14 |
| Outlet fingers, x / z [µm] | 83 / 12 | **25 / 15** | 25 / 14 |
| Horseshoe rim, z [µm] | 80 | **34** | 26 |
| Contact cells, x / z [µm] | 6.9 / 6.9 | **12 / 12** | 13.8 / 14 |
| Contact core strip, x [µm] | 6.1 | **12** | 13.8 |

- **Quality is about equal and high in both meshes:** v4 has OQ min 0.84, volume change max 2.1 and AR max 45; v6 has 0.83, 2.0 and 72.
- **So the gain comes from where the cells are placed and how fine they are where the interface sits**, not from quality.
- **Caveat:** v4 1e-4 ran with time-discretisation flag 0 and v6 with 1, so the mesh comparison is not completely clean.

### Mesh quality alone does not decide it
- **Sim2 has the worst quality of all** (OQ min 0.21, volume change up to 118), yet it has the cleanest gap. Its bad cells sit in the upper air and the far band region (OQ 0.21 there), where no critical interface passes. In the contact, meniscus and outlet its OQ is ≥ 0.67 and its volume change ≤ 1.1.
- **Your ICEM mesh with inflation** has 64–69 µm cells across the contact, only 4 cells across the gap, and AR up to 1372. Its contact runs dry: 99.8 % air, no meniscus.
- **The 230k mesh** has sub-micron contact cells (0.6 µm), which at dt 1e-3 gives a Courant number of 97 (p99 314). The result is 66 % air in the inlet gap and a 0.77 mm meniscus.
- **What decides it:** the cell size along the walls at the interface, the cell count across the gap, and a time step that keeps the Courant number at about 1 or below.

## 3. What is left against Sim2, and where (`fig2`, `fig6`)
1. **Gap air is concentrated at the symmetry plane.** In the inlet gap (2.7 < x < 3.54):
   - **air share by distance from the plane** (`fig6` right):

     | | z < 0.03 mm | z > 0.06 mm |
     |---|---|---|
     | v6 1e-4 | 13 % | 1–2 % |
     | Sim2 | 0.9 % | 0.1–0.3 % |

   - **across the gap height,** the air sits mid-gap, not at the walls. At t = 0.96 s the profile from track to ball is 2 / 7 / 10 / 9 / 3 %.
   - **the meniscus is notched at the centre line:** at x = 2.4 the gap is 12 % full for z < 0.3, against 89 % at z 0.3–0.6. Sim2's meniscus front is straight.
2. **Why the notch: v6 starves the centre line** (`fig6` left).
   - Sim2 carries a **ridge of oil 4–12 µm thick right on the symmetry plane** (z < 0.06) along the whole lane, so the meniscus centre is fed.
   - v6 carries a uniform 1.5–2 µm film there, falling to about 0 just before the meniscus.
   - The ridge starts at the outlet: near the symmetry plane the outlet is 48 % air in v6 against 31 % in Sim2. Less oil leaves along the centre line, so less comes back round the periodic loop.
   - Both v6 runs show this at the same level (5–7 % air at z < 0.06), so it is **not a time-step effect**.
3. **Ball-flank fingers.** They form at z 2.0–2.6 mm on the ball, about 0.6 mm apart (`fig4`), and Sim2 has none.
   - The wall cell on the ball flank is 19.5 µm in v6 against 8 µm in Sim2. In-plane the cells are the same size (42 against 41 µm).
   - The mesh change v4 → v6 did not touch this wall-cell height and did not reduce this ripple (factor 0.9).
   - A film thinner than its wall cell becomes partly-filled cells, which the compressive scheme breaks into fingers.

## 4. Ranking of the remaining factors
| # | Factor | Evidence | Affects |
|---|---|---|---|
| 1 | Wall-cell height outside the gap: 17–20 µm (v6) against 8 µm (Sim2), on the ball flank and the track lane | The ball-flank ripple did not respond to the v4 → v6 change; the Sim2 centre-lane ridge (4–12 µm) fits within its 8 µm wall cells | Ball-flank fingers; centre-lane supply, hence the notch and gap air |
| 2 | Solver numerics: Solve VOF Every Iteration off, relaxation 0.75 (Sim2 0.5), time-discretisation flag 1 (Sim2 0) | Not separable with the runs available; the time step is no longer the cause, since the v6 1e-4 Courant number is half of Sim2's | Gap air, meniscus |
| 3 | Oil density 882 instead of 822 (7 % heavier) | A uniform physical change, not a numerical one | Small; it makes every comparison against Sim2 and Fischer unfair |
| – | Time step | Fixed: the v6 1e-4 Courant number is 0.47 against Sim2's 1.0 | – |
| – | Global mesh quality (OQ, AR, volume change) | v6 is the best of all meshes, and Sim2 the worst yet cleanest | Not a limiting factor |

## 5. Next steps
1. **Correct the density to 822**, turn **Solve VOF Every Iteration on**, set the **unsteady relaxation to 0.5** and **time-discretisation flag 0** (as in Sim2). Run v6 at dt 1e-4 (or 2.5e-4, where the Courant number would still be about 1.2) to at least 1.0 s.
   - **If the centre-line notch disappears,** it was numerics.
   - **If it stays,** it is the wall-cell height.
2. **If the notch or the ball fingers stay: build mesh-v7** with an 8–10 µm first cell on the ball and track outside the gap (ball flank and centre lane at least), keeping everything else from v6. This brings back the Sim2-like "spreading" look on wall contours, so judge the bands by oil column thickness (`fig3`), not by the wall contour.
