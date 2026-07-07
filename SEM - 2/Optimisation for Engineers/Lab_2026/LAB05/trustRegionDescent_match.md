# trustRegionDescent — Algorithm Match File

**Algorithm:** Trust Region Method (Algorithm 5.8, script p. 76), descent quality σ_δ from eq. (5.33)
**Code file:** `trustRegionDescent.py`

Naming: script x_δk = code `x_delta`, script σ_δk = code `sigma`, script δ_k = code `delta`.

---

## Match Table

| Algorithm Step (Script, 5.8) | Code Line | Match |
|---|---|---|
| 2. Set x_k ← x₀, δ_k ← δ₀ | `x = x0`; `delta = delta0` (template, above INCOMPLETE block) | ✓ exact |
| 3. While ‖∇f(x_k)‖ > ε | `while np.linalg.norm(f.gradient(x)) > eps:` | ✓ exact |
| 3a. Initialize quadratic model Q_f(x; x_k) at x_k | `gradx = f.gradient(x)`; `hessx = f.hessian(x)` (the data implying Q_f, passed to trustRegionSolver) | ✓ exact |
| 3a. Set σ_δk ← 0 | `sigma = 0` | ✓ exact |
| 3b. While σ_δk ≤ 0 | `while sigma <= 0:` | ✓ exact |
| 3b.i. Find x_δk as approximate (GMP) of Q_f on Ω_δk | `x_delta, isBoundary = TRS.trustRegionSolver(hessx, gradx, x, delta, verbose)` | ✓ exact (dogleg, Alg. 11.9) |
| 3b.ii. Compute σ_δk using (5.33): (f(x_k) − f(x_δk)) / −(∇f(x_k)ᵀ(x_δk−x_k) + ½(x_δk−x_k)ᵀ∇²f(x_k)(x_δk−x_k)) | `sigma = (f.objective(x) - f.objective(x_delta)) / (-((gradx.T @ (x_delta - x))[0, 0] + 0.5 * ((x_delta - x).T @ hessx @ (x_delta - x))[0, 0]))` | ✓ exact |
| 3b.iii. If σ_δk < 1/4, set δ_k ← (1/4)δ_k | `if sigma < 1 / 4:` → `delta = 1 / 4 * delta` | ✓ exact |
| 3b.iv. Else if σ_δk > 3/4 and x_δk is on the boundary, set δ_k ← 2δ_k | `elif sigma > 3 / 4 and isBoundary:` → `delta = 2 * delta` | ✓ exact |
| 3c. Set x_k ← x_δk | `x = x_delta` | ✓ exact |
| 4. Output: x_* ← x_k | `return x` (template) | ✓ exact |

`countIter = countIter + 1` counts each outer (step 3) iteration for the template's termination message; not part of the script pseudocode.

---

## Summary

Implementation mirrors Algorithm 5.8 line by line with the script's constants 1/4, 3/4,
shrink factor 1/4 and growth factor 2 — no η/γ parameters appear in this script version.
No sign differences. No convention differences.

Check05 verification: Check 06 (8-dim objective) and Check 07 (banana valley) both
terminate after 13 iterations (< 20 required).
