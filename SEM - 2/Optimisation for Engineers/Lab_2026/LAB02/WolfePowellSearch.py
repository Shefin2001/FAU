# Optimization for Engineers - Dr.Johannes Hild
# Wolfe-Powell line search

# Purpose: Find t to satisfy f(x+t*d)<=f(x) + t*sigma*gradf(x).T@d
# and gradf(x+t*d).T@d >= rho*gradf(x).T@d

# Input Definition:
# f: objective class with methods .objective() and .gradient()
# x: column vector in R ** n(domain point)
# d: column vector in R ** n(search direction)
# sigma: value in (0, 1 / 2), marks quality of decrease. Default value: 1.0e-3
# rho: value in (sigma, 1), marks quality of steepness. Default value: 1.0e-2
# verbose: bool, if set to true, verbose information is displayed

# Output Definition:
# t: t is set, such that t satisfies both Wolfe - Powell conditions

# Required files:
# < none >

# Test cases:
# p = np.array([[0], [1]])
# myObjective = simpleValleyObjective(p)
# x = np.array([[-1.01], [1]])
# d = np.array([[1], [1]])
# sigma = 1.0e-3
# rho = 1.0e-2
# t = WolfePowellSearch(myObjective, x, d, sigma, rho, 1)
# should return t=1

# p = np.array([[0], [1]])
# myObjective = simpleValleyObjective(p)
# x = np.array([[-1.2], [1]])
# d = np.array([[0.1], [1]])
# sigma = 1.0e-3
# rho = 1.0e-2
# t = WolfePowellSearch(myObjective, x, d, sigma, rho, 1)
# should return t=16

# p = np.array([[0], [1]])
# myObjective = simpleValleyObjective(p)
# x = np.array([[-0.2], [1]])
# d = np.array([[1], [1]])
# sigma = 1.0e-3
# rho = 1.0e-2
# t = WolfePowellSearch(myObjective, x, d, sigma, rho, 1)
# should return t=0.25

import numpy as np


def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


def WolfePowellSearch(f, x: np.array, d: np.array, sigma=1.0e-3, rho=1.0e-2, verbose=0):
    fx = f.objective(x) # store objective
    gradx = f.gradient(x) # store gradient
    descent = gradx.T @ d # store descent value

    if descent >= 0: # if not a descent direction
        raise TypeError('descent direction check failed!')

    if sigma <= 0 or sigma >= 0.5: # if sigma is out of range
        raise TypeError('range of sigma is wrong!')

    if rho <= sigma or rho >= 1: # if rho does not fit to sigma
        raise TypeError('range of rho is wrong!')

    if verbose: # print information
        print('Start WolfePowellSearch...') # print start

    t = 1 # initial step size guess

    # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

    def W1(t): # first Wolfe-Powell rule W1, the sufficient decrease (Armijo) check

        xt = x + t * d # candidate point we reach by stepping t along direction d

        fxt = f.objective(xt) # objective value at that candidate point

        return fxt <= fx + t * sigma * descent # true if the decrease is at least the Armijo amount

    def W2(t): # second Wolfe-Powell rule W2, the sufficient steepness check

        xt = x + t * d # candidate point we reach by stepping t along direction d

        gradxt = f.gradient(xt) # gradient at that candidate point

        return (gradxt.T @ d)[0, 0] >= rho * descent # true if the slope along d is flat enough

    if not W1(t): # step 6: W1 fails at t=1, the step is too long, so we backtrack

        t = t / 2 # step 6a: halve the step once

        while not W1(t): # step 6b: keep halving while W1 still fails

            t = t / 2 # shrink the step further

        tMinus = t # step 6c: this t satisfies W1, it becomes the lower bracket t_-

        tPlus = 2 * t # step 6c: the previous t failed W1, it becomes the upper bracket t_+

    elif W2(t): # step 7: W1 holds and W2 already holds at t=1

        return t # step 7: t=1 satisfies both rules, return it right away

    else: # step 8: W1 holds but W2 fails, the step is too short, so we fronttrack

        t = 2 * t # step 8a: double the step once

        while W1(t): # step 8b: keep doubling while W1 still holds

            t = 2 * t # grow the step further

        tMinus = t / 2 # step 8c: the previous t satisfied W1, it becomes the lower bracket t_-

        tPlus = t # step 8c: this t breaks W1, it becomes the upper bracket t_+

    t = tMinus # step 9: start the refining from the lower bracket

    while not W2(t): # step 10: refine while W2 is not yet satisfied

        t = (tMinus + tPlus) / 2 # step 10a: bisect the current bracket

        if W1(t): # step 10b: the midpoint still satisfies W1

            tMinus = t # move the lower bracket up to the midpoint

        else: # the midpoint violates W1

            tPlus = t # move the upper bracket down to the midpoint

    t = tMinus # step 11: output t_* = t_-, the lower bracket which always satisfies W1

    # INCOMPLETE CODE ENDS

    if verbose: # print information
        xt = x + t * d # store solution point
        fxt = f.objective(xt) # get its objective
        gradxt = f.gradient(xt) # get its gradient
        print('WolfePowellSearch terminated with t=', t) # print terminatin and step size
        print('Wolfe-Powell: ', fxt, '<=', fx+t*sigma*descent, ' and ', gradxt.T @ d, '>=', rho*descent) # print Wolfe-Powell checks

    return t
