"""Mercury and GW150914. The nine readings are digitizations, not strain samples."""
from math import degrees, log1p, pi, radians, sin, sqrt

from common import AU, C, GM_SUN, fit, macros, number, table
from planetary_orbits import elements


def mercury():
    a, e = elements()['水星'][1][:2]
    axis = a*AU
    p = axis*(1-e**2)
    rg = GM_SUN/C**2
    delta = 6*pi*rg/p
    period = 2*pi*sqrt(axis**3/GM_SUN)/86400
    return dict(MercuryAxis=a, MercuryEcc=e, MercuryP=f'{p/1e10:.4f}',
                MercuryRg=f'{rg:.1f}', MercuryRad=f'{delta*1e7:.3f}e-7',
                MercuryArc=f'{degrees(delta)*3600:.5f}', MercuryPeriod=f'{period:.3f}',
                MercuryCycles=f'{36525/period:.1f}', MercuryAdvance=f'{degrees(delta)*3600*36525/period:.2f}')


def chirp():
    rows = table('gw150914_frequency','time_ms frequency_Hz',9)
    t = [number(ms)/1000 for ms,_ in rows]
    f = [number(hz) for _,hz in rows]
    if min(f) <= 0 or any(b <= a for a,b in zip(t,t[1:])):
        raise ValueError('Non-positive frequency or unordered crossing times')
    y = [v**(-8/3) for v in f]
    intercept,slope = fit(t,y)
    def mass(s):
        if s >= 0:
            raise ValueError('Expected decreasing inverse power of frequency')
        return (5*(-s)/(256*pi**(8/3)))**.6 * C**3/GM_SUN
    def line(ms):
        return f'({ms},{1e5*(intercept+slope*ms/1000):.7f})'
    lower = 4**.6*30.4
    speed = [(pi*GM_SUN*lower*freq/C**3)**(1/3) for freq in (f[0],f[-1])]
    return dict(GwLower=f'{lower:.1f}', GwSlow=f'{speed[0]:.2f}', GwFast=f'{speed[1]:.2f}',
                GwTime=' & '.join(row[0] for row in rows), GwFrequency=' & '.join(row[1] for row in rows),
                GwPoints=','.join(f'{ms}/{hz}/{value*1e5:.7f}' for (ms,hz),value in zip(rows,y)),
                GwLine=line(345)+'--'+line(420), GwSlope=f'{-slope*1e4:.2f}',
                GwMass=round(mass(slope)), GwEarly=round(mass(fit(t[:5],y[:5])[1])),
                GwSolarTime=f'{1e6*GM_SUN/C**3:.4f}')


def shapiro():
    """Delay relative to zero phase, in units of 2 G M2 / c^3."""
    phases = sorted(set(range(0,361,3)) | set(range(75,106)))
    return {'Shapiro'+name: ' '.join(
        f'({q/360:.6f},{-log1p(-sin(radians(i))*sin(radians(q))):.6f})'
        for q in phases) for name,i in [('Low',30),('Mid',60),('High',85)]}


def decay():
    row, = table('b1913', 'period_d e m1_sun m2_sun '
                           'sigma_period_d sigma_e sigma_m1_sun sigma_m2_sun', 1)
    days,e,a,b = map(number, row[:4])
    t = days*86400
    factor = (1+73*e**2/24+37*e**4/96)/(1-e**2)**3.5
    circular = -192*pi/5*(2*pi*GM_SUN/(C**3*t))**(5/3)*a*b/(a+b)**(1/3)
    # Calibrate the vector drawing against the first and last labelled ticks.
    marks = []
    for row in table('b1913_plot', 'x y lower upper', 27):
        x, y, lo, hi = map(number, row)
        if not lo <= y <= hi:
            raise ValueError('Invalid periastron marker')
        year = (x-113.76)*30/(488.88-113.76)  # years after 1975
        shifts = [(v-522.96)*45/(522.96-79.92) for v in (y,lo,hi)]
        marks.append('/'.join(f'{v:.5f}' for v in [year, *shifts]))
    # Start the comparison at the approximate origin of the published curve.
    rate = circular*factor*(365.25*86400)**2/(2*t)
    return dict(DecayMarks=','.join(marks),
                DecayCurve=' '.join(f'({j/5-.2:.1f},{rate*(j/5)**2:.5f})' for j in range(165)),
                DecayT=round(t), DecayE=e, DecayA=f'{a:.3f}', DecayB=f'{b:.3f}',
                DecayFactor=f'{factor:.2f}', DecayCircle=f'{circular*1e13:.2f}',
                DecayRate=f'{circular*factor*1e12:.2f}',
                DecayTime=round(-circular*factor*(30*365.25*86400)**2/(2*t)))


if __name__ == '__main__':
    macros('relativity-results', {**mercury(), **chirp(), **decay(), **shapiro()})
