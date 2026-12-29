"""Orthographic landmark positions, landing coordinates and Solar System tables."""
from math import acos, cos, degrees, pi, radians, sin

from common import G, macros, number, table
from planetary_orbits import PLANETS, elements

SATELLITE_COLUMNS = ('planet name code GM_km3_s2 sigma_GM ref_GM R_km sigma_R ref_R '
                     'rho_g_cm3 sigma_rho ref_rho eph plane epoch_TDB a_km e P_d')
PLANET_COLUMNS = ('planet R_eq_km sigma_R_eq ref_R_eq ref_R ref_M rho_g_cm3 '
                  'sigma_rho ref_rho spin_d sigma_spin ref_spin')
LANDING_COLUMNS = 'tag vehicle year lat_deg east_deg uncertainty_m source'
NAME_COLUMNS = 'id name type lat_deg east_deg diameter_km'
SATELLITE_NAMES = ('月球 火卫一 火卫二 木卫一 木卫二 木卫三 木卫四 '
                   '土卫一 土卫二 土卫三 土卫四 土卫五 土卫六 土卫七 土卫八 土卫九 '
                   '天卫一 天卫二 天卫三 天卫四 天卫五 海卫一 海卫二 海卫八 冥卫一').split()
CODES = [301, 401, 402, *range(501, 505), *range(601, 610), *range(701, 706), 801, 802, 808, 901]


def landing_data():
    data = table('moon_atlas_landings', LANDING_COLUMNS, 14)
    if len({r[0] for r in data}) != len(data):
        raise ValueError('Expected distinct landing sites')
    return data


def well_data():
    """Quantities already recorded for the potential wells in chapter 2."""
    rows = table('well_bodies', 'body r_mean_km sigma_r_km mass_1e24kg sigma_mass_1e24kg '
                 'gm_km3_s2 sigma_gm_km3_s2', 12)
    return {name: values for name, *values in rows}


def satellite_data():
    rows = table('moon_atlas_satellites', SATELLITE_COLUMNS, len(CODES))
    if [int(row[2]) for row in rows] != CODES:
        raise ValueError('Unexpected JPL satellite IDs or order')
    known = well_data()
    for values in rows:
        name = values[1]
        if name in known:
            if any(values[3:5] + values[6:8]):
                raise ValueError(f'Duplicate radius or GM for {name}')
            values[3:5] = known[name][4:6]
            values[6:8] = known[name][:2]
    return rows


def project(latitude, east):
    """Selenocentric coordinates to disk radii. North is up, east to the right."""
    if not (-90 <= latitude <= 90 and 0 <= east < 360):
        raise ValueError('Expected signed latitude and east longitude in [0, 360)')
    near = east <= 90 or east >= 270
    d, a = radians(latitude), radians(east if near else east-180)
    return ('Near' if near else 'Far'), cos(d)*sin(a), sin(d), cos(d)*cos(a)


def crater_rim(latitude, east, radius, count=60):
    """Project a small circle. Radius is an angular radius, in radians."""
    face, x, y, z = project(latitude, east)
    if z < sin(radius):
        raise ValueError('Profile crosses the limb; split it into visible arcs first')
    a = radians(east if face == 'Near' else east-180)
    d = radians(latitude)
    # Local east and north form an orthonormal basis tangent to the sphere.
    for k in range(count):
        u = 2*pi*k/count
        dx = cos(a)*cos(u) - sin(d)*sin(a)*sin(u)
        dy = cos(d)*sin(u)
        yield x*cos(radius) + dx*sin(radius), y*cos(radius) + dy*sin(radius)


def maps():
    rows = table('moon_atlas_names', NAME_COLUMNS, 38)
    lunar_radius = number(satellite_data()[0][6])
    features = {'Near': [], 'Far': []}
    for key, name, kind, lat, lon, diameter in rows:
        d, a = number(lat), number(lon)
        face, x, y, _ = project(d, a)
        point = f'{{{key}}}{{{x:.6f},{y:.6f}}}'
        if kind == 'AA':
            rim = crater_rim(d, a, number(diameter)/(2*lunar_radius))
            path = ' '.join(f'({u:.6f},{v:.6f})' for u, v in rim)
            mark = r'\astLunarCrater' + point + '{' + name + '}{' + path + '}'
        elif kind in ('ME', 'OC'):
            mark = r'\astLunarSea' + point
        else:
            raise ValueError(kind)
        features[face].append(mark)
    for tag, _, _, lat, lon, _, _ in landing_data():
        face, x, y, _ = project(number(lat), number(lon))
        features[face].append(fr'\astLunarSite{{{tag}}}{{{x:.6f},{y:.6f}}}')
    return {'Lunar'+side+'Points': '\n'.join(data) for side, data in features.items()}


def row(cells):
    return ' & '.join(cells) + r' \\'


def landing_rows():
    rows = []
    for tag, _, year, lat, lon, *_ in landing_data():
        d, a = number(lat), number(lon)
        a = a if a <= 180 else a-360
        rows.append([tag, year, f'${d:+.2f}$', f'${a:+.2f}$'])
    mid = len(rows)//2
    return '\n'.join(row(left + right) for left, right in zip(rows[:mid], rows[mid:]))


def landing_examples():
    sites = {tag: tuple(map(number, (lat, east))) for tag, _, _, lat, east, *_ in landing_data()}
    _, x, y, _ = project(*sites['A11'])
    lat4, east4 = sites['C4']
    lat6, east6 = sites['C6']
    d4, d6, da = map(radians, (lat4, lat6, east6-east4))
    angle = acos(sin(d4)*sin(d6) + cos(d4)*cos(d6)*cos(da))
    radius = number(satellite_data()[0][6])
    return dict(AtlasApolloX=f'{x:.3f}', AtlasApolloY=f'{y:.3f}',
                AtlasSiteLongitude=f'{east6-east4:.2f}', AtlasSiteAngle=f'{degrees(angle):.2f}',
                AtlasSiteDistance=f'{angle*radius:.0f}')


def planet_tables():
    """Mean physical quantities and JPL fit evaluated at its reference epoch."""
    bodies = table('moon_atlas_planets', PLANET_COLUMNS, 8)
    known = well_data()
    orbits = elements()
    phys, shape = [], []
    volumes = {}
    for key, body in zip(PLANETS, bodies):
        if PLANETS[key] != body[0]:
            raise ValueError(f'Expected {PLANETS[key]}')
        eq, density, spin = body[1], body[6], body[9]
        radius, _, mass, *_ = known[body[0]]
        volumes[key] = (number(eq)/number(radius))**3
        period, (a, e, inc, longitude, peri, node), _ = orbits[key]
        phys.append(row([key, f'${mass}$', f'${number(eq):.6g}$', f'${number(radius):.6g}$',
                         f'${density}$', f'${number(spin):.6g}$', f'${period:.3f}$']))
        # A negative fitted i with the nominal node at zero is equivalent to
        # positive i with both node and argument shifted by half a revolution.
        if inc < 0:
            inc, node = -inc, (node+180) % 360
        w, mean = (peri-node) % 360, (longitude-peri) % 360
        inc_text = f'{inc:.6f}' if inc < .001 else f'{inc:.4f}'
        shape.append(row(['地月质心' if key == '地球' else key, f'${a:.6f}$', f'${e:.6f}$',
                          f'${inc_text}$', f'${node:.3f}$', f'${w:.3f}$', f'${mean:.3f}$']))
    return dict(AtlasPhysicalRows='\n'.join(phys), AtlasElementRows='\n'.join(shape),
                AtlasSaturnVolume=f"{100*(volumes['土星']-1):.1f}")


def satellite_mass(gm, sigma):
    """Mass in 10^20 kg; a null GM for Nereid is not a measurement."""
    mu = number(gm)
    if mu == 0:
        return '---'
    relative_error = number(sigma)/mu
    digits = 2 if relative_error > .1 else 3 if relative_error > .01 else 4
    mass = mu*1e9/G/1e20
    value = f'{mass:.{digits-1}e}' if mass < .001 else f'{mass:.{digits}g}'
    return fr'\num{{{value}}}'


def satellite_density(data):
    code, gm, radius, density = data[2], data[3], data[6], data[9]
    if code == '901':
        # The JPL row contains Pluto's density. Recompute Charon's in g/cm^3
        # using GM and R in matching km units (Brozović & Jacobson 2024).
        return number(gm)/G/(4*pi*number(radius)**3/3)/1000
    return None if density == 'n/a' else number(density)


def satellite_rows():
    # For all four Galilean satellites keep the NASA periods used in ch. 2.
    periods = {name: p for name, _, p in table('galilean', 'satellite mean_distance_km period_d', 4)}
    lines = []
    for label, data in zip(SATELLITE_NAMES, satellite_data()):
        planet, name, code, gm, sigma, _, r, *_ = data
        a, e, period = data[-3:]
        if planet == 'Jupiter':
            period = periods[name]
        if lines and code.endswith('01'):
            lines.append(r'\addlinespace[.35em]')
        density = satellite_density(data)
        rho = '---' if density is None else f'${density:.3f}$'
        lines.append(row([label, name, satellite_mass(gm, sigma), f'${number(r):g}$', rho, f'${number(a):.0f}$',
                          f'${e}$', f'${number(period):.6g}$']))
    return '\n'.join(lines)


if __name__ == '__main__':
    macros('moon-atlas', {**maps(), **planet_tables(), **landing_examples(), 'AtlasLandingRows': landing_rows(),
                          'AtlasSatelliteRows': satellite_rows()})
