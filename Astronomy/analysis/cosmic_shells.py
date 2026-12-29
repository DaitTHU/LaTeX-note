"""Cutaway views of the last-scattering layer and a local acoustic front.

Lengths are fractions of each panel's own outer shell radius. The slanted
plane passes through the centre. Thickness and texture are illustrative.
"""

import numpy as np

from common import OUTPUT
from vector_view import Plate, circle

FORESHORTENING = 0.56
EARLIER = 0.50


def section(x, y):
    """Radius and line-of-sight coordinate of the point in the section plane."""
    u = 0.8 * x + 0.6 * y
    v = 0.8 * y - 0.6 * x
    across = u / FORESHORTENING
    z = -np.sqrt(1 - FORESHORTENING**2) * across
    return np.hypot(across, v), z


def texture(rng, x, y):
    """Correlated fluctuations, only used to show the curvature of a shell."""

    def field(scale):
        a, b = (v * scale for v in (x, y))
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        s, t = a - i, b - j
        i -= i.min()
        j -= j.min()
        grid = rng.standard_normal((j.max() + 2, i.max() + 2))
        return (1 - t) * ((1 - s) * grid[j, i] + s * grid[j, i + 1]) + t * (
            (1 - s) * grid[j + 1, i] + s * grid[j + 1, i + 1]
        )

    return sum(
        w * field(k)
        for w, k in [(0.20, 7), (0.22, 16), (0.30, 32), (0.30, 59), (0.26, 113), (0.21, 251)]
    )


def shell(x, y, acoustic, rng):
    """Render the remaining hemisphere and the bright annular section through it."""
    rho = np.hypot(x, y)
    radius, plane = section(x, y)
    mu = np.sqrt(np.maximum(0, 1 - rho**2))
    # Sample a locally equal-area map of the sphere to compress texture near the limb.
    factor = np.sqrt(2 / (1 + mu))
    grain = texture(rng, x * factor, y * factor)
    fine = rng.standard_normal(rho.shape)
    light = np.clip(0.64 + 0.50 * y + 0.37 * mu, 0, 1)
    limb = np.exp(-(((rho - 1) / 0.025) ** 2))
    front = np.clip(plane / 0.25, 0, 1)
    outer = np.clip((radius - 0.925) * 8, 0, 1)
    occ = np.clip(-plane / 0.25, 0, 1) * outer
    near = front * outer
    diffuse = np.exp(-(((radius - 1) / 0.065) ** 2))
    stripe = np.exp(-(((radius - 1) / 0.026) ** 2))
    # Compress the transition near the section. The near and far surfaces have
    # different contrast so that the opening is visible even at textbook scale.
    fade = np.clip((1.025 - rho) / 0.055, 0, 1)
    weight = 0.06 + 0.20 * (1 - mu) + 0.03 * grain
    weight += near * (0.50 + 0.33 * (1 - light) + 0.165 * grain + 0.021 * fine)
    weight += 0.20 * limb
    weight *= fade * (1 - occ)
    weight *= 1 - 0.79 * diffuse
    weight += diffuse * (0.50 + 0.055 * grain) + 0.48 * stripe
    weight += 0.032 * fine * np.maximum(weight, 0)
    if acoustic:
        palette = [
            (255, 255, 255),
            (227, 248, 246),
            (120, 220, 209),
            (28, 181, 168),
            (10, 126, 137),
            (14, 74, 108),
            (12, 42, 80),
        ]
    else:
        palette = [
            (255, 255, 255),
            (232, 245, 255),
            (143, 211, 251),
            (51, 158, 229),
            (32, 99, 183),
            (30, 53, 130),
            (19, 31, 89),
        ]
    levels = [0, 0.18, 0.42, 0.64, 0.86, 1.08, 1.29]
    picture = np.stack([np.interp(weight, levels, c) for c in zip(*palette)], axis=-1)
    glint = 0.55 * np.exp(-(((radius - 0.946) / 0.010) ** 2))
    glint += 0.18 * np.exp(-(((radius - 1.047) / 0.012) ** 2))
    picture += (255 - picture) * glint[..., None]
    return picture


def view(plate, acoustic):
    # Follow the ellipses of the section plane. Refine the mesh across
    # the narrow illuminated rims while leaving the open interior sparse.
    rng = np.random.default_rng(143 if not acoustic else 145)
    c, s = circle(304)
    rim = np.linspace(0.87, 1.09, 22)
    interior = np.linspace(0, 0.85, 21)
    if acoustic:
        interior = np.r_[np.linspace(0, 0.245, 24), np.linspace(0.25, 0.85, 46), EARLIER * rim]
    radii = np.r_[interior, rim, np.linspace(1.11, 1.85, 62)]
    # Follow the spherical limb too, so its fade does not show radial spikes.
    limb = 1 / np.hypot(FORESHORTENING * c, s)
    bands = [np.broadcast_to(radii[:, None], (len(radii), len(c))), limb, limb * 0.975, limb * 1.025]
    if acoustic:
        bands.extend([EARLIER * limb, EARLIER * limb * 0.975, EARLIER * limb * 1.025])
    radius = np.sort(np.vstack(bands), axis=0)
    u, v = radius * FORESHORTENING * c, radius * s
    x, y = 0.8 * u - 0.6 * v, 0.6 * u + 0.8 * v
    picture = shell(x, y, acoustic, rng)
    if acoustic:
        inner = shell(x / EARLIER, y / EARLIER, True, rng)
        picture *= 0.55 + 0.45 * (inner / 255)
        rho = np.hypot(x, y)
        clumps = texture(rng, 6 * x, 6 * y)
        cloud = 3.2 * np.exp(-rho / 0.069 + 0.50 * clumps)
        picture = [16, 41, 82] + (picture - [16, 41, 82]) * np.exp(-cloud[..., None])
    picture[:, -1] = picture[:, 0]
    # The mesh extends beyond the limb. Keep each half in its own panel.
    left = 800 if acoustic else 0
    plate.mesh(left + 400 + x * 800 / 2.28, 400 + y * 800 / 2.28, picture, clip=(left, 0, 800, 800))


if __name__ == '__main__':
    plate = Plate(1600, 800)
    view(plate, False)
    view(plate, True)
    plate.save(OUTPUT / 'cosmic-shells.pdf')
