"""Stars in historical records and the observer's reference tables."""
from functools import lru_cache
from math import acos, asin, atan2, cos, degrees, hypot, pi, radians, sin

from common import AU, C, EV, G, GM_SUN, H, K, L_SUN, macros, number, table
from sky_atlas import ecliptic
from star_fields import bsc, distance, horizon, messier, plate, project
from stars import R_SUN, T_SUN


@lru_cache(maxsize=8)
def angles(year):
    """IAU 2006 Fukushima-Williams angles, centuries from J2000.0."""
    t = (year-2000)/100
    rows = table('precession_angles', 'angle c0 c1 c2 c3 c4 c5', 4)
    if [row[0] for row in rows] != ['gamma','phi','psi','epsilon']:
        raise ValueError('Unexpected precession angle order')
    return [radians(sum(number(c)*t**j for j, c in enumerate(row[1:]))/3600)
            for row in rows]


def rotate(u, v, a):
    return u*cos(a)-v*sin(a), u*sin(a)+v*cos(a)


def polar(x, y, z):
    return degrees(atan2(y, x)) % 360, degrees(atan2(z, hypot(x, y)))


def mean_star(hr, year):
    """Approximate BSC directions as inertial, ignoring stellar space motion."""
    a,d = map(radians, bsc()[hr][:2])
    gamma,phi,psi,eps = angles(year)
    x,y,z = cos(d)*cos(a),cos(d)*sin(a),sin(d)
    x,y = rotate(x,y,-gamma)
    y,z = rotate(y,z,-phi)
    x,y = rotate(x,y,psi)
    y,z = rotate(y,z,eps)
    return polar(x,y,z)


def half_arc(phi, dec, altitude):
    p,d,h = map(radians, (phi,dec,altitude))
    return degrees(acos((sin(h)-sin(p)*sin(d))/(cos(p)*cos(d))))


def twilight(lon, year=-999, lat=35):
    eps = angles(year)[-1]
    l = radians(lon)
    ra,dec = polar(cos(l), *rotate(sin(l),0,eps))
    theta = ra+half_arc(lat,dec,-6)
    a,d = mean_star(6134,year)
    return horizon(lat,d,theta-a)


def shen_shang(phi, limit, year=760):
    arcs = []
    for hr in (1903,6134):
        a,d = mean_star(hr,year)
        h = half_arc(phi,d,limit)
        arcs.append(((a-h)/15,(a+h)/15))
    return arcs


def pair_bounds(lat, limit):
    """Rising of Shang and setting of Shen, in local sidereal hours."""
    (_, setting), (rising, _) = shen_shang(lat, limit)
    return rising, setting


def overlap_latitude(limit):
    """Northern latitude where Shang reaches the limit as Shen drops to it."""
    lo, hi = 0., 50.
    # At both negative declinations, increasing latitude shortens each arc.
    for _ in range(50):
        lat = (lo+hi)/2
        rise, setting = pair_bounds(lat, limit)
        if rise < setting:
            lo = lat
        else:
            hi = lat
    tip = (lo+hi)/2
    rise, setting = pair_bounds(tip, limit)
    if not 0 < tip < 50 or abs(rise-setting) > 1e-8:
        raise ValueError('No common crossing between the equator and 50 N')
    return tip


def altitude_band(hr, limit, crossings=()):
    """Trace the small circle of zeniths at angular distance 90° − limit from the star."""
    ra, dec = mean_star(hr, 760)
    d, h = radians(dec), radians(limit)
    if limit < -dec:
        # The cap contains the south pole. At fixed sidereal time the
        # altitude equation is R sin(beta - latitude) = sin(h).
        def point(t):
            x, y = cos(d)*cos(radians(15*t-ra)), -sin(d)
            return t, degrees(atan2(x, y) - asin(sin(h)/hypot(x, y)))

        upper = ra/15
        lower = upper+12 if upper < 10 else upper-12
        knots = sorted({*range(-2, 23), *crossings, upper, lower})
    else:
        # For these two stars the remaining circles lie inside the time
        # window. Sweep the zenith around the star in the local meridian frame.
        def point(bearing):
            b = radians(bearing)
            x, z = rotate(sin(h), cos(h)*cos(b), d)
            y = cos(h)*sin(b)
            return (ra+degrees(atan2(y, x)))/15, degrees(atan2(z, hypot(x, y)))

        knots = range(0, 361, 30)

    # Refine where the curve midpoint deviates from the chord by more than
    # 0.025 degrees, measuring both coordinates in degrees.
    points = [point(knots[0])]

    def segment(a, b, end):
        m = (a+b)/2
        mid = point(m)
        t, lat = points[-1]
        dt, dp = 15*(end[0]-t), end[1]-lat
        error = abs(dt*(mid[1]-lat) - dp*15*(mid[0]-t))
        if error > .025*hypot(dt, dp):
            segment(a, m, mid)
            segment(m, b, end)
        else:
            points.append(end)

    for a, b in zip(knots, knots[1:]):
        segment(a, b, point(b))
    return points if limit < -dec else points[:-1]


def chart_path(points):
    return ' '.join(f'({t:.7f},{lat:.7f})' for t, lat in points)


def altitude_bands(hr):
    _, dec = mean_star(hr, 760)
    paths = []
    for limit in range(5, 90, 5):
        path = chart_path(altitude_band(hr, limit))
        base = r'\astPairBase' if limit < -dec else ''
        paths.append(rf'\astPairBand{{{limit}}}{{{path}}}{{{base}}}')
    return '%\n'.join(paths)


def pair_chart():
    lat0, h0 = 20, 5
    tip = overlap_latitude(0)
    values = {'PairLat': lat0, 'PairAlt': h0, 'TipHorizon': f'{tip:.1f}',
              'TipHigh': f'{overlap_latitude(h0):.1f}'}
    # At h = 0 the antipodal observer also has both stars on the horizon.
    # Represent the sidereal day by [-2, 22], and wrap only the labels.
    north, _ = pair_bounds(tip, 0)
    south = north-12
    for side, t, lat in [('North', north, tip), ('South', south, -tip)]:
        hour, minute = divmod(round(60*(t % 24)), 60)
        values['Pair'+side+'XY'] = f'({t:.7f},{lat:.7f})'
        values['Pair'+side+'Time'] = rf'{hour}^{{\raHour}}{minute:02d}^{{\raMinute}}'
    for star, hr in [('Shen', 1903), ('Shang', 6134)]:
        _, dec = mean_star(hr, 760)
        values[star+'Polar'] = f'{90+dec:.1f}'
        values[star+'Horizon'] = chart_path(altitude_band(hr, 0, (north, south)))
        values[star+'Bands'] = altitude_bands(hr)
    for site, lat in [('North', 35), ('South', lat0)]:
        rise, setting = pair_bounds(lat, 0)
        values['Gap'+site] = round(60*(setting-rise))

    # Take one simultaneous pair of directions, on the 5 degree rising
    # boundary of Shang at 20 N. Its hour angle is negative.
    rise, _ = pair_bounds(lat0, h0)
    theta = rise*15
    shen, shang = mean_star(1903, 760), mean_star(6134, 760)
    for star, (ra, dec) in [('Shen', shen), ('Shang', shang)]:
        values[star+'Dec'] = f'{dec:.7f}'
        values[star+'HA'] = f'{theta-ra:.7f}'
    az, _ = horizon(lat0, shang[1], theta-shang[0])
    values['PairAz'] = f'{az:.7f}'
    return values


def sky_history():
    fire = [twilight(l) for l in (90,120,150,180)]
    values = {'FirePoints': ','.join(f'{a:.5f}/{h:.5f}/{l}' for (a,h),l in
              zip(fire,(90,120,150,180)))}
    values['FirePath'] = ' '.join(f'({a:.4f},{h:.4f})' for a,h in
                                  (twilight(l) for l in range(90,181)))
    values['FireInitial'] = round(fire[0][1])
    values['FireFinal'] = round(fire[-1][1])
    values.update(pair_chart())
    return values


def history_fields():
    # North-up, east-left stereographic finder charts. x,y in central degrees.
    results = {}
    pos = dict((i,p) for i,p,_ in messier())
    for name,a,d,w,h in [('Crab',83,21,15,8),('Tang',243,-23,16,13)]:
        points = []
        for hr,(ra,dec,mag) in bsc().items():
            x,y = project(ra,dec,a,d)
            if abs(x)<w/2 and abs(y)<h/2:
                points.append(f'{hr}/{x:.5f}/{y:.5f}/{mag}')
        results[name+'Field'] = ','.join(points)
        if name=='Crab':
            results['CrabXY'] = '({:.5f},{:.5f})'.format(*project(*pos[1],a,d))
            results['CrabSeparation'] = f'{distance(pos[1],bsc()[1910]):.2f}'
        else:
            path = table('mars_643','date_julian time_ut1 ra_deg dec_deg',57)
            track = {date[5:]: (number(ra),number(dec)) for date,t,ra,dec in path
                     if t=='16:00' and date.startswith('0643-')}
            if len(track)!=57:
                raise ValueError('Check Horizons calendar dates and UT1')
            xy = {date:'({:.5f},{:.5f})'.format(*project(*p,a,d)) for date,p in track.items()}
            # The longitude interval lies entirely between 230 and 250 degrees.
            peak = max(track, key=lambda date: ecliptic(*track[date], inverse=True)[0])
            if not peak.startswith('03-'):
                raise ValueError('Expected the westward turn in March')
            results['TangPeakDay'] = int(peak[3:])
            results['TangTrack'] = ' '.join(xy.values())
            results['TangDots'] = ' '.join(list(xy.values())[::4])
            for tag,key in [('Start','03-08'),('A','04-01'),('B','04-17'),('Stop','05-03')]:
                results['Tang'+tag] = xy[key]
            for tag,key,hr in [('Heart','04-01',6084),('Hook','04-17',5993),
                               ('HookB','04-17',5997)]:
                results['Tang'+tag] = f'{distance(track[key],bsc()[hr]):.1f}'
            results['TangDrift'] = f"{distance(track['04-01'],track['04-17']):.1f}"
    return results


def deep_sky():
    types = {'1':'疏散星团','2':'球状星团','3':'行星状星云','4':'发射星云',
             '5':'旋涡星系','6':'椭圆星系','7':'星系','9':'超新星遗迹'}
    rows = []
    coords, major, kly = {}, {}, {}
    for i,(a,d),entry in messier():
        m,ngc,con,kind,hh,mm,dd,dm,mag,diam,dist,name = entry
        coords[i] = (a,d)
        major[i] = number(diam.split('x')[0])
        kly[i] = number(dist)
        page = plate(a,d)
        extent = diam.replace('x', r'\times ')
        url = ('https://www.eso.org/public/news/eso1406/' if i == 7 else
               'https://science.nasa.gov/mission/hubble/science/explore-the-night-sky/'
               f'hubble-messier-catalog/messier-{m}/')
        rows.append(rf'\hyperref[fig:atlas-{page}]{{{page}}} & '
                    rf'\href{{{url}}}{{M\,{m}}}'
                    rf' & {name} & {types[kind]} & ${hh}^{{\raHour}}{mm}^{{\raMinute}}$'
                    rf" & ${dd}^\circ {dm}'$ & ${mag}$ & ${extent}$ & $\num{{{dist}}}$ \\")
    pair = 60*distance(coords[81], coords[82])
    width = pair+(major[81]+major[82])/2
    # Angle in arcminutes and distance in kly give a transverse size in ly.
    size = {i: 1000*kly[i]*radians(major[i]/60) for i in (13,51)}
    return dict(GuideObjects='\n'.join(rows), GuidePair=round(pair),
                GuideField=round(width), GuideCluster=int(round(size[13], -1)),
                GuideGalaxy=f'{size[51]:.1e}', GuideRatio=int(round(size[51]/size[13], -1)))


def conversions():
    pc = AU*648000/pi
    ly = C*365.25*86400
    sigma = 2*pi**5*K**4/(15*H**3*C**2)
    return dict(RefC=C,RefG=f'{G:.5e}',RefH=f'{H:.8e}',RefK=f'{K:.6e}',RefEV=f'{EV:.9e}',
                RefSigma=f'{sigma:.7e}',RefAU=AU,RefLuminosity=f'{L_SUN:.3e}',RefLightTime=f'{AU/C:.4f}',
                RefGM=f'{GM_SUN:.12e}',RefMass=f'{GM_SUN/G:.5e}',RefRadius=R_SUN,
                RefTeff=T_SUN,RefLY=f'{ly:.7e}',RefPC=f'{pc:.7e}',RefParsec=f'{pc/ly:.6f}',
                RefArcsec=f'{648000/pi:.4f}',RefSolLength=f'{GM_SUN/C**2/1000:.5f}',
                RefSolTime=f'{GM_SUN/C**3*1e6:.5f}',
                RefHubble=f'{(pc*1e3/70)/(1e9*365.25*86400):.2f}',
                RefSolarMag=f'{10**.4:.5f}',RefMas=f'{AU/(365.25*86400*1000):.5f}')


if __name__ == '__main__':
    macros('reading-sky', {**sky_history(), **history_fields()})
    macros('reference-values', {**deep_sky(), **conversions()})
