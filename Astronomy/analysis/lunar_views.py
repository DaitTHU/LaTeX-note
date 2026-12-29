"""Illustrative phases and polar view of the same synchronously rotating Moon.

Coordinates in the Moon's frame: +x to the right on the visible disk, +y
north, +z towards Earth.  As in figures/lunar-disk.tex, the mare shapes
and bright ejecta are landmarks for comparison, not a measured albedo map.
"""
import numpy as np
from PIL import Image

from common import OUTPUT


def view(size, polar=False):
    """Orthographic projection, either from Earth or from the north pole."""
    u = (2*np.arange(size) + 1)/size - 1
    x, up = np.meshgrid(u, -u)
    r2 = x*x + up*up
    front = np.sqrt(np.maximum(1 - r2, 0))
    y, z = (front, -up) if polar else (up, front)
    return x, y, z, r2 < 1


def incidence(x, z, angle):
    """Cosine of the solar incidence angle, orbital angle in degrees from new Moon."""
    u = np.deg2rad(angle)
    return x*np.sin(u) - z*np.cos(u)


def surface(x, y, z, polar=False):
    """Sample one rough spherical surface, including in foreshortened views."""
    rng = np.random.default_rng(3475)

    def noise(n):
        # Blend three planar fields to avoid a seam along a meridian.
        def field(u, v):
            a, i = np.modf((u + 1)*n/2)
            b, j = np.modf((v + 1)*n/2)
            i, j = i.astype(int), j.astype(int)
            grid = rng.normal(size=(n+2, n+2))
            return ((1-b)*((1-a)*grid[j,i] + a*grid[j,i+1])
                    + b*((1-a)*grid[j+1,i] + a*grid[j+1,i+1]))
        return x*field(y,z) + y*field(z,x) + z*field(x,y)

    broad, fine = noise(32), noise(110)
    grit = noise(270)
    # Coarse silhouettes in the Earth-facing projection, rounded on the sphere.
    edge = .30*broad + .15*fine + .07*grit
    basin = 0.
    for u, v, r in [(-.72,.26,.33), (-.60,.00,.28), (-.74,-.18,.20),
                    (-.26,.48,.31), (.29,.38,.205), (.39,.11,.19),
                    (.65,-.08,.13), (.82,.29,.14), (.46,-.24,.10),
                    (-.29,-.30,.19), (-.58,-.42,.11), (-.10,.78,.115),
                    (-.04,.80,.11), (.08,.81,.10), (.22,.80,.08), (.09,.06,.09)]:
        d2 = (x-u)**2 + (y-v)**2 + (z-np.sqrt(1-u*u-v*v))**2
        basin = np.maximum(basin, np.clip(4*(1 + edge - d2/r**2), 0, 1))
    rock = 1 - .39*basin + (.065*broad + .08*fine + .11*grit)*(1 - .35*basin)
    # Bright ejecta around two young craters.
    for u, v, r in [(-.16,-.63,.035), (-.35,.14,.028)]:
        dx, dy = x-u, y-v
        a = np.arctan2(dy,dx)
        d = np.hypot(dx,dy)/r
        rays = np.maximum(0, np.cos(15*a + 2*np.sin(5*a) + .38*fine))**9
        rock += (z > 0)*(.52*np.exp(-d/9)*rays + .56*np.exp(-d*d))
    # The rougher highlands have deeper relief than the dark plains.
    height = (.55*broad + .37*fine + .21*grit)*(1 - .74*basin)
    for p in rng.normal(size=(230, 3)):
        u,v,w = p/np.linalg.norm(p)
        r = rng.uniform(.012, .047)
        if (v if polar else w) < -r:
            continue
        # Locate only the pixels near this crater in either projection.
        up = -w if polar else v
        n = len(x)
        key = np.s_[max(0,int((1-up-r)*n/2)):int((1-up+r)*n/2)+1,
                    max(0,int((1+u-r)*n/2)):int((1+u+r)*n/2)+1]
        d2 = ((x[key]-u)**2 + (y[key]-v)**2 + (z[key]-w)**2)/r**2
        rim = np.exp(-((d2-.62)/.23)**2)
        floor = np.maximum(0, 1-d2/.57)
        height[key] += (rim*.9 - 2.9*floor)
        rock[key] += .15*rim - .16*floor
    return rock, height


def panels(size):
    """Polar reference tile followed by phases 2 to 8; ignore lunar libration."""
    x,y,z,disk = view(size, polar=True)
    rock, _ = surface(x,y,z,polar=True)
    # Neutral relief shading in the polar diagram is independent of the Sun.
    polar = (rock*(.78 + .22*y))[...,None]*[235,230,214]
    yield np.where(disk[...,None],polar,255)
    x,y,z,disk = view(size)
    rock, height = surface(x,y,z)
    slopes = np.gradient(height, axis=1)
    for angle in range(45, 360, 45):
        mu = incidence(x,z,angle)
        direct = np.maximum(mu,0)
        # A diffuse and a backscattering term keep the full Moon nearly flat.
        light = .33*direct + 1.34*direct/np.maximum(direct+z,1e-6)
        relief = np.clip(mu - .34*slopes*np.sin(np.deg2rad(angle)), .0, 1)
        light *= np.sqrt((relief+.09)/(direct+.09))
        face = (light**.65*rock)[...,None]*[243,236,219]
        night = rock[...,None]*[47,62,81]
        rgb = np.where((mu>0)[...,None], face, night)
        yield np.where(disk[...,None],rgb,[20,43,67])


if __name__ == '__main__':
    # Each tile spans 4/3 of a diameter. Its margins match the two TikZ backgrounds.
    strip = Image.new('RGB', (8*320, 320), (20,43,67))
    for i, rgb in enumerate(panels(480)):
        if not i:
            strip.paste('white', (0,0,320,320))
        disk = Image.fromarray(np.uint8(np.clip(rgb+.5,0,255)))
        strip.paste(disk.resize((240,240), Image.Resampling.LANCZOS), (320*i+40,40))
    strip.save(OUTPUT/'lunar.png')
