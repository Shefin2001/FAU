---
Optimization for Engineers - Dr.Johannes Hild
LAB05
---

---
Files
---
trustRegionSolver: Finds an approximate GMP on the dogleg path from center point to Cauchy point to Newton point, needs to be completed.
trustRegionDescent: Descent method with global q-superlinear convergence rate using adaptive trust region. Needs to be completed.
Check05: Run this to check your files for correctness, requires files from previous LABs.

---
Tasks
---
1. Complete trustRegionSolver.py and trustRegionDescent.py and check them with Check05.py for correctness.
2. The script needs to run without error messages AND the number of iterations of the last two checks must be smaller than 20.
3. You need to add a short comment for each line of code you write. In each line you need to explain in your own words what the line does.
4. Upload trustRegionSolver.py and trustRegionDescent.py within the deadline.

---
Hints
---
For trustRegionSolver you need to write the code that finds the best candidate on the dogleg path, see Algorithm 11.9 on script page 128. You can use PrecCGSolver to find the Newton point.
For trustRegionDecent implement Algorithm 5.8 on script page 76 and call trustRegionSolver to get an approximate GMP on the trust region. trustRegionSolver directly takes gradient and hessian data that imply the quadratic model. It will also return a bool that is true whenever the approximate (GMP) is on the boundary.


