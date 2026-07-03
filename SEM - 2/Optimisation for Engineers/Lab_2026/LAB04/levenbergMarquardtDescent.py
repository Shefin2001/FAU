# Optimization for Engineers - Dr.Johannes Hild
# Levenberg-Marquardt descent

# Purpose: Find pmin to satisfy norm(jacobian_R.T @ R(pmin))<=eps

# Input Definition:
# R: error vector class with methods .residual() and .jacobian()
# p0: column vector in R**n (parameter point), starting point.
# eps: positive value, tolerance for termination. Default value: 1.0e-4.
# alpha0: positive value, starting value for damping. Default value: 1.0e-3.
# beta: positive value bigger than 1, scaling factor for alpha. Default value: 100.
# verbose: bool, if set to true, verbose information is displayed.

# Output Definition:
# pmin: column vector in R**n (parameter point)

# Required files:
# d = PrecCGSolver(A,b) from PrecCGSolver.py

# Test cases:

import numpy as np
import PrecCGSolver as PCG


def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def levenbergMarquardtDescent(R, p0: np.array, eps=1.0e-4, alpha0=1, beta=100, verbose=0):
    if eps <= 0: # check for positive eps
        raise TypeError('range of eps is wrong!')

    if alpha0 <= 0: # check for positive alpha0
        raise TypeError('range of alpha0 is wrong!')

    if beta <= 1: # check for sufficiently large beta
        raise TypeError('range of beta is wrong!')

    if verbose: # print information
        print('Start levenbergMarquardtDescent...') # print start

    countIter = 0 # counter for loop iterations

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    p = p0.copy() # step 2: setting the parameter iterate p_k to the starting point p_0

    alpha = alpha0 # step 2: setting the damping value alpha_k to alpha_0

    J = R.jacobian(p) # forming the Jacobian J(p_k) at the current iterate

    Rp = R.residual(p) # forming the residual vector R(p_k) at the current iterate

    grad = J.T @ Rp # forming the least squares gradient J(p_k)^T R(p_k)

    while np.linalg.norm(grad) > eps: # step 3: iterating while ||J(p_k)^T R(p_k)|| stays above eps

        countIter = countIter + 1 # counting this Levenberg-Marquardt iteration

        d = PCG.PrecCGSolver(J.T @ J + alpha * np.eye(p.shape[0]), -grad) # step 3a: solving (J^T J + alpha_k I) d_k = -J^T R for d_k with the CG solver

        Rp_trial = R.residual(p + d) # step 3b: evaluating the trial residual R(p_k + d_k)

        if 0.5 * (Rp_trial.T @ Rp_trial)[0, 0] < 0.5 * (Rp.T @ Rp)[0, 0]: # step 3b: testing whether 1/2 R(p_k+d_k)^T R(p_k+d_k) < 1/2 R(p_k)^T R(p_k)

            p = p + d # step 3b.i: accepting the step, setting p_{k+1} = p_k + d_k

            alpha = alpha / beta # step 3b.i: shrinking the damping alpha_k = alpha_k / beta so accepted steps let the method approach Gauss-Newton (q-superlinear)

            J = R.jacobian(p) # forming the Jacobian J(p_k) at the accepted iterate

            Rp = R.residual(p) # forming the residual R(p_k) at the accepted iterate

            grad = J.T @ Rp # forming the gradient J(p_k)^T R(p_k) at the accepted iterate

        else: # step 3c: rejecting the step because it did not decrease the objective

            alpha = beta * alpha # step 3c: increasing the damping alpha_k = beta * alpha_k

    # INCOMPLETE CODE ENDS
    if verbose: # print information
        gradp = R.jacobian(p).T @ R.residual(p) # store final gradient
        print('levenbergMarquardtDescent terminated after ', countIter, ' steps with norm of gradient =', np.linalg.norm(gradp)) # print termination and gradient information

    return p
