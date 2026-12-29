"""Dust positions relative to Halley's nucleus at perihelion, in the orbital plane.

The Sun lies to the left. The nucleus is moving upwards. Grains are released
with zero velocity relative to the nucleus and a constant ratio beta of
radiation pressure to solar gravity. No fit to a particular apparition.
"""
import numpy as np
from PIL import Image

from common import OUTPUT
from planetary_orbits import eccentric_anomaly, halley_elements


def dust(days, beta, steps=256):
    """Advance from each release epoch to perihelion. Return offsets in au."""
    a, e, period = halley_elements()
    n = 2*np.pi/period
    t = np.array(days, ndmin=1, dtype=float)
    E = -np.array([eccentric_anomaly(e, n*age) for age in t])
    b = a*np.sqrt(1-e*e)
    rate = n/(1-e*np.cos(E))
    x = a*(np.cos(E)-e)
    y = b*np.sin(E)
    u = -a*np.sin(E)*rate
    v = b*np.cos(E)*rate
    h = t/steps
    mu = (1-np.asarray(beta))*n*n*a**3
    # Velocity Verlet, using the previous step's endpoint acceleration.
    kick = -.5*h*mu*(x*x+y*y)**(-1.5)
    for _ in range(steps):
        u, v = u+kick*x, v+kick*y
        x, y = x+h*u, y+h*v
        kick = -.5*h*mu*(x*x+y*y)**(-1.5)
        u, v = u+kick*x, v+kick*y
    return x-a*(1-e), y


def dust_light(x, y, span):
    """Blend thin streamers of different beta at a single observing time."""
    # Time indexes particles, not successive frames of the comet.
    beta = np.geomspace(.06, 1., 140)
    age = np.linspace(0, 28, 512)
    u,v = dust(age, beta[:,None])
    light = np.zeros_like(x+y)
    for b, xs, ys in zip(beta,u,v):
        # Up to this release age every sampled curve is monotone in x.
        offset = np.interp(span*x, xs, ys)/span
        released = np.interp(span*x, xs, age)
        spread = .0021 + .004*np.maximum(x,0)
        weight = np.exp(-.5*((b-.54)/.29)**2)
        weight *= .66 + .26*np.sin(95*b) + .18*np.cos(41*b)
        fade = np.exp(-(released/16)**4) / (1+3*np.maximum(x,0))
        modulation = 1+.30*np.sin(5.2*released)+.16*np.sin(14.3*released)
        light += 3*weight*fade*modulation*np.exp(-.5*((y-offset)/spread)**2)
    return np.where(x>0, light, 0.)


def ion_light(x, y):
    """Illustrative plasma filaments centred on the antisolar ray."""
    u = np.maximum(x,0)
    rng = np.random.default_rng(122)
    light = .62*np.exp(-.5*(y/(.012+.034*u))**2)
    for _ in range(55):
        slope = rng.normal(0,.055)
        bend = .010*np.sin(rng.uniform(17,62)*u+rng.uniform(0,2*np.pi))
        centre = u*(slope+bend) + rng.normal(0,.002)
        width = rng.uniform(.00045,.0015)+.0008*u
        light += rng.uniform(.35,1.2)*np.exp(-.5*((y-centre)/width)**2)
    return light*np.exp(-3.6*u - (u/.68)**6)*(x>0)


def render(width=1080):
    # Nucleus at (0.28,0.40) of frame dimensions from top left.
    x = (np.arange(width)+.5)/width-.28
    y = (.40-(np.arange(2*width//3)+.5)/(2*width//3))[:,None]*2/3
    r = np.hypot(x,y)
    dust_glow = dust_light(x,y,.079)
    ion = ion_light(x,y)
    # False colours distinguish plasma, sunlight scattered by grains and the coma.
    coma = np.exp(-r/.053)/(1+(r/.036)**1.5)
    glow = np.exp(-(r/.006)**2)*5+.44*np.exp(-(r/.019)**2)
    layers = [(ion,(.07,.42,1.1)), (dust_glow,(.24,.124,.045)),
              (coma,(.83,4.5,3.2)), (glow,(2.,1.,1.))]
    flux = sum(f[...,None]*np.array(rgb) for f,rgb in layers)
    bg = np.array([5,13,29])
    grain = np.random.default_rng(1986).normal(0,.065,r.shape)
    image = bg + (255-bg)*(1-np.exp(-(flux*np.exp(grain[...,None]))**.8))
    return Image.fromarray(np.uint8(image+.5))


if __name__ == '__main__':
    render().save(OUTPUT/'halley-tail.png')
