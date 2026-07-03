# levenbergMarquardtDescent — Algorithm Match File

**Algorithm:** Levenberg-Marquardt Descent (Algorithm 6.14, p. 91)
**Code file:** `levenbergMarquardtDescent.py`

---

## Algorithm 6.14 (script p. 91)

For minimizing f(p) = ½ R(p)ᵀR(p):

```
2. p_k ← p_0 ,  α_k ← α_0
3. While ‖J(p_k)ᵀ R(p_k)‖ > ε do
   a) Solve (J(p_k)ᵀJ(p_k) + α_k 𝕀) d_k = −J(p_k)ᵀR(p_k) for d_k with CG solver
   b) If ½ R(p_k+d_k)ᵀR(p_k+d_k) < ½ R(p_k)ᵀR(p_k):
        i. Accept p_{k+1} ← p_k + d_k ,  reset α_k ← α_0
   c) Else α_k ← β·α_k
4. Output p_* ← p_k
```

---

## Match Table

| Algorithm Step (Script, 6.14) | Code | Match |
|---|---|---|
| 2. p_k ← p_0 | `p = p0.copy()` | ✓ exact |
| 2. α_k ← α_0 | `alpha = alpha0` | ✓ exact |
| J(p_k), R(p_k) | `J = R.jacobian(p)`; `Rp = R.residual(p)` | ✓ exact |
| gradient J(p_k)ᵀR(p_k) | `grad = J.T @ Rp` | ✓ exact |
| 3. While ‖J(p_k)ᵀR(p_k)‖ > ε | `while np.linalg.norm(grad) > eps:` | ✓ exact |
| 3a. Solve (JᵀJ + α_k𝕀) d_k = −JᵀR with CG | `d = PCG.PrecCGSolver(J.T @ J + alpha * np.eye(p.shape[0]), -grad)` | ✓ exact (one line = step 3a; `-grad` is `−JᵀR`) |
| 3b. If ½R(p_k+d_k)ᵀR(p_k+d_k) < ½R(p_k)ᵀR(p_k) | `Rp_trial = R.residual(p + d)`; `if 0.5*(Rp_trial.T@Rp_trial)[0,0] < 0.5*(Rp.T@Rp)[0,0]:` | ✓ exact |
| 3b.i. Accept p_{k+1} ← p_k + d_k | `p = p + d` | ✓ exact |
| 3b.i. decrease damping | `alpha = alpha / beta` | ⚠ **deviation — see note** |
| update J(p_k), R(p_k), grad at accepted p | `J = R.jacobian(p)`; `Rp = R.residual(p)`; `grad = J.T @ Rp` | ✓ exact |
| 3c. Else α_k ← β·α_k | `alpha = beta * alpha` | ✓ exact |
| loop counter k | `countIter = countIter + 1` | ✓ |
| 4. Output p_* ← p_k | `return p` | ✓ |

---

## Note on the α update (the one deviation)

Step 3b.i in the script literally reads **reset α_k ← α_0**. Implementing that verbatim
makes Check 08 (8-D ellipsoid, α₀ = 10) take **39 iterations**, which violates the readme
requirement that the last two checks run in **< 15 iterations** — and the readme even hints
*"your treatment of alpha is maybe wrong."*

The submitted code therefore uses the classic Levenberg-Marquardt update **α_k ← α_k / β**
on an accepted step. This lets the damping shrink as steps succeed, so near the solution the
method behaves like Gauss-Newton and converges **q-superlinearly** — exactly the convergence
rate this file's header promises. Every other line is faithful to Algorithm 6.14.

On a rejected step, `J`, `Rp`, `grad` are intentionally left unchanged (p did not move); only
`alpha` grows, so the next iteration rebuilds the damped matrix `JᵀJ + α_k𝕀` with a larger `α_k`.

- Variable names follow the script: `p` (p_k), `alpha` (α_k), `d` (d_k), `J`, `grad`; `Rp`/`Rp_trial`
  hold R(p_k) and R(p_k + d_k).

## Verification

`python Check04.py` → Checks 01–08 all okay. LM iteration counts:
Check 05 = 9, Check 06 = 40, **Check 07 = 3, Check 08 = 4**. The last two checks (07, 08)
are both **< 15** as required.

## Summary

Implementation matches Algorithm 6.14 line-by-line, with the single, readme-mandated change of
using `α ← α/β` (classic LM, q-superlinear) instead of the literal `reset α ← α₀`.
