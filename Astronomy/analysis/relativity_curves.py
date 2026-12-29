"""Recompute the dimensionless TOV and null-geodesic plots used in §§4.3–4.4.

Run with Python 3. The sampled curves ship with the atlas so building it
does not depend on a Python interpreter or additional numerical packages.
"""
from math import atan2, cos, exp, log, pi, radians, sin, sqrt
from common import C, G, GM_SUN, OUTPUT, macros

LENGTH = C / sqrt(4 * pi * G * 4e17)  # m
MASS = LENGTH * C**2 / GM_SUN  # solar masses


def rk4(rhs, x, u, v, h):
    """One fourth-order step of a two-variable system."""
    a, b = rhs(x, u, v)
    c, d = rhs(x + h / 2, u + h * a / 2, v + h * b / 2)
    e, f = rhs(x + h / 2, u + h * c / 2, v + h * d / 2)
    g, k = rhs(x + h, u + h * e, v + h * f)
    return x + h, u + h * (a + 2 * c + 2 * e + g) / 6, v + h * (b + 2 * d + 2 * f + k) / 6


def star(s, central, step=0.0005):
    """Integrate to y = 0 with a regular central expansion and interpolate the surface."""
    def rhs(x, q, y):
        density = 1 + y / s
        return (x**2 * density,
                -(density + y) * (q + x**3 * y) / (x * (x - 2 * q)))

    density = 1 + central / s
    x = step
    q = density * x**3 / 3
    y = central - (density + central) * (density / 3 + central) * x**2 / 2
    trace = [(0, central)]
    for i in range(int(2 / step)):
        nx, nq, ny = rk4(rhs, x, q, y, step)
        if ny <= 0:
            frac = y / (y - ny)
            radius = (x + step * frac) * LENGTH / 1000
            mass = (q + frac * (nq - q)) * MASS
            trace.append((radius, 0))
            return radius, mass, trace
        x, q, y = nx, nq, ny
        if i % 50 == 48:
            trace.append((x * LENGTH / 1000, y))
    raise ArithmeticError("TOV surface outside integration interval")


def null_rhs(phi, u, v):
    """Dimensionless inverse radius u = r_g/r, angular distance phi."""
    return v, 3*u**2 - u


DISK_INCLINATION = 81  # degrees from the normal
DISK_INNER, DISK_OUTER = 6, 25  # radii in r_g
PATCH_RADIUS = 12


def disk_markers():
    """Two images of the same patch, at opposite position angles on the screen."""
    inc = radians(DISK_INCLINATION)
    for k, tag in enumerate(('Upper', 'Lower')):
        x, y = (-.6,.8) if k == 0 else (.6,-.8)
        phi = atan2(cos(inc), -y*sin(inc)) + k*pi
        # At fixed phi the inverse radius falls as b increases. At the critical
        # impact parameter the ray is still near the photon sphere at this phi.
        lo, hi = sqrt(27), DISK_OUTER+2
        for _ in range(30):
            b = (lo+hi)/2
            w, v = 0., 1/b
            for _ in range(400):
                _, w, v = rk4(null_rhs, 0, w, v, phi/400)
                if w <= 0:
                    break
            if w > 1/PATCH_RADIUS:
                lo = b
            else:
                hi = b
        if abs(w-1/PATCH_RADIUS) > 1e-7:
            raise ArithmeticError('Disk marker outside bracket')
        yield tag, x*b, y*b


def ray(b, stop):
    """Incoming direction along +x. The angular parameter increases clockwise."""
    phi, u, v = 0, 0, 1 / b
    for i in range(stop):
        phi, u, v = rk4(null_rhs, phi, u, v, 0.001)
        if u <= 0:
            break
        x, y = -cos(phi) / u, sin(phi) / u
        if x >= -11 and (i < 400 and i % 7 == 0 or i % 36 == 0):
            yield x, y
        if u >= 0.501 or x > 11 or y < -8:
            yield x, y
            break


def geometric(start, end, n):
    return (start * exp(i / n * log(end / start)) for i in range(n + 1))


def curves(values):
    for s, label in [(1 / 3, "Soft"), (1, "Stiff")]:
        yield label + "Pressure", star(s, 0.6)[2]
        lo, hi = 0.5, 3.5
        for _ in range(30):
            a, b = (2 * lo + hi) / 3, (lo + 2 * hi) / 3
            if star(s, a)[1] < star(s, b)[1]:
                lo = a
            else:
                hi = b
        peak = (lo + hi) / 2
        radius, mass, _ = star(s, peak)
        values[label+'Radius'] = f'{radius:.4f}'
        values[label+'Peak'] = f'{mass:.4f}'
        values[label+'Max'] = f'{mass:.2f}'
        yield label + "Mass", [star(s, p)[:2] for p in geometric(0.002, peak, 42)]
        yield label + "Tail", [star(s, p)[:2] for p in geometric(peak, 25, 16)]
    yield "Capture", ray(4.3, 6000)
    yield "Critical", ray(sqrt(27), 6650)
    yield "Escape", ray(6.7, 6000)


if __name__ == "__main__":
    lines = ["% !TeX root = ../figures/tikz.tex", "% 由 relativity_curves.py 从径向方程数值积分生成。"]
    radius, mass, _ = star(1/3,.6)
    values = dict(TovStiff=f'{star(1,.6)[0]:.2f}', TovX=f'{1000*radius/LENGTH:.3f}', TovQ=f'{mass/MASS:.3f}',
                  TovL=f'{LENGTH/1000:.2f}', TovScale=f'{MASS:.2f}',
                  TovRadius=f'{radius:.2f}', TovMass=f'{mass:.2f}')
    values.update(DiskTilt=DISK_INCLINATION, DiskInner=DISK_INNER, DiskOuter=DISK_OUTER,
                  DiskPatch=PATCH_RADIUS)
    for tag, x, y in disk_markers():
        values['Disk'+tag] = f'{x:.5f},{y:.5f}'
    for label, data in curves(values):
        points = [f"({x:.4f},{y:.4f})" for x, y in data]
        lines.append(r"\def\astGR" + label + r"{plot[smooth,tension=.55] coordinates {")
        for i in range(0, len(points), 5):
            lines.append("  " + " ".join(points[i:i + 5]))
        lines.append("}}")
    (OUTPUT / "relativity_curves.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    macros("tov-results", values)
