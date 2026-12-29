"""Zero-velocity boundaries for the restricted circular three-body example."""
from math import cos, hypot, pi, sin

from common import macros

NU = .1
LEVELS = {'Closed': 3.72, 'Open': 3.56}
WINDOW = (.39, .79, -.12, .12)  # identical detail windows, in units of separation


def twice_u(x, y):
    """Twice the dimensionless rotating-frame potential, excluding the primaries."""
    return (x*x+y*y + 2*(1-NU)/((x+NU)**2+y*y)**.5
            + 2*NU/((x-1+NU)**2+y*y)**.5)


def bisect(f, a, b):
    left = f(a)
    if left*f(b) > 0:
        raise ValueError('Root not bracketed')
    for _ in range(48):
        mid = (a+b)/2
        if left*f(mid) > 0:
            a = mid
        else:
            b = mid
    return (a+b)/2


def collinear():
    """Solve U_x = 0 along the line of centres, in L1, L2, L3 order."""
    def slope(x):
        return x-(1-NU)*(x+NU)/abs(x+NU)**3-NU*(x-1+NU)/abs(x-1+NU)**3

    return tuple(bisect(slope, lo, hi) for lo,hi in ((.1,.8),(1.,1.8),(-1.8,-.2)))


def boundaries(level):
    # Primaries at x=-0.1, +0.9. The outer component is star-shaped about O.
    def residual(x,y):
        return twice_u(x,y)-level

    outer = []
    for i in range(100):
        u,v = cos(2*pi*i/100), sin(2*pi*i/100)
        r = bisect(lambda t: residual(t*u,t*v), 1.29, 2)
        outer.append((r*u,r*v))
    yield outer

    # At fixed x the inner boundary lies below the minimum of 2U as y increases.
    # The neck opens between the two specified Jacobi levels.
    def axis(x):
        return residual(x,0)
    left, right = bisect(axis,-.9,-.2), bisect(axis,1,1.21)
    first = collinear()[0]
    if axis(first) < 0:
        intervals = [(left,bisect(axis,.1,first)),(bisect(axis,first,.89),right)]
    else:
        intervals = [(left,right)]
    for a,b in intervals:
        points = [(a,0)]
        for i in range(1,80):
            x = (a+b-(b-a)*cos(pi*i/80))/2
            minimum = bisect(lambda y: 1-(1-NU)/hypot(x+NU,y)**3-NU/hypot(x-1+NU,y)**3, 0,2)
            points.append((x,bisect(lambda y: residual(x,y),0,minimum)))
        yield points+[(b,0)]+[(x,-y) for x,y in points[:0:-1]]


if __name__ == '__main__':
    first, second, third = collinear()
    left, right, bottom, top = WINDOW
    values = dict(LagrangeFirst=f'{first:.6f}', LagrangeSecond=f'{second:.6f}',
                  LagrangeThird=f'{third:.6f}', JacobiCritical=f'{twice_u(first,0):.3f}',
                  LagrangeWindow=f'({left},{bottom}) rectangle ({right},{top})',
                  LagrangeOffset=f'{(first-left)/(right-left)-.5:.6f}')
    for name,level in LEVELS.items():
        values['Jacobi'+name] = level
        for i,points in enumerate(boundaries(level)):
            values['Lobe'+name+'ABC'[i]] = ' '.join(f'({x:.5f},{y:.5f})' for x,y in points)
    macros('gravity',values)
