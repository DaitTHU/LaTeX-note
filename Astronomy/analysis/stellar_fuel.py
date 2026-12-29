"""One solar mass: photospheres on a compressed radius scale and magnified interiors.

Only the outer radii are derived from MIST. Burning layers are schematic.
"""

import numpy as np

from common import OUTPUT
from stellar_tracks import fuel_stages, tracks
from vector_view import Plate, circle

WIDTH = 480
BLUE = (42, 132, 201)
GOLD = (249, 190, 67)
VIOLET = (132, 97, 186)


def noise(rng, x, y, cells):
    """Smooth random field, one cell per 1/cells of a stellar radius."""
    field = np.pad(rng.standard_normal((148, 148)), ((0, 1), (0, 1)), mode='wrap')
    i, j = (x * cells + 74) % 148, (y * cells + 74) % 148
    a, b = i.astype(int), j.astype(int)
    u, v = i - a, j - b
    return (1 - v) * ((1 - u) * field[b, a] + u * field[b, a + 1]) + v * (
        (1 - u) * field[b + 1, a] + u * field[b + 1, a + 1]
    )


def surfaces(plate, radii, rng):
    # All five radii use the same sixth-root compression, including the remnant.
    colours = [(255, 212, 125), (255, 111, 50), (255, 172, 77), (255, 83, 35), (161, 217, 255)]
    plate.mesh([0, 2400], [[508], [892]], (5, 13, 29))
    for k, (size, colour) in enumerate(zip(radii, colours)):
        radius = 0.316 * (size / max(radii)) ** (1 / 6)
        # Separate the photosphere from the halo at the limb.
        n = (30, 57, 33, 61, 24)[k]
        c, s = circle(3 * n)
        r = np.r_[np.linspace(0, 1, n), np.linspace(1.008, 0.49 / radius, 60 if k in (3, 4) else 18)][
            :, None
        ]
        a, b = r * c, r * s
        mu = np.sqrt(np.maximum(0, 1 - r * r))
        f = np.arccos(mu) / np.maximum(r, 1e-6)
        u, v = a * f, b * f
        granules = sum(
            w * noise(rng, u, v, n)
            for w, n in ((0.45, 5), (0.39, 13), (0.50, 31), (0.51, 75), (0.35, 145))
        )
        layer = np.full((*a.shape, 3), (5.0, 13.0, 29.0))
        tint = np.array(colour)
        halo = np.exp(-np.maximum(0, r - 1) * 5.2) + 0.24 * np.exp(-1.1 * r)
        layer += halo[..., None] * tint * (0.48 if k != 4 else 0.98)
        if k in (3, 4):
            # Filamentary outflow and the much fainter detached envelope.
            a, b = a * radius / 0.37, b * radius / 0.37
            clouds = sum(
                w * noise(rng, a, b, n) for w, n in ((0.53, 5), (0.38, 16), (0.3, 39), (0.22, 90))
            )
            rho = np.hypot(a, b) + 0.05 * clouds
            shell = np.exp(-(((rho - 0.83) / 0.22) ** 2)) * (0.52 + 0.48 * np.sin(48 * rho))
            layer += (shell * np.exp(clouds))[..., None] * ([84, 42, 14] if k == 3 else [5, 18, 29])
        intensity = (0.42 + 0.67 * mu**0.63) * np.exp(granules * (0.18 if k != 4 else 0.03))
        # Light and dark regions on the giant photospheres.
        if k in (1, 3):
            intensity *= np.exp(0.21 * noise(rng, u, v, 3))
        surface = intensity[..., None] * tint + np.maximum(0, intensity[..., None] - 1) * [0, 95, 65]
        # Fade the far halo smoothly into the sky at the edge of its cell.
        fade = np.clip((0.49 - radius * r) / 0.075, 0, 1)
        layer = [5, 13, 29] + (layer - [5, 13, 29]) * fade[..., None]
        layer[:n] = surface[:n]
        plate.mesh(
            WIDTH * (k + 0.5 + radius * r * c),
            700 + WIDTH * radius * r * s,
            layer,
            clip=(0, 508, 2400, 384),
        )


def interior(plate, k, rng):
    # Rotate the oblique section into the figure plane.
    def draw(u, v, rgb):
        x = 0.8 * (u + 0.09) - 0.6 * v
        y = 0.6 * (u + 0.09) + 0.8 * v
        plate.mesh(WIDTH * (k + 0.5 + 0.328 * x), 178 + 0.328 * WIDTH * y, rgb)

    c, s = circle(96)
    r = np.sin(np.linspace(0, np.pi / 2, 24))[:, None]
    u, v = r * c, r * s
    shade = (
        0.47
        + 0.55 * np.sqrt(np.maximum(0, 1 - r * r))
        + 0.26 * (0.6 * u + 0.8 * v)
        - 0.09 * (0.8 * u - 0.6 * v)
    )
    # Only the far half of the hemisphere surrounds an exposed cut.
    if k != 4:
        u, v, shade = (a[:, c <= 1e-12] for a in (u, v, shade))
    draw(u, v, shade[..., None] * np.array(VIOLET if k == 4 else BLUE))
    if k == 4:
        return
    rings = ((0.36,), (0.69,), (0.69, 0.31), (0.73, 0.39))[k]
    samples = [np.linspace(0, 1, 18)] + [np.linspace(r - 0.08, r + 0.08, 13) for r in rings]
    cut = np.unique(np.concatenate(samples))[:, None]
    u, v = 0.78 * cut * c, cut * s
    grain = noise(rng, u, v, 77)
    face = (1.07 + 0.16 * v - 0.18 * u - 0.12 * cut**3 + 0.022 * grain)[..., None] * BLUE
    if k > 0:
        helium = 0.69 if k != 3 else 0.73
        face = np.where(
            (cut < helium)[..., None], (1.06 - 0.17 * u + 0.022 * grain)[..., None] * GOLD, face
        )
    if k == 3:
        face = np.where(
            (cut < 0.39)[..., None], (1.03 + 0.33 * v + 0.03 * grain)[..., None] * VIOLET, face
        )
    # A central burning region or shell(s). The glow denotes nuclear reactions,
    # not the local temperature or an optical view of the stellar interior.
    for radius in rings:
        central = k == 0 or (k == 2 and radius < 0.4)
        d = cut - radius + 0.006 * grain
        if central:
            d = np.maximum(d, 0)
        strength = np.exp(-((d / 0.067) ** 2))
        edge = np.exp(-((d / 0.027) ** 2))
        face = face * (1 - 0.94 * strength[..., None]) + strength[..., None] * [222, 19, 6]
        face += edge[..., None] * [65, 78, 11]
        if central:
            face += (np.maximum(0, 1 - cut / radius) ** 0.8)[..., None] * [0, 141, 97]
    draw(u, v, face)


if __name__ == '__main__':
    rng = np.random.default_rng(1409)
    plate = Plate(2400, 892)
    surfaces(plate, list(fuel_stages(tracks()[1])), rng)
    for k in range(5):
        interior(plate, k, rng)
    plate.save(OUTPUT / 'stellar-fuel.pdf')
