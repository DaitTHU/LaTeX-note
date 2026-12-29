"""Project the SPARC NGC 3198 rotation curve onto an illustrative inclined disk."""

import numpy as np

from common import OUTPUT
from dynamics_data import INTERVAL, TILT, rotation_samples
from vector_view import Plate


def rotation():
    return np.array([(0.0, 0.0)] + [(r, v) for r, v, *_ in rotation_samples('NGC3198')]).T


def projected(x, y, tilt=TILT):
    """Sky coordinates in kpc. Positive velocities recede, relative to systemic."""
    radii, speeds = rotation()
    i = np.deg2rad(tilt)
    r = np.hypot(x, y / np.cos(i))
    fraction = x / np.where(r == 0, 1, r)
    return np.where(r <= radii[-1], np.interp(r, radii, speeds) * np.sin(i) * fraction, np.nan)


def colour(v):
    # Interpolate the map and its scale in the same diverging palette.
    palette = [
        (19, 34, 89),
        (30, 79, 162),
        (41, 137, 197),
        (107, 191, 219),
        (185, 228, 235),
        (248, 246, 234),
        (252, 216, 155),
        (248, 161, 90),
        (230, 94, 58),
        (180, 44, 46),
        (110, 21, 55),
    ]
    levels = np.arange(-5, 6) * INTERVAL
    return np.stack([np.interp(v, levels, channel) for channel in zip(*palette)], axis=-1)


def isovelocities(radii, vmax):
    """Radius and azimuth along each positive-velocity contour in the upper half."""
    for v in np.arange(INTERVAL, vmax.max(), INTERVAL):
        # Each contour meets the major axis once in this rotation curve.
        crossing = np.flatnonzero(np.diff(vmax >= v))
        if len(crossing) != 1:
            raise ValueError('Expected a single crossing of the projected speed')
        k = crossing[0]
        start = np.interp(v, vmax[k : k + 2], radii[k : k + 2])
        r = np.r_[start + (radii[k + 1] - start) * np.linspace(0, 1, 17) ** 2, radii[k + 2 :]]
        angle = np.arccos(np.clip(v / np.interp(r, radii, vmax), 0, 1))
        yield v, r, angle


def render():
    radii, speeds = rotation()
    i = np.deg2rad(TILT)
    vmax = speeds * np.sin(i)
    scale = 600 / radii[-1]
    height = 600 * np.cos(i)
    plate = Plate(1200, round(2 * height) + 60)

    def sky(r, angle):
        return 600 + scale * r * np.cos(angle), 60 + height + scale * r * np.cos(i) * np.sin(angle)

    # Ring vertices coincide with the observed radii, including each kink.
    theta = np.linspace(0, 2 * np.pi, 161)
    theta[-1] = 0  # identical seam vertices even after coordinate quantization
    plate.mesh(*sky(radii[:, None], theta), colour(vmax[:, None] * np.cos(theta)))
    plate.line([600, 600], [60, 60 + 2 * height], (116, 114, 113), 2.4)
    for v, r, angle in isovelocities(radii, vmax):
        for sign in (-1, 1):
            x, y = sky(r, angle if sign > 0 else np.pi - angle)
            ink = 0.41 * colour(sign * v) + 0.59 * np.array([27, 36, 57])
            plate.line(np.r_[x[::-1], x[1:]], np.r_[y[::-1], 2 * (60 + height) - y[1:]], ink, 2.4)

    plate.mesh(np.linspace(0, 1200, 11), np.array([[0], [60]]), colour(np.arange(-5, 6) * INTERVAL))
    plate.save(OUTPUT / 'velocity-field.pdf')


if __name__ == '__main__':
    render()
