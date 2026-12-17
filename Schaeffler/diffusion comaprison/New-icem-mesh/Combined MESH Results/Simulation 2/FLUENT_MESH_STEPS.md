# Simulation 2: how the Fluent part of the mesh was built

Mesh: `Mesh-Interface-created-6.cas.h5`, 321,318 cells.
- Fluent Meshing polyhedral fluid `cut-fff-17--polyhedral-mesh-fluid`: **137,718** cells.
- ICEM hex gap `gap-region`: **183,600** cells.
- The two are joined by a **non-conformal mesh interface** in the Fluent solver.

Reconstructed on 2026-12-17 from these sources:
- journal entries 71–79, 83 and 89;
- the session transcripts of 23 and 24 Nov 2026, which hold the user's console results.

Items marked ✔ were checked against the case file (read-only, h5py).

---

## Stage 0: Geometry (SpaceClaim/Discovery, `Cut FFF-17`)
- The fluid was split into two bodies:
  - `Polyhedral mesh-Fluid`;
  - `Hexamesh-Gap`, spanning x 1.6135–5.4665 mm and z 0–1.9265 mm, between ball and track.
- Only the fluid body goes to Fluent Meshing. Its faces towards the gap carry the label `polyhedral_mesh_interface`.
- The gap body is meshed separately in ICEM, as `gap_hex.msh`. That is not covered here.

## Stage 1: Fluent Meshing, Watertight Geometry workflow (fluid body only)

1. **Import Geometry:** fluid body only, units **mm**.

2. **Add Local Sizing.** All values in mm:

   | Name | Type | Selected by label | Size | Growth |
   |---|---|---|---|---|
   | facesize_1 | Face Size | `polyhedral_mesh_interface` | 0.014 | 1.15 |
   | meniscus BOI | Body of Influence | box x 0.8–6.3, y 1.9–2.6, z 0–2.5 | 0.08 | 1.2 |
   | ball_curv | Curvature | `ball` | min 0.014, max 0.08, normal angle 18° | 1.2 |
   | track_curv | Curvature | `track` | min 0.014, max 0.20, normal angle 18° | 1.2 |
   | ball_track_prox | Proximity (face–face) | `ball` + `track` | min 0.014, max 0.20, 3 cells per gap, scope faces | 1.2 |
   | film_top | Face Size | `front-top`, `rear-top`, `ball-front-pressure-outlet`, `ball-rear_pressure-outlet` (the triangular tops at y = 3) | 0.2 | 1.2 |

   One face sizing covers the whole interface label; the front and side sizings were merged into it.

3. **Generate the Surface Mesh:**
   - min 0.008, max 0.25, growth 1.2;
   - size functions Curvature & Proximity, 18°, 3 cells per gap;
   - surface quality: max skewness 0.6.

4. **Describe Geometry:**
   - "The geometry consists of only fluid regions with no voids";
   - Share Topology: **No**;
   - change fluid–fluid boundaries to internal: **No**.

5. **Update Boundaries:**
   - `polyhedral_mesh_interface` is **not** set to interior, because it has fluid on one side only. Set it to interface if offered, otherwise leave it as wall.
   - The other zones keep their types: outlets, symmetry, and the periodic/interface pairs.

6. **Add Boundary Layers** ✔ (the case's prism control is `uniform_1`, 8e-6 m, 5 layers, growth 1.2, `track ball`):
   - only on `ball` and `track`, offset method **uniform**;
   - **5 layers, first height 0.008 mm, growth 1.2** (about 0.06 mm total);
   - stair-step at collisions on; side imprint onto the interface faces off.

7. **Generate the Volume Mesh:**
   - fill **polyhedra**, not poly-hexcore; the user chose it for its smoother size transitions;
   - growth 1.2, max cell length 0.2 mm, parallel meshing on;
   - quality improvement: orthogonal, limit 0.3.
   - Result: 137,823 cells, volume 4.30e-8 m³, clean mesh check, **min orthogonal quality 0.188** (11 cells below 0.3).

8. **Improve Volume Mesh**: right-click Generate the Volume Mesh → Insert Next Task. Quality method orthogonal, cell quality limit **0.3**.
   - Result: min orthogonal quality **0.300**, 0 cells below 0.3.
   - Final fluid: **137,718 cells** ✔.
   - A 3-layer variant (0.01 mm, growth 1.25) was proposed to stay under 300k cells. It was **not used**: the 321k total was accepted.

9. Set the interface type, which clears the "internal" warning:
   ```
   /boundary/manage/type polyhedral-mesh-interface () interface
   ```

10. **File → Write → Mesh** → `fluid_poly.msh.h5`.
    - In the final case `polyhedral-mesh-interface` has **10,110** faces ✔.
    - The 17,984-triangle surface belongs to the abandoned conformal attempt, not to this mesh.

## Stage 2: Fluent solver, joining the gap

1. **Read the fluid mesh.** File → Read → Mesh → `fluid_poly.msh.h5`, then Check.
   - Extents x −0.006…0.01308, y 0.0019…0.003, z 0…0.004 m. The mesh is already in metres, so don't scale it.
2. **Append the gap.** Domain → Zones → Append → Append Mesh File → `gap_hex.msh` (`/mesh/modify-zones/append-mesh`).
   - Total **321,318** cells.
   - The gap arrives as cell zone `solid`, id 15, of type solid.
3. **Gap cell zone.** Set Type → **fluid** and leave the material unchanged (VOF uses the mixture). Rename it; it ended up as **`gap-region`** ✔.
4. **Merge the ICEM mirror halves:**
   ```
   /mesh/modify-zones/merge-zones gap-ball-front gap-ball_rear ()
   /mesh/modify-zones/merge-zones gap-track-front gap-track_rear ()
   /mesh/modify-zones/merge-zones gap-side-front gap-side_rear ()
   /mesh/modify-zones/merge-zones gap-symplane-front gap-symplane_rear ()
   ```
   Use Domain → Combine → Merge, not the Surfaces Group dialog, which only groups post-processing surfaces.
5. **Rename** the merged zones to `gap-ball`, `gap-track`, `gap-side` and `gap-symplane`. Face counts ✔:

   | Zone | Faces |
   |---|---|
   | `gap-ball` | 18,360 |
   | `gap-track` | 18,360 |
   | `gap-side` | 1,800 |
   | `gap-symplane` | 1,800 |
   | `gap-front` | 1,020 |
   | `gap-rear` | 1,020 |
   | `int_solid` | 529,620 |

6. **Zone types** ✔:

   | Zones | Type |
   |---|---|
   | `polyhedral-mesh-interface`, `gap-front`, `gap-rear`, `gap-side` | **interface** |
   | `gap-symplane` | **symmetry** |
   | `gap-ball`, `gap-track` | wall |

7. **Mesh Interfaces → Manual Create…** Don't use the plain Create button, because it auto-pairs zones.
   - Name `polymesh-hexamesh-interface`.
   - Side 1 `polyhedral-mesh-interface`; side 2 `gap-front`, `gap-rear`, `gap-side`.
   - **All options unticked**: periodic, coupled, matching, mapped and static ✔.
   - Fluent pairs the zones one to one, which gives 3 interfaces ✔:

     | Interior zone | Faces | Overlap area |
     |---|---|---|
     | `polymesh-hexamesh-interface:01:…::gap-front` | 7,281 | 4.3809e-7 m² |
     | `polymesh-hexamesh-interface:02:…::gap-rear` | 7,279 | 4.3796e-7 m² |
     | `polymesh-hexamesh-interface:03:…::gap-side` | 11,764 | 6.3719e-7 m² |
     | **Total** | | **1.5132e-6 m²** |

   - Coverage: 99.89 % of the fluid side and 99.75 % of the gap side.
8. **Non-overlapping zones.** Set them all to type **symmetry** ✔ (zero flux and zero shear, so they don't pin or drag the oil):

   | Zone | Faces |
   |---|---|
   | `gap-front-non-overlapping` | 71 |
   | `gap-rear-non-overlapping` | 72 |
   | `gap-side-non-overlapping` | 158 |
   | `polyhedral-mesh-interface-non-overlapping` | 261 |

   - Total area 0.006 mm², about 0.4 % of the interface.
   - Don't set them as walls copied from `track` (that adds drag and a contact angle) or as interior (they have cells on one side only).
   - After any interface is recreated, check their type again, because Fluent regenerates them as walls.
9. **Periodic pairs.** Both are matching, face-periodic mesh interfaces ✔:
   - `periodic_rear-outlet_front-inlet`: offset (−0.01908, ~0, ~0) m, 100 % coverage.
   - `periodic_ball-periodic-rear_ball-periodic-front`: auto offset (−0.007999992, 2.0e-8, −4.5e-8) m, 99.98 / 99.97 % coverage, with a "non-intersected faces" warning. The exact offset (−0.008, 0, 0) was suggested but **not applied** ✔ (the case still holds the auto value).
10. **Settings:**
    - read the earlier `.set` file;
    - point the report definitions (max-courant, velocity, …) at **both** cell zones;
    - Boundary Conditions → Copy `ball` → `gap-ball` and `track` → `gap-track`.
11. **Save** as `Mesh-Interface-created-6.cas.h5`.
    - The Sim2 solver changes compared with Sim1: dt 2.5e-4 s, velocity limiter 0.5 m/s, gap-track wall 0.05 m/s and 169°, explicit air backflow.

## Gaps in the record
- **BOI box:** it isn't known whether it was a separate Discovery body or a "Create Local Refinement Region". The size-field log did report a BOI as processed.
- **Moved nodes:** about 1,149 poly nodes moved by up to 27 µm near the ball periodic/top between Sim1 and Sim2. The step that moved them isn't recorded.
- **Surface-mesh settings:** the workflow's local sizing values are not stored in the case file. They come from the transcripts only.

## Tried and abandoned: conformal fuse in Fluent Meshing (23–24 Nov)
The attempt went like this:
1. Append the gap in meshing mode, rename its zones, and check the areas (1.5170e-6 vs 1.5163e-6 m²).
2. Extract the 8 loop edge zones (788 edges).
3. Delete the 17,984 interface triangles.
4. Set scoped sizing `gap-seed` (1.4e-5 m, growth 1.15).
5. Remesh ball, track and symmetryplane with Surface Retriangulation, conformal.

It failed. The dialog only allows a conformal remesh with **Size Field on**, which re-spaced the ICEM loop and left 1,120 free faces. Merging nodes at 1e-7 to 5e-6 m did not close them. → Switched to the non-conformal route above.

For a later 1:1 join, see the Sim2 interface plan: conformal remesh in the TUI by zone id with the size field off, or an ICEM tetra/prism fill against the frozen hex.
