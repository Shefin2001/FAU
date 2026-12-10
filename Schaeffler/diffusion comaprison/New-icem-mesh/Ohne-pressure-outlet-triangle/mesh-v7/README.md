# mesh-v7 (B9): mesh-v6 with 8 µm wall cells outside the contact box

**Status:** built by script and checked in the emulator on 2026-12-10. Not yet built in ICEM.

**Why.** The mesh-v6 dt 1e-4 analysis (`mesh-v6/results/analysis/compare_all_v6e4/`, graphs G and H) showed the problem was cell height at the walls. Outside the contact box, v6's first cell on the track and the ball is 16–26 µm, against Simulation 2's 8 µm. The 1.5–4 µm oil films that feed the inlet meniscus fill only 8–10 % of those cells and fade on the way round the periodic loop. That leaves:
- a notch at the centre line of the meniscus, and air in the gap;
- fingers on the ball flank;
- the fast "parasitic" air cells.

In-plane (x and z), v6 is already as fine as Simulation 2 or finer wherever the oil–air boundary passes (`interface_res.txt`), so that stays as it is.

## What changed from mesh-v6 (wall-normal only)
Blocking, vertices, associations, geometry, every in-plane edge and every node count are identical to v6. Only the end spacings (`h1`, `h2`) of **61 edges running from track to ball** change.

| Rule | mesh-v6 | **mesh-v7** |
|---|---|---|
| First cell on track and ball, gap columns | min(gap/12, **20 µm**) | min(gap/12, **8 µm**) |
| First cell, side columns z = 3.8 / 4 | v4 laws (18–26 µm on the outer flank) | min(v4 rule, **8 µm**) |
| Layers across the gap | 12 (7 below the SHEET, 5 above) | 12, unchanged |

**Side effect inside the box (corrected 2026-12-10).** ICEM fills a block by blending the spacings of its edges. The block x 1.54–2.94 (inlet wedge and meniscus) has one edge column at x = 1.54, and that column now carries 8 µm instead of 14–17 µm. So the wall cells there also get **about 2× thinner** than in v6 and Sim2. The contact core (x 2.94–3.54) does not change.

### Resulting first-cell height on the track (median, µm; ball within ±1 µm of these)
Sim2 and v6 values are measured from their Fluent cases; the v7 values come from the emulator. The emulator reproduces v6's Fluent values to within about 0.5 µm.

| Zone (z < 1.8 unless stated) | Simulation 2 | mesh-v6 | **mesh-v7** |
|---|---|---|---|
| Inlet, x < 0.5 | 8 | 16–20 | **6.6–8** ✓ |
| Centre-lane feed, x 0.5–1.54 | 8 | 15–16 | **6.1–6.4** ✓ |
| Box edge, x 1.54–2.0 | 12.5–14.6 | 13.6–14.9 | 6.2–6.6 (2× finer) |
| x 2.0–2.4 | 8.1–10.3 | 7.9–9.2 | 3.4–4.1 (2× finer) |
| Meniscus, x 2.4–2.94 | 3.6–5.6 | 3.4–4.8 | 1.7–2.5 (2× finer) |
| Contact, x 2.94–3.54 | 0.6–2.1 | 0.4–1.6 | 0.4–1.6, unchanged |
| Flank z 1.8–2.5 (ball fingers), x 1.54–3.54 | 6.3–8 | 7.5–16.7 | **4.8–6.7** ✓ |
| Outer flank z 2.5–3.8 | 8 | 15–23 | **5.5–10** ✓ |

**Why the box side effect was kept.** The alternative `design_v9b_alt.py` (emulated, not packaged) keeps all 93,990 box cells identical to v6. But it leaves the centre-lane feed at x 0.5–1.54 at 12–13 µm, and the flank at x 1.54–2.4 at 10–14 µm. Those are exactly the zones where v6 lost its oil. A thinner wall cell in the meniscus wedge holds the films better and keeps the aspect ratio ≤ 15 there. The price is that a v7 result can't be credited to the outside zones alone.

- **Exception:** 248 ball cells (583 in v6) stay at 14–73 µm, all at x < 1.5, z > 2.5, y = 2.8–3.7 mm, on the upper ball, at least 0.8 mm above the track.
- **This part of the ball stays dry:** 0 % of its wall cells carry oil in Simulation 2 at 1.0 s, and 1.5 % (max α 0.47) in v6 at 0.96 s. The flank below is 85–89 % wetted. So those cells don't matter.

See `v7_wall_cells.png`, which shows the first-cell height on track and ball from above, v6 on the left and v7 on the right.

## Emulated cell count and quality
**197,532 cells in the half model, 395,064 mirrored**, the same as v6. No inverted cells.

| Region | Cells | Angle < limit (min) | Quality < limit (min) | OQ min | AR max | VC max (face) |
|---|---|---|---|---|---|---|
| Gap | 11,969 | 0 (88.6) | 0 (0.984) | 0.866 | 72.0 | 1.12 |
| Film | 108,668 | 0 (80.7) | 0 (0.896) | 0.932 | 24.7 | **1.93** (v6 1.34) |
| Air | 51,876 | 3,971 (63.2) | 2,676 (0.702) | 0.843 | 20.7 | 2.68 (v6 2.05) |
| Inlet strip | 24,780 | **180 (79.9)** | 0 (0.887) | 0.985 | 37.4 | 2.34 |
| Crease | 239 | 0 (62.9) | 0 (0.699) | 0.839 | 18.0 | 2.68 |

- **The price** of a thinner first cell with the same 12 layers is faster growth away from the wall:
  - **Face volume change** in the film region is 1.93 (v6 1.34).
  - **Node-sharing volume change:** max 4.83, with 1,143 cells above 3 and 8 above 4 (v6: 3.80 / 176 / 0).
  - These jumps sit in the air, 100–350 µm above the walls. Near the walls, where the films are, cells grow 8 → 12 → 18 µm.
- **180 inlet-strip cells at 79.9°** are 0.1° under the 80° limit, and well above your 60° floor.
- Air cells below 80° / 0.85 are the same crease cells as in v4 and v6 (65° creases at x = −0.46 and z = 4), where the relaxed limits apply.
- **Contact aspect ratio is unchanged at 72** (limit 75).

## How to run
1. Open `ohne-pressure-outlet-triangle_v7.prj` and replay `build_OHNE_B9.rpl`. It runs the same steps as B8 and writes `build_OHNE_B9_log.txt`.
2. Run Pre-Mesh. Expect **197,532 cells**.
   - **Check** in Pre-Mesh Quality: min angle, AR and volume change. The emulator matched ICEM within 0.1 µm for v4, but check the numbers anyway.
3. Mirror and export with `MIRROR_AND_EXPORT.md`. The counts are identical to v6:
   - delete **14,396** SHEET and **1,416** SYM-PLANE-YZ quads;
   - un-project the nodes;
   - expect **1,547** merged nodes, then **436,135** nodes and **395,064** cells.
4. Fluent, with these settings changed from the v6 run (see Part 9 of `MIRROR_AND_EXPORT.md`):
   - **under-relaxation 0.5** on all equations;
   - **oil density 822**;
   - implicit VOF, dt 1e-4;
   - converge each step;
   - watch the count of velocity-limited cells;
   - run to at least 1.2 s.

**Order of tests (one change at a time):**
1. First rerun **v6** with relaxation 0.5 and density 822. That separates the solver effect.
2. Then run v7 with the same settings. Any further gain then comes from the wall cells.

## Files
| File | Contents |
|---|---|
| `build_OHNE_B9.rpl` | Replay script. Differs from `build_OHNE_B8.rpl` only in the `h1`/`h2` of 61 track-to-ball edges and in the file names. |
| `ohne-pressure-outlet-triangle_v7.prj`, `_v7_sheet.tin` | Copies of the v6 project and geometry. The geometry is a byte copy. |
| `MIRROR_AND_EXPORT.md` | Mirror, clean-up and export procedure, with the solver settings for v7 in Part 9. |
| `emulator_report.json` | Per-region quality. |
| `v7_wall_cells.png` | First-cell height on track and ball, v6 against v7. |

Source: `analysis/mesh_design/agentB_ohne/`:
- `design_v9.py` (the wall-cell rules);
- `make_rpl_v9.py` (replay writer);
- `fig_v9_wallcells.py` (figure).
