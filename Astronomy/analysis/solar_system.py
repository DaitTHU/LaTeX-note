"""Chapters 1–2. All angles in the source tables are degrees unless marked."""
from datetime import date
from math import acos, atan2, cos, degrees, exp, hypot, log, pi, radians, sin, sqrt

from common import G, GM_SUN, macros, number, table
from extract import ecliptic, mars_field
from star_fields import catalogue
from planetary_orbits import elements
from venus_views import venus_phases


EARTH_RADIUS_KM = 6371
SURFACE_GRAVITY = 9.8  # m/s^2, as in the lunar fall example
EARTH_MU = SURFACE_GRAVITY/1000*EARTH_RADIUS_KM**2  # km^3/s^2
LOW_HEIGHT_KM = 400


def sidereal_seconds(year_days):
    return 86400*year_days/(year_days+1)


def calendar():
    rows = table('yuan', 'day shadow_chi', 3)
    if [d for d, _ in rows] != ['14', '21', '22']:
        raise ValueError('Expected Yuan dates 14, 21, 22')
    a, b, c = [number(length) for _, length in rows]
    if not c < a < b:
        raise ValueError('Shadow lengths do not bracket the equal-length crossing')
    back = 100*(a-c)/(b-c)
    # Historical convention: use the integral number of ke before taking the midpoint.
    span = 800 - int(back)
    mid = 50 + span/2
    values = dict(YuanEarly=rows[0][1], YuanMiddle=rows[1][1], YuanLate=rows[2][1],
                  YuanBack=f'{back:.2f}', YuanKe=int(back), YuanSpan=span,
                  YuanMid=mid, YuanTime=mid % 100)
    row, = table('periods', 'sidereal_month_d synodic_month_d sidereal_year_d '
                 'tropical_year_d draconic_month_d anomalistic_month_d node_cycle_yr', 1)
    moon, syn, year, tropical, node, peri, cycle = map(number, row)
    rate = 360/(cycle*365.25)
    # The illustrative first full moon precedes node passage by a quarter lunation.
    season = 180/(360/year+rate)
    values.update(SeasonWindow=f'{17/(360/year+rate):.5f}',
                  SeasonCentre=f'{season:.5f}', FixedNodeHalf=f'{year/2:.5f}',
                  SeasonPhases=','.join(f'{(j-.5)*syn/2:.5f}/{j%2}' for j in range(-2,16)))
    values.update(MoonRate=f'{360/moon:.4f}', SunRate=f'{360/year:.4f}',
                  MoonArc=f'{360*moon/year:.1f}', SynArc=f'{360*syn/year:.1f}',
                  NodeCycle=cycle, NodeAnnual=f'{360/cycle:.1f}', NodeRate=f'{rate:.4f}',
                  SeasonDays=f'{season:.1f}', NodeDays=f'{360/(360/moon+rate):.2f}',
                  YearShort=f'{year:.3f}', MonthShort=f'{moon:.2f}',
                  DayArc=f'{360/year:.3f}', StarSeconds=round(sidereal_seconds(year)))
    values.update(SiderealMonth=row[0], SynodicMonth=row[1], SiderealYear=row[2],
                  TropicalYear=row[3], NodeMonth=row[4], PeriMonth=row[5],
                  MoonDays=f'{moon:.4f}', SynDays=f'{syn:.4f}', YearDays=f'{year:.4f}',
                  SynMean=f'{syn:.5f}', SynCalc=f'{1/(1/moon-1/year):.2f}',
                  MetonYear=f'{19*tropical:.3f}', MetonMoon=f'{235*syn:.3f}',
                  TermDays=f'{tropical/12:.2f}', Saros=f'{223*syn:.2f}',
                  SarosNode=f'{242*node:.2f}', SarosPeri=f'{239*peri:.2f}',
                  NodeCount=f'{223*syn/node:.4f}', PeriCount=f'{223*syn/peri:.4f}')
    return values


def mars():
    stars = sorted((*ecliptic(s), s['V'], s['HR']) for s in catalogue() if mars_field(s))
    values = dict(MarsStars=','.join(f'{x:.3f}/{y:.3f}/{v}' for x,y,v,_ in stars))
    for key, hr in [('A','1497'), ('B','1392'), ('C','1620')]:
        (x,y), = [(x,y) for x,y,_,i in stars if i == hr]
        values['MarsRef'+key] = f'{x:.3f},{y:.3f}'
        if key == 'A':
            values['MarsRefLon'] = f'{x:.3f}'
    track = table('mars_track', 'date_UT RA_hms Dec_dms mark', 27)
    epochs = [date.fromisoformat(t) for t,_,_,_ in track]
    if any(b <= a for a,b in zip(epochs, epochs[1:])) or any(r[3] not in ('0','1') for r in track):
        raise ValueError('Invalid Mars epochs or markers')
    dates = [day for day, row in zip(epochs, track) if row[3] == '1']
    if len(dates) != 21 or any((b-a).days != 10 for a,b in zip(dates, dates[1:])):
        raise ValueError('Expected 21 ten-day marks')
    positions = [ecliptic({'RA':ra, 'Dec':dec}) for _,ra,dec,_ in track]
    lons = [x for x,y in positions]
    rows = [(t if mark == '1' else '', f'{x:.3f}', f'{y:.3f}')
            for (t,_,_,mark),(x,y) in zip(track,positions)]
    # The last March longitude exceeds the October turning point.
    steps = [b-a for a,b in zip(lons,lons[1:])]
    turns = [k for k in range(1,len(steps)) if steps[k-1]*steps[k] < 0]
    if len(turns) != 2 or steps[0] <= 0 or 0 in steps:
        raise ValueError('Expected direct, retrograde, direct motion')
    i, j = turns
    xy = [f'({x},{y})' for _,x,y in rows]
    dated = {t:(x,y) for t,x,y in rows if t}
    values.update(MarsFirst=' '.join(xy[:i+1]), MarsBack=' '.join(xy[i:j+1]),
                  MarsLast=' '.join(xy[j:]), MarsBackSpan=(epochs[j]-epochs[i]).days, MarsStart=xy[0], MarsEast=xy[i], MarsWest=xy[j],
                  MarsOpp='(' + ','.join(dated['2022-12-08']) + ')',
                  MarsEastLon=f'{lons[i]:.1f}', MarsWestLon=f'{lons[j]:.1f}',
                  MarsPair='0/'+'/'.join(dated['2022-09-09'])+'/9,7.42/'+'/'.join(dated['2022-09-19'])+'/19')
    for direct, key in [(True,'MarsDirect'), (False,'MarsReverse')]:
        values[key] = ','.join(f'{x}/{y}' for k,(t,x,y) in enumerate(rows)
                               if t and (k < i or k > j) == direct)
    samples = table('mars_quadrature', 'date_UT elongation_deg', 4)
    dates = [date.fromisoformat(t) for t,_ in samples]
    opposition = date(2022,12,8)
    year = number(calendar()['SiderealYear'])
    earth = 2*pi/year
    for planet, period, radius in table('synodic', 'planet synodic_d a_au', 3):
        days = number(period)
        values[planet+'Synodic'] = days
        if planet == 'Venus':
            values['VenusDays'] = f'{year*days/(year+days):.1f}'
            continue
        a = number(radius)
        speed = earth-2*pi/days
        t = days/(2*pi)*acos((a*a*speed+earth)/(a*(speed+earth)))
        arc = degrees(atan2(sin(earth*t)-a*sin(speed*t), a*cos(speed*t)-cos(earth*t)))
        values[planet+'Circle'] = radius
        values[planet+'BackDays'] = round(2*t)
        values[planet+'Arc'] = round(2*arc)
        if planet == 'Jupiter':
            # From opposition to opposition in the frame following the Sun-Jupiter line.
            delays = [hypot(a-cos(2*pi*j/100),sin(2*pi*j/100))-(a-1)
                      for j in range(101)]
            values['IoDelay'] = ' '.join(f'({j/100},{y:.6f})' for j,y in enumerate(delays))
            values['IoQuarter'] = f'{delays[25]:.6f}'
        if planet == 'Mars':
            # Mark the same seven epochs in the heliocentric and sky panels.
            def position(u):
                E, M = earth*t*u, speed*t*u
                phi = degrees(atan2(a*sin(M)-sin(E), a*cos(M)-cos(E)))
                return degrees(E), degrees(M), phi
            epochs = [-3, -1, -.4, 0, .4, 1, 3]
            values['MarsSight'] = ','.join(
                f'{j}/{u}/' + '/'.join(f'{v:.6f}' for v in position(u))
                for j,u in enumerate(epochs, 1))
            values['MarsTurn'] = ' '.join(
                f'({u/20},{position(u/20)[2]:.6f})' for u in range(-60,61))
            values.update(MarsDays=f'{2*pi/speed:.1f}', MarsStation=f'{t:.1f}',
                          StationAngle=f'{arc:.1f}', ArcGap=f'{lons[i]-lons[j]-2*arc:.1f}')
    synodic = values['MarsSynodic']
    values['QuadDates'] = ' & '.join((f'{t.year} 年 ' if i%2 == 0 else '') +
                                      f'{t.month} 月 {t.day} 日' for i,t in enumerate(dates))
    for key, (_, angle) in zip('ABCD', samples):
        values['Quad'+key] = angle
    for k, tag in [(0,'Before'), (2,'After')]:
        a, b = [number(v) for _,v in samples[k:k+2]]
        f = (90-a)/(b-a)
        if not 0 < f < 1 or (dates[k+1]-dates[k]).days != 1:
            raise ValueError('Invalid quadrature bracket')
        dt = abs((opposition-dates[k]).days + 6/24 - f)
        values['Fraction'+tag] = f'{f:.2f}'
        values['Interval'+tag] = f'{dt:.1f}'
        values['Radius'+tag] = f'{1/cos(2*pi*dt/synodic):.2f}'
    return values


def tycho():
    rows = table('tycho', 'date pm_hm sun_sign sun_deg sun_arcmin sun_arcsec '
                 'mars_sign mars_deg mars_arcmin mars_arcsec', 2)
    # Kepler, Astronomia nova XLII. Signs start at successive multiples of 30 degrees.
    signs = {'Pisces':11, 'Capricorn':9, 'Leo':4, 'Libra':6}

    def longitude(sign, d, m, s, offset=0):
        return ((30*signs[sign]+int(d)+offset) % 360, int(m), int(s))

    def rad(d, m, s):
        return radians(d + m/60 + s/3600)

    lines, angles = [], []
    for t, _, sun, d, m, s, mars, a, b, c in rows:
        day = date.fromisoformat(t)
        earth = longitude(sun,d,m,s,180)
        planet = longitude(mars,a,b,c)
        lines.append(f'{day.year} 年 {day.month} 月 {day.day} 日 & ' +
                     r'$\ang{%d;%d;%d}$ & $\ang{%d;%d;%d}$\\' % (*earth, *planet))
        angles.append((rad(*earth), rad(*planet)))
    (u, a), (v, b) = angles
    x, y = cos(u), sin(u)
    dx, dy = cos(v)-x, sin(v)-y
    s = (dx*sin(b)-dy*cos(b))/sin(b-a)
    p, q = x+s*cos(a), y+s*sin(a)
    scale = 5.72 / hypot(p-cos(v), q-sin(v))
    values = dict(TychoRows='\n'.join(lines), TychoRay=f'{s:.3f}',
                  TychoRange=f'{hypot(p,q):.2f}', TychoAngle=round(degrees(atan2(q,p))),
                  TychoBase=f'{scale*s*cos(b-a):.4f}', TychoHeight=f'{scale*s*sin(b-a):.4f}')
    for key, (r,t) in zip('ABP', [(x,y),(cos(v),sin(v)),(p,q)]):
        values['Tycho'+key] = f'({r:.3f},{t:.3f})'
        values['TychoPlot'+key] = f'{r:.6f},{t:.6f}'
    return values


def galilean():
    """Edge-on circular orbits with illustrative phases, not an ephemeris."""
    rows = table('galilean', 'satellite mean_distance_km period_d', 4)
    if [r[0] for r in rows] != ['Io', 'Europa', 'Ganymede', 'Callisto']:
        raise ValueError('Expected the four Galilean satellites in orbital order')
    periods = [number(p) for _, _, p in rows]
    lines, positions = [], []
    for i, ((name, radius, days), phase) in enumerate(zip(rows, (225, 25, 195, 0))):
        b, period = number(radius), periods[i]
        mu = 4*pi**2*b**3/(period*86400)**2
        lines.append(f'木卫{"一二三四"[i]}（{name}） & {radius} & {days} & {mu/1e8:.3f}' + r' \\')
        xs = [b/1e6*cos(radians(phase) + k*pi*periods[0]/period) for k in range(3)]
        positions.append('/'.join([str(i+1), *(f'{x:.6f}' for x in xs)]))
    return dict(GalileanRows='\n'.join(lines), GalileanPositions=','.join(positions))


def earth_orbits():
    """Spherical Earth, using the same surface gravity as the lunar fall example."""
    radius, g = EARTH_RADIUS_KM, SURFACE_GRAVITY
    mu, height = EARTH_MU, LOW_HEIGHT_KM
    r = radius + height
    day = sidereal_seconds(number(calendar()['SiderealYear']))
    sync = (mu*(day/(2*pi))**2)**(1/3)
    return dict(EarthRadius=radius, SurfaceGravity=g, LowHeight=height,
                LowSpeed=f'{(mu/r)**.5:.1f}', LowMinutes=round(2*pi*(r**3/mu)**.5/60),
                LowGravity=f'{(radius/r)**2:.2f}', SyncHeight=100*round((sync-radius)/100),
                SyncRatio=f'{sync/radius:.8f}',
                FirstSpeed=f'{(mu/radius)**.5:.1f}', EscapeSpeed=f'{(2*mu/radius)**.5:.1f}')


def well_dimensions():
    """Mean radius and constant-g equivalent escape height, in km."""
    rows = table('well_bodies', 'body r_mean_km sigma_r_km mass_1e24kg sigma_mass_1e24kg '
                 'gm_km3_s2 sigma_gm_km3_s2', 12)
    result = {}
    for name, radius, _, mass, _, gm, _ in rows:
        if bool(mass) == bool(gm) or name in result:
            raise ValueError(f'Expected unique body with one mass parameter: {name}')
        r = number(radius)
        mu = G*number(mass)*1e15 if mass else number(gm)  # km³/s²
        result[name] = r, mu/r/(SURFACE_GRAVITY/1000)
    return result


def gravity_wells():
    values = {}
    dimensions = well_dimensions()
    for name, (r, depth) in dimensions.items():
        values['Well'+name+'Radius'] = f'{r/1000:.9f}'
        values['Well'+name+'Height'] = f'{depth/1000:.9f}'
        values['Well'+name+'Label'] = str(int(float(f'{depth:.3g}')))
    values['WellJupiterSaturn'] = f"{dimensions['Jupiter'][1]/dimensions['Saturn'][1]:.2f}"
    return values


def departure(year_days, ratio):
    """Prograde transfer from a circular parking orbit, speeds in km/s."""
    earth = (2*pi*GM_SUN/(year_days*86400))**(1/3)/1000
    transfer = earth*sqrt(2*ratio/(1+ratio))
    excess = transfer - earth
    circular = sqrt(EARTH_MU/(EARTH_RADIUS_KM + LOW_HEIGHT_KM))
    perigee = hypot(excess, sqrt(2)*circular)
    eccentricity = 1 + (excess/circular)**2
    bend = degrees(acos(-1/eccentricity)) - 90
    burn = perigee - circular
    exhaust = 3.2  # illustrative constant effective exhaust speed
    mass_ratio = exp(burn/exhaust)
    return dict(EarthOrbitalSpeed=f'{earth:.3f}', TransferSpeed=f'{transfer:.3f}',
                ExcessSpeed=f'{excess:.3f}', PerigeeSpeed=f'{perigee:.2f}',
                DepartureEcc=f'{eccentricity:.8f}', DepartureBend=f'{bend:.1f}',
                DepartureBurn=f'{burn:.2f}', ExhaustSpeed=exhaust,
                DepartureMassRatio=f'{mass_ratio:.2f}',
                DeparturePropellant=round(100*(1 - 1/mass_ratio)))


def kepler():
    rows = elements()
    t0, (a0, *_), _ = rows['地球']
    relative = {name: (initial[0]/a0, t/t0) for name, (t, initial, _) in rows.items()}
    lines = []
    for name, (a,t) in relative.items():
        cells = '1 & 1 & 1' if name == '地球' else f'{a:.5f} & {t:.5f} & {t**2/a**3:.4f}'
        lines.append(f'{name} & {cells}' + r' \\')
    a, t = relative['火星']
    # Half an ellipse tangent to the two circular orbits. Distances in Earth
    # orbital radii and times in terrestrial years, as in the comparison table.
    flight = .5*((1+a)/2)**1.5
    lead = 180 - 360*flight/t
    return dict(**departure(t0, a), TransferDays=round(flight*t0), TransferLead=f'{lead:.1f}',
                TransferAngle=f'{lead:.6f}', TransferRatio=f'{a:.7f}',
                KeplerRows='\n'.join(lines), MarsPeriod=f'{t:.3f}', MarsAxis=f'{a:.3f}',
                MarsExponent=f'{log(t)/log(a):.2f}')


if __name__ == '__main__':
    macros('solar-system', {**calendar(), **mars(), **venus_phases(), **tycho(), **kepler(),
                            **galilean(), **earth_orbits(), **gravity_wells()})
