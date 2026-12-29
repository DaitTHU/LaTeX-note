"""Fraunhofer diffraction of an ideal disk and a twelve-blade iris."""
from math import asin, cos, degrees, fsum, log10, pi, sin
from struct import pack
from zlib import compress, crc32

from common import OUTPUT, macros

WAVE_NM = 500
OPEN_CM = 10
STOPPED_CM = OPEN_CM / 2
BLADES = 12
CURVATURE_RADIUS = 1.55 / 1.12  # blade radius in units of the fully open pupil radius
DETAIL, FIELD = 9, 120  # full field widths in arcseconds
LOG_MIN, LOG_MAX = -6, -2


def amplitude(x):
    """2 J_1(x)/x for the circular-pupil profiles, including the origin."""
    term = 1.0
    terms = [term]
    for k in range(1, 60):
        term *= -x*x/(4*k*(k+1))
        terms.append(term)
        if abs(term) < 1e-17:
            break
    return fsum(terms)


def first_null(field=amplitude):
    lo, hi = 3.0, 4.0
    for _ in range(50):
        mid = (lo + hi)/2
        if field(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi)/2


X1 = first_null()


def airy(t):
    return amplitude(X1*t)**2


def arc_nodes(order):
    """Fejér's first quadrature rule on [-1, 1], with unit weight."""
    for j in range(order):
        t = pi*(j+.5)/order
        w = 1 - 2*fsum(cos(2*k*t)/(4*k*k-1) for k in range(1, order//2+1))
        yield cos(t), 2*w/order


class Iris:
    """Uniform pupil bounded by identical arcs, in units of the inscribed radius."""

    def __init__(self, diameter_cm, order=64):
        self.unit = degrees(WAVE_NM*1e-9/(pi*diameter_cm*1e-2))*3600  # arcsec per x
        radius = CURVATURE_RADIUS * OPEN_CM/diameter_cm
        offset = radius - 1
        half = pi/BLADES
        # Adjacent circles intersect on the bisector, at azimuth ±half.
        self.arc = half - asin(offset*sin(half)/radius)
        area = BLADES*radius*(radius*self.arc - offset*sin(self.arc))
        self.edges = []
        for t, w in arc_nodes(order):
            # Opposite arcs are paired. Store the position and weighted outward normal.
            weight = 2*radius*self.arc*w/area
            for i in range(BLADES//2):
                a = 2*i*half
                nx, ny = cos(a + t*self.arc), sin(a + t*self.arc)
                self.edges.append((radius*nx - offset*cos(a), radius*ny - offset*sin(a),
                                   weight*nx, weight*ny))

    def amplitude(self, u, v=0.0):
        """Normalized Fourier integral, (u,v) = pi D (theta_x,theta_y)/lambda."""
        q2 = u*u + v*v
        if q2 == 0:
            return 1.0
        # div[q sin(q.r)] = |q|² cos(q.r). Centrosymmetry cancels the imaginary part.
        return sum((u*nx+v*ny)*sin(u*x+v*y) for x, y, nx, ny in self.edges)/q2

    def null_arcsec(self):
        return first_null(self.amplitude)*self.unit


def write_field(filename, iris, width, pixels, logarithmic=False):
    """Sample one octant, then reflect the twelvefold pupil's intensity on the grid."""
    if pixels % 2 == 0 or BLADES % 4:
        raise ValueError("Octant reflection requires a central pixel and fourfold symmetry")
    mid = pixels//2
    step = width/(pixels*iris.unit)
    octant = []
    for i in range(mid+1):
        row = bytearray()
        for j in range(i+1):
            intensity = iris.amplitude(i*step, j*step)**2
            if logarithmic:
                level = (log10(max(intensity, 10**LOG_MIN))-LOG_MIN)/(LOG_MAX-LOG_MIN)
            else:
                level = intensity**(1/3)
            row.append(round(255*min(1, level)))
        octant.append(row)

    # Plain RGB PNG, no plotting or imaging library needed for the offline build.
    palette = [bytes(round(c + (255-c)*i/255) for c in (11, 24, 37)) for i in range(256)]
    lines = []
    for y in range(mid+1):
        line = [palette[octant[max(x,y)][min(x,y)]] for x in range(mid+1)]
        lines.append(b'\0' + b''.join(line[:0:-1] + line))

    def chunk(name, data):
        return pack('>I', len(data)) + name + data + pack('>I', crc32(name+data))

    header = pack('>IIBBBBB', pixels, pixels, 8, 2, 0, 0, 0)
    data = compress(b''.join(lines[:0:-1] + lines), 9)
    (OUTPUT / filename).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header)
                                    + chunk(b'IDAT', data) + chunk(b'IEND', b''))


def optics():
    angle = X1/pi * (WAVE_NM*1e-9)/(OPEN_CM*1e-2)
    seconds = degrees(angle)*3600
    # The two incoherent sources are one first-null radius apart for a circular pupil.
    def profile(steps, intensity):
        return ' '.join(f'({i/40:.3f},{intensity(i/40):.7f})' for i in range(-steps, steps+1))

    result = dict(AiryRoot=f'{X1:.3f}', AiryFactor=f'{X1/pi:.2f}', AiryWave=WAVE_NM,
                  AiryWide=OPEN_CM, AiryNarrow=f'{STOPPED_CM:g}',
                  AiryMicro=f'{angle*1e6:.1f}', AiryWideAngle=f'{seconds:.2f}',
                  AiryNarrowAngle=f'{seconds*OPEN_CM/STOPPED_CM:.2f}',
                  AiryProfile=profile(96, airy), AiryPair=profile(72, lambda t: airy(t-.5)+airy(t+.5)),
                  IrisPitch=f'{360/BLADES:g}', IrisRadius=f'{CURVATURE_RADIUS:.10f}',
                  IrisDetail=DETAIL, IrisField=FIELD, IrisLow=LOG_MIN, IrisHigh=LOG_MAX)
    for key, d in [('Open', OPEN_CM), ('Stopped', STOPPED_CM)]:
        iris = Iris(d)
        result['Iris'+key+'Arc'] = f'{degrees(iris.arc):.8f}'
        angle = iris.null_arcsec()
        result['Iris'+key+'Angle'] = f'{angle:.2f}'
        if key == 'Stopped':  # gold radius in panel (b)
            result['IrisStoppedNull'] = f'{angle:.8f}'
    return result


if __name__ == '__main__':
    macros('optics', optics())
    write_field('iris-open.png', Iris(OPEN_CM, order=20), DETAIL, 385)
    write_field('iris-stopped.png', Iris(STOPPED_CM, order=20), DETAIL, 385)
    write_field('iris-field.png', Iris(STOPPED_CM), FIELD, 841, logarithmic=True)
