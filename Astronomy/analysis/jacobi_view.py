"""Equal-scale details of the opening at L1, with one shared dimensionless speed scale."""

import numpy as np

from common import OUTPUT
from gravity import LEVELS, WINDOW, bisect, collinear, twice_u
from vector_view import Plate


def colours(speed):
    palette = [
        (235, 251, 248),
        (162, 231, 218),
        (72, 192, 185),
        (39, 141, 166),
        (43, 87, 143),
        (29, 44, 99),
    ]
    ticks = np.linspace(0, 1, len(palette))
    return np.stack([np.interp(speed, ticks, c) for c in zip(*palette)], axis=-1)


def contours(level):
    """Upper half of 2U = level, clipped to the detail window."""
    left, right, _, top = WINDOW
    neck = collinear()[0]

    def axis(x):
        return twice_u(x, 0) - level

    if axis(neck) < 0:
        intervals = []
        if axis(left) > 0:
            intervals.append((left, bisect(axis, left, neck)))
        if axis(right) > 0:
            intervals.append((bisect(axis, neck, right), right))
    else:
        intervals = [(left, right)]
    for a, b in intervals:
        # Resolve vertical tangents at intersections with the line of centres.
        x = (a + b - (b - a) * np.cos(np.linspace(0, np.pi, 121))) / 2
        # Insert exact crossings with the top/bottom edges before sampling.
        edge = twice_u(x, top) - level
        crossings = [
            bisect(lambda t: twice_u(t, top) - level, x[i], x[i + 1])
            for i in np.flatnonzero(np.diff(edge >= 0))
        ]
        x = np.unique(np.r_[x, crossings])
        lo, hi = np.zeros_like(x), np.full_like(x, top)
        for _ in range(30):
            y = (lo + hi) / 2
            inside = twice_u(x, y) >= level
            lo, hi = np.where(inside, y, lo), np.where(inside, hi, y)
        yield x, lo


def render():
    left, right, _, top = WINDOW
    scale = 1000 / (right - left)
    plate = Plate(2000, 650)
    plate.mesh([0, 2000], [[50], [650]], (236, 232, 244))
    for j, level in enumerate(LEVELS.values()):

        def screen(x, panel=j):
            return 1000 * panel + (x - left) * scale

        for x, height in contours(level):
            y = height * np.sin(np.linspace(-np.pi / 2, np.pi / 2, 41))[:, None]
            speed = np.sqrt(np.maximum(twice_u(x, y) - level, 0))
            if speed.max() > 1:
                raise ValueError('Speed exceeds colour scale')
            plate.mesh(screen(x), 350 + scale * y, colours(speed))
        for k in range(5):
            v = k / 5
            ink = (
                (93, 65, 136)
                if not k
                else 0.48 * colours(v) + 0.52 * np.array([10, 78, 94] if k < 3 else [244, 254, 255])
            )
            for x, y in contours(level + v * v):
                visible = np.flatnonzero(twice_u(x, top) <= level + v * v + 1e-10)
                for group in np.split(visible, np.flatnonzero(np.diff(visible) > 1) + 1):
                    if len(group) < 2:
                        continue
                    for sign in (-1, 1):
                        plate.line(
                            screen(x[group]), 350 + sign * scale * y[group], ink, 4 if not k else 2
                        )
    plate.mesh(np.linspace(0, 2000, 6), [[0], [50]], colours(np.linspace(0, 1, 6)))
    plate.save(OUTPUT / 'jacobi.pdf')


if __name__ == '__main__':
    render()
