# Optimization for Engineers - Dr.Johannes Hild
# projected inexact Newton descent

# Purpose: Find xmin to satisfy norm(xmin - P(xmin - gradf(xmin)))<=eps
# Iteration: x_k = P(x_k + t_k * d_k)
# d_k starts as a steepest descent step and then CG steps are used to improve the descent direction until negative curvature is detected or a full Newton step is made.
# t_k results from projected backtracking

# Input Definition:
# f: objective class with methods .objective() and .gradient()
# P: box projection class with method .project() and .activeIndexSet()
# x0: column vector in R ** n(domain point)
# eps: tolerance for termination. Default value: 1.0e-3
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# xmin: column vector in R ** n(domain point)

# Required files:
# dH = projectedHessApprox(f, P, x, d) from projectedHessApprox.py
# t = projectedBacktrackingSearch(f, P, x, d) from projectedBacktrackingSearch.py

# Test cases:
# p = np.array([[1], [1]])
# myObjective = simpleValleyObjective(p)
# a = np.array([[1], [1]])
# b = np.array([[2], [2]])
# myBox = projectionInBox(a, b)
# x0 = np.array([[2], [2]], dtype=float)
# eps = 1.0e-3
# xmin = projectedInexactNewtonCG(myObjective, myBox, x0, eps, 1)
# should return xmin close to [[1],[1]]

import numpy as np
import projectedBacktrackingSearch as PB
import projectedHessApprox as PHA

def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def projectedInexactNewtonCG(f, P, x0: np.array, eps=1.0e-3, verbose=0):

    if eps <= 0: # check for positive eps
        raise TypeError('range of eps is wrong!')

    if verbose: # print information
        print('Start projectedInexactNewtonCG...') # print start

    countIter = 0 # counter for number of loop iterations
    xp = P.project(x0) # use projected x as starting iteration
    
    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    gradx = f.gradient(xp)  # step 2: taking the gradient of f at the projected starting iterate x_k
    stationarity = np.linalg.norm(xp - P.project(xp - gradx))  # measuring the projected stationarity ||x_k - P(x_k - grad f(x_k))||
    eta_k = np.min([0.5, np.sqrt(stationarity)]) * stationarity  # step 2: setting the forcing term eta_k = min(1/2, sqrt(stat)) * stat

    while stationarity > eps:  # step 3: keeping on iterating while x_k is not yet eps-stationary
        countIter = countIter + 1  # counting this outer Newton-CG iteration

        x_j = xp.copy()  # step 3a: starting the inner CG iterate x_j at the current outer point x_k
        r_j = gradx.copy()  # step 3a: starting the CG residual r_j as the gradient at x_k
        d_j = -r_j.copy()  # step 3a: taking the first CG direction d_j as the steepest descent direction -r_j

        while np.linalg.norm(r_j) > eta_k:  # step 3b: running CG steps while the residual is staying above the forcing term eta_k
            d_A = PHA.projectedHessApprox(f, P, xp, d_j)  # step 3b.i: forming projected Hessian times direction, d_A = reduced-Hessian * d_j (Alg 11.6)
            rho_j = (d_j.T @ d_A)[0, 0]  # step 3b.ii: measuring the curvature rho_j of the model along d_j
            if rho_j <= eps * (np.linalg.norm(d_j) ** 2):  # step 3b.iii: detecting that too-small or negative curvature is making CG untrustworthy
                break  # step 3b.iii: breaking the CG loop on curvature failure
            t_j = (np.linalg.norm(r_j) ** 2) / rho_j  # step 3b.iv: computing the CG step length t_j that is minimizing the model along d_j
            x_j = x_j + t_j * d_j  # step 3b.iv: advancing the inner CG iterate (building a new array, so x_j is not aliasing xp)
            r_old = r_j.copy()  # step 3b.v: keeping the old residual r_old for the beta update
            r_j = r_old + t_j * d_A  # step 3b.v: updating the CG residual r_j
            beta_j = (np.linalg.norm(r_j) ** 2) / (np.linalg.norm(r_old) ** 2)  # step 3b.vi: computing the CG update factor beta_j = ||r_j||^2 / ||r_old||^2
            d_j = -r_j + beta_j * d_j  # step 3b.vi: building the new conjugate search direction d_j

        if not np.array_equal(x_j, xp):  # step 3c: checking whether the CG loop is actually moving the inner iterate away from x_k
            d_k = x_j - xp  # step 3c: using the accumulated CG displacement as the outer search direction d_k
        else:  # step 3c: finding CG is failing at the very first step, so x_j is still equalling x_k
            d_k = -gradx.copy()  # step 3c: falling back to the steepest descent direction -grad f(x_k)

        t_k = PB.projectedBacktrackingSearch(f, P, xp, d_k)  # step 3d: running the projected backtracking line search for the step size t_k

        xp = P.project(xp + t_k * d_k)  # step 3e: taking the projected step to obtain the new outer iterate x_k

        gradx = f.gradient(xp)  # taking the gradient at the new outer iterate x_k
        stationarity = np.linalg.norm(xp - P.project(xp - gradx))  # re-measuring the projected stationarity
        eta_k = np.min([0.5, np.sqrt(stationarity)]) * stationarity  # step 3e: updating the forcing term eta_k for the next iteration

        if verbose:  # reporting optional progress
            print('Iteration ', countIter, ': stationarity =', stationarity)  # showing the iteration count and current stationarity

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        gradx = f.gradient(xp) # store final gradient
        stationarity = np.linalg.norm(xp - P.project(xp - gradx)) # stationarity value
        print('projectedInexactNewtonCG terminated after ', countIter, ' steps with stationarity =', np.linalg.norm(stationarity)) # print termination and stationarity data

    return xp

