# Optimization for Engineers - Dr.Johannes Hild
# Newton descent

# Purpose: Find xmin to satisfy norm(gradf(xmin))<=eps
# Iteration: x_k = x_k + d_k
# d_k is the Newton direction

# Input Definition:
# f: objective class with methods .objective() and .gradient() and .hessian()
# x0: column vector in R ** n(domain point)
# eps: tolerance for termination. Default value: 1.0e-3
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# xmin: column vector in R ** n(domain point)

# Required files:
# d = PrecCGSolver(A,b) from PrecCGSolver.py

# Test cases:
# myObjective = bananaValleyObjective()
# x0 = np.array([[0], [1]])
# xmin = NewtonDescent(myObjective, x0, 1.0e-6, 1)
# should return
# xmin close to [[1],[1]]

import numpy as np
import PrecCGSolver as PCG


def matrnr():
    # set your matriculation number here
    matrnr = 0
    return matrnr


def NewtonDescent(f, x0: np.array, eps=1.0e-3, verbose=0):

    if eps <= 0: # check for correct range of eps
        raise TypeError('range of eps is wrong!')

    if verbose: # print information
        print('Start NewtonDescent...') # print start

    countIter = 0 # counter for number of loop iterations
    x = x0 # initialize with starting value

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    gradf = f.gradient(x) # compute the gradient of the objective function at the starting point x

    while np.linalg.norm(gradf) > eps: # keep iterating as long as the gradient length is bigger than the tolerance
        H = f.hessian(x) # compute the Hessian matrix of the objective function at the current point x
        d = PCG.PrecCGSolver(H, -gradf) # solve the linear system H*d = -gradf to get the Newton direction d
        x = x + d # update x by adding the Newton direction (step size is always 1 in pure Newton method)
        gradf = f.gradient(x) # recompute the gradient at the new x to check the stopping condition
        countIter = countIter + 1 # add 1 to the iteration counter

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        gradx = f.gradient(x) # get gradient at solution
        print('NewtonDescent terminated after ', countIter, ' steps with norm of gradient =', np.linalg.norm(gradx)) # print termination and gradient norm information

    return x
