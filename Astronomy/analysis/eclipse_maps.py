"""Rebuild eclipse-maps.tex with Python 3, NumPy and contourpy.

Natural Earth 1:110m coastline, public domain (data/ne_110m_coastline.geojson):
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_110m_coastline.geojson
The rendered paths are checked in so the atlas needs no network or Python.

Solar elements and path table (Fred Espenak, NASA/GSFC). In eclipse_path_1973.csv
angles are decimal degrees, east and north positive.
https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm1951/SE1973Jun30Tbeselm.html
https://eclipse.gsfc.nasa.gov/SEpath/SEpath1951/SE1973Jun30Tpath.html
Concorde 001, flight 376: digitized Los Alamos chart, see data/README.md.
https://mach-2-magazine.co.uk/wp-content/uploads/2018/06/Mach-2-magazine-Jun-2018.pdf#page=5
Lunar eclipse at maximum, also used for the two-station parallax example:
https://www.imcce.fr/newsletter/docs/eclipselune_juin2011.pdf (pp. 1-2).
"""
import csv
import json

import contourpy
import numpy as np

from common import DATA, OUTPUT, number, table

# Elevation zero, WGS 84. Angles are in degrees unless converted explicitly.
E2 = 1 - (1 - 1 / 298.257223563)**2
SOLAR = (-90, 90, -47, 57)
LUNAR = (-180, 180, -90, 90)
EPOCH, DELTA_T, TAN_F1, TAN_F2 = map(number, table(
    'eclipse_geometry_1973', 'epoch_TD_h delta_T_s tan_f1 tan_f2', 1)[0])
ELEMENTS = {name: tuple(map(number, coeff)) for name, *coeff in
            table('eclipse_elements_1973', 'element c0 c1 c2 c3', 6)}
with (DATA / 'lunar_parallax.csv').open(encoding='utf-8', newline='') as source:
    observation, = csv.DictReader(source)
PEAK_MIN = number(observation['peak_min_UT'])
MOON_LON = number(observation['peak_lon_deg']) + number(observation['peak_lon_min'])/60
MOON_DEC = -(number(observation['south_deg']) + number(observation['peak_south_min'])/60)


def sexagesimal(value):
    a, b, c = map(number, value.split(':'))
    return np.copysign(abs(a) + b/60 + c/3600, a)


(geometry,) = table('eclipse_geometry_2011',
    'shadow_ra_hms shadow_dec_dms moon_ra_hms moon_hp_dms sun_hp_arcsec', 1)
shadow_ra, shadow_dec, moon_ra, MOON_HP = map(sexagesimal, geometry[:4])
# At fixed UT, the subpoint longitude difference is the RA difference.
SUN_LON = MOON_LON + 15*(shadow_ra - moon_ra) - 180
SUN_DEC = -shadow_dec
SUN_HP = number(geometry[4])/3600


def element(name, t):
    a, b, c, d = ELEMENTS[name]
    return a + t*(b + t*(c + t*d))


def shadow(lon, lat, ut):
    """Station and cone geometry in Earth equatorial radii."""
    t = ut - EPOCH + DELTA_T/3600  # hours since the TD epoch
    x, y = element('x', t), element('y', t)
    d = np.radians(element('d_deg', t))
    # The tabulated mu assumes TD for Earth's rotation too. Restore UT
    # at the sidereal rate before adding the east-positive longitude.
    mu = element('mu_deg', t) - 360.985647*DELTA_T/86400
    h = np.radians(lon + mu)
    phi = np.radians(lat)
    n = 1 / np.sqrt(1 - E2*np.sin(phi)**2)
    c, s = n*np.cos(phi), n*(1 - E2)*np.sin(phi)
    # Project the station onto the plane normal to the shadow axis.
    xi = c*np.sin(h)
    eta = s*np.cos(d) - c*np.cos(h)*np.sin(d)
    zeta = s*np.sin(d) + c*np.cos(h)*np.cos(d)
    distance = np.hypot(x - xi, y - eta)
    pen = element('l1', t) - TAN_F1*zeta
    umb = TAN_F2*zeta - element('l2', t)
    # Local geometric horizon, neglect refraction and the finite solar limb.
    up = np.sin(phi)*np.sin(d) + np.cos(phi)*np.cos(d)*np.cos(h)
    return distance, pen, umb, up


def solar(lon, lat, ut):
    distance, pen, umb, up = shadow(lon, lat, ut)
    return np.minimum(up, pen - distance), np.minimum(up, umb - distance)


def total_seconds(lon, lat, inside):
    """Bracket both ends of each station's single interval of totality."""
    edges = []
    for outside in (9 - DELTA_T/3600, 15 - DELTA_T/3600):
        t = inside
        for _ in range(22):
            mid = (t + outside)/2
            covered = solar(lon, lat, mid)[1] > 0
            t, outside = np.where(covered, mid, t), np.where(covered, outside, mid)
        edges.append((t + outside)/2)
    return (edges[1] - edges[0])*3600


def swept(lon, lat):
    """Union of footprints, refining the closest approach near each boundary."""
    pen, umb = np.full((2, len(lat), len(lon)), -np.inf)
    tp, tu = np.zeros_like(pen), np.zeros_like(umb)
    for t in np.arange(9, 15, 1/12):
        p, u = solar(lon, lat[:, None], t)
        tp[p > pen] = t
        tu[u > umb] = t
        np.maximum(pen, p, out=pen)
        np.maximum(umb, u, out=umb)
    # Over 2.5 min a boundary travels < 0.04 Earth radii. Restrict
    # refinement to the strip that can change the zero contour.
    for i, (field, peak) in enumerate(((pen, tp), (umb, tu))):
        row, col = np.where(abs(field) < .05)
        t, best = peak[row, col], field[row, col]
        step = 1/12
        for _ in range(9):
            step /= 2
            for shift in (-step, step):
                trial = np.clip(t + shift, 9 - DELTA_T/3600, 15 - DELTA_T/3600)
                value = solar(lon[col], lat[row], trial)[i]
                t = np.where(value > best, trial, t)
                best = np.maximum(best, value)
        field[row, col] = best
        peak[row, col] = t
    row, col = np.where(umb > 0)
    duration = np.zeros_like(umb)
    duration[row, col] = total_seconds(lon[col], lat[row], tu[row, col])
    return pen, umb, duration


def horizon(lon, lat, sub_lon, dec, parallax):
    """Dot the topocentric vector with the local geodetic zenith."""
    h, phi = np.radians(lon - sub_lon), np.radians(lat)
    d, hp = np.radians([dec, parallax])
    return (np.sin(phi)*np.sin(d) + np.cos(phi)*np.cos(d)*np.cos(h)
            - np.sin(hp)*np.sqrt(1 - E2*np.sin(phi)**2))


def simplify(points, tolerance):
    """Thin coastlines and contours only below the printed line width."""
    if tolerance == 0 or len(points) <= 2:
        return points
    a, b = points[0], points[-1]
    v = b - a
    if np.all(v == 0):
        distance = np.linalg.norm(points - a, axis=1)
    else:
        distance = abs((points - a) @ np.array([-v[1], v[0]])) / np.linalg.norm(v)
    idx = np.argmax(distance)
    if distance[idx] <= tolerance:
        return points[[0, -1]]
    return np.vstack((simplify(points[:idx+1], tolerance)[:-1],
                      simplify(points[idx:], tolerance)))


def path(style, xy, tolerance):
    pts = simplify(xy, tolerance)
    if len(pts) == 2 and np.linalg.norm(pts[1] - pts[0]) < tolerance:
        return ''
    # Absolute coordinates keep long paths within TeX's dimension limits.
    coords = [f'({x:.3f},{y:.3f})' for x, y in pts]
    return r'\path[' + style + '] ' + '--\n  '.join(
        '--'.join(coords[i:i+6]) for i in range(0, len(coords), 6)) + ';\n'


def coastlines(features, region):
    west, east, south, north = region
    lines = []
    for f in features:
        xy = np.asarray(f['geometry']['coordinates'])
        x, y = xy.T
        keep = (west-2 < x) & (x < east+2) & (south-2 < y) & (y < north+2)
        for part in np.split(xy, np.flatnonzero(keep[1:] != keep[:-1]) + 1):
            if len(part) >= 2 and west-2 < part[0, 0] < east+2 and south-2 < part[0, 1] < north+2:
                lines.append(path('eclipse coast', part, (east - west)/1800))
    return ''.join(lines)


def region_path(lon, lat, field, style, tolerance, level=0):
    cg = contourpy.contour_generator(x=lon, y=lat, z=field, fill_type='OuterOffset')
    polygons, offsets = cg.filled(level, np.inf)
    if not polygons or any(len(o) != 2 for o in offsets):
        raise ValueError(f'Unexpected eclipse contour topology for {style}')
    return ''.join(path(style, poly, tolerance) for poly in polygons)


def shadow_positions():
    """Check the centres and both limits against NASA's rounded path table."""
    columns = 'UT center_lat center_lon north_lat north_lon south_lat south_lon width_km duration_s'
    for row in table('eclipse_path_1973', columns, 5):
        label = row[0]
        hour, minute = map(int, label.split(':'))
        ut = hour + minute/60
        lat, lon, nlat, nlon, slat, slon = map(float, row[1:7])
        if 6378.137 * shadow(lon, lat, ut)[0] > .3:
            raise ValueError(f'Shadow misses the tabulated centre at {label}')
        limits = solar(np.array([nlon, slon]), np.array([nlat, slat]), ut)[1]
        if 6378.137 * max(abs(limits)) > .3:
            raise ValueError(f'Shadow misses a tabulated limit at {label}')
        if abs(total_seconds(lon, lat, ut) - number(row[-1])) > .15:
            raise ValueError(f'Incorrect duration at {label}')
        yield label, ut, lon, lat


def make_maps(features):
    yield '% Natural Earth 1:110m coastlines and eclipse contours. See eclipse_maps.py.\n'
    positions = list(shadow_positions())
    hour, minute = divmod(PEAK_MIN, 60)
    yield fr'\newcommand{{\astLunarTime}}{{{int(hour)} 时 {minute:.1f} 分}}' + '\n'
    yield r'\newcommand{\astUmbraTime}[1]{\ifcase#1 ' + r'\or '.join(
        label for label, *_ in positions) + '\\fi}\n'
    w, e, s, n = SOLAR
    lon, lat = np.linspace(w, e, (e-w)*8+1), np.linspace(s, n, (n-s)*8+1)
    pen, umb, duration = swept(lon, lat)
    yield '\\newcommand{\\astSolarRegion}{%\n'
    # The shadow axis approximates the Sun direction at the scale of this map.
    night = -shadow(lon, lat[:, None], positions[2][1])[3]
    yield region_path(lon, lat, night, 'eclipse night', .045)
    yield region_path(lon, lat, pen, 'eclipse partial', .045)
    yield '\\astSolarGrid\n'
    yield coastlines(features, SOLAR)
    yield region_path(lon, lat, umb, 'eclipse track', .024)
    # Successive half-minute isochrones approximate the time integral of
    # the umbra indicator. Clip the interpolated levels to the swept footprint.
    yield '\\begin{scope}\n'
    yield region_path(lon, lat, umb, 'clip', .024)
    for seconds in range(30, 421, 30):
        yield region_path(lon, lat, duration, 'eclipse exposure', .018, seconds)
    yield '\\end{scope}\n'
    for i, (label, t, x, y) in enumerate(positions):
        footprint = solar(lon, lat[:, None], t)[1]
        yield region_path(lon, lat, footprint, 'eclipse spot', .012)
        yield fr'\coordinate (umbra{i}) at ({x:.5f},{y:.5f}); % {label} UT' + '\n'
    # The aircraft track is independent of the Besselian elements.
    flight = np.array([[number(x), number(y)] for x, y in
                       table('concorde_1973', 'lon_deg lat_deg', 28)])
    yield path('eclipse flight', flight, 0)
    for name, (x, y) in zip(('LasPalmas', 'FortLamy'), flight[[0, -1]]):
        yield fr'\coordinate ({name}) at ({x:.1f},{y:.1f});' + '\n'
    yield '}\n'
    yield '\\newcommand{\\astLunarRegion}{%\n'
    lon, lat = np.linspace(-180, 180, 1441), np.linspace(-90, 90, 721)
    night = -horizon(lon, lat[:, None], SUN_LON, SUN_DEC, SUN_HP)
    yield region_path(lon, lat, night, 'eclipse night', .08)
    yield '\\astLunarGrid\n'
    yield coastlines(features, LUNAR)
    visible = horizon(lon, lat[:, None], MOON_LON, MOON_DEC, MOON_HP)
    cg = contourpy.contour_generator(x=lon, y=lat, z=visible)
    boundary, = cg.lines(0)
    yield path('eclipse visible', boundary, .06)
    # Label each branch along its local direction in the equirectangular map.
    for tag, side in (('rise', -1), ('set', 1)):
        branch = boundary[side*(boundary[:, 0] - MOON_LON) > 0]
        for i, latitude in enumerate((10, 24)):
            x, y = branch[np.argmin(abs(branch[:, 1] - latitude))]
            yield fr'\coordinate ({tag}{i}) at ({x:.3f},{y:.3f});' + '\n'
    for tag in ('A', 'B'):
        x, y = (number(observation[k + '_' + tag]) for k in ('lon', 'lat'))
        if horizon(x, y, MOON_LON, MOON_DEC, MOON_HP) <= 0:
            raise ValueError('Parallax station below lunar horizon')
        yield fr'\coordinate (lunar{tag}) at ({x},{y});' + '\n'
    yield '}\n'


if __name__ == '__main__':
    source = json.loads((DATA / 'ne_110m_coastline.geojson').read_text(encoding='utf-8'))
    if source['name'] != 'ne_110m_coastline':
        raise ValueError('Expected Natural Earth 1:110m coastline')
    data = ''.join(make_maps(source['features']))
    (OUTPUT / 'eclipse-maps.tex').write_text(data, encoding='utf-8')
