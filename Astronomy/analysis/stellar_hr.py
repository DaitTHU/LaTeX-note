"""Rebuild the stellar density layer in stellar-hr.png (NumPy and Pillow).

Run python3 stellar_hr.py hip.tsv mdwarf.tsv wd.tsv with these VizieR exports:
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/471/770/table2&-out=Teff,L&dplx=0..0.20&Q=0..0.10&-out.max=unlimited
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=VI/156/mdwarfp&-out=Teff,Rad&BadTeff=0&-out.max=unlimited
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJ/898/84/param&-out=Teff,Mass,log%28g%29&-out.max=unlimited

McDonald et al. (2017), Morrell & Naylor (2019, updated catalogue), and
Kilic et al. (2020). The three selections differ, so their relative counts
do not measure space densities. Only the rendered layer is needed by TeX.
"""
from pathlib import Path
from common import OUTPUT
import sys

import numpy as np
from PIL import Image


def read_table(filename, columns):
    with Path(filename).open() as stream:
        for line in stream:
            if line.split() == columns.split():
                next(stream)  # units
                next(stream)  # rule
                return np.loadtxt(stream, unpack=True)
    raise ValueError(f"Expected {columns} in {filename}")


def samples(hip, mdwarf, wd):
    t, luminosity = read_table(hip, "Teff L")
    yield t, luminosity
    t, radius = read_table(mdwarf, "Teff Rad")
    yield t, radius**2 * (t / 5772)**4
    t, mass, log_g = read_table(wd, "Teff Mass log(g)")
    # R²/R_sun² = (M/M_sun) g_sun/g, with both accelerations in cm/s².
    yield t, mass * 27420 / 10**log_g * (t / 5772)**4


def smooth(counts, sigma):
    half = round(3.5 * sigma)
    kernel = np.exp(-0.5 * (np.arange(-half, half + 1) / sigma)**2)
    kernel = (kernel / kernel.sum()).astype(np.float32)
    for axis in (0, 1):
        counts = np.apply_along_axis(np.convolve, axis, counts, kernel, "same")
    return counts


def render(catalogues):
    width, height = 2400, 1920
    counts = np.zeros((height, width), dtype=np.float32)
    # Refuse an incomplete or silently truncated VizieR export.
    for (temperature, luminosity), expected in zip(catalogues, (86966, 15718, 1772)):
        if len(temperature) != expected or not np.all(np.isfinite(temperature + luminosity)):
            raise ValueError(f'Expected {expected} finite catalogue entries')
        keep = ((2500 <= temperature) & (temperature <= 40000)
                & (1e-5 <= luminosity) & (luminosity <= 1e6))
        x = np.log(40000 / temperature[keep]) / np.log(16)
        y = (6 - np.log10(luminosity[keep])) / 11
        print(f"{len(x)} / {len(keep)} records in the plot")
        np.add.at(counts, ((y * (height - 1)).round().astype(int),
                           (x * (width - 1)).round().astype(int)), 1)

    # A narrow kernel resolves single points. A broader kernel makes the
    # crowded branches readable without plotting a fictitious star at a gap.
    core = smooth(counts, 1.48)
    halo = smooth(counts, 6.6)
    alpha = 1 - np.exp(-0.56 * np.log1p(34.8 * core) - 0.19 * np.log1p(16.8 * halo))
    # Illustrative temperature scale, not photometric RGB measurements.
    palette = np.array([(40000, 88, 143, 255), (21000, 100, 165, 255),
                        (11500, 148, 202, 255), (8200, 203, 226, 255),
                        (6900, 250, 249, 241), (5650, 255, 220, 143),
                        (4500, 255, 160, 79), (3700, 255, 119, 63), (2500, 255, 72, 47)])
    knots = np.log(40000 / palette[:, 0]) / np.log(16)
    rgba = np.empty((height, width, 4), dtype=np.uint8)
    for i, channel in enumerate(palette[:, 1:].T):
        tint = np.interp(np.linspace(0, 1, width), knots, channel)
        rgba[:, :, i] = tint + 0.14 * alpha**3 * (255 - tint)
    rgba[:, :, 3] = np.rint(255 * alpha)
    Image.fromarray(rgba).save((OUTPUT / "stellar-hr.png"))


if __name__ == "__main__":
    render(samples(*sys.argv[1:]))
