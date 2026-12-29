"""Local shape comparison for background galaxies around a cluster.

Keep the same centres in the two views and remove the common isotropic
factor 1/(1-kappa). There is no global lens model or position remapping.
"""

import numpy as np
from PIL import Image

from common import OUTPUT, macros

SHEAR = 0.20


def source_offsets(dx, dy, phi, g):
    """Map local image offsets to the source in a radial/tangential frame."""
    c, s = np.cos(phi), np.sin(phi)
    radial = (c * dx + s * dy) * (1 + g)
    tangent = (-s * dx + c * dy) * (1 - g)
    return c * radial - s * tangent, s * radial + c * tangent


def catalogue():
    """One synthetic field. Angle increases counterclockwise from screen right."""
    rng = np.random.default_rng(522)
    galaxies = []
    for i in range(105):
        # Leave room around the cluster centre. Fainter galaxies can be closer.
        scale = rng.uniform(0.035, 0.053) if i < 50 else rng.uniform(0.013, 0.026)
        for _ in range(500):
            x, y = rng.uniform(-1 + 2.4 * scale, 1 - 2.4 * scale, 2)
            if np.hypot(x, y) < 0.20 + scale:
                continue
            if all(
                (a - x) ** 2 + (b - y) ** 2 > (2.24 * (scale + r)) ** 2 for a, b, r, *_ in galaxies
            ):
                break
        else:
            raise ValueError('Could not separate galaxy centres')
        angle = rng.uniform(0, np.pi)
        ratio = rng.uniform(0.38, 0.95)
        colour = rng.choice(['gold', 'blue', 'white'], p=[0.33, 0.49, 0.18])
        flux = rng.uniform(0.62, 1.36) * (1 if i < 50 else 0.48)
        galaxies.append((x, y, scale, angle, ratio, colour, flux))
    return galaxies


def tangential_count(galaxies, g):
    """Count model ellipses whose projected width is larger along the tangent."""
    count = 0
    for x, y, _, angle, q, *_ in galaxies:
        theta = angle - np.arctan2(y, x)
        c, s = np.cos(theta), np.sin(theta)
        # Half-widths in units of the unsheared semimajor axis.
        radial = np.hypot(c, q * s) / (1 + g)
        tangent = np.hypot(s, q * c) / (1 - g)
        if tangent > radial:
            count += 1
    return count


def field(galaxies, g, n=880):
    rng = np.random.default_rng(719)
    grid = (np.arange(n) + 0.5) * 2 / n - 1
    light = np.zeros((n, n, 3))
    colours = {'gold': (1.0, 0.58, 0.24), 'blue': (0.24, 0.58, 1.0), 'white': (0.82, 0.90, 1.0)}
    for x, y, scale, angle, ratio, colour, flux in galaxies:
        # Evaluate the same surface brightness profile at inverse-mapped points.
        u, v = (grid - x) / scale, (-grid - y) / scale
        rows, cols = np.ix_(abs(v) < 6, abs(u) < 6)
        dx, dy = source_offsets(u[cols], v[rows], np.arctan2(y, x), g)
        a, b = np.cos(angle), np.sin(angle)
        major, minor = a * dx + b * dy, (-b * dx + a * dy) / ratio
        rho = np.hypot(major, minor)
        disk = 1.75 * np.exp(-1.53 * rho)
        if colour == 'blue':
            pitch = rng.uniform(1.9, 3.7) * rng.choice([-1, 1])
            spiral = np.arctan2(minor, major) - pitch * np.log(rho + 0.24) + rng.uniform(0, np.pi)
            arms = np.exp(-((np.sin(spiral) / 0.41) ** 2))
            # The same knots must appear in both views, so interpolate in source coordinates.
            knots = rng.normal(size=(192, 192))
            u, v = 10 * dx + 96, 10 * dy + 96
            i, j = u.astype(int), v.astype(int)
            du, dv = u - i, v - j
            patch = (1 - dv) * ((1 - du) * knots[j, i] + du * knots[j, i + 1]) + dv * (
                (1 - du) * knots[j + 1, i] + du * knots[j + 1, i + 1]
            )
            disk *= 0.42 + 1.2 * arms * np.exp(0.66 * patch)
        core = 2.7 * np.exp(-5.7 * rho)
        light[rows, cols] += flux * (
            disk[..., None] * colours[colour] + core[..., None] * [1.0, 0.87, 0.67]
        )
    sky = np.array([4, 10, 22])
    return np.uint8(sky + (255 - sky) * (1 - np.exp(-1.7 * light**0.77)) + 0.5)


if __name__ == '__main__':
    galaxies = catalogue()
    image = np.concatenate([field(galaxies, g) for g in (0, SHEAR)], axis=1)
    Image.fromarray(image).save(OUTPUT / 'shear-field.png')
    macros(
        'shear-field',
        {
            'ShearInput': f'{SHEAR:.2f}',
            'ShearTotal': len(galaxies),
            'ShearBefore': tangential_count(galaxies, 0),
            'ShearAfter': tangential_count(galaxies, SHEAR),
        },
    )
