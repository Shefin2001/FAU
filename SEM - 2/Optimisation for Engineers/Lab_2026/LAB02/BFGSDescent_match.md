# BFGSDescent — Algorithm Match File

**Algorithm:** Quasi-Newton with inverse BFGS update (Algorithm 6.7, script p. 84)
**Code file:** `BFGSDescent.py`
**Readme anchor:** "For BFGSDescent implement Algorithm 6.7 on script page 84, make sure
that you use the *inverse* (BFGS) update formula" + "Do a descent direction check right
before calling Wolfe-Powell: if d_k is not a descent direction, switch to steepest descent
AND reset B_k to the identity matrix".

---

## Match Table

| Algorithm Step (Script, 6.7) | Code Line | Match |
|---|---|---|
| 1. Input f, x_0, ε > 0 | function signature + `if eps <= 0: raise TypeError` (fixed skeleton) | ✓ exact |
| 2. Set x_k ← x_0, B_k ← I | `x = x0`, `E = np.eye(n)`, `B = E` (fixed skeleton) | ✓ exact |
| (init) Compute ∇f(x_0) | `gradx = f.gradient(x)` | ✓ exact |
| 3. While ‖∇f(x_k)‖ > ε do | `while np.linalg.norm(gradx) > eps:` | ✓ exact |
| 3a. d_k = −B_k ∇f(x_k) | `d = -B @ gradx` | ✓ exact |
| 3b. If d_k not a descent direction, d_k = −∇f, B_k ← I | `if (d.T @ gradx)[0,0] >= 0: d = -gradx; B = E.copy()` | ✓ exact |
| 3c. Find t_k with Wolfe-Powell | `t = WP.WolfePowellSearch(f, x, d)` | ✓ exact |
| 3d. Δg ← ∇f(x+t d) − ∇f(x); Δx ← t d | `dg = gradxNew - gradx`, `dx = t * d` (with `gradxNew = f.gradient(x + t*d)`) | ✓ exact |
| 3e. x_k ← x_k + t_k d_k | `x = x + t * d` | ✓ exact |
| 3f. If Δgᵀ Δx ≤ 0: reset B_k ← I | `if (dg.T @ dx)[0,0] <= 0: B = E.copy()` | ✓ exact |
| 3f. else: update B_k via inverse BFGS (Lemma 6.6) | `else: rho = 1/(dg.T@dx); B = (E - rho*dx@dg.T) @ B @ (E - rho*dg@dx.T) + rho*dx@dx.T` | ✓ exact |
| (carry state for next ‖∇f‖ test) | `gradx = gradxNew` | ✓ exact |
| 4. Output x_* ← x_k | `return x` | ✓ exact |
| (loop counter for verbose) | `countIter = countIter + 1` | ✓ |

---

## Naming map (script → code)

- `B_k` (inverse Hessian approximation) → `B`; identity `I` → `E`
- `Δg` (gradient change) → `dg`; `Δx` (step) → `dx`
- `ρ_k = 1/(Δgᵀ Δx)` → `rho`

---

## Inverse (BFGS) update formula — Lemma 6.6

With s = Δx = `dx`, y = Δg = `dg`, ρ = 1/(yᵀs):

  B₊ = (I − ρ s yᵀ) B (I − ρ y sᵀ) + ρ s sᵀ

coded as `(E - rho*(dx @ dg.T)) @ B @ (E - rho*(dg @ dx.T)) + rho*(dx @ dx.T)`. This is the
**inverse** update (B approximates the inverse Hessian), as the readme demands.

---

## Notes

- Step 3b (descent check + steepest-descent fallback + reset B ← I) is placed **right before**
  the Wolfe-Powell call, exactly as the readme hint requires.
- Step 3f has **both** branches: reset `B ← I` on curvature failure (Δgᵀ Δx ≤ 0) and the
  inverse BFGS update otherwise. With a Wolfe-Powell step size the second Wolfe condition
  guarantees Δgᵀ Δx > 0, so the reset branch is a safeguard that is not normally reached, but
  it is implemented to match Algorithm 6.7 literally.

---

## Verification

`python Check02.py` → Checks 05–07 pass. For the Hessian-free test (Check 06) the result is
`xmin ≈ [[0.26],[-0.21]]` with inverse BFGS matrix `[[0.00784832, 0.00051555],
[0.00051555, 0.00801928]]`, matching the documented `[[0.0078, 0.0005], [0.0005, 0.0080]]`.
The last check (banana valley) converges in **19 < 30** iterations (readme task 2).

## Summary

Every step of Algorithm 6.7 matches the code exactly, including both branches of the
curvature/update step (3f) and the inverse BFGS update formula from Lemma 6.6.
