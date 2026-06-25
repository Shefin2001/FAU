# projectedBacktrackingSearch — Algorithm Match File

**Algorithm:** Projected Backtracking with Wolfe-Powell (Algorithm 4.17, p. 64)
**Code file:** `projectedBacktrackingSearch.py`

---

## Match Table

| Algorithm Step (Script, 4.17) | Code | Match |
|---|---|---|
| 1. Input f, x_k, d_k; σ∈(0,½), ρ∈(½,1) | function args `f, P, x, d, sigma, rho` | ✓ |
| 2. If ∇f(x_k)ᵀd_k ≥ 0 error | `if descent >= 0: raise TypeError` (above block) | ✓ |
| 3. If P(x_k+d_k)==x_k error | `if np.array_equiv(P.project(xp + d), xp): raise` (above block) | ✓ |
| 4. W1(t): ∇f(x_k)ᵀ(P(x_k+t d_k)−x_k) < 0 AND f(P(x_k+t d_k)) ≤ f(x_k)+σ∇f(x_k)ᵀ(P(x_k+t d_k)−x_k) | `def W1(t)`: `projDescent < 0 and sufficientDecrease` | ✓ exact |
| 5. W2(t): x_k+t d_k ≠ P(x_k+t d_k) OR ∇f(P(x_k+t d_k))ᵀd_k ≥ ρ∇f(x_k)ᵀd_k | `def W2(t)`: `leavesBox` (via `np.array_equal`) or `steepness` | ✓ exact |
| 6. t ← 1 | `t = 1` (above block) | ✓ |
| 7. backtracking: halve until W1, t_−=t, t_+=2t | `if not W1(t): t=t/2; while not W1(t): t=t/2; t_minus=t; t_plus=2*t` | ✓ exact |
| 8. elseif W2(t) return t | `elif W2(t): t_minus=t; t_plus=t` (returned via common output) | ✓ |
| 9. fronttracking: double while W1 and in-box, t_−=t/2, t_+=t | `else: t=2*t; while W1(t) and np.array_equal(...): t=2*t; t_minus=t/2; t_plus=t` | ✓ exact |
| 10. t ← t_− | `t = t_minus` | ✓ |
| 11. refining: while ¬W2(t): t=(t_−+t_+)/2; if W1 set t_−=t else t_+=t | `while not W2(t): t=(t_minus+t_plus)/2; if W1(t): t_minus=t else: t_plus=t` | ✓ exact |
| 12. Output t_* ← t_− | `t = t_minus` then existing `return t` | ✓ exact |

---

## Notes

- All conditions evaluate f and ∇f only on **projected** points `P.project(x + t*d)`
  (readme: never evaluate on unprojected points).
- The in-box feasibility test uses `numpy.array_equal` (readme hint), not `allclose`.
- Variable names follow the script: `t`, `t_minus` (t_−), `t_plus` (t_+), `W1`, `W2`.

## Verification

`python Check03.py` → Check 01 `t=0.125`, Check 02 `t=24`, Check 03 `t=6`. All okay.

## Summary

Implementation matches Algorithm 4.17 exactly. No sign or convention differences.
