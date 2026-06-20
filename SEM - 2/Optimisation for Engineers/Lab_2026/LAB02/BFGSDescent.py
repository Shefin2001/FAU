# Optimization for Engineers - Dr.Johannes Hild
# global BFGS descent

# Purpose: Find xmin to satisfy norm(gradf(xmin))<=eps
# Iteration: x_k = x_k + t_k * d_k
# d_k is the BFGS direction. If a descent direction check fails, d_k is set to steepest descent and the inverse BFGS matrix is reset.
# t_k results from Wolfe-Powell

# Input Definition:
# f: objective class with methods .objective() and .gradient()
# x0: column vector in R ** n(domain point)
# eps: tolerance for termination. Default value: 1.0e-3
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# xmin: column vector in R ** n(domain point)

# Required files:
# t = WolfePowellSearch(f, x, d) from WolfePowellSearch.py

# Test cases:
# myObjective = noHessianObjective()
# x0 = np.array([[-0.01], [0.01]])
# xmin = BFGSDescent(myObjective, x0, 1.0e-6, 1)
# should return
# xmin close to [[0.26],[-0.21]] with the inverse BFGS matrix being close to [[0.0078, 0.0005], [0.0005, 0.0080]]


import numpy as np
import WolfePowellSearch as WP


def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def BFGSDescent(f, x0: np.array, eps=1.0e-3, verbose=0):
    if eps <= 0: # check for positive eps
        raise TypeError('range of eps is wrong!')

    if verbose: # print information
        print('Start BFGSDescent...') # print start

    countIter = 0 # counter for number of loop iterations
    x = x0 # starting value
    n = x0.shape[0] # dimension of vector space
    E = np.eye(n) # store identity matrix of proper dimension
    B = E # initialize B with identity matrix

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    gradx = f.gradient(x) # gradient at the starting point, needed for the loop test and the first direction

    while np.linalg.norm(gradx) > eps: # step 3: iterate while the gradient norm is still above the tolerance

        countIter = countIter + 1 # count this iteration

        d = -B @ gradx # step 3a: BFGS direction, apply the inverse Hessian approximation B to the gradient

        if (d.T @ gradx)[0, 0] >= 0: # step 3b: d is not a descent direction, the slope along d is not negative

            d = -gradx # switch to the steepest descent direction

            B = E.copy() # reset the inverse Hessian approximation back to the identity

        t = WP.WolfePowellSearch(f, x, d) # step 3c: Wolfe-Powell line search returns a suitable step size t

        gradxNew = f.gradient(x + t * d) # gradient at the new point x + t*d

        dg = gradxNew - gradx # step 3d: delta g, the change in the gradient

        dx = t * d # step 3d: delta x, the step we actually take

        x = x + t * d # step 3e: move to the new point

        if (dg.T @ dx)[0, 0] <= 0: # step 3f: curvature failure, the curvature condition does not hold

            B = E.copy() # reset the inverse Hessian approximation back to the identity

        else: # the curvature condition holds, so it is safe to update B

            rho = 1.0 / (dg.T @ dx)[0, 0] # scaling factor 1/(dg^T dx) used in the inverse BFGS formula

            B = (E - rho * (dx @ dg.T)) @ B @ (E - rho * (dg @ dx.T)) + rho * (dx @ dx.T) # inverse (BFGS) update formula from Lemma 6.6

        gradx = gradxNew # carry the new gradient into the next iteration

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        gradx = f.gradient(x) # store final gradient
        print('BFGSDescent terminated after ', countIter, ' steps with norm of gradient =', np.linalg.norm(gradx), 'and the inverse BFGS matrix is') # print termination
        print(B) # print final inverse BFGS matrix

    return x
