"""Heliocentric orbits and simultaneous positions in the J2000 ecliptic."""
import json
from datetime import datetime, timedelta
from math import cos, pi, radians, sin, sqrt
from typing import NamedTuple

from common import DATA, macros, number, table


PLANETS = dict(zip('水星 金星 地球 火星 木星 土星 天王星 海王星'.split(),
                   'Mercury Venus Earth Mars Jupiter Saturn Uranus Neptune'.split()))
H_LIMIT = 11.5


def elements():
    header = 'planet period_d a_au e i_deg L_deg varpi_deg Omega_deg da de di dL dvarpi dOmega'
    rows = table('planetary_orbits', header, 8)
    if [row[0] for row in rows] != list(PLANETS):
        raise ValueError('Expected the eight planets in order of increasing semimajor axis')
    return {name: (number(period), tuple(map(number, fields[:6])), tuple(map(number, fields[6:])))
            for name, period, *fields in rows}


class Orbit(NamedTuple):
    a: float
    e: float
    inclination: float
    node: float
    peri: float  # argument of perihelion
    mean: float  # mean anomaly, all angles in degrees

    def project(self, E):
        """Project the ellipse at eccentric anomaly E (radians) onto the ecliptic."""
        x = self.a*(cos(E) - self.e)
        y = self.a*sqrt(1 - self.e**2)*sin(E)
        w, inc, node = map(radians, (self.peri, self.inclination, self.node))
        u = x*cos(w) - y*sin(w)
        v = (x*sin(w) + y*cos(w))*cos(inc)
        return u*cos(node) - v*sin(node), u*sin(node) + v*cos(node)

    def position(self):
        return self.project(eccentric_anomaly(self.e, radians(self.mean % 360)))


def eccentric_anomaly(e, M):
    """Solve on one revolution. Start at pi for very eccentric orbits."""
    E = M if e < .8 else pi
    for _ in range(20):
        step = (E - e*sin(E) - M)/(1 - e*cos(E))
        E -= step
        if abs(step) < 1e-14:
            return E
    raise ValueError('Kepler equation did not converge')


def halley_elements():
    """Osculating orbital elements, distances in au and period in days."""
    row, = table('halley', 'epoch_jd_tdb a_au e period_d', 1)
    _, a, e, days = map(number, row)
    return a, e, days


def halley():
    a, e, days = halley_elements()
    b = a*sqrt(1-e**2)
    # Orbital plane, Sun at the origin. Sample one of the equal-time sectors
    # at each apsis in eccentric anomaly to resolve the bend near perihelion.
    def xy(E):
        return a*(cos(E)-e), b*sin(E)

    steps = 24
    angles = [eccentric_anomaly(e, 2*pi*k/steps) for k in range(steps)]

    def arc(k):
        start, end = angles[k:k+2]
        return coordinates(xy(start + (end-start)*j/60) for j in range(61))

    return dict(HalleyA=f'{a:.2f}', HalleyE=f'{e:.5f}', HalleyB=f'{b:.8f}',
                HalleyCentre=f'{-a*e:.8f}', HalleyAxis=f'{a:.8f}',
                HalleyPeri=f'{a*(1-e):.3f}', HalleyApo=f'{a*(1+e):.2f}',
                HalleyRatio=f'{(1+e)/(1-e):.1f}', HalleyStep=f'{days/365.25/steps:.2f}',
                HalleyCount=steps, HalleyPoints=coordinates(map(xy, angles)),
                HalleyNear=arc(0), HalleyFar=arc(steps//2 - 1))


def planets(jd):
    centuries = (jd - 2451545.0)/36525
    result = {}
    for name, (_, initial, rates) in elements().items():
        a, e, inc, longitude, peri, node = [x + centuries*d for x, d in zip(initial, rates)]
        result[name] = Orbit(a, e, inc, node, peri - node, longitude - peri)
    return result


def asteroids():
    rows = table('asteroids', 'pdes class epoch a e i om w ma H', 1800)
    epochs = {number(row[2]) for row in rows}
    if len(epochs) != 1 or len({row[0] for row in rows}) != len(rows):
        raise ValueError('SBDB: expected distinct objects at a common epoch')
    groups = {'MBA': {}, 'TJN': {}}
    for ident, group, _, *fields, h in rows:
        if number(h) < H_LIMIT:
            groups[group][ident] = Orbit(*map(number, fields)).position()
    return epochs.pop(), groups


def coordinates(points):
    return ' '.join(f'({x:.6f},{y:.6f})' for x, y in points)


def earth_disc():
    """Coastlines on an orthographic globe centred on the equator at 32° E."""
    data = json.loads((DATA/'ne_110m_coastline.geojson').read_text(encoding='utf-8'))
    lines = [f['geometry']['coordinates'] for f in data['features']]
    # Join the two mainland pieces at the African coast. The other ends
    # both pass behind the eastern limb. Keep large islands and the visible
    # eastern coast of South America; close cut boundaries along the limb.
    west, = (p for p in lines if p[-1][0] == 180 and -20 < p[0][0] < 0 and p[0][1] > 0)
    east, = (p for p in lines if p[-1] == west[0])
    america, = (p for p in lines if -80 < p[0][0] < -70 and p[-1][1] < -50 and len(p) > 100)
    shapes = [east + west[1:], america + [[-58, lat] for lat in range(-52, 10)]]
    shapes.extend(p for p in lines if p[0] == p[-1] and len(p) >= 20
                  and any(-58 < lon < 122 and lat > -60 for lon, lat in p))

    def outline(points):
        path = []
        for lon, lat in points:
            x = cos(radians(lat))*sin(radians(max(-90, min(90, lon-32))))
            y = sin(radians(lat))
            if not path or (x-path[-1][0])**2 + (y-path[-1][1])**2 > .016**2:
                path.append((x, y))
        return ' '.join(f'({x:.4f},{y:.4f})' for x, y in path)

    return ','.join('{' + outline(p) + '}' for p in shapes)


def orbit_map():
    jd, groups = asteroids()
    epoch = datetime(2000, 1, 1, 12) + timedelta(days=jd - 2451545.0)
    values = dict(EarthCoasts=earth_disc(),
                  OrbitEpoch=f'{epoch.year} 年 {epoch.month} 月 {epoch.day} 日 {epoch.hour} 时',
                  BeltPoints=coordinates(groups['MBA'].values()),
                  TrojanPoints=coordinates(groups['TJN'].values()))
    for name, orbit in planets(jd).items():
        key = PLANETS[name]
        values[key+'Path'] = coordinates(orbit.project(radians(E)) for E in range(0, 360, 4))
        values[key+'Point'] = coordinates([orbit.position()])
        # Affine image of the unit circle: centre, cosine and sine vectors.
        p, q, far = (orbit.project(E) for E in (0, pi/2, pi))
        centre = [(x + y)/2 for x, y in zip(p, far)]
        vectors = [x - c for point in (p, q) for x, c in zip(point, centre)]
        values[key+'Ellipse'] = '/'.join(f'{x:.8f}' for x in [*centre, *vectors])
    return values


if __name__ == '__main__':
    macros('planetary-orbits', {**orbit_map(), **halley()})
