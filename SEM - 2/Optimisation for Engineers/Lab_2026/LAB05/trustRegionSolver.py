# Optimization for Engineers - Dr.Johannes Hild
# Trust Region Solver

# Purpose: trustRegionSolver finds y as an approximate GMP of the quadratic model 0.5*x.T*A*x + b.T*x
# on the trust region ||x-x_k||<=delta_k with classical dogleg path.

# Input Definition:
# A: real valued matrix nxn, the Hessian (approximation) of f at x_k
# b: column vector in R ** n, the gradient (approximation) of f at x_k
# x_k: column vector in R ** n, center point of the trust region
# delta_k: positive value, trust region radius
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# y: column vector in R ** n (solution in trust region)
# isBoundary: bool for the solution being blocked by the boundary

# Required files:
# x = PrecCGSolver(A, b, delta, 1) from PrecCGSolver.py

# Test cases:
# <none>


import numpy as np

import PrecCGSolver
import PrecCGSolver as PCS

def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def trustRegionSolver(A: np.array, b: np.array, x_k: np.array, delta_k, verbose=0):

    if verbose: # print information
        print('Start trustRegionSolver...') # print start

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    t = delta_k / np.linalg.norm(b) # step 2: setting t = delta_k / ||b||, the step length pushing the direction -b exactly onto the trust region boundary

    bTAb = (b.T @ A @ b)[0, 0] # step 2: forming the curvature b^T A b of the quadratic model along the direction b

    if bTAb <= 0 or (b.T @ b)[0, 0] / bTAb >= t: # step 3: checking for nonpositive curvature b^T A b <= 0 or alpha = b^T b / b^T A b reaching beyond the boundary step t

        y = x_k - t * b # step 3: setting y to the Cauchy point clipped at the boundary, y = x_k - t * b

        isBoundary = True # step 3: setting boundaryBool to true because the Cauchy point lies at the boundary

    else: # step 4: handling the case of positive curvature with the Cauchy point inside the trust region

        alpha = (b.T @ b)[0, 0] / bTAb # step 2: setting alpha = b^T b / b^T A b, the step length minimizing the model along -b

        x_C = x_k - alpha * b # step 4a: setting the Cauchy point x_C = x_k - alpha * b

        d_N = PCS.PrecCGSolver(A, -b) # step 4a: solving A d_N = -b for d_N with PrecCGSolver to get the Newton direction

        x_N = x_k + d_N # step 4a: setting the Newton point x_N = x_k + d_N

        if ((x_N - x_C).T @ (x_C - x_k))[0, 0] <= 0: # step 4b: checking if the dogleg leg from x_C to x_N turns against the leg from x_k to x_C

            y = x_C # step 4b: setting y to the interior Cauchy point x_C

            isBoundary = False # step 4b: setting boundaryBool to false because the Cauchy point lies inside the trust region

        elif np.linalg.norm(x_N - x_k) <= delta_k: # step 4c: checking if the Newton point stays inside the trust region

            y = x_N # step 4c: setting y to the interior Newton point x_N

            isBoundary = False # step 4c: setting boundaryBool to false because the Newton point lies inside the trust region

        else: # step 4d: intersecting the dogleg leg from x_C to x_N with the trust region boundary

            lamda = (-((x_C - x_k).T @ (x_N - x_C))[0, 0] + np.sqrt((((x_C - x_k).T @ (x_N - x_C))[0, 0]) ** 2 - ((x_N - x_C).T @ (x_N - x_C))[0, 0] * (((x_C - x_k).T @ (x_C - x_k))[0, 0] - delta_k ** 2))) / ((x_N - x_C).T @ (x_N - x_C))[0, 0] # step 4d: setting lambda to the positive root of ||x_C + lambda * (x_N - x_C) - x_k|| = delta_k

            y = x_C + lamda * (x_N - x_C) # step 4d: setting y to the intersection point x_C + lambda * (x_N - x_C)

            isBoundary = True # step 4d: setting boundaryBool to true because the intersection point lies at the boundary

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        if isBoundary:
            print('trustRegionSolver terminated successfully with a boundary point') # print termination
        else:
            print('trustRegionSolver terminated successfully with an interior point')  # print termination

    return y, isBoundary