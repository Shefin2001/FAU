# trustRegionSolver — Algorithm Match File

**Algorithm:** Classical Dogleg Search for Trust Region (Algorithm 11.9, script p. 128)
**Code file:** `trustRegionSolver.py`

Signature mapping: script x₀ = code `x_k`, script δ = code `delta_k`, script x_* = code `y`, script boundaryBool = code `isBoundary`, script λ = code `lamda` (`lambda` is reserved in Python).

---

## Match Table

| Algorithm Step (Script, 11.9) | Code Line | Match |
|---|---|---|
| 2. t ← δ/‖b‖ | `t = delta_k / np.linalg.norm(b)` | ✓ exact |
| 2. α ← bᵀb / bᵀAb | `bTAb = (b.T @ A @ b)[0, 0]` then `(b.T @ b)[0, 0] / bTAb` in the step-3 check, `alpha = (b.T @ b)[0, 0] / bTAb` in the else branch | ✓ (α evaluated after the bᵀAb ≤ 0 short-circuit so a zero division cannot occur) |
| 3. If bᵀAb ≤ 0 or α ≥ t | `if bTAb <= 0 or (b.T @ b)[0, 0] / bTAb >= t:` | ✓ exact |
| 3. x_* ← x₀ − t·b, boundaryBool ← True (Cauchy point at boundary) | `y = x_k - t * b`; `isBoundary = True` | ✓ exact |
| 4a. x_C ← x₀ − α·b | `x_C = x_k - alpha * b` | ✓ exact |
| 4a. Solve A·d_N = −b for d_N | `d_N = PCS.PrecCGSolver(A, -b)` | ✓ exact (readme hint: use PrecCGSolver) |
| 4a. x_N ← x₀ + d_N | `x_N = x_k + d_N` | ✓ exact |
| 4b. If (x_N−x_C)ᵀ(x_C−x₀) ≤ 0: x_* ← x_C, boundaryBool ← False (interior Cauchy point) | `if ((x_N - x_C).T @ (x_C - x_k))[0, 0] <= 0:` → `y = x_C`; `isBoundary = False` | ✓ exact |
| 4c. Else if ‖x_N−x₀‖ ≤ δ: x_* ← x_N, boundaryBool ← False (interior Newton point) | `elif np.linalg.norm(x_N - x_k) <= delta_k:` → `y = x_N`; `isBoundary = False` | ✓ exact |
| 4d. λ ← [−(x_C−x₀)ᵀ(x_N−x_C) + √(((x_C−x₀)ᵀ(x_N−x_C))² − (x_N−x_C)ᵀ(x_N−x_C)·((x_C−x₀)ᵀ(x_C−x₀) − δ²))] / (x_N−x_C)ᵀ(x_N−x_C) | `lamda = (-((x_C - x_k).T @ (x_N - x_C))[0, 0] + np.sqrt(...)) / ((x_N - x_C).T @ (x_N - x_C))[0, 0]` | ✓ exact |
| 4d. x_* ← x_C + λ(x_N−x_C), boundaryBool ← True (intersection point) | `y = x_C + lamda * (x_N - x_C)`; `isBoundary = True` | ✓ exact |
| 5. Output: x_*, boundaryBool | `return y, isBoundary` (template) | ✓ exact |

---

## Summary

Implementation mirrors Algorithm 11.9 line by line with the script's variable names.
No sign differences. No convention differences. Only deviation: α is evaluated after the
bᵀAb ≤ 0 test (Python short-circuit) instead of unconditionally in step 2, avoiding a
division by zero for bᵀAb = 0; the branch logic is unchanged.

Check05 verification: all 5 solver checks pass (Newton point, boundary intersection,
boundary Cauchy point, interior Cauchy point with indefinite A, intersection point).
