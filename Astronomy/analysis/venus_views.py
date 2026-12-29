"""One circular-orbit model for the plan view, illuminated areas and apparent disks."""

from math import acos, cos, degrees, hypot, radians, sin

from common import OUTPUT

Q = 0.72  # Sun–Venus distance in Earth–Sun units


def geometry():
    for label, angle in zip('ABCD', (22, degrees(acos(Q)), 90, 141)):
        c = cos(radians(angle))
        s = hypot(1 - Q * c, Q * sin(radians(angle)))
        yield label, angle, s, (Q - c) / s


def venus_phases():
    rows = list(geometry())
    samples = [
        f'{label}/{angle:.7f}/{s:.7f}/{cs:.7f}/{50 * (1 + cs):.0f}' for label, angle, s, cs in rows
    ]
    return {
        'VenusQ': Q,
        'VenusPhases': ','.join(samples),
        'VenusSizeRatio': f'{rows[-1][2] / rows[0][2]:.1f}',
    }


def illumination(size, cs):
    """Sunlight arrives from the right. z points towards the observer."""
    import numpy as np

    x = 2 * (np.arange(size) + 0.5) / size - 1
    y = -x[:, None]
    r2 = x * x + y * y
    z = np.sqrt(np.maximum(0, 1 - r2))
    return x, y, z, r2 <= 1, x * np.sqrt(1 - cs * cs) + z * cs


def render():
    import numpy as np

    from vector_view import Plate

    rng = np.random.default_rng(214)
    plate = Plate(2600, 520)
    plate.mesh([0, 2600], [[0], [520]], (20, 43, 67))
    for i, (_, _, _, cs) in enumerate(geometry()):
        # On each parallel the illuminated arc extends from the terminator
        # at longitude -asin(cs) to the right limb at pi/2.
        lat = np.linspace(-np.pi / 2, np.pi / 2, 121)[:, None]
        start = -np.arcsin(cs)
        lon = start + (np.pi / 2 - start) * np.linspace(0, 1, 38) ** 1.6
        x = np.cos(lat) * np.sin(lon)
        y = np.sin(lat)
        z = np.cos(lat) * np.cos(lon)
        mu = x * np.sqrt(1 - cs * cs) + z * cs

        def noise(u, v, n):
            a, i = np.modf((96 + u * n) % 191)
            b, j = np.modf((96 + v * n) % 191)
            i, j = i.astype(int), j.astype(int)
            grid = np.pad(rng.normal(size=(191, 191)), ((0, 1), (0, 1)), mode='wrap')
            return (1 - b) * ((1 - a) * grid[j, i] + a * grid[j, i + 1]) + b * (
                (1 - a) * grid[j + 1, i] + a * grid[j + 1, i + 1]
            )

        band = lat + 0.21 * np.sin(2 * lat) * lon + 0.052 * noise(lon, lat, 3)
        clouds = sum(w * noise(lon / 4, band, n) for n, w in [(9, 0.055), (35, 0.037), (96, 0.023)])
        lit = np.maximum(0, mu)
        intensity = lit**0.37 * (1 + clouds) * (0.91 + 0.11 * z)
        rgb = [20, 43, 67] + intensity[..., None] * np.array([264, 220, 164])
        rgb += [22, 16, 7]
        plate.mesh(325 + 650 * i + 260 * x, 260 + 260 * y, rgb)
    plate.save(OUTPUT / 'venus.pdf')


if __name__ == '__main__':
    render()
