# How to Complete Optimisation for Engineers — Lab Files

**Course:** Optimisation for Engineers, Dr. Johannes Hild, FAU  
**Purpose:** Step-by-step methodology for reading, implementing, and submitting each lab.  
Use this file as a checklist every time a new lab appears.

---

## Step 1 — Read the readme first

Every lab folder has a `readmeXX.txt`. Read it completely before touching any code.  
Look for these four things:

| What to find | What it tells you |
|---|---|
| **Files:** section | Which files to complete, which are reference-only |
| **Tasks:** section | Exactly what the algorithm must do; check script requirements |
| **Hints:** section | Python/NumPy tricks the lecturer wants you to use |
| **Check script** | File named `CheckXX.py` — run this to verify your work |

---

## Step 2 — Identify where the code is missing

Search every `.py` file for this pattern:

```
# INCOMPLETE CODE STARTS
...
# INCOMPLETE CODE ENDS
```

Everything between those two comments is your job to fill in.  
Do **not** touch anything outside those markers.

---

## Step 3 — Work in a copied file (course rule)

Never edit the original starter file directly. Always copy it first:

```
PrecCGSolver.py         →  PrecCGSolver_complete.py
NewtonDescent.py        →  NewtonDescent_complete.py
```

Name pattern: `<OriginalName>_complete.py`.  
All your edits go into `_complete.py`.  
The original stays untouched so you can always diff against it.

> **To run Check scripts with your complete files:**  
> Temporarily rename `_complete.py` → original name (or copy it over).  
> The check script imports by the original name, e.g. `import PrecCGSolver as PCG`.

---

## Step 4 — Comment rule (mandatory for this course)

Every single line of **new** code you write must have an inline comment.  
Explain what the line does in plain English, not just what function it calls.

```python
# GOOD
alpha = rho / denom  # compute the step size: how far to move along the search direction

# BAD (just repeating the code)
alpha = rho / denom  # divide rho by denom
```

---

## Step 5 — Understand the tool chain (LAB00 utilities)

These two files from LAB00 are reused in every lab that involves linear systems:

### `incompleteCholesky.py`

```python
L = IC.incompleteCholesky(A)
```

- Takes matrix `A` and returns a lower-triangular matrix `L`
- `L @ L.T` is the **preconditioner** `M` — it approximates `A` but is always positive definite
- Handles indefinite (not positive definite) matrices by clamping small/negative diagonal entries

### `LLTSolver.py`

```python
y = LLT.LLTSolver(L, r)
```

- Solves `(L @ L.T) @ y = r` using forward and backward substitution
- In PCG terms: this computes `y = M^(-1) * r`
- Call it whenever you need to apply the preconditioner to a vector

---

## Step 6 — Algorithm templates

### Template A: Preconditioned Conjugate Gradient (PCG)

Use when: you need to solve a linear system `A * x = b`.  
Reference: Algorithm 11.1 in the course script (page 125).

```python
# --- setup (already given in starter code) ---
L = IC.incompleteCholesky(A)        # build preconditioner M = L*L^T
x = LLT.LLTSolver(L, b)            # initial guess: x0 = M^(-1) * b

# --- algorithm body (your job to fill in) ---
r = b - A @ x                       # standard residual: r = b - Ax (goes to zero at solution)
y = LLT.LLTSolver(L, r)            # preconditioned residual: y = M^(-1)*r
p = y.copy()                        # first search direction = preconditioned residual

while np.linalg.norm(r) > delta:    # loop until residual is small enough
    v     = A @ p                   # A times current search direction
    rho   = float(r.T @ y)         # dot product r^T * y  (scalar)
    denom = float(p.T @ v)         # dot product p^T * A * p  (scalar)
    alpha = rho / denom             # step size along search direction
    x     = x + alpha * p          # move solution one step
    r_new = r - alpha * v          # new residual after the step
    y_new = LLT.LLTSolver(L, r_new)  # new preconditioned residual
    beta  = float(r_new.T @ y_new) / rho  # scale factor for conjugate direction
    p     = y_new + beta * p       # new search direction (conjugate to previous)
    r     = r_new                  # update residual
    y     = y_new                  # update preconditioned residual
    countIter = countIter + 1      # count the iteration
```

**Key NumPy notes:**
- `r.T @ y` returns a 1×1 matrix, **not** a scalar. Use `(r.T @ y)[0, 0]` to extract the number. `float()` will crash on newer NumPy versions.
- Use `p = y.copy()` not `p = y` — otherwise both names point to the same array and you overwrite it
- The same `[0, 0]` fix applies to every dot product in the loop: `rho`, `denom`, and `beta`

---

### Template B: Newton Descent

Use when: you are minimising a function `f(x)` and you have both gradient and Hessian.  
Reference: Algorithm 4.13 in the course script (page 59) with course-specific modifications.

```python
# --- algorithm body (your job to fill in) ---
gradf = f.gradient(x)               # gradient at starting point

while np.linalg.norm(gradf) > eps:  # loop until gradient is small enough
    H = f.hessian(x)                # Hessian matrix at current x
    d = PCG.PrecCGSolver(H, -gradf) # Newton direction: solve H*d = -grad
    x = x + d                       # update x (step size tk = 1)
    gradf = f.gradient(x)           # recompute gradient at new x
    countIter = countIter + 1       # count the iteration
```

**Course modifications vs. textbook Algorithm 4.13:**
- Step 3a): `Bk` is always `f.hessian(xk)` (no approximation)
- Linear system `Bk * dk = -gradfk` is solved with `PrecCGSolver` (not direct inversion)
- Step 3b) is skipped — step size `tk = 1` always

---

### Template C: Gradient Descent (for future labs)

Use when: you are minimising `f(x)` and only have the gradient (no Hessian).

```python
gradf = f.gradient(x)               # gradient at starting point

while np.linalg.norm(gradf) > eps:  # loop until gradient is small enough
    d = -gradf                      # steepest descent direction
    tk = armijo(f, x, d, ...)       # line search for step size (see ArmijoSearch.py)
    x = x + tk * d                  # update x
    gradf = f.gradient(x)           # recompute gradient
    countIter = countIter + 1       # count the iteration
```

---

## Step 7 — Set your matriculation number

Every file has this function near the top:

```python
def matrnr():
    # set your matriculation number here
    matrnr = 0          # ← change 0 to your actual number
    return matrnr
```

The check script will raise an error if this is still 0 at submission time.

---

## Step 8 — Run the check script

```bash
cd "D:\FAU\SEM - 2\Optimisation for Engineers\Lab_2026\LABXX"
python CheckXX.py
```

All checks must pass **without errors**.  
The final check must finish in **fewer than 30 iterations** (the script prints the count).  
If you see `0 iterations`, you forgot `countIter = countIter + 1` inside the loop.

---

## Step 9 — Submission checklist

Before uploading to the course portal:

- [ ] Renamed `_complete.py` files back to original names (`PrecCGSolver.py`, etc.)
- [ ] `Check script` runs with zero errors
- [ ] Last check iteration count is < 30
- [ ] Every new line of code has an inline comment
- [ ] `matrnr()` returns your real matriculation number in both files
- [ ] Only the two required files are uploaded (not `_complete` versions, not check scripts)

---

## Quick Reference: Common NumPy patterns used in this course

| What you need | How to write it |
|---|---|
| Matrix × vector | `A @ x` |
| Transpose | `x.T` |
| Dot product (gives 1×1 matrix) | `x.T @ y` — index with `[0, 0]` to extract a scalar: `(x.T @ y)[0, 0]` |
| Norm of a vector | `np.linalg.norm(x)` |
| Square root | `np.sqrt(value)` |
| Absolute value | `np.abs(value)` |
| Copy an array | `x.copy()` — needed when you reuse a name in a loop |
| Index starts at | `0` not `1` — so `range(n)` gives `0, 1, ..., n-1` |

---

## Lab-by-lab notes

| Lab | Files to complete | Algorithm | Solver used |
|---|---|---|---|
| LAB00 | `incompleteCholesky.py`, `LLTSolver.py` | Cholesky factorisation, forward/backward sub | — |
| LAB01 | `PrecCGSolver.py`, `NewtonDescent.py` | Preconditioned CG, Newton descent | LLTSolver |
| LAB02 | TBD | TBD | PrecCGSolver |
| LAB03 | TBD | TBD | PrecCGSolver |

*(Fill in LAB02+ as you go)*
