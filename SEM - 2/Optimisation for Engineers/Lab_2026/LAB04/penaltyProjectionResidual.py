# Optimization for Engineers - Dr.Johannes Hild
# Penalty Projection Residual

# Purpose: Provides .residual() and .jacobian() of the least squares mapping y -> 0.5*||y-x||**2 + 0.5*gamma^2*(g(y))**2,
# where x is a point that should be projected into the constraint g(x)=0 with convex g.

# Input Definition:
# g: objective class with methods .objective() and .gradient(), objective
# x: column vector in R**n with g(x) > 0
# gamma: positive value, penalty parameter for constraint.

# Output Definition:
# residual(): column vector in R**(n+1)
# jacobian(): matrix in R**(n+1)xn

# Required files:
# <none>

# Test cases:
# for
# p0 = np.array([[0],[0]], dtype=float)
# myErrorVector.residual(p0) should be [[-1], [0], [1]]
# myErrorVector.jacobian(p0) should be [[1, -1], [1, -1], [1, -1]]

import numpy as np


def matrnr():
    # set your matriculation number here
    matrnr = 23523469
    return matrnr


class penaltyProjectionResidual:

    def __init__(self, g: object, x: np.array, gamma: float):
        if g.objective(x)<=0:
            raise TypeError('x is not outside g(x)<=0!')

        if gamma <= 0: # check for positive gamma
            raise TypeError('range of gamma is wrong!')

        self.g = g # constraint
        self.x = x # point to project into g
        self.gamma = gamma # penalty
        self.N = x.shape[0] # number of dimensions


    def residual(self, y: np.array):
        myResidual = np.zeros((self.N+1,1)) # initialize residual with zero vector
        # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

        myResidual[0:self.N] = y - self.x # building the first n residual entries R[0:n] = y - x, the distance we want to minimize

        myResidual[self.N] = self.gamma * self.g.objective(y) # setting the last entry R[n] = gamma * g(y), the penalty on the constraint violation

        # INCOMPLETE CODE ENDS

        return myResidual

    def jacobian(self, y: np.array):
        myJacobian = np.zeros((self.N+1,self.N)) # initialize residual with zero matrix
        # INCOMPLETE CODE STARTS, DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE YOU WRITE

        myJacobian[0:self.N, 0:self.N] = np.eye(self.N) # filling the top n rows of J with the identity, since d(y-x)/dy = I

        grad_g = self.g.gradient(y) # taking the constraint gradient grad g(y) needed for the last Jacobian row

        myJacobian[self.N, :] = self.gamma * grad_g.T # setting the last row J[n,:] = gamma * grad g(y)^T, since d(gamma*g(y))/dy = gamma * grad g(y)
        
        # INCOMPLETE CODE ENDS

        return myJacobian
