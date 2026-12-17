# ICEM hex mesh history, mesh-v1 to mesh-v7 (geometry "Ohne pressure outlet triangle")

Compiled 2026-12-17 from journal entries 160–205 and the README of each `mesh-vN` folder.
All folders are under `D:\FAU\Schaeffler\diffusion comaprison\New-icem-mesh\Ohne-pressure-outlet-triangle\`.

## Key files
| What | Path |
|---|---|
| **Success simulation (Sim2) case** | `D:\FAU\Schaeffler\diffusion comaprison\New-icem-mesh\Combined MESH Results\Simulation 2\Mesh-Interface-created-6.cas.h5` (data: `Mesh-Interface-created-6-0.100000.dat.h5` … `-1.000000.dat.h5` in the same folder) |
| Sim2 Fluent mesh recipe | `…\Combined MESH Results\Simulation 2\FLUENT_MESH_STEPS.md` |
| **mesh-v7 Fluent case (run MESH-6-2)** | `D:\FAU\Schaeffler\diffusion comaprison\New-icem-mesh\Ohne-pressure-outlet-triangle\mesh-v7\Pressure-burst\MESH-6-2.cas.h5` (data 0.40–0.50 s in the same folder) |
| mesh-v7 ICEM build files | `…\mesh-v7\build_OHNE_B9.rpl`, `ohne-pressure-outlet-triangle_v7.prj`, `ohne-pressure-outlet-triangle_v7_sheet.tin` |
| mesh-v7 export guide | `…\mesh-v7\MIRROR_AND_EXPORT.md` (expected 395,064 cells) |

- **The exported v7 `.msh` is not on disk.** It is produced in ICEM from the `.rpl` + `.prj`/`.tin`. The v7 mesh as used in Fluent sits inside `MESH-6-2.cas.h5`.
- **Sim2 is a different kind of mesh.** It is a hybrid: an ICEM hex gap block (183,600 cells) plus a Fluent poly fluid (137,718 cells) behind a non-conformal interface. v1–v7 are single all-hex ICEM meshes of the whole domain, built by replay scripts.

## Overview
"Emu" means numbers from the offline emulator. VC is the volume change; node-VC uses the ICEM (node-sharing) definition.

| Ver. | Script (blocking) | Cells (mirrored) | Main idea | Outcome |
|---|---|---|---|---|
| v1 | `build_OHNE_B.rpl` (B1) | ~275k (emu) | free-form lattice, tilted Bezier columns, no helper surface | intermediate: optimiser killed by low memory; air near x = −0.46 and the crease cells fail; Tcl flat-list bug fixed |
| v2 | `build_OHNE_B2.rpl` (B2) | ~250k (emu) | simple H-grid + helper surfaces SHEET / SHEET_TOP | ICEM run: min angle 63.5° (crease), ICEM VC max 15 (363 cells > 3) |
| v3 | `build_OHNE_B5.rpl` (B5) | — | HGRID9-style, thin wall lines x = −0.38 / z = 3.92, one gap-fraction SHEET | **does not meet the criteria** (node-VC 38): not used |
| v4 | `build_OHNE_B6.rpl` (B6) | **274,600** | 66-block HGRID9-style H-grid, one SHEET, wall-graded layers, 12 gap layers | first one run in Fluent; mesh OK, but meniscus diffusive and outlet fingers large |
| v5 | `build_OHNE_B7.rpl` (B7) | 390,280 (emu) | v4 blocking; in-plane box 25 µm (x) / 35 µm (z); first cell 20 µm cap | superseded by v6 (fine cross strips seen in ICEM) |
| v6 | `build_OHNE_B8.rpl` (B8) | **395,064** | v5 without the 6 µm cross strips; Sim2-like contact grading (12 µm core) | dt 1e-4 better than 1e-3; still gap air and ball fingers; blew up at 0.98 s |
| v7 | `build_OHNE_B9.rpl` (B9) | **395,064** | v6 with an **8 µm first wall cell** outside the contact box (as Sim2) | ran as MESH-6-2; **pressure burst at 0.41–0.42 s**; gap still diffusive vs Sim2 |

## Version by version

### mesh-v1 (B1), 2026-12-05: intermediate
- **Goal:** new geometry without the top triangle outlet.
  - Targets: angle > 80°, quality > 0.85, OQ > 0.75, AR < 75, VC < 3. These are relaxed only at the 65.2° ball/wall creases.
  - No helper surface.
- **Method:**
  - new lattice generator plus a 3D TFI/projection emulator;
  - tilted Bezier columns;
  - least-squares optimisation of the block-corner angles.
- **Lesson:** interior level faces are chords. Their sag inside the 2 µm gap destroys cells (OQ 0.1). Block lines therefore have to follow the sag and the thin-cell OQ rule (about 30 µm at the contact).
- **Result:** about 275k cells.
  - Gap, film and inlet strip pass.
  - Air: 186 cells fail the angle (min 77.7°) and 1,524 have VC > 3.
  - Crease OQ is 0.001.
  - The run was killed for low memory.
- **ICEM bug:** Tcl data tables were written as one flat list. Fixed by bracing every row.

### mesh-v2 (B2), 2026-12-05
- **Topology:** the inlet step at (x = −0.46, y = 2.6) must be a block vertex line, which is impossible without a helper. Helper surfaces were therefore allowed:
  - **SHEET** (half gap, exactly 2.6 at x = −0.46);
  - **SHEET_TOP**.
- **Blocking:** a 252-block lattice with straight columns.
- **Emulator:** about 250k cells. Gap, strip and corners pass. The film has 11 cells at 79.5°. 486 air cells fail the angle.
- **ICEM run:**
  - min angle 63.5° at the crease, with 1,450 cells at 76.5–81°;
  - **VC max 15** against 5.28 in the emulator.
- **Calibration:** ICEM's "volume change" uses node-sharing neighbours, not face neighbours. From here on VC was designed against the node definition.
- **Rule conflict:** with vertical columns, an angle > 80° is geometrically impossible where the ball slope exceeds 10°.

### mesh-v3 (B5), 2026-12-05: rejected
- **B3 (not written):** clamp-built SHEET. It fixed VC but made the angles worse.
- **B4:**
  - 66-block HGRID9-style layout, one smooth SHEET, tilted straight columns;
  - 2,501 air cells < 80°;
  - not delivered, because it was worse than B2.
- **B5:**
  - B4 plus thin wall lines (x = −0.38, z = 3.92), 77 blocks;
  - air: 2,012 cells fail the angle;
  - **node-VC max 38** (B2 had 15).
  - Delivered only for inspection; **does not meet the criteria**.
- **Finding** (pictures in `explain/`): any cell touching the 65° crease is ≤ 65° (hex), 57.5° (prism) or about 33° (O-grid). So "angle > 80° everywhere" is impossible on this CAD.

### mesh-v4 (B6), 2026-12-06: first Fluent run
- **Blocking:**
  - B4-style 66 blocks;
  - wall block 0.20 mm / 3 cells;
  - hyperbolic laws only;
  - inlet strip graded on both sides, 0.05 mm at TRACK and FRONT-TOP.
- **Size:** 137,300 half / **274,600 mirrored**; 12 gap layers, 0.167 µm at the contact.
- **Emulator:** air 3,453 cells < 80°, all in the crease strip; face VC 2.40; node-VC 3.31; OQ min 0.839.
- **`MIRROR_AND_EXPORT.md`** written (the MESH1 procedure):
  - delete SHEET, bars and SYM-PLANE-YZ;
  - mirror about x = 3.54;
  - merge at 5e-8.
- **Fluent runs** (`mesh-v4\results\MESH-4-1.cas.h5`, `1e-3\Mesh4-2.cas.h5`, `1e-4\Mesh4-4.cas.h5`):
  - **The mesh was OK:** no ± pressure pockets.
  - High Courant numbers appeared only at the oil/air interface inside the 2–3 µm contact (parasitic currents).
  - Setup errors: velocity limiter 0.05 m/s; ball axis y 0.01125 instead of 0.011427.
- **Comparison with Sim2** (`mesh-v4\results\analysis\compare_sim2_v4\`):

  | Quantity | v4 | Sim2 |
  |---|---|---|
  | In-plane cell size at the meniscus/outlet | 68–107 µm | 25 × 14 µm box |
  | Wall cells | 22–40 µm | 8 µm |

  → v4 had a 2.3× smeared meniscus, large fingers and low wall oil.

### mesh-v5 (B7), 2026-12-07: superseded
- **Blocking:** v4 lattice, vertices and associations unchanged; only edge counts and laws changed.
- **Sizes:**
  - x 1.54–2.94 uniform 25 µm;
  - z 0.6–1.8 uniform 35 µm;
  - first cell min(H/12, 20 µm).
- **Emulator:** 195,140 half / **390,280 mirrored**; AR 60; node-VC 3.79; OQ 0.80.
- **In ICEM:** very fine strips appeared (x 3.42–3.54 and z 0–0.12, 6–8 µm cells) running through the whole domain. → replaced by v6.

### mesh-v6 (B8), 2026-12-07
- **Change:** removed the fine cross strips. Sim2-like grading:
  - 12 µm uniform core in x and z (AR 72);
  - x grows 12 → 25 µm to 2.94;
  - z grows 12 → 16 → 30 → 36 µm.
- **Size:** 197,532 half / **395,064 mirrored**; node-VC 3.80; OQ 0.84.
- **Fluent runs** (`mesh-v6\results\1e-3\Mesh5-1.cas.h5`, `1e-4\Mesh5-3.cas.h5`):
  - **dt 1e-3:** much better than v4. The mesh at the contact/meniscus now equals Sim2 (dx 24.9, dz 14–15 µm). Gap diffusion and small waves remain, driven by numerics (Sim2 used dt 2.5e-4 and VOF every iteration). The oil density was a typo: 882 instead of 822.
  - **dt 1e-4:**
    - contact Courant 4.8 → 0.47;
    - gap air 8.7 → 4.1 % (Sim2 1.8 %);
    - ripple 61 → 12 µm;
    - meniscus smear equal to Sim2.
  - **What remained:** a mid-gap air tongue at the symmetry plane, and ball-flank fingers. Wall cells were 16–20 µm against 8 µm in Sim2.
  - **Blow-up at 0.98 s** (`1e-4\explosion\`): |p| about 1e13 Pa. The mesh at the origin was excellent (OQ 0.9996), so the cause was numerics: VOF every iteration off, relaxation 0.75.
- **Cause of the gap air** (`gapcause.py`): outside the box, the coarse wall cells cap the feed films at a 1.5 µm floor. → v7.

### mesh-v7 (B9), 2026-12-10
- **Change (wall-normal only):**
  - first cell cap 20 → **8 µm** in the gap columns, and on the z = 3.8/4 side columns;
  - 61 vertical edges changed; node counts identical to B8.
- **Size:** **395,064 cells**, 0 inverted. The gap is unchanged (AR 72).
- **Wall cells:**
  - track first cell outside the box: median 18.8 → 7.5 µm;
  - ball flank: 11–44 → 6–8 µm.
- **Cost:** film VC 1.34 → 1.93; node-VC 3.80 → 4.83 (8 cells > 4); 180 strip cells at 79.9°.
- **Verification note:** the x = 1.54 column at 8 µm makes the box wall cells at x 1.54–2.94 about 2× finer than v6/Sim2. Kept, and the README was corrected.
- **Extras:**
  - meniscus planes and monitor journals (`meniscus_planes_and_monitor.jou` etc.);
  - a flattened-contact variant (`..\Flattened\`);
  - sensitivity meshes `mesh-v7-sensitivity\half` (195,408 cells, all limits met) and `quarter` (99,456 cells; 6 cells at VC 3.26).
- **Fluent run MESH-6-2** (dt 1e-4), forensics in `mesh-v7\Pressure-burst\BURST_REPORT.md`:
  - **Pressure burst** in the 98 steps between 0.4100 and 0.4198 s.
  - Origin: inlet wedge at x 2.31, z 0.80 mm, h 95 µm, in pure oil, with the nearest air 421 µm away.
  - The mesh there is perfect: OQ ≥ 0.997, volume ratio ≤ 1.35.
  - So this is a numerical blow-up. The suspects are 2nd-order time and the PISO skew/neighbour coupling, ahead of relaxation; the mesh is only the timing trigger.
  - Only v6 at dt 1e-4 and v7 burst; all first-order runs (v4 at 1e-4, Sim2, own ICEM) did not.
  - A/B test journals: `bisect_burst.jou`, `ab_tests.jou`.
- **Ball axis check:** a sphere fit gives the centre y = 11.427 mm. The case rotates about 11.25 mm, which is 1.8 % slip.
- **Same-box comparison with Sim2** (`mesh-v7\sim2_vs_v7_gap\SUMMARY.md`):

  | Item | v7 | Sim2 |
  |---|---|---|
  | dx upstream | 24.85 µm | 24.85 µm |
  | OQ | better | — |
  | Wall cells | thinner | — |
  | Gap layers | 12 asymmetric (0.04 h at the walls, 0.135 h in the middle) | 10 symmetric (0.083 / 0.117 h) |
  | Across-gap size ratio | p95 1.37 | 1.10 |
  | Lz for z > 0.4 | 9–31 % coarser | — |
  | Column tilt | 6–14° | ≤ 4.5° |
  | Join | conformal | non-conformal interface |

  The v7 solver settings also still differ: dt, every-iteration VOF, time flag, URF, LSQ and density.

## Where it stands (after v7)
- **mesh-v8 (B10, 2026-12-17)** adds:
  - Sim2's symmetric layer law in the gap box (nbr ratio 1.08 against v7's 1.36);
  - Sim2's z spacing.
- v8 has 448,632 cells. It is emulated only, not built in ICEM. Details in `mesh-v8\README.md`.
- **Open:** a v7/v8 run with Sim2's solver settings. That is needed to separate mesh effects from numerics.
