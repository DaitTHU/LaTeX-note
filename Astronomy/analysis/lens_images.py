"""Point-mass lens. In the sky plane, +x points right, +y up.

All angular coordinates are in Einstein radii. Each view samples the
same illustrative source, without a magnification factor on intensity.
"""
import numpy as np
from PIL import Image

from common import OUTPUT
from dynamics_data import LENS_RADIUS as RADIUS, OFFSETS


def source_position(x, y):
    """Trace an image-plane ray back to the source. The origin is singular."""
    r2 = np.asarray(x)**2 + np.asarray(y)**2
    factor = 1 - 1/np.where(r2 == 0, np.nan, r2)
    return x*factor, y*factor


def galaxy(x, y):
    """Illustrative surface brightness, with two recognisable off-axis knots."""
    rng = np.random.default_rng(109)
    r = np.hypot(x, y)

    def noise(n):
        # Always sample the same source field, including in the magnified views.
        grid = rng.normal(size=(2*n+2, 2*n+2))
        u, v = (x+1)*n, (y+1)*n
        i, j = u.astype(int), v.astype(int)
        a, b = u-i, v-j
        return ((1-b)*((1-a)*grid[j, i] + a*grid[j, i+1]) +
                b*((1-a)*grid[j+1, i] + a*grid[j+1, i+1]))

    texture = .51*noise(12) + .55*noise(24) + .42*noise(49) + .4*noise(103)
    phase = np.arctan2(y, x) - 1.1 - 2.7*np.log((r+.11)/.72) + .12*noise(8)
    arms = np.exp(-(np.sin(phase)/.31)**2)
    dust = np.exp(-(np.sin(phase+.35)/.27)**2)
    young = (.057+.87*arms)*np.exp(.96*texture)
    core = 2.7*np.exp(-r/.103) + .23*np.exp(-r/.48)
    blue = np.exp(-((x-.23)**2 + (y-.53)**2)/.014)
    red = np.exp(-((x+.43)**2 + (y+.35)**2)/.025)
    window = np.clip((1-r)/.33, 0, 1)**2
    rgb = []
    for a, b, c, d in [(1.5, .12, .14, 2.15), (.76, .51, 1.38, .17), (.22, 1.38, 3.8, .13)]:
        light = (a*core + b*young*(1-np.exp(-15*r*r))) * np.exp(-dust*.90)
        rgb.append((light+c*blue+d*red)*window)
    return np.stack(rgb, axis=-1)


def panel(width, height, scale, offset, centre):
    """Pixels per Einstein radius set the scale. Use offset=None for the source."""
    # Sample 2 x 2 subpixels, especially for the narrow inner image.
    width, height, scale = 2*width, 2*height, 2*scale
    x = centre + (np.arange(width)+.5-width/2)/scale
    y = (height/2-.5-np.arange(height)[:, None])/scale
    if offset is None:
        u, v = np.broadcast_arrays(x, y)
    else:
        u, v = source_position(x, y)
        u -= offset
    inside = u*u + v*v < RADIUS**2
    rgb = np.empty((height, width, 3), dtype=np.uint8)
    sky = np.array([4, 10, 22])
    rgb[:] = sky
    light = galaxy(u[inside]/RADIUS, v[inside]/RADIUS)
    rgb[inside] = np.rint(sky + (255-sky)*(1-np.exp(-1.7*light**.78)))
    avg = rgb.reshape(height//2, 2, width//2, 2, 3).mean(axis=(1, 3))
    return np.rint(avg).astype(np.uint8)


def views():
    """The top row shows both roots and the source at 4.5 times the lower scale."""
    full = [panel(720, 520, 200, u, 0.) for u in OFFSETS]
    u = OFFSETS[0]
    delta = np.hypot(u, 2.)
    detail = [panel(480, 480, 900, offset, x) for offset, x in
              [(u, (u-delta)/2), (None, 0.), (u, (u+delta)/2)]]
    canvas = Image.new('RGB', (2160, 1000), 'white')
    canvas.paste(Image.fromarray(np.hstack(detail)), (720, 0))
    canvas.paste(Image.fromarray(np.hstack(full)), (0, 480))
    return canvas


def foreground_disk():
    """Illustrative foreground galaxy centred at L, independent of the source and ray geometry."""
    rng = np.random.default_rng(520)
    y,x = np.mgrid[144:-144:-1,-240:240]
    u,v = (x+.5)/240,(y-.5)/240
    a = np.radians(17)
    X,Y = u*np.cos(a)+v*np.sin(a), v*np.cos(a)-u*np.sin(a)
    r = np.hypot(X,Y/.40)
    phase = np.arctan2(Y/.40,X) - 3.9*np.log(r+.07)

    def noise(n):
        patch = Image.fromarray(rng.standard_normal((n,n)).astype('f'))
        return np.asarray(patch.resize((480,288), Image.Resampling.BICUBIC))

    texture = .44*noise(46)+.54*noise(125)+.55*noise(320)
    phase += .13*noise(20)
    arms = np.exp(-(np.sin(phase)/.42)**2)
    dust = np.exp(-(np.sin(phase+.57)/.31)**2)
    knots = arms*np.exp(.96*texture)*np.minimum(4*r,1)
    bulge = np.exp(-np.hypot(X,Y/.72)/.11)
    disk = np.exp(-1.8*r)
    rgb = (bulge[...,None]*[6.,3.3,1.2] + disk[...,None]*[.29,.42,.92]
           + (knots*disk)[...,None]*[.81,1.74,3.8])
    rgb *= np.exp(-dust[...,None]*[.64,.85,1.1])
    alpha = np.clip((1-r+.025*texture)/.46,0,1)
    alpha = alpha**2*(3-2*alpha)
    return Image.fromarray(np.uint8(np.dstack((1-np.exp(-rgb),alpha))*255+.5))


if __name__ == '__main__':
    views().save(OUTPUT/'lens-images.png')
    foreground_disk().save(OUTPUT/'lens-galaxy.png')
