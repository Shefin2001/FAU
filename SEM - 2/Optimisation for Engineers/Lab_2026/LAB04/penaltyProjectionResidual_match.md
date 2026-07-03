# penaltyProjectionResidual — Algorithm Match File

**Formula:** Penalty Projection Residual (pp. 108–109)
**Code file:** `penaltyProjectionResidual.py`

---

## Formula from Script

Given a constraint function g, the penalty projection formulation defines:

**Residual vector** R: R^n → R^(n+1)

    R(y) = [ y − x       ]   (first n entries)
           [ γ · g(y)    ]   (last entry)

**Jacobian matrix** J: R^n → R^(n+1) x n

    J(y) = [ I              ]   (first n rows: n×n identity)
           [ γ · ∇g(y)^T   ]   (last row: 1×n scaled gradient)

---

## Match Table — residual()

| Formula Term | Code Line | Match |
|---|---|---|
| Initialize zero vector of size n+1 | `myResidual = np.zeros((self.N+1,1))` (above INCOMPLETE block) | ✓ |
| R[0:n] = y − x | `myResidual[0:self.N] = y - self.x` | ✓ exact |
| R[n] = γ · g(y) | `myResidual[self.N] = self.gamma * self.g.objective(y)` | ✓ exact |

## Match Table — jacobian()

| Formula Term | Code Line | Match |
|---|---|---|
| Initialize zero matrix of size (n+1) × n | `myJacobian = np.zeros((self.N+1,self.N))` (above INCOMPLETE block) | ✓ |
| J[0:n, 0:n] = I | `myJacobian[0:self.N, 0:self.N] = np.eye(self.N)` | ✓ exact |
| ∇g(y) | `grad_g = self.g.gradient(y)` | ✓ exact |
| J[n, :] = γ · ∇g(y)^T | `myJacobian[self.N, :] = self.gamma * grad_g.T` | ✓ exact |

---

## Summary

Implementation matches the penalty projection formula from pp. 108–109 exactly. No sign differences.
