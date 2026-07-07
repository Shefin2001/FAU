# Optimization for Engineers - Dr.Johannes Hild
# Programming Homework Check Script
# Do not change this file

print('Welcome to Optimization for Engineers.\n')
print('If this script fails, then your programming homework is not working correctly.')

import numpy as np
import bananaValleyObjective as BO
import multidimensionalObjective as MO
import trustRegionSolver as TRS
import trustRegionDescent as TRD

A = np.array([[2,1],[1,1]], dtype=float)
b = np.array([[3],[2]], dtype=float)
x0 = np.array([[2],[2]], dtype=float)
delta = 100
y,bound = TRS.trustRegionSolver(A,b,x0,delta,1)
xs = np.array([[1],[1]], dtype=float)
if np.linalg.norm(y-xs)<1.0e-3 and not bound:
    print('Check 01 okay')
else:
    raise Exception('Your trustRegionSolver does not return the correct Newton point and the correct boundary bool.')

A = np.array([[0.2,0.1],[0.1,0.1]], dtype=float)
b = np.array([[3],[2]], dtype=float)
x0 = np.array([[2],[2]], dtype=float)
delta = 16
y,bound = TRS.trustRegionSolver(A,b,x0,delta,1)
xs = np.array([[-8],[-8]], dtype=float)
if np.linalg.norm(y-xs)<1.0e-3 and not bound:
    print('Check 02 okay')
else:
    raise Exception('Your trustRegionSolver does not return the correct boundary intersection point and the correct boundary bool.')

A = np.array([[0.2,0.1],[0.1,0.1]], dtype=float)
b = np.array([[3],[2]], dtype=float)
x0 = np.array([[2],[2]], dtype=float)
delta = 4
y,bound = TRS.trustRegionSolver(A,b,x0,delta,1)
xs = np.array([[-1.3282],[-0.2188]], dtype=float)
if np.linalg.norm(y-xs)<1.0e-3 and bound:
    print('Check 03 okay')
else:
    raise Exception('Your trustRegionSolver does not return the correct boundary Cauchy point and the correct boundary bool.')

A = np.array([[0.2,0.1],[0.1,-0.1]], dtype=float)
b = np.array([[3],[2]], dtype=float)
x0 = np.array([[2],[2]], dtype=float)
delta = 20
y,bound = TRS.trustRegionSolver(A,b,x0,delta,1)
xs = np.array([[-13],[-8]], dtype=float)
if np.linalg.norm(y-xs)<1.0e-3 and not bound:
    print('Check 04 okay')
else:
    raise Exception('Your trustRegionSolver does not return the correct interior Cauchy point and the correct boundary bool.')

A = np.array([[133,-161],[-161,200]], dtype=float)
b = np.array([[-0.483],[-0.878]], dtype=float)
x0 = np.array([[0.158],[0.403]], dtype=float)
delta = 0.25
y,bound = TRS.trustRegionSolver(A,b,x0,delta,1)
xs = np.array([[0.3492],[0.5640]], dtype=float)
if np.linalg.norm(y-xs)<1.0e-3 and bound:
    print('Check 05 okay')
else:
    raise Exception('Your trustRegionSolver does not return the correct intersection point and the correct boundary bool.')


myObjective = MO.multidimensionalObjective()
x0 = np.array([[1], [1], [1], [1], [1], [1], [1], [1]])
delta0 = 1.0e-3
eps = 1.0e-3
xmin = TRD.trustRegionDescent(myObjective, x0, delta0, eps, 1)
xe = np.array([[1.02614], [0], [0], [0], [0], [0], [0], [0]])
if np.linalg.norm(xmin - xe) < 1.0e-2:
    print('Check 06 okay')
else:
    raise Exception('Your trustRegionDescent does not work for the 8-dimensional test function')

myObjective = BO.bananaValleyObjective()
x0 = np.array([[0], [0]])
delta0 = np.linalg.norm(myObjective.gradient(x0))
eps = 1.0e-3
xmin = TRD.trustRegionDescent(myObjective, x0, delta0, eps, 1)
xe = np.array([[1], [1]])

if np.linalg.norm(xmin - xe) < 1.0e-2:
    print('Check 07 okay')
else:
    raise Exception('Your trustRegionDescent does not work for the banana valley objective')

if TRS.matrnr() == 0:
    raise Exception('Please set your matriculation number in trustRegionSolver.py!')
elif TRD.matrnr() == 0:
    raise Exception('Please set your matriculation number in trustRegionDescent.py!')
else:
    print('Check completed. DO NOT FORGET TO WRITE A COMMENT FOR EACH LINE OF CODE YOU WRITE.')

print('\nWe finished now trust region descent, which is a q-superlinear descent algorithm, that converges globally for unconstrained problems and also works for kinked objectives.')
print('It does require Hessian information and a linear system solver like CG, but improved versions can approximate the Hessian.')