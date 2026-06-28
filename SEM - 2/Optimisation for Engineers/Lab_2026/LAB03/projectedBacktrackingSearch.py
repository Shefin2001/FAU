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

    def W1(t):  # defining W1(t) for step 4, holding true when the projected move is descending AND giving sufficient decrease
        xPt = P.project(x + t * d)  # projecting the trial point P(x_k + t d_k) so we are never evaluating f on infeasible points
        move = xPt - xp  # taking the movement actually realized after projection, P(x_k + t d_k) - x_k
        projDescent = (gradx.T @ move)[0, 0]  # measuring the directional value of the gradient along the realized projected movement
        sufficientDecrease = f.objective(xPt) <= fx + sigma * projDescent  # checking the projected sufficient decrease condition (W1, first Wolfe-Powell condition from Definition 4.16)
        return bool(projDescent < 0 and sufficientDecrease)  # returning true only when the move is descending and is decreasing f enough

    def W2(t):  # defining W2(t) for step 5, being true when the step is leaving the box OR the steepness condition is holding
        xt = x + t * d  # forming the unprojected trial point x_k + t d_k
        leavesBox = not np.array_equal(P.project(xt), xt)  # using array_equal to tell whether projection is changing the point, i.e. it is leaving the box
        if leavesBox:  # checking whether the step is leaving the feasible box, which is automatically satisfying W2
            return True  # returning W2 as true for the infeasibility case
        steepness = (f.gradient(P.project(xt)).T @ d)[0, 0] >= rho * descent[0, 0]  # evaluating the second Wolfe-Powell steepness condition
        return bool(steepness)  # returning true for a feasible step only when the gradient is still being steep enough

    if not W1(t):  # step 7: detecting that W1 is failing at t=1, meaning the step is too big, so backtracking
        t = t / 2  # step 7a: halving t once
        while not W1(t):  # step 7b: keeping on halving while W1 is still false
            t = t / 2  # step 7b.i: halving t again
        t_minus = t  # step 7c: keeping the last t satisfying W1 as the lower bracket
        t_plus = 2 * t  # step 7c: keeping the previous t violating W1 as the upper bracket
    elif W2(t):  # step 8: finding that t=1 is already satisfying both conditions, so accepting it directly
        t_minus = t  # storing t as the lower bracket so the common output below is returning it
        t_plus = t  # setting the upper bracket equal as well, so the refining loop is not moving it
    else:  # step 9: finding t=1 satisfying W1 but not W2, meaning the step is too small, so fronttracking
        t = 2 * t  # step 9a: doubling t once
        while W1(t) and np.array_equal(P.project(x + t * d), x + t * d):  # step 9b: growing t while W1 is holding and the step is staying in the box
            t = 2 * t  # step 9b.i: doubling t again
        t_minus = t / 2  # step 9c: keeping the previous (still feasible, W1-satisfying) t as the lower bracket
        t_plus = t  # step 9c: keeping the current t as the upper bracket

    t = t_minus  # step 10: starting the refining search at the lower bracket
    while not W2(t):  # step 11: refining as long as W2 is not yet satisfied
        t = (t_minus + t_plus) / 2  # step 11a: bisecting the bracket to get a new candidate t
        if W1(t):  # step 11b: checking whether the candidate is still giving sufficient decrease
            t_minus = t  # moving the lower bracket up to the candidate
        else:  # otherwise finding the candidate is decreasing f too little
            t_plus = t  # moving the upper bracket down to the candidate

    t = t_minus  # step 12: taking the output step size t_* as the final lower bracket t_minus

    # INCOMPLETE CODE ENDS

    if verbose: # print verbose information
        xt = P.project(x + t * d) # get x+td for found step size t
        fxt = f.objective(xt) # get objective value at this point
        print('projectedBacktracking terminated with t=', t) # print termination
        print('Sufficient decrease: ', fxt, '<=', fx+t*sigma*descent) # print result of sufficient decrease check

    return t
