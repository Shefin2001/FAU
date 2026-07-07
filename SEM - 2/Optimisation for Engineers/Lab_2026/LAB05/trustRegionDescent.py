# Optimization for Engineers - Dr.Johannes Hild
# trust region descent

# Purpose: Find xmin to satisfy f(xmin)-f(xmin - eps*gradf(xmin)/norm(gradf(xmin))<=eps
# Iteration: x_k = x_k + d_k
# d_k is the trust region direction, the trust region radius is adjusted during runtime

# Input Definition:
# f: objective class with methods .objective() and .gradient() and .hessian()
# x0: column vector in R ** n(domain point)
# delta0: positive value, starting trust region. Recommended: np.linalg.norm(f.gradient(x0))
# eps: tolerance for termination. Default value: 1.0e-3
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# xmin: column vector in R ** n(domain point)

# Required files:
# d = trustRegionSolver(A, b, x_k, delta_k) from trustRegionSolver.py

# Test cases:
# <none>

import numpy as np
import trustRegionSolver as TRS


def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def trustRegionDescent(f, x0: np.array, delta0:float, eps=1.0e-3, verbose=0):
    if delta0 <= 0: # check for positive delta0
        raise TypeError('range of delta0 is wrong!')

    if eps <= 0: # check for positive eps
        raise TypeError('range of eps is wrong!')

    if verbose: # print information
        print('Start trustRegionDescent...') # print start

    countIter = 0 # counter for number of loop iterations
    x = x0 # starting value
    delta = delta0 # starting trust region

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    while np.linalg.norm(f.gradient(x)) > eps: # step 3: iterating while the gradient norm ||gradf(x_k)|| stays above eps

        countIter = countIter + 1 # counting this trust region iteration

        gradx = f.gradient(x) # step 3a: forming the gradient gradf(x_k) for the quadratic model Q_f at x_k

        hessx = f.hessian(x) # step 3a: forming the Hessian hessf(x_k) for the quadratic model Q_f at x_k

        sigma = 0 # step 3a: setting the descent quality sigma to 0

        while sigma <= 0: # step 3b: repeating while the descent quality sigma stays nonpositive

            x_delta, isBoundary = TRS.trustRegionSolver(hessx, gradx, x, delta, verbose) # step 3b.i: finding x_delta as approximate GMP of Q_f on the trust region with radius delta

            sigma = (f.objective(x) - f.objective(x_delta)) / (-((gradx.T @ (x_delta - x))[0, 0] + 0.5 * ((x_delta - x).T @ hessx @ (x_delta - x))[0, 0])) # step 3b.ii: computing sigma = (f(x_k) - f(x_delta)) / (Q_f(x_k) - Q_f(x_delta)) using (5.33)

            if sigma < 1 / 4: # step 3b.iii: checking for poor descent quality sigma < 1/4

                delta = 1 / 4 * delta # step 3b.iii: shrinking the trust region radius to delta = 1/4 * delta

            elif sigma > 3 / 4 and isBoundary: # step 3b.iv: checking for good descent quality sigma > 3/4 with x_delta blocked at the boundary

                delta = 2 * delta # step 3b.iv: enlarging the trust region radius to delta = 2 * delta

        x = x_delta # step 3c: accepting the step, setting x_k = x_delta

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        print('trustRegionDescent terminated after ', countIter, ' steps with trust region radius ', delta) # print termination

    return x
