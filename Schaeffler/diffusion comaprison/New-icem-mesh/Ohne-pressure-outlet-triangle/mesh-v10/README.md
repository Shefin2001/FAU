# mesh-v10 (B12): mesh-v9 with Sim2-like 8 µm film cells in the feed lane

[OPUS] Built by `analysis/mesh_design/agentB_ohne/design_v12.py` and `make_rpl_v12.py`. Reason: `../diffusion_root_cause/ROOT_CAUSE.md`.

**One change against v9:** the first cells on track and ball between the inlet and the Sim2 box. The box, blocking, vertices, node counts and associations are the same.

| First cell, µm (median, z < 0.3 mm) | v9 track / ball | v10 track / ball | v7 (run) | Sim2 |
|---|---|---|---|---|
| inlet strip x −5…−1 | 20 / – | 8.1 / – | 8.0 / – | 8 |
| x −0.4…0 | 17 / 6.9 | 6.9 / 6.7 | 6.9 / 6.7 | 8 |
| x 0…1 | 13 / 12 | 5.4 / 7.9 | 5.7 / 7.6 | 8 |
| x 1…1.54 | 15 / 17 | 6.5 / 8.6 | 6.7 / 8.3 | 8 |
| ring x 1.54…1.61 | 18 / 17 | 12.5 / 12.5 | 7.7 / 8.0 | – |

**Emulated quality outside the box** (full mesh 364,320 cells):

| | v8 | v9 | v10 |
|---|---|---|---|
| min angle | 62.9° | 62.9° | 61.8° (none < 60°) |
| max volume change | 2.82 | 2.80 | **3.74** (12,954 half-model cells > 3) |
| max aspect ratio | 37 | 22 | 37 |
| min orthogonal quality | 0.839 | 0.840 | 0.839 |

**The cost is the volume change.** With 5 layers below the SHEET, 8 µm over a 0.7 mm column needs it. The cells sit above the track film at x < 0.41 (y 1.90–2.51). It breaks the earlier "within 1 % of v8" rule.

**First ICEM run (23 Dec 2026):** step 4 (restricted SHEET split) worked: +37 vertices, 0 on box columns. Step 5 stopped with 17 vertices "missing", all at x = 1.6135: the script rounded positions to whole µm, and 1613.5 sits on the rounding edge. Now fixed (nearest vertex within 2 µm).

**Not proven:** steps 6–10 in ICEM, and any Fluent run. The remaining ICEM points of v9's README apply here too (buffer faces, `project_bspline 0`). Dry run in the Tcl stand-in: same result as v9.

Run steps: `MIRROR_AND_EXPORT.md`. Solver settings: ROOT_CAUSE.md, section 5.
