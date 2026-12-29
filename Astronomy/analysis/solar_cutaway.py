"""Orthographic solar section. Radii in solar radii, texture scales enlarged."""

import numpy as np

from vector_view import Plate

R_BASE = 0.713  # helioseismic convection boundary, see text (Basu & Antia 1997)
TILT, WEST, EAST = np.deg2rad((14, -20, 68))


def section(x, y):
    """For rays inside the solar limb, locate the cut faces in polar coordinates."""
    # Wedge longitude is measured from the near meridian, about the tilted y axis.
    s, c = np.sin(TILT), np.cos(TILT)
    z = np.sqrt(np.maximum(0.0, 1 - x * x - y * y))
    lon = np.arctan2(x, c * z - s * y)
    inside = (lon > WEST) & (lon < EAST)
    edge = np.where(x > 0, EAST, WEST)
    u = x / np.sin(edge)
    v = (y + s * u * np.cos(edge)) / c
    # At the lower cusp the line of sight can miss both faces (radius > 1).
    return inside, np.hypot(u, v), np.arctan2(v, u)


def noise(x, y, scale, rng):
    """Smooth interpolation of independent values on a square grid."""

    def weights(t):
        a = scale * t
        i = np.floor(a).astype(int)
        f = a - i
        return i - i.min(), f * f * (3 - 2 * f)

    i, u = weights(x)
    j, v = weights(y)
    a = rng.standard_normal((i.max() + 2, j.max() + 2))
    lo = a[i, j] * (1 - u) + a[i + 1, j] * u
    hi = a[i, j + 1] * (1 - u) + a[i + 1, j + 1] * u
    return lo * (1 - v) + hi * v


def granules(x, y, rng):
    """Dark intergranular lanes along the borders of jittered cells."""
    # Map projected points to an equal-area chart before drawing the cells.
    mu = np.sqrt(np.maximum(0.0, 1 - x * x - y * y))
    u, v = (a * np.sqrt(2 / (1 + mu)) for a in (x, y))
    k = 54
    i, j = (a * k + 0.15 * noise(u, v, k * 2, rng) for a in (u, v))
    ix, iy = np.floor(i).astype(int), np.floor(j).astype(int)
    dx, dy = rng.uniform(0.08, 0.92, (2, 3 * k, 3 * k))
    first = second = 9.0
    for m in (-1, 0, 1):
        for n in (-1, 0, 1):
            a, b = ix + m, iy + n
            dist = (i - a - dx[a, b]) ** 2 + (j - b - dy[a, b]) ** 2
            second = np.minimum(second, np.maximum(first, dist))
            first = np.minimum(first, dist)
    lanes = np.exp(-7 * (second - first))
    background = (
        0.044 * noise(u, v, 7, rng) + 0.056 * noise(u, v, 24, rng) + 0.048 * noise(u, v, 108, rng)
    )
    # A few spots help separate the rounded photosphere from the section.
    spots = 0.0
    for cx, cy, r in [
        (-0.51, -0.53, 0.035),
        (-0.448, -0.545, 0.020),
        (-0.433, -0.51, 0.013),
        (-0.63, -0.51, 0.014),
        (-0.66, -0.485, 0.010),
        (-0.66, 0.154, 0.016),
    ]:
        d = np.hypot(u - cx, v - cy) / r + 0.94 * background
        spots += 0.66 * np.exp(-(d**4)) + 0.32 * np.exp(-0.16 * d**4)
    return 0.14 + 0.66 * mu + background - 0.23 * lanes - spots


def interior(r, a, east, rng):
    """The colour gradient is schematic, not a temperature calibration."""
    x, y = r * np.cos(a), r * np.sin(a)
    grain = (
        0.5 * noise(x, y, 15, rng)
        + 0.34 * noise(x, y, 37, rng)
        + 0.24 * noise(x, y, 85, rng)
        + 0.18 * noise(x, y, 209, rng)
    )
    core = 0.66 + 0.53 * np.exp(-((r / 0.33) ** 2)) - 0.26 * r + 0.04 * grain
    # The broad bright plumes split into finer cells toward the surface.
    h = (r - R_BASE) / (1 - R_BASE)
    phase = 21 * a + 0.94 * noise(x, y, 5, rng) + 0.62 * grain
    down = np.exp(-3 * (1 - np.cos(phase)))
    convection = (
        0.50
        - 0.17 * h
        + 0.16 * grain
        - 0.36 * down
        + 0.09 * np.cos(2.9 * phase + 4 * grain) * np.clip(1.8 * h, 0.0, 1.0)
    )
    value = np.where(h < 0, core, convection)
    value -= np.where(east, 0.0, 0.19) * np.clip(4 * r, 0, 1)
    value += 0.17 * np.exp(-((r - R_BASE) ** 2) / 0.006**2)
    value += 0.54 * np.exp(-((r - 1) ** 2) / 0.016**2)
    return value


def palette(value):
    levels = [-0.25, 0, 0.22, 0.48, 0.67, 0.86, 1.09]
    colours = [
        (61, 7, 16),
        (136, 23, 10),
        (204, 50, 7),
        (250, 119, 12),
        (255, 180, 37),
        (255, 225, 107),
        (255, 255, 231),
    ]
    return np.stack([np.interp(value, levels, plane) for plane in zip(*colours)], axis=-1)


def render():
    from common import OUTPUT

    plate = Plate(1200, 1200)
    rng = np.random.default_rng(322)
    s, c = np.sin(TILT), np.cos(TILT)

    # The visible part of each uncut meridian runs from z = 0 to the north pole.
    # Allocate more meridians to the face-on photosphere than to the
    # foreshortened cap behind the north pole.
    lon = np.linspace(EAST, 2 * np.pi + WEST, 801)
    area = np.cumsum(0.12 + np.maximum(np.cos(lon), 0))
    lon = np.interp(np.linspace(area[0], area[-1], 347), area, lon)
    horizon = np.arctan2(-c * np.cos(lon), s)
    lat = horizon + (np.pi / 2 - horizon) * np.linspace(0, 1, 267)[:, None]
    x = np.cos(lat) * np.sin(lon)
    y = c * np.sin(lat) - s * np.cos(lat) * np.cos(lon)
    plate.mesh(600 * (1 + x), 600 * (1 + y), palette(granules(x, y, rng)))

    # Sample the two exposed half-disks separately to keep the projected
    # fold, the convection boundary and the bright outer rim sharp.
    radius = np.unique(
        np.r_[
            np.linspace(0, R_BASE - 0.02, 26),
            R_BASE + np.array([-0.012, -0.006, 0, 0.006, 0.012]),
            np.linspace(R_BASE + 0.02, 1, 42),
        ]
    )[:, None]
    for edge, n in ((WEST, 150), (EAST, 238)):
        theta = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
        u, v = radius * np.cos(theta), radius * np.sin(theta)
        value = interior(radius, theta, edge == EAST, rng)
        plate.mesh(
            600 * (1 + np.sin(edge) * u), 600 * (1 + c * v - s * u * np.cos(edge)), palette(value)
        )
    plate.save(OUTPUT / 'solar-cutaway.pdf')


if __name__ == '__main__':
    render()
