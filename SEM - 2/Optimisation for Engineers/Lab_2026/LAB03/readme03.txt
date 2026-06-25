---
Optimization for Engineers - Dr.Johannes Hild
LAB03
---

---
Files
---
projectedBacktrackingSearch: Line search method for projection methods, works similar to Wolfe-Powell, needs to be completed.
projectedInexactNewtonCG: Descent method for box constraints with global q-superlinear convergence rate. Does not require Hessian information or a linear system solver. Needs to be completed.
projectionInBox: Provides projection into boxes and active index sets.
projectedHessApprox: Provides projected directional Hessian approximations, i.e. Algorithm 11.6.
boxObjective: Test problem that is not defined outside a box. If you get an error from this file, you probably miss a projection.
Check03: Run this to check your files for correctness, requires files from previous LABs.

---
Tasks
---
1. Complete projectedBacktrackingSearch.py and projectedInexactNewtonCG.py and check them with Check03.py for correctness.
2. The script needs to run without error messages AND the number of iterations of ALL checks is smaller than 15.
3. You need to add a short comment for each line of code you write. In each line you need to explain in your own words what the line does.
4. Upload projectedBacktrackingSearch.py and projectedInexactNewtonCG.py within the deadline.

---
Hints
---
For projectedBacktrackingSearch implement Algorithm 4.17 on script page 64. 
P is already provided and can project(), you can look in the file projectionInBox.py to see how it works. Use numpy.array_equal() to compare vectors.
For projectedInexactNewtonCG you have to implement Alg. 11.7 on script page 127. In projectedHessApprox Algorithm 11.6. is already implemented.
Use numpy.sqrt and numpy.min([,]) for eta_k.
Do not use allclose() to compare vectors, it does not work properly in this context.
Do not confuse xk and xj, they have different meanings.
Make sure that a change in x leads to a proper change in all variables depending on x.
Be careful: numpy arrays are not copied for assignments like "x = x_j".
A statement like  "x_j += td" would then also change "x", even if not intended.
You can avoid this by using ".copy()" and not using "+=".
Make sure that you never evaluate the objective or its derivatives on unprojected points.
For all checks you should have fewer than 15 iterations, otherwise you use steepest-descent-like steps too often and end up with a poor q-linear algorithm.