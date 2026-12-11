# mesh-v7 pressure burst: forensics (2026-12-11, [OPUS])

**Run:** `MESH-6-2`. The mesh is v7: first wall cells measure 6.7–8 µm outside the box. It has 395,064 hex cells and uses dt = 1e-4 s.

**Scripts:**
- `analysis/burst_diag.py` writes `analysis/burst_diag.txt`.
- `analysis/burst_onset.py` finds the first bad step.

**Data:** each `.dat.h5` also stores the two previous time levels (`_M1`, `_M2`). Phase indices in the files: phase-1 = mixture, phase-2 = oil, phase-3 = air.

## 1. When
| t (s) | max \|p\| (Pa) | cells at 0.5 m/s velocity limit | oil volume (mm³) |
|---|---|---|---|
| 0.40 | 2.2e5 | 6 | 1.8803 |
| 0.41 | 2.0e5 | 18 | 1.8806 |
| 0.4198 (stored `_M2` level) | **1.3e12** | 85,845 | 2.431 |
| 0.42 | 1.3e12 | 74,063 | 2.439 |
| 0.43 to 0.50 | 6e17 | about 390,000 (all) | 10 to 14 (invalid) |

- **The blow-up happened somewhere in the 98 steps between 0.4100 and 0.4198.**
- Already in the `_M2` level, the 42 hottest cells (|p| > 1e11) have the same centre as at 0.42. So no stored file shows the onset itself.
- Everything from 0.42 on is invalid: the oil volume grows by 30 % and then by 7×.

## 2. Where (origin cell cluster)
- **Centre:** x = 2.31–2.33 mm, y = 1.93–1.98 mm, z = 0.79–0.82 mm, gap h ≈ 95 µm.
  - This is the inlet wedge, in the x 1.54–2.94 block, at layers k = 2–7. It spans the full height of the column, not one wall cell.
- **The same cells at 0.41 s:**
  - 100 % oil (α = 1.00), p ≈ 750–870 Pa, |U| 0.014–0.03 m/s.
  - Face Courant number 0.07–0.15.
  - Nearest oil–air interface cell 56 µm away, and 101 µm at 0.40, so the inlet meniscus is approaching. Nearest pure-air cell 421 µm away.
- **At 0.4198 s:**
  - the same cells are **α = 0.00 to 0.2 (air)**;
  - |U| sits at the 0.5 m/s limit;
  - p is ±1e12 Pa.
- **Air cannot have been carried there.** At 0.017 m/s, 100 steps move fluid about 170 µm, but the nearest air was 421 µm away. The volume fraction and the pressure were destroyed by the solver itself.
- **So this is a numerical blow-up (pressure–velocity–VOF coupling), not a physical air finger.**
- **The v6 burst (0.98 s) looked the same:**
  - inlet wedge at x 1.7, z 1.26, h ≈ 215 µm;
  - at an oil–air interface;
  - excellent mesh;
  - no precursor in the last saved file.

## 3. What it is NOT (from the files)
| Suspect | Evidence | Verdict |
|---|---|---|
| Bad cells at the origin | OQ ≥ 0.997, neighbour volume ratio ≤ 1.35, AR ≤ 6.6, non-orthogonality < 4° | not the cause |
| SHEET (layer k6\|k7) | volume ratio across SHEET median 1.04 (other layers 1.12–1.37); burst cells spread over k 2–7 and whole columns; no extra zone, no boundary face inside the fluid (track wall-cell max 5.5 µm, ball 29.7 µm = upper dry ball) | not the cause |
| Mesh quality overall | OQ min 0.838, non-orthogonality max 32.6°, AR max 72 (contact) | acceptable |
| Courant number at the origin | 0.07–0.15 before the burst | not the cause |
| Fast air cells (velocity limit) | 6–18 cells, Co ≈ 5, all at the **outlet** (x 5.12–5.20, z 0.1–0.19), 2.8 mm away from the origin | a symptom of spurious (parasitic) currents; **not where it started** |
| Liquid in tension | p min −1.11e5 Pa gauge (−9.8 kPa absolute) in 300 cells just behind the contact (x 3.62–3.67), steady over time | physically questionable, but not at the origin |

## 4. Mesh or numerics? The confound
| Run | Mesh made by | Time formulation | dt | PISO neighbour corr. | Other | Outcome |
|---|---|---|---|---|---|---|
| v7 (this) | Claude | **2nd order** | 1e-4 | 1 | | **burst 0.41–0.42** |
| v6e4 | Claude | **2nd order** | 1e-4 | 1 | | **burst 0.96–0.98** |
| v6e3 | Claude | 2nd order | 1e-3 | 1 | | ran to 1.2 s |
| v4e3 | Claude | 2nd order | 1e-3 | 1 | | ran to 1.0 s |
| v4e4 | Claude | **1st order** | 1e-4 | 1 | | no burst up to 0.64 s (last file) |
| Sim2 | you | **1st order** | 2.5e-4 | 1 | node gradient flag off | ran to 1.0 s |
| own ICEM | you | **1st order** | 1e-3 | **3** | **explicit** VOF, velocity limit **0.05**, no anti-diffusion, pressure scheme 18 | ran |

- **Both bursts share second-order time at dt 1e-4. No first-order run has burst.**
- **Your meshes were never run with these numerics,** so "only Claude's meshes burst" cannot yet be separated from "only these settings burst". v4e4 is a Claude mesh run with first-order time, and it has no burst on file.
- **The mesh changes the timing:** v7 burst at 0.42 s, v6 at 0.98 s, with identical settings. v7's wall cells in the x 1.54–2.94 block are 2× thinner, and that block holds the origin. One mechanism I cannot check from the files: thinner cells lower the explicit surface-tension (capillary) time-step limit, Δt ≲ √(ρ̄Δx³/2πσ). That limit is about 1 µs at 8 µm, so dt = 1e-4 is far above it, in both v6 and v7. But the dt 1e-3 runs did not burst, so this alone does not explain the data.

## 5. What has to be run to settle it (Fluent; journals in this folder)
1. **`bisect_burst.jou`**
   - Restart from 0.41 with no change. Monitor p max/min, |U| max and oil volume at every step, save data every 10 steps, and keep a transcript.
   - Then run every step through the bad 10-step window.
   - `analysis/burst_onset.py bisect/p2` then names the first exploding cell and its state one step before.
   - If the burst does **not** reproduce, the instability is marginal and depends on round-off (partitioning). That would also rule out a mesh defect.
2. **`ab_tests.jou`**, from 0.41, one change each:
   - **B1:** first-order implicit time;
   - **B2:** PISO with skewness–neighbour coupling off and neighbour correction 3. Ansys documents the default coupling as "more economical but less robust".
   - **B3:** relaxation 0.5.
   - Optional **B4:** Green-Gauss node gradient.
3. **Reverse test, if you want the mesh question closed:** your own ICEM mesh with exactly the v7 numerics.

**Decision rule:** a cause counts only if B0 reproduces the burst **and** that single change removes it.

**Current ranking, not yet proven:**
1. Second-order time with implicit VOF at small dt, with the default PISO coupling (B1, B2).
2. Relaxation (B3).
3. Mesh, only as a trigger for timing.

## Sources
- Ansys Fluent docs, pressure-based solver settings. Skewness–neighbour coupling is "more economical, but a less robust variation of PISO"; for VOF, lower the relaxation and disable the coupling: https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_ug/flu_ug_sec_uns_solve_pvel_1.html
- Ansys Fluent theory, time schemes in multiphase flow: https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_th/flu_th_sec_multiphase_scheme.html
- Fluent user guide, VOF recommendations (higher-order schemes can reduce stability; lower the relaxation or the time step): https://wwwafs.portici.enea.it/project/neptunius/docs/fluent/html/ug/node760.htm
- CFD-Online 198842, implicit VOF diverging in pressure correction with second-order time (a user report, no resolution seen): https://www.cfd-online.com/Forums/fluent/198842-vof-implicit-formulation-divergence-issue.html
- Ansys forum, capillary-dominated case needing dt 1e-7 in 3D (surface tension makes the system stiff): https://innovationspace.ansys.com/forum/?p=249127
- Capillary time-step constraint and implicit surface tension (Brackbill limit): https://ar5iv.labs.arxiv.org/html/2203.01963

## 6. Has anyone else had this problem? (web search, 2026-12-11)
**No exact match was found.** No public report describes a Fluent implicit-VOF run that blows up suddenly, with no warning, inside a lubricant film or rolling-contact inlet. These are the closest reports, and what was said about them:

- **Ansys forum, "Suddenly divergence in transient simulation with VOF" (2024):**
  - Ran fine at first, then the residuals rose and the run diverged after about 100 s.
  - "Turbulent viscosity limited" messages appeared first, the same kind of limiter warning as our velocity limit.
  - Ansys moderator: under-resolved interfaces "may cause stability issues", and rapid flow changes "may require smaller time steps".
  - No working fix was reported.
  - https://innovationspace.ansys.com/forum/forums/topic/suddenly-divergence-in-transient-simulation-with-vof/
- **CFD-Online, "courant number in vof":**
  - Divergence with a fixed step, even though the Courant number was below 1 at the start.
  - Advice: use adaptive time stepping with a global Courant number of about 1.
  - https://www.cfd-online.com/Forums/fluent/125887-courant-number-vof.html
- **CFD-Online 198842:** with implicit VOF, second-order time diverged in pressure correction while first-order ran. This is the closest match to our pattern, but the thread's answers could not be read.
  - https://www.cfd-online.com/Forums/fluent/198842-vof-implicit-formulation-divergence-issue.html
- **CFD-Online, "Explicit vs Implicit VOF":**
  - Second-order time exists in Fluent only for implicit VOF.
  - One user: with a good mesh and a small time step, first order is as accurate as second order.
  - https://www.cfd-online.com/Forums/fluent/115272-explicit-vs-implicit-vof-fluent.html
- **Ansys forum, capillary-dominated case:** dt had to be cut to 1e-7 s in 3D, because "surface tension dominates" and makes the system stiff.
  - https://innovationspace.ansys.com/forum/?p=249127
- **Ansys theory guide:** the CSF/CSS surface-tension models produce parasitic currents because pressure gradient and surface force do not balance. That matches our fast air cells.
  - https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_th/flu_th_vof_surf_tens.html
- **Ansys solver docs:** PISO skewness–neighbour coupling is "less robust"; if unstable, disable it and lower relaxation. This is test B2.
  - https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_ug/flu_ug_sec_uns_solve_pvel_1.html
- **Rolling-contact (EHL) VOF work:**
  - Fischer (RWTH) and the grease-starvation CFD thesis used **OpenFOAM** (geometric VOF), not Fluent.
  - The thesis PDF could not be read online (empty page), so it is unknown whether they report blow-ups.
  - https://publications.rwth-aachen.de/record/954341

**What the reported fixes have in common:** a smaller or adaptive time step, lower relaxation, more robust PISO settings, and first-order time. Nobody reports a mesh "sheet" or a blocking artefact as the cause.
