"""Two orthogonal projections of one illustrative barred spiral galaxy.

The grid is centred on the Galactic centre, in kpc, with +x to the right.
The old disk, young complexes, bar, bulge and stellar halo are separate
stellar populations. Dust is a schematic absorbing layer in each projection.
"""
import numpy as np
from PIL import Image

from common import OUTPUT

HALF = 20
SIZE = 1120


def noise(rng, n, m=None):
    """A correlated random field with n by m cells across the image."""
    if m is None:
        m = n
    grid = rng.normal(size=(m+1,n+1))
    def weights(n):
        f, i = np.modf((np.arange(SIZE)+.5)*(n/SIZE))
        return i.astype(int), f*f*(3-2*f)
    i,u = weights(n)
    j,v = weights(m)
    rows = grid[:,i]*(1-u) + grid[:,i+1]*u
    return rows[j,:]*(1-v[:,None]) + rows[j+1,:]*v[:,None]


def spiral(x, y, rng):
    r = np.hypot(x,y)
    theta = np.arctan2(y,x)
    # The nearby end of the bar is on the +y side. The arms trail clockwise rotation.
    bar = np.deg2rad(-27)
    a = x*np.cos(bar) + y*np.sin(bar)
    b = y*np.cos(bar) - x*np.sin(bar)
    central = np.hypot(a/5.6, b/.90)
    bar_light = 1.37*np.exp(-1.9*central**2) + .52*np.exp(-central**4)
    bulge = 4.2*np.exp(-np.hypot(a/1.08,b/.90))
    warp = .23*noise(rng,6) + .07*noise(rng,16) + .029*noise(rng,40)
    phase = theta - bar - np.log((r+.01)/4.90)*3.78 + warp
    # Offset, more fragmented secondary arms.
    main = np.sin(phase)
    minor = np.cos(phase + .38 + .24*np.sin(theta*3))
    arm = np.exp(-(main/.34)**2) + .39*np.exp(-(minor/.23)**2)
    dust = np.exp(-(np.sin(phase+.29)/.25)**2) + .42*np.exp(-(minor/.4)**2)
    radial = np.exp(-r/5.9) / (1+np.exp((r-16.2)/1.12))
    outer = radial / (1+np.exp((4.84-r)/.32))
    knots = (.57*noise(rng,36) + .68*noise(rng,81) + .58*noise(rng,177) +
             .48*noise(rng,353) + .42*noise(rng,700))
    clouds = .65*noise(rng,45) + .57*noise(rng,128) + .5*noise(rng,298) + .35*noise(rng,520)
    obscuration = (2.72*dust+.68)*outer*np.exp(.93*clouds)
    return [
        # Surface brightness, scale height, relative RGB luminosity, fluctuation strength
        (.031/(1+(r/8)**2), 7., (.6,.71,1.), .29),
        (.35*radial, .68, (1.,.78,.62), .16),
        (bulge, 1.25, (1.,.62,.32), .08),
        (bar_light, .51, (1.,.66,.38), .12),
        ((.14+1.9*arm)*outer*np.exp(.67*knots), .28, (.28,.56,1.31), .63),
        (.077*arm*outer*np.exp(1.65*knots), .19, (1.7,.16,.26), 1.2)
    ], obscuration


def scatter(flux,rng):
    """Draw stellar knots from each projected population, retaining faint diffuse light."""
    faint = rng.poisson(np.minimum(flux*8,300))*.075
    bright = rng.poisson(np.minimum(flux*.084,1.)) * rng.lognormal(1,.88,flux.shape)
    return faint + bright


def smooth(a, sigma):
    radius = int(3*sigma+.5)
    kernel = np.exp(-.5*(np.arange(-radius,radius+1)/sigma)**2)
    kernel /= kernel.sum()
    for axis in (0,1):
        a = np.apply_along_axis(lambda v: np.convolve(v,kernel,'same'),axis,a)
    return a


def project(populations, dust, y, rng, edge):
    flux = np.zeros((3,SIZE,SIZE))
    stars = np.zeros_like(flux)
    if edge:
        # Integrate along y, retaining x, and distribute across z.
        lane = (.05*noise(rng,14,10)+.045*noise(rng,56,28))
        dust = (dust.sum(axis=0)/SIZE * 26 * np.exp(-np.abs(y+lane)/.20)
                * np.exp(.35*noise(rng,125,50) + .25*noise(rng,360,110)))
    for surface, h, colour, weight in populations:
        if edge:
            vertical = np.exp(-np.abs(y)/h)
            if h > 1:
                vertical = 1/np.cosh(y/h)**2
            surface = surface.sum(axis=0)*vertical/vertical.sum()
            surface = surface*(.49 if h < 1 else .85)
        points = scatter(np.round(surface, 6),rng)*weight
        for plane, spark, c in zip(flux,stars,colour):
            plane += surface*c
            spark += points*c
    for plane,spark,opacity in zip(flux,stars,(.77,1.,1.27)):
        transmission = np.exp(-opacity*dust)
        plane *= transmission
        spark *= transmission
        plane += .35*spark + 1.4*smooth(spark,1.1) + .48*smooth(spark,2.8)
        plane += .22*smooth(plane,9)
    # A common stretch retains both the luminous bulge and the low-density halo.
    background = np.array([3.,6.,14.])[:,None,None]
    picture = background+(255-background)*(1-np.exp(-1.4*flux**.78))
    return np.uint8(picture.transpose(1,2,0)+.5)


if __name__ == '__main__':
    rng = np.random.default_rng(2783)
    x = (np.arange(SIZE)+.5-SIZE/2)*(2*HALF/SIZE)
    y = -x[:,None]
    planes, dust = spiral(x,y,rng)
    panels = [project(planes,dust,y,rng,edge) for edge in (False,True)]
    Image.fromarray(np.concatenate(panels,axis=1)).save(OUTPUT/'galaxy.png')
