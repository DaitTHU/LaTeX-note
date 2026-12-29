"""Apparent bolometric intensity of a geometrically thin Schwarzschild disk.

Distances in r_g. The observer looks from (sin i, 0, cos i) towards the origin.
Screen right is +Y, up is the projection of +Z. The gas rotates about +Z.
"""
import numpy as np
from PIL import Image, ImageFilter

from common import OUTPUT
from relativity_curves import (DISK_INCLINATION, DISK_INNER, DISK_OUTER,
                               null_rhs, rk4)

LEFT, RIGHT, BOTTOM, TOP = -28, 28, -13, 15


def rays(max_b, db=.002, steps=480, orders=3):
    """Tabulate w = r_g/r along rays, stopping at the horizon or escape."""
    b = np.arange(int(max_b/db)+2)*db
    w = np.zeros_like(b)
    v = 1/np.maximum(b, db)
    result = np.empty((steps*orders+1, b.size), dtype=np.float32)
    result[0] = w
    for j in range(1, len(result)):
        _, w, v = rk4(null_rhs, 0, w, v, np.pi/steps)
        np.clip(w, 0, .5, out=w)
        v[(w == 0) | (w == .5)] = 0
        result[j] = w
    return result, db, steps


def sample(field, x, y):
    """Bilinear lookup at interior points, in pixel units."""
    i, j = x.astype(int), y.astype(int)
    u, v = x-i, y-j
    return ((1-v)*((1-u)*field[j,i] + u*field[j,i+1]) +
            v*((1-u)*field[j+1,i] + u*field[j+1,i+1]))


def intersections(table, x, y, inclination=DISK_INCLINATION):
    """Locate the first emitting surface. Missing intersections have order -1."""
    w, db, steps = table
    inc = np.deg2rad(inclination)
    b = np.hypot(x, y)
    # The plane of each light ray intersects the equator every pi radians.
    phi = np.arctan2(b*np.cos(inc), -y*np.sin(inc))
    radius = np.full_like(b, np.nan)
    order = np.full(b.shape, -1, dtype=int)
    for k in range((len(w)-1)//steps):
        mask = (order < 0) & (b > 0)
        if k:
            mask &= b > np.sqrt(27)
        q = sample(w, b[mask]/db, (k+phi[mask]/np.pi)*steps)
        hit = (q >= 1/DISK_OUTER) & (q <= 1/DISK_INNER)
        order[mask] = np.where(hit, k, -1)
        radius[order == k] = 1/q[hit]
    # Equatorial azimuth of the emitting patch. The opposite node is pi away.
    azimuth = np.arctan2(x*np.cos(inc), -y) + order*np.pi
    # Conserved photon angular momentum about +Z divided by its energy at infinity.
    axial = -x*np.sin(inc)
    g = np.sqrt(1 - 3/radius)/(1 - axial/radius**1.5)
    return radius, azimuth, g, order


def filaments(r, azimuth):
    """Sheared emissivity fluctuations on the disk, periodic in azimuth."""
    rng = np.random.default_rng(6624)
    rho = np.log(r/DISK_INNER)
    def field(n, m, s):
        a = rng.normal(size=(2*n+2, m))
        return sample(np.column_stack((a,a[:,0])), (azimuth/(2*np.pi) % 1)*m, s*n)
    distortion = .017*field(10, 14, rho) + .006*field(32, 30, rho)
    azimuth = azimuth + .84*rho + .28*field(4, 3, rho)
    s = rho + distortion + .038 + .0017*field(122,106,rho)
    noise = (.28*field(15, 8, s) + .53*field(52, 16, s) +
             .56*field(160, 30, s) + .48*field(375, 73, s) +
             .28*field(800, 92, s))
    return np.exp(1.15*noise)


def intensity(width):
    height = width*(TOP-BOTTOM)//(RIGHT-LEFT)
    x = LEFT + (np.arange(width)+.5)*(RIGHT-LEFT)/width
    y = TOP - (np.arange(height)+.5)*(TOP-BOTTOM)/height
    table = rays(np.hypot(RIGHT, TOP))
    r, az, g, k = intersections(table, x[None,:], y[:,None])
    hit = k >= 0
    radius = r[hit]
    # Illustrative zero-stress radial profile with a smooth outer cutoff.
    local = (DISK_INNER/radius)**3 * (1-np.sqrt(DISK_INNER/radius))
    local *= np.clip((DISK_OUTER-radius)/6, 0, 1)**1.4
    light = np.zeros_like(r)
    light[hit] = g[hit]**4 * local * filaments(radius, az[hit])
    return light


def display(light):
    """Warm false colour with a soft highlight halo, no added background stars."""
    height, width = light.shape
    value = np.log1p(light*435)/5.36
    mask = Image.fromarray(np.uint8(255*np.clip(value,0,1)))
    blur = sum(strength*np.asarray(mask.filter(ImageFilter.GaussianBlur(width*size)))/255
               for size, strength in [(.0018,.13),(.008,.2),(.032,.3),(.09,.26)])
    v = value + blur
    # Intensity is compressed only after ray tracing and frequency integration.
    levels = [0,.09,.22,.38,.56,.75,.97,1.22,1.55]
    palette = [(2,4,10),(18,12,22),(64,25,29),(137,43,20),(224,82,22),
               (254,144,40),(255,202,105),(255,241,189),(255,255,246)]
    rgb = np.stack([np.interp(v, levels, channel) for channel in zip(*palette)], axis=-1)
    return Image.fromarray(np.uint8(rgb+.5))


if __name__ == '__main__':
    display(intensity(1920)).save(OUTPUT/'accretion.png')
