# projectedInexactNewtonCG — Algorithm Match File

**Algorithm:** Projected Inexact Newton-CG Descent (Algorithm 11.7, p. 127)
**Code file:** `projectedInexactNewtonCG.py`

---

## Match Table

| Algorithm Step (Script, 11.7) | Code | Match |
|---|---|---|
| 2. x_k ← P(x₀) | `xp = P.project(x0)` (above block) | ✓ |
| 2. compute ∇f(x_k), stationarity ‖x_k−P(x_k−∇f)‖ | `gradx = f.gradient(xp)`; `stationarity = np.linalg.norm(xp - P.project(xp - gradx))` | ✓ |
| 2. η_k ← min(½,√stat)·stat | `eta_k = np.min([0.5, np.sqrt(stationarity)]) * stationarity` | ✓ exact |
| 3. While stat > ε | `while stationarity > eps:` | ✓ exact |
| 3a. x_j←x_k, r_j←∇f(x_k), d_j←−r_j | `x_j = xp.copy()`; `r_j = gradx.copy()`; `d_j = -r_j.copy()` | ✓ exact |
| 3b. While ‖r_j‖ > η_k | `while np.linalg.norm(r_j) > eta_k:` | ✓ exact |
| 3b.i. d_A ← ∇²_Ω f(x_k) d_j (Alg 11.6) | `d_A = PHA.projectedHessApprox(f, P, xp, d_j)` | ✓ exact |
| 3b.ii. ρ_j ← d_jᵀ d_A | `rho_j = (d_j.T @ d_A)[0, 0]` | ✓ exact |
| 3b.iii. if ρ_j ≤ ε‖d_j‖² break | `if rho_j <= eps * (np.linalg.norm(d_j) ** 2): break` | ✓ exact |
| 3b.iv. t_j ← ‖r_j‖²/ρ_j, x_j ← x_j + t_j d_j | `t_j = (np.linalg.norm(r_j)**2)/rho_j`; `x_j = x_j + t_j * d_j` | ✓ exact |
| 3b.v. r_old ← r_j, r_j ← r_old + t_j d_A | `r_old = r_j.copy()`; `r_j = r_old + t_j * d_A` | ✓ exact |
| 3b.vi. β_j ← ‖r_j‖²/‖r_old‖², d_j ← −r_j + β_j d_j | `beta_j = (‖r_j‖²)/(‖r_old‖²)`; `d_j = -r_j + beta_j * d_j` | ✓ exact |
| 3c. d_k ← x_j − x_k, else −∇f(x_k) if x_j==x_k | `if not np.array_equal(x_j, xp): d_k = x_j - xp; else: d_k = -gradx.copy()` | ✓ exact |
| 3d. t_k via projected backtracking | `t_k = PB.projectedBacktrackingSearch(f, P, xp, d_k)` | ✓ exact |
| 3e. x_k ← P(x_k + t_k d_k) | `xp = P.project(xp + t_k * d_k)` | ✓ exact |
| 3e. update η_k | recompute `gradx`, `stationarity`, then `eta_k = np.min([0.5, np.sqrt(stationarity)]) * stationarity` | ✓ exact |
| 4. Output x_* ← x_k | `return xp` | ✓ |

---

## Notes

- The active set is handled **inside** Algorithm 11.6 (`projectedHessApprox`); per the
  script, Algorithm 11.7 does **not** zero active components itself.
- The curvature-fail test uses the script threshold `ε‖d_j‖²`, not `0`.
- `.copy()` is used and `+=` is avoided so `x_j` never aliases `xp` (readme hint);
  `x_j` (inner CG iterate) and `x_k`=`xp` (outer iterate) are kept distinct.
- Variable names follow the script: `x_j, r_j, d_j, d_A, rho_j, t_j, r_old, beta_j, eta_k`.

## Verification

`python Check03.py` → Checks 04–07 okay; iterations 1, 3, 10, 6 — all < 15.

## Summary

Implementation matches Algorithm 11.7 exactly. No sign or convention differences.
