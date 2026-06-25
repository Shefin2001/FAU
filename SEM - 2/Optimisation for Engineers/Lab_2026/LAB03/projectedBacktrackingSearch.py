# Optimization for Engineers - Dr.Johannes Hild
# projected Wolfe-Powell line search

# Purpose: Find t to satisfy f(P(x+t*d))<f(x) + sigma*gradf(x).T@(P(x+t*d)-x) with P(x+t*d)-x being a descent direction
# and in addition but only if x+t*d is inside the feasible set gradf(x+t*d).T@d >= rho*gradf(x).T@d

# Input Definition:
# f: objective class with methods .objective() and .gradient()
# P: box projection class with method .project()
# x: column vector in R ** n(domain point)
# d: column vector in R ** n(search direction)
# sigma: value in (0, 1), marks quality of decrease. Default value: 1.0e-4
# rho: value in (sigma, 1), marks quality of steepness. Default value: 1.0e-2
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# t: t is set to the biggest 2**m, such that 2**m satisfies the projected sufficient decrease condition
# and in addition if x+t*d is inside the feasible set, the second Wolfe-Powell condition holds

# Required files:
# <none>

# Test cases:

import numpy as np


def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def projectedBacktrackingSearch(f, P, x: np.array, d: np.array, sigma=1.0e-4, rho=1.0e-2, verbose=0):
    xp = P.project(x) # initialize with projected starting point
    fx = f.objective(xp) # get current objective
    gradx = f.gradient(xp) # get current gradient
    descent = gradx.T @ d # descent direction check value

    if descent >= 0: # if not a descent direction
        raise TypeError('descent direction check failed!')
    
    if np.array_equiv(P.project(xp + d), xp): # if already stationary
        raise TypeError('xp is already stationary!')

    if sigma <= 0 or sigma >= 1: # if sigma is out of range
        raise TypeError('range of sigma is wrong!')

    if rho <= sigma or rho >= 1: # if rho does not fit to sigma
        raise TypeError('range of rho is wrong!')

    if verbose: # print information
        print('Start projectedBacktracking...') # print start

    t = 1 # starting guess for t

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    def W1(t):  # W1(t) from step 4: true if the projected step is a descent AND gives sufficient decrease
        xPt = P.project(x + t * d)  # project the trial point, P(x_k + t d_k), so we never evaluate f on infeasible points
        move = xPt - xp  # the movement actually realized after projection, P(x_k + t d_k) - x_k
        projDescent = (gradx.T @ move)[0, 0]  # directional value of the gradient along the realized projected movement
        sufficientDecrease = f.objective(xPt) <= fx + sigma * projDescent  # projected Armijo sufficient decrease test
        return bool(projDescent < 0 and sufficientDecrease)  # W1 holds only if the move descends and decreases f enough

    def W2(t):  # W2(t) from step 5: true if the step leaves the box OR the steepness condition holds
        xt = x + t * d  # the unprojected trial point x_k + t d_k
        leavesBox = not np.array_equal(P.project(xt), xt)  # array_equal tells us if projection changed the point, i.e. it left the box
        if leavesBox:  # if the step leaves the feasible box, W2 is automatically satisfied
            return True  # report W2 as true for the infeasibility case
        steepness = (f.gradient(P.project(xt)).T @ d)[0, 0] >= rho * descent[0, 0]  # second Wolfe-Powell steepness condition
        return bool(steepness)  # W2 holds for a feasible step only if the gradient is still steep enough

    if not W1(t):  # step 7: if W1 fails at t=1 we took too big a step, so do backtracking
        t = t / 2  # step 7a: halve t once
        while not W1(t):  # step 7b: keep halving while W1 is still false
            t = t / 2  # step 7b.i: halve t again
        t_minus = t  # step 7c: the last t satisfying W1 is the lower bracket
        t_plus = 2 * t  # step 7c: the previous t violating W1 is the upper bracket
    elif W2(t):  # step 8: t=1 already satisfies both conditions, accept it directly
        t_minus = t  # store t as the lower bracket so the common output below returns it
        t_plus = t  # set the upper bracket equal as well, the refining loop will not move it
    else:  # step 9: t=1 satisfies W1 but not W2, the step is too small, so do fronttracking
        t = 2 * t  # step 9a: double t once
        while W1(t) and np.array_equal(P.project(x + t * d), x + t * d):  # step 9b: grow while W1 holds and the step stays in the box
            t = 2 * t  # step 9b.i: double t again
        t_minus = t / 2  # step 9c: the previous (still feasible, W1-satisfying) t is the lower bracket
        t_plus = t  # step 9c: the current t is the upper bracket

    t = t_minus  # step 10: start the refining search at the lower bracket
    while not W2(t):  # step 11: refine as long as W2 is not yet satisfied
        t = (t_minus + t_plus) / 2  # step 11a: bisect the bracket to get a new candidate t
        if W1(t):  # step 11b: if the candidate still gives sufficient decrease
            t_minus = t  # move the lower bracket up to the candidate
        else:  # otherwise the candidate decreased f too little
            t_plus = t  # move the upper bracket down to the candidate

    t = t_minus  # step 12: the output step size t_* is the final lower bracket t_minus

    # INCOMPLETE CODE ENDS

    if verbose: # print verbose information
        xt = P.project(x + t * d) # get x+td for found step size t
        fxt = f.objective(xt) # get objective value at this point
        print('projectedBacktracking terminated with t=', t) # print termination
        print('Sufficient decrease: ', fxt, '<=', fx+t*sigma*descent) # print result of sufficient decrease check

    return t
