# WolfePowellSearch — Algorithm Match File

**Algorithm:** Wolfe-Powell Line Search (Algorithm 4.10, script pp. 56–57)
**Code file:** `WolfePowellSearch.py`
**Readme anchor:** "For Wolfe-Powell see Algorithm 4.10 on script page 56" + "Define inner
functions to check the Wolfe-Powell rules" + "Make sure that a change in t leads to a
proper change in all variables depending on t".

---

## Match Table

| Algorithm Step (Script, 4.10) | Code Line | Match |
|---|---|---|
| 1. Input f, x_k, d_k; σ ∈ (0,½), ρ ∈ (σ,1) | function signature + `sigma`/`rho` range checks (fixed skeleton) | ✓ exact |
| 2. If ∇f(x_k)ᵀd_k ≥ 0, return error | `if descent >= 0: raise TypeError` (fixed skeleton) | ✓ exact |
| 3. W1(t) = f(x+td) ≤ f(x) + tσ∇f ᵀd | inner `def W1(t): ... return fxt <= fx + t * sigma * descent` | ✓ exact |
| 4. W2(t) = ∇f(x+td)ᵀd ≥ ρ∇f ᵀd | inner `def W2(t): ... return (gradxt.T @ d)[0,0] >= rho * descent` | ✓ exact |
| 5. Set t ← 1 | `t = 1` (fixed skeleton, line above INCOMPLETE block) | ✓ exact |
| 6. If W1(t)==FALSE do **backtracking** | `if not W1(t):` | ✓ exact |
| 6a. t ← t/2 | `t = t / 2` | ✓ exact |
| 6b. While W1(t)==FALSE: t ← t/2 | `while not W1(t): t = t / 2` | ✓ exact |
| 6c. t₋ ← t, t₊ ← 2t | `tMinus = t`, `tPlus = 2 * t` | ✓ exact |
| 7. Elseif W2(t)==TRUE return t | `elif W2(t): return t` | ✓ exact |
| 8. Else do **fronttracking** | `else:` | ✓ exact |
| 8a. t ← 2t | `t = 2 * t` | ✓ exact |
| 8b. While W1(t)==TRUE: t ← 2t | `while W1(t): t = 2 * t` | ✓ exact |
| 8c. t₋ ← t/2, t₊ ← t | `tMinus = t / 2`, `tPlus = t` | ✓ exact |
| 9. Set t ← t₋ | `t = tMinus` | ✓ exact |
| 10. While W2(t)==FALSE do **refining** | `while not W2(t):` | ✓ exact |
| 10a. t ← (t₋+t₊)/2 | `t = (tMinus + tPlus) / 2` | ✓ exact |
| 10b. If W1(t)==TRUE: t₋ ← t, else t₊ ← t | `if W1(t): tMinus = t` / `else: tPlus = t` | ✓ exact |
| 11. Output t_* ← t₋ | `t = tMinus` (then `return t`) | ✓ exact |

---

## Naming map (script → code)

- `t₋` (lower bracket, always satisfies W1) → `tMinus`
- `t₊` (upper bracket, violates W1) → `tPlus`
- `W1`, `W2` (the two rule functions) → `W1`, `W2`

---

## Notes

- The two rules are coded as **inner functions** `W1(t)`, `W2(t)` (readme hint). Each one
  recomputes `xt = x + t*d` and the corresponding objective/gradient on every call, so a
  change in `t` propagates to every dependent quantity (readme hint).
- `descent = gradx.T @ d` is a 1×1 array. In `W1` the comparison stays array-shaped and in
  `W2` the left side is reduced with `[0,0]`; NumPy evaluates both correctly.
- The three phases (backtracking / fronttracking / refining) and the output `t_* = t₋` are
  implemented exactly as written, with no early break other than step 7's literal `return`.

---

## Verification

`python Check02.py` → Checks 01–04 pass: returns `t = 1`, `16.0`, `6.0`, `0.0625`,
matching the expected values exactly.

## Summary

All 11 steps of Algorithm 4.10 match the code exactly. No sign differences, no convention
differences, no merged or skipped steps.
