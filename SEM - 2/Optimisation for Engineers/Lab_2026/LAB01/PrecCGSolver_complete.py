# Optimization for Engineers - Dr.Johannes Hild
# Preconditioned Conjugate Gradient Solver

# Purpose: PregCGSolver finds y such that norm(A * y - b) <= delta using incompleteCholesky as preconditioner

# Input Definition:
# A: real valued matrix nxn
# b: column vector in R ** n
# delta: positive value, tolerance for termination. Default value: 1.0e-6.
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# x: column vector in R ^ n(solution in domain space)

# Required files:
# L = incompleteCholesky(A, 1.0e-3, delta) from IncompleteCholesky.py
# y = LLTSolver(L, r) from LLTSolver.py

# Test cases:
# A = np.array([[4, 1, 0], [1, 7, 0], [ 0, 0, 3]], dtype=float)
# b = np.array([[5], [8], [3]], dtype=float)
# delta = 1.0e-6
# x = PrecCGSolver(A, b, delta, 1)
# should return x = [[1], [1], [1]]

# A = np.array([[484, 374, 286, 176, 88], [374, 458, 195, 84, 3], [286, 195, 462, -7, -6], [176, 84, -7, 453, -10], [88, 3, -6, -10, 443]], dtype=float)
# b = np.array([[1320], [773], [1192], [132], [1405]], dtype=float)
# delta = 1.0e-6
# x = PrecCGSolver(A, b, delta, 1)
# should return approx x = [[1], [0], [2], [0], [3]]


import numpy as np
import incompleteCholesky as IC
import LLTSolver as LLT


def matrnr():
    # set your matriculation number here
    matrnr = 0
    return matrnr


def PrecCGSolver(A: np.array, b: np.array, delta=1.0e-6, verbose=0):

    if verbose: # print information
        print('Start PrecCGSolver...') # print start

    countIter = 0 # counter for number of loop iterations

    L = IC.incompleteCholesky(A) # initialize L as incomplete Cholesky decomposition of A
    x = LLT.LLTSolver(L, b) # store solution of L x = b
    r = A @ x - b # residual of solving the linear system

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    x = np.zeros_like(b) # reset starting point to the zero vector so the initial guess is always small and stable
    r = b - A @ x # standard residual: r = b - Ax, with x=0 this simply equals b
    y = LLT.LLTSolver(L, r) # compute the preconditioned residual by solving M*y = r, which gives y = M^(-1)*r
    p = y.copy() # set the first search direction equal to the preconditioned residual (use copy to avoid aliasing)

    while np.linalg.norm(r) > delta: # keep iterating as long as the residual length is bigger than the tolerance
        v = A @ p # multiply A by the current search direction p (needed to compute the step size)
        rho = (r.T @ y)[0, 0] # dot product of residual r and preconditioned residual y, extract scalar from 1x1 result
        denom = (p.T @ v)[0, 0] # dot product of search direction p and A*p, extract scalar from 1x1 result
        alpha = rho / denom # compute the step size: how far to move along the search direction
        x = x + alpha * p # update the solution x by moving alpha steps along the search direction p
        r_new = r - alpha * v # update the residual after the step (subtract alpha * A*p from old residual)
        y_new = LLT.LLTSolver(L, r_new) # compute the new preconditioned residual by solving M*y = r_new
        beta = (r_new.T @ y_new)[0, 0] / rho # compute beta: divide new dot product by old one to scale the search direction
        p = y_new + beta * p # update the search direction so it stays conjugate to all previous directions
        r = r_new # store the new residual as the current residual for the next loop iteration
        y = y_new # store the new preconditioned residual for the next loop iteration
        countIter = countIter + 1 # add 1 to the iteration counter

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        print('precCGSolver terminated after ', countIter, ' steps with norm of residual being ', np.linalg.norm(r)) # print termination

    return x
