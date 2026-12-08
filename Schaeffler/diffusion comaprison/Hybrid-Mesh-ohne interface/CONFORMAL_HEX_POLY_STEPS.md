# [OPUS] Conformal hybrid mesh: hex gap + poly elsewhere, no mesh interface

Goal: rebuild the Simulation 2 mesh as one conformal mesh, with no mesh interface and no non-overlapping faces.

* **Gap block:** hex cells, the same cells as the ICEM gap mesh (`gap_hex.msh`, 183,600 hex).
* **Everything else:** polyhedra, with the same Fluent Meshing settings as `fluid-polymesh.wft`.

## 0. Sources and what was measured

| Source | What it gave |
|---|---|
| `Unconfirmed 724911.crdownload` | The ICEM gap mesh, complete: 0x32111 = 205,073 nodes, 183,600 hex. Rename it to `gap_hex.msh`. |
| `fluid-polymesh.wft` and the 14 screenshots | Every Fluent Meshing setting of the poly mesh. |
| `Cut FFF-17 complete1.msh.h5` | The Simulation 2 poly mesh: 137,718 cells; zone face counts identical to Simulation 2. |
| `Polyhedral Mesh-partitioned.scdocx` | Two bodies (*Polyhedralmesh Region*, *Hexamesh Region 1*), Share Topology = **Share**. The common faces exist once per body, i.e. they are shared. |

Gap body faces in the partitioned file:

* front x = 1.6135, rear x = 5.4665, side z = 1.9265 (all three shared with the poly body)
* symmetry z = 0
* ball (lowest point y = 1.9020, the 2 µm point contact)
* track groove (z 0–1.8)
* track shoulder (z 1.8–1.9265, y = 2.0)

## 1. Gap mesh parameters (measured from the ICEM nodes)

All lengths are in mm unless the unit is µm. The cell count is 180 × 102 × 10 = **183,600 hex**.

### x, rolling direction (180 cells)

| Segment | x from | x to | Cells | Spacing | Law |
|---|---|---|---|---|---|
| X1 | 1.6135 | 3.1539 | 62 | 24.71 → 24.94 µm (mean 24.85) | uniform (ICEM grading < 1 %) |
| X2 core | 3.1539 | 3.9261 | 56 | 13.79 µm | uniform |
| X3 | 3.9261 | 5.4665 | 62 | 24.94 → 24.71 µm | uniform |

The core is symmetric about the contact: 3.54 ± 28 × 0.013790 = 3.54 ± 0.38612.

### z, across the track (102 cells)

| Segment | z from | z to | Cells | Spacing | Law |
|---|---|---|---|---|---|
| Z1 | 0 | 0.6163 | 44 | 14.007 µm | uniform |
| Z2 | 0.6163 | 1.8000 | 54 | 14.20 → 32.00 µm | geometric, growth 1.0154 per cell (last/first 2.254), small end at z = 0.6163 |
| Z3 shoulder | 1.8000 | 1.9265 | 4 | 31.6 µm | uniform |

### y, across the film: 10 layers in every column

Symmetric bi-geometric spacing:

* growth **1.1** from each wall to the middle
* the middle two layers are equal
* first layer = **0.0820 · h**
* largest/smallest layer = 1.1⁴ = **1.4641**

| Column | h | Layers (µm) |
|---|---|---|
| contact x 3.54, z 0 | 2.00 µm | 0.164 0.180 0.198 0.218 0.239 \| 0.239 … 0.164 |
| x 2.508, z 0 | 58.6 µm | 4.87 5.32 5.82 6.36 6.92 \| mirrored |
| front x 1.6135, z 0 | 198.9 µm | 16.3 17.9 19.7 21.7 23.8 \| mirrored |
| front corner, z 1.9265 | 300.0 µm | 24.6 27.1 29.8 32.7 35.8 \| mirrored |

## 2. Poly mesh parameters (from `fluid-polymesh.wft` + screenshots)

### Local sizing

| Control | Type | Labels | Size(s) [m] | Growth | Other |
|---|---|---|---|---|---|
| facesize_1 | Face Size | polyhedral-mesh-interface | 1.4e-5 | 1.15 | **drop it**: these faces become shared hex faces, sized by the gap mesh |
| boi_1 | Body of Influence | cut-fff-17--boi | 8e-5 | 1.2 | |
| curvature_ball | Curvature | ball | min 1.4e-5 / max 8e-5 | 1.2 | normal angle 18°, scope faces |
| curvature_track | Curvature | track | min 1.4e-5 / max 2e-4 | 1.2 | normal angle 18°, scope faces |
| ball-track-proximity | Proximity | ball, track | min 1.4e-5 / max 2e-4 | 1.2 | cells per gap 3, scope faces, refine thin regions (ignore orientation) Yes |
| top-surfaces | Face Size | ball-front/rear-pressure-outlet, front-top, rear-top | 2e-4 | 1.2 | |

### Surface mesh, boundaries, regions and prism layers

| Task | Settings |
|---|---|
| **Generate the Surface Mesh** | min 8e-6, max 2.5e-4, growth 1.2, size functions Curvature & Proximity, normal angle 18°, cells per gap 3, scope proximity to edges, set volume max size No, separate boundary zones by angle No |
| **Update Boundaries** | ball wall; ball-front-pressure-outlet pressure-outlet; ball-periodic-front wall; ball-periodic-rear wall; ball-rear-pressure-outlet pressure-outlet; front-inlet wall; front-top pressure-outlet; rear-outlet pressure-outlet; rear-top pressure-outlet; side pressure-outlet; symmetryplane symmetry; track wall. (Periodic and inlet types are set later in the solver, as before.) |
| **Update Regions** | fluid |
| **Add Boundary Layers** (uniform_1) | offset uniform, **5 layers, first height 8e-6, growth 1.2**, add in fluid-regions, grow on selected labels **ball, track** (poly region only) |

### Generate the Volume Mesh

* Fill With **polyhedra**, growth 1.2, max cell length 2e-4, parallel on
* Quality method Orthogonal, quality improve limit 0.3, use size field yes
* Poly feature angle 30°, check self proximity no, write prism control file no
* Merge BL cells within regions yes, gap factor 0.25, max AR 25, min AR 1
* Keep first BL height no, adjacent attach angle 80°, default stair-step yes, normal smooth relaxation 100

### Improve Volume Mesh

* Orthogonal, cell quality limit 0.3
* Extra criteria: min edge 3.443e-9 m, min face area 2.662e-17 m², max Fluent AR 106.711, max face warp 0.47801
* Min angle 0, iterations 5, smoothing of features yes

## 3. SpaceClaim: prepare the geometry

Start from `Polyhedral Mesh-partitioned.scdocx`. Save it as `Hybrid-conformal.scdocx`.

**1. Split the gap body into 3 × 3 blocks.** This puts block corners exactly where the ICEM spacing changes. Each block then has 4-sided faces, which the multizone mesher can map to hex with exact counts.

* Design › **Split Body**, target *Hexamesh Region 1*, with the planes below. Make each one with Design › Plane, then Move.

  | Plane | Position |
  |---|---|
  | YZ plane | x = **3.1539** |
  | YZ plane | x = **3.9261** |
  | XY plane | z = **0.6163** |
  | XY plane | z = **1.8000** (the groove/shoulder edge) |

* Result: 9 hex bodies plus the poly body, all in the **same component**.
* Check: Measure one core block. It should span x 3.1539–3.9261.

**2. Share topology.**
* Click the component in the Structure tree. In Properties, set **Share Topology = Share**.
* Then go to the Workbench tab › **Share**, and check the message: it should report shared faces between all touching bodies.

**3. Named selections (Groups).** Create these for the gap faces:

| Group | Faces |
|---|---|
| `gap-ball` | all ball faces of the 9 blocks |
| `gap-track` | groove and shoulder faces of the 9 blocks |
| `gap-symplane` | the z = 0 faces of the 3 blocks at z = 0 |

* Do **not** label the front, rear, side or block-split faces. They are shared, and become interior.
* **Delete** the old groups *Polymesh-interface* and *hexamesh-interface*.

**4. BOI body.**
* The old workflow used the body `cut-fff-17--boi` from `Cut FFF-17 .dsco`.
* Copy that body into this file as its **own component**, with Share Topology **None**, so it is not merged.
* If it is lost, recreate it as a box: x 0.8–6.3 mm, y 1.9–2.6 mm, z 0–2.5 mm. This is the box from the 23 Nov plan; check it against the old file.

**5. Save.**

## 4. Fluent Meshing, Watertight Geometry

Keep the task order shown below. When multizone is switched on, the workflow inserts **Add Multizone Controls** and **Generate Multizone and Boundary Layer Mesh** by itself.

**1. Import Geometry:** `Hybrid-conformal.scdocx`, same units as before.
   * Check: bounding box x −0.006 to 0.01308 m.

**2. Add Local Sizing:** create **boi_1, curvature_ball, curvature_track, ball-track-proximity and top-surfaces** exactly as in section 2.
   * Do **not** create facesize_1.
   * Do **not** add gap-ball or gap-track to the curvature or proximity controls: the multizone counts decide the gap.

**3. Generate the Surface Mesh:** the settings in section 2.

**4. Describe Geometry:**
   * Fluid only
   * **Change all fluid-fluid boundary types from 'wall' to 'internal'? Yes**
   * **Apply Share Topology? Yes**. It reconnects anything SpaceClaim did not share; with tolerance default.
   * **Enable Multizone Meshing? Yes**

**5. Update Boundaries:** the types in section 2, plus:
   * `gap-ball` wall
   * `gap-track` wall
   * `gap-symplane` symmetry
   * Every shared face must show as **internal**. If any `…-interface` label is still listed, the share failed. Stop and fix the geometry.

**6. Update Regions:** all regions fluid (1 poly + 9 gap blocks).

**7. Add Boundary Layers:** uniform_1 as in section 2. The region is the **poly region only**; the labels are ball and track.
   * **No** layers on gap-ball or gap-track, because the 10 hex layers are already there.

**8. Add Multizone Controls**

* Region control: select the 9 gap regions, method **Standard** (mapped/swept hex).
* Edge controls, one per direction (all counts are cells, not nodes):

| Edges | Cells | Distribution |
|---|---|---|
| x-edges, x 1.6135–3.1539 and 3.9261–5.4665 | 62 each | uniform |
| x-edges, x 3.1539–3.9261 | 56 | uniform |
| z-edges, z 0–0.6163 | 44 | uniform |
| z-edges, z 0.6163–1.8 | 54 | geometric, growth 1.0154 (bias factor 2.254), **small end at z = 0.6163** |
| z-edges, z 1.8–1.9265 | 4 | uniform |
| y-edges (all vertical block edges, track → ball) | 10 | double-sided / bi-geometric, growth 1.1 (bias factor largest/smallest 1.4641), small at both walls |

* If your dialog asks for a bias factor instead of a growth rate, use the bias factor column.
* If it only offers single-sided bias for the y-edges, stop and tell me which options it shows. There are two options. One is to split the blocks at a mid-film surface, which is a SpaceClaim change, so decide it before meshing. The other is the Ansys Meshing fallback in section 6, which has double-ended bias ("Bias Type" with both ends small).

**9. Generate Multizone and Boundary Layer Mesh.** Checks:
   * The gap regions have **183,600 hex** and no other cell type (Report › Cell Info / Mesh info).
   * Clip at z = 0 and look at x = 3.54: there should be 10 layers, the first about 0.16 µm.
   * The first z cell next to z = 0.6163 is about 14.2 µm; the last before 1.8 is about 32 µm. If they are reversed, flip the bias and regenerate.

**10. Generate the Volume Mesh:** the settings in section 2. Only the poly region is filled; the hex regions are kept.

**11. Improve Volume Mesh:** the settings in section 2.

**12. Mesh › Check and Quality.**
   * No free or multi faces.
   * Expected poly cell count: close to 137,718. It may differ by a few percent: the shared faces are now 14–32 µm quads instead of 14 µm triangles.

**13. Switch to Solution, then save** as `Hybrid-conformal.msh.h5` (mesh only).

## 5. Checks in Fluent (solver)

* Domain › **Mesh Interfaces**: the list is **empty**. There are no `…-non-overlapping` zones.
* Cell zones: 1 poly + 9 gap zones.
  * Domain › Zones › Combine › **Merge** the 9 gap zones into one (`gap-region`).
  * Then merge the matching interior zones the same way.
* Mesh › Check: no errors.
* Set the boundary conditions exactly as in Simulation 2. `gap-track` moves like `track`; `gap-ball` rotates like `ball`.

## 6. Risk to watch (cannot be tested without Fluent)

**Prism layers next to the shared faces.**

* The 5 prism layers on the poly-side ball and track run into the shared front, rear and side faces of the gap block.
* Those faces already carry the hex quads (10 layers, 16–36 µm high). The prisms cannot match them one to one.
* Fluent Meshing should step the prisms down there ("default stair-step handling = yes").
* If step 9 or step 10 fails, or leaves bad cells along the block edges, send me the console log.
* The fallback is Ansys Meshing: the same blocks swept to hex, tet + inflation outside, and Fluent › Make Polyhedra › Convert Domain (hex cells are kept).

## 7. Verification by me after you build it

Send `Hybrid-conformal.msh.h5`. I will compare it with `gap_hex.msh` and the Simulation 2 poly mesh:

* gap x/z lines and y layers node by node
* cell counts per type
* first prism height
* poly sizes near the block
* quality (AR, orthogonality, volume ratio across the hex/poly faces)
