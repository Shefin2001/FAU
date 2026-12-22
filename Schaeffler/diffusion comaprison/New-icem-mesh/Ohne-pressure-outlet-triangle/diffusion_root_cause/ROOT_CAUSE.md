# What causes the diffusion, and what it means for the next mesh (2026-12-22)

[OPUS] Runs: Sim1, Sim2, v4 (dt 1e-3, 1e-4), v6 (dt 1e-3, 1e-4), v7 (0.40–0.41 s only, before its burst). One script measures all of them.
D = volume mean of 4a(1−a): 0 is sharp. All values are for the inlet half unless stated.

## 1. Answers
| Question | Answer | Evidence | Strength |
|---|---|---|---|
| Is Sim2's y spacing uniform? | Only near the contact. In the inlet wedge it is bigeometric: middle cell 1.25 × wall cell (ratio ≤ 1.10) | section 2 | measured |
| Does uniform y spacing stop diffusion? | **No** | v4 and v6 are more uniform than Sim2 (1.05) and more diffusive | strong |
| Do the leaning cells cause it? | **No sign of it** | where the air enters, Sim2 leans as much as v6 (median 2.6° vs 1.9°); no consistent link inside position-matched bins | good |
| Is mesh quality the limit? | No | Sim2 has the worst global quality of all runs | strong |
| Time step / Courant number? | **Yes, but the limit is about 1, not 5** | v6, dt 1e-3 → 1e-4 only: contact D 0.053 → 0.032; section 3 | strong |
| In-plane x spacing? | Yes: 68 → 25 µm at the meniscus helped | v4 → v6 at dt 1e-4: meniscus D 0.18 → 0.08 (time scheme and density also differ) | medium |
| **First cell on the oil film before the gap?** | **Main remaining mesh difference** | section 4 | medium: consistent, not isolated |

## 2. Cell heights across the gap (inlet wedge x 1.6–3.0, z < 0.6)
| | Sim2 | v4 | v6 | v7 | v8 | v9 / v10 |
|---|---|---|---|---|---|---|
| layers | 10 | 12 | 12 | 12 | 12 | 10 |
| thickest / thinnest cell (median) | 1.25 | 1.05 | 1.06 | 3.26 | 1.32 | 1.33 (emulator; the box is Sim2's) |
| law | bigeometric | uniform | uniform | finer at walls | nearly uniform | bigeometric |

## 3. Time step
A sharp front carried over 100 cells in a controlled 1D test (`advect1d.py`; approximates Fluent's Compressive scheme, so use it for the trend):

| Courant number | 0.25 | 0.5 | 1 | 2 | 5 |
|---|---|---|---|---|---|
| front width in cells, 1st-order time | 5 | 8 | 16 | 35 | 67 |
| front width in cells, 2nd-order time | 3 | 2 | 3 | 9 | 31 |

- Courant 5 smears heavily with either scheme. Keep it at **1 or below** in the gap.
- Below 1 it isn't the limit any more: v6 at 0.43 is no cleaner than Sim2 at 0.94.
- With wall speed 0.05 m/s: dt ≤ dx / 0.05. For Sim2's 13.8 µm contact cells that is dt ≤ 2.8e-4 s.

## 4. Where the gap air comes from
- Late in the runs (t ≥ 0.7 s) the air sits on the symmetry line: D at z < 0.06 is 0.12 in v6 (dt 1e-4) against 0.035 in Sim2. Away from it the two are close.
- It rises at about 0.5 s, when oil that left the outlet returns through the periodic boundary as a wall film. That film feeds the meniscus.
- The film is only 1.3–7 µm thick, so it sits inside the first wall cell in **every** mesh:

| Feed lane, z < 0.06, track | first cell | wall cell filled | film |
|---|---|---|---|
| v4, v6 (dt 1e-4) | 15–30 µm | 5–10 % | 1.2–1.8 µm |
| v7 | 6–8 µm | 27–46 % | 2.3–3.2 µm |
| Sim2 | 8 µm | 32–74 % | 3–7 µm (more just before the meniscus) |

**Design rule:** film thickness / first cell ≥ about 0.3. Below about 0.1 (15 µm cells and larger) the film is smeared and the centre of the meniscus is starved.

**Limits of this evidence**
- v6 → v7 changes only the wall cells and points the same way (centre-line D at 0.40 s: 0.017 → 0.007). But v6 itself swings 0.023–0.005 within 0.04 s, and v7 burst at 0.42 s.
- Sim2 also differs from v6/v7 in solver settings, so mesh and settings are not separated.
- Sim2's thicker centre film may partly be a mesh effect of its own. No measurement here shows which film is physically right.

**Sim1 warning:** Sim1 has exactly Sim2's gap mesh and is the most diffusive run (contact D 0.27–0.31). It is not a clean comparison: its `gap-track` wall ran at 5.25 m/s instead of 0.05 m/s, with a 90° instead of 169° contact angle, plus dt 1e-3. It proves that this mesh alone does not guarantee a sharp gap.

## 5. v9, and the corrected v10
v9 has the right box, but its feed-lane first cells are **13–20 µm**, in the range of the diffusive v4/v6. `../mesh-v10` fixes only that (5–9 µm), at the same 364,320 cells. Its cost: volume change 3.74.

**Use Sim2's solver settings, otherwise the mesh is not being tested:**

| Setting | Sim2 | v6 / v7 had |
|---|---|---|
| time step | 2.5e-4 s | 1e-4 (v6 also 1e-3) |
| time scheme | 1st order | 2nd order (both bursts were 2nd order at 1e-4) |
| Solve VOF every iteration | on | off |
| unsteady relaxation | 0.5 | 0.75 |
| node-based LSQ gradient | off | on |
| oil density | 822 | 882 |

Check too: track wall 0.05 m/s and 169° on **all** track zones.

**Pass / fail against Sim2:**
- At 0.42 s: no pressure burst; first-cell oil fill on the track lane (x 0–1, z < 0.06) ≥ 0.3.
- At 0.6–0.7 s: centre-line D ≤ 0.04 and contact D ≤ 0.03 (`gapmetrics.py`).
- If it fails at 0.42 s, stop the run: the cause is then not the film cells.

No mesh can be promised to be 100 % non-diffusive before a run: an implicit VOF interface always spans 2–3 cells, Sim2's included.

## Files
`colstack.py`, `layerlaw.py` (layer laws, lean) · `gapmetrics.py` (D, Courant) · `feedlane.py` (film) · `controls.py` (matched checks) · `advect1d.py` · `wallcell.py` · results in `out/`
