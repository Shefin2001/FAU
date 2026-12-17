# mesh-v8 (B10): mesh-v7 with Simulation 2's gap-mesh layout inside the Sim2 gap box

**Status:** built by script and checked in the ICEM emulator on 2026-12-17. Not yet built in ICEM, not yet run in Fluent.

**Why.** The same-box comparison (`../mesh-v7/sim2_vs_v7_gap/SUMMARY.md`) found two mesh differences in the Sim2 gap box (x 1.6135–3.54, z 0–1.9265) that the quality and refinement matching had not covered:
1. **The layer law across the gap.** In the inlet wedge, where the meniscus sits, Sim2 is near-uniform, with neighbouring layers within 10 % of each other. v7 has thin wall cells, 0.04 h, and thick middle cells, 0.14 h, with neighbouring layers up to 1.5× apart. The cause is v7's 8 µm cap on the column at x = 1.54: ICEM blends that column's law into the whole wedge.
2. **The z spacing.** v7 is up to 31 % coarser than Sim2 in z between z = 0.6 and 1.9.

## What changed from mesh-v7
| | mesh-v7 | **mesh-v8** |
|---|---|---|
| Lattice lines | x … 1.54, 2.94 …; z … 1.8, 3.8 … | **+ x = 1.6135 and + z = 1.9265**, exactly on the Sim2 box edge |
| Across-gap law, column x = 1.6135, z 0–1.8 (sets the wedge) | (column x = 1.54: first cell 8 µm, about 0.04 h) | symmetric, ratio 1.06: first cell **0.072 h**, middle **0.096 h** (Sim2: 0.082 h and 0.117 h, ratio 1.10) |
| Columns x = 3.54, 3.42, 2.94 (contact) | uniform h/12 | unchanged (already uniform) |
| Transition columns x = 1.54 and z = 1.9265 | 8 µm cap | first cell = geometric mean of the v7 and v8 values |
| z spacing | 12 → 16 µm to z 0.6, → 30 at 1.2, → 36 at 1.8, then 36 → 110 | 12 → 14 µm to z 0.6, → 23.3 at 1.2, → 31.6 at 1.8, **4 × 31.6 µm** to 1.9265, then 31.6 → 110 (Sim2 measured: 14.0 / 23.3 / 32.3 / 31.6) |
| z 0–0.12 | 12 µm | 12 µm, kept (Sim2: 14; keeps the contact AR at 72) |
| x spacing, 12 layers, 8 µm walls outside, geometry | | unchanged (the tin is a byte copy) |

**Why the two new lines and the transition columns.** I emulated three ways to apply the box law:

| Variant | Box | Outside the box |
|---|---|---|
| Law on the x = 1.54 column, no new lines | as v8 | feed lane x 0.5–1.54 coarsens: wall cell 6–8 → **11–15 µm** |
| New lines, hard jump at the box edge | as v8 | 2,900 film cells below 80°, min **64.5°**, in the 73 µm strip x 1.54–1.6135 |
| **New lines + transition columns (chosen)** | as v8 | feed lane **8–11 µm** (Sim2 poly: 8 µm); 498 film cells below 80°, min **75.0°**; overall min angle **62.9°**, the same crease cells as v7 |

## Result inside the box (emulated; `gap_compare.txt`)
| Inlet wedge x 2.0–2.9 | Sim2 | mesh-v7 | **mesh-v8** |
|---|---|---|---|
| Layers | 10 | 12 | 12 |
| Wall cell / h, z < 1.2 | 0.090 | 0.041 | **0.075** |
| Thickest layer / h, z < 1.2 | 0.105 | 0.141 | **0.093** |
| Neighbour ratio, z < 1.2 (median / max) | 1.09 / 1.10 | 1.36 / 1.41 | **1.08 / 1.09** |
| Neighbour ratio, z 1.2–1.8 (median / max) | 1.08 / 1.09 | 1.38 / 1.49 | **1.06 / 1.08** |
| Thickest cell, z < 1.2 (median / max) | 7.9 / 16.5 µm | 10.3 / 23.4 µm | **6.9 / 14.4 µm** |

| Lz on the track at x = 2.5 | z 0.06 | 0.6 | 0.9 | 1.2 | 1.5 | 1.75 | 1.9 |
|---|---|---|---|---|---|---|---|
| Sim2 | 14.0 | 14.0 | 18.5 | 23.3 | 27.5 | 31.6 | 31.6 |
| mesh-v7 | 12.0 | 16.3 | 24.6 | 30.3 | 33.8 | 35.8 | 41.9 |
| **mesh-v8** | 12.0 | 14.2 | 19.6 | 23.6 | 27.5 | 31.1 | 31.6 |

- **Contact (x 2.94–3.54):** the same as v7, 12 uniform layers of 0.083 h. Sim2 has 10 layers of about 0.1 h there.
- **Emulator check:** at four columns in the wedge, the emulated v7 layer stacks match the v7 Fluent case to within 0.001–0.012 h.

**Pictures:**
- `gap_slices.png`: the slice at z = 0.05 mm (centre lane) for Sim2, v7 and v8, showing the whole box, a wedge zoom and a contact zoom.
- `gap_layers.png`:
  - layer thickness / h at x = 2.0, 2.5 and 2.9;
  - Lz against z;
  - the neighbour-ratio distribution in the wedge;
  - the thickest layer along the centre lane.

## Remaining differences from Sim2 in the box (not changed)
- **12 layers instead of 10.** Kept so the SHEET split (7 below, 5 above) and every edge count outside stay as in v7.
- **x spacing at the contact:** v7/v8 grade it 25 → 12 µm, where Sim2 steps from 24.85 to 13.8 µm at x = 3.154.
- **Connection:** v7/v8 are one conformal mesh; Sim2's gap is a separate zone joined by a non-conformal interface.
- **Across-gap line tilt in the wedge:** 6–14° against Sim2's ≤ 4.5°. This is set by the vertex directions, which are unchanged.

## Emulated cell count and quality
**224,316 cells in the half model, 448,632 mirrored** (v7: 395,064). No inverted cells.

| Region | Cells | Angle < limit (min) | Quality < limit (min) | OQ min | AR max | VC max |
|---|---|---|---|---|---|---|
| Gap | 12,720 | 0 (88.6) | 0 (0.984) | 0.866 | 72.0 | 1.12 |
| Film | 126,307 | 498 (75.0) | 75 (0.833) | 0.945 | 24.7 | 1.83 |
| Air | 56,894 | 4,443 (63.2) | 2,901 (0.702) | 0.843 | 20.7 | 2.82 |
| Inlet strip | 28,140 | 180 (79.9) | 0 (0.887) | 0.985 | 37.4 | 2.34 |
| Crease | 255 | 0 (62.9) | 0 (0.699) | 0.839 | 18.0 | 2.82 |

All cells are above 60° (your bar) and AR < 200.

## How to run
1. Open `ohne-pressure-outlet-triangle_v8.prj` and replay `build_OHNE_B10.rpl`. The log is `build_OHNE_B10_log.txt`.
2. Pre-Mesh. Expect **224,316 cells** and **248,265 nodes**.
3. Mirror and export with `MIRROR_AND_EXPORT.md`:
   - delete **16,348** SHEET and **1,608** SYM-PLANE-YZ quads;
   - expect **1,755** merged nodes, then **494,775** nodes and **448,632** cells.
4. Fluent: to test the mesh alone, use **Simulation 2's solver settings**. The table at the end of Part 9 of `MIRROR_AND_EXPORT.md` lists the six case variables that differ from the v7 run on disk.

## Files
| File | Contents |
|---|---|
| `build_OHNE_B10.rpl` | Replay script: 184 vertices, 441 edges, 104 curve associations. Tcl parse OK. |
| `ohne-pressure-outlet-triangle_v8.prj`, `_v8_sheet.tin` | Project; the geometry is a byte copy of v7's. |
| `MIRROR_AND_EXPORT.md` | Mirror and export procedure with the v8 counts. Every count was reproduced for v7 by the same method. |
| `gap_compare_v8.py`, `gap_compare.txt`, `gap_slices.png`, `gap_layers.png` | Sim2 / v7 / v8 comparison in the box. |
| `emulator_report.json` | Per-region quality. |

Source: `analysis/mesh_design/agentB_ohne/design_v10.py` (rules) and `make_rpl_v10.py` (replay writer).
