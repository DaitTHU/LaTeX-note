"""Astrometric, photometric and binary-star examples of chapter 3."""
from math import acos, asin, cos, exp, hypot, log, log10, pi, radians, sin, sqrt

from common import C, EV, G, GM_SUN, H, K, ME, macros, number, table

R_SUN = 695700  # km
T_SUN = 5772   # K


def bessel():
    rows = table('cyg61','reference bessel_arcsec sigma_arcsec refit_arcsec refit_sigma_arcsec',3)
    lines = [rf'${ref}$ & ${v} \pm {e}$ & ${w} \pm {s}$ \\' for ref,v,e,w,s in rows]
    a,b,p = [number(row[1]) for row in rows]
    ea,eb,ep = [number(row[2]) for row in rows]
    terms = table('cyg61_temperature','reference intercept_arcsec coefficient_arcsec sigma_arcsec',3)
    params = [(number(v),number(c)) for _,v,c,_ in terms]
    (gaia, _, ref_a, ref_b), = table('cyg61_calibration',
        'modern_arcsec sigma_arcsec ref_a_arcsec ref_b_arcsec',1)
    modern = number(gaia)
    k = (modern-params[2][0])/params[2][1]
    va,vb = [v+k*c for v,c in params[:2]]
    return dict(ModernCyg=gaia, CygRefA=ref_a, CygRefB=ref_b,
                BesselRows='\n'.join(lines), BesselA=rows[0][1], BesselB=rows[1][1], BesselP=rows[2][1],
                BesselErrorA=rows[0][2], BesselErrorB=rows[1][2],
                BesselDiff=f'{abs(a-b):.4f}', BesselZ=f'{abs(a-b)/hypot(ea,eb):.2f}',
                TempA=f'{va:.4f}', TempB=f'{vb:.4f}', TempK=f'{k:.4f}', TempDiff=f'{abs(va-vb):.4f}',
                **{'TempModel'+key:f'{u:.4f} - {-v:.4f} k' for key,(u,v) in zip('ABC',params)},
                BesselMean=f'{(a+b)/2:.5f}', BesselStd=f'{hypot(ea,eb)/2:.4f}',
                BesselD=f'{1/p:.2f}', BesselDErr=f'{ep/p**2:.2f}')


def sirius():
    rows = table('sirius_positions','B_year rho_arcsec sigma_rho_arcsec pa_deg sigma_pa_deg',17)
    if not all(number(r[2]) > 0 and number(r[4]) > 0 for r in rows):
        raise ValueError('Check Sirius position uncertainties')
    orbit = {k:number(v) for k,v,_ in table('sirius_orbit','parameter value sigma',9)}
    a, p, plx, aa = [orbit[k] for k in ('a_arcsec','period_yr','parallax_arcsec','a_A_arcsec')]
    e = orbit['eccentricity']
    i, n, w = [radians(orbit[k]) for k in ('inclination_deg','node_deg','peri_deg')]
    b = a*sqrt(1-e*e)
    # Project (a(cos E - e), b sin E) onto east and north, respectively.
    east = (a*(sin(n)*cos(w)+cos(n)*sin(w)*cos(i)), b*(-sin(n)*sin(w)+cos(n)*cos(w)*cos(i)))
    north = (a*(cos(n)*cos(w)-sin(n)*sin(w)*cos(i)), b*(-cos(n)*sin(w)-sin(n)*cos(w)*cos(i)))
    def project(u,v):
        return rf'{-e*u:.5f}{u:+.5f}*cos(\x){v:+.5f}*sin(\x)'
    axis = a/plx
    mass = axis**3/p**2
    mb = mass*aa/a
    row, = table('sirius_light', 'T_A_K L_A_sun T_B_K L_B_sun '
                                  'sigma_T_A_K sigma_L_A_sun sigma_T_B_K sigma_L_B_sun', 1)
    ta,la,tb,lb = map(number, row[:4])
    ra,rb = sqrt(la)*(T_SUN/ta)**2, sqrt(lb)*(T_SUN/tb)**2
    rho = 3*mb*GM_SUN/G/(4*pi*(rb*R_SUN*1000)**3)
    return dict(SiriusPoints=','.join(f'{r[1]}/{r[3]}' for r in rows),
                SepFirst=rows[0][1], AngleFirst=rows[0][3], SepLast=rows[-1][1], AngleLast=rows[-1][3],
                SiriusEast=project(*east), SiriusNorth=project(*north), SiriusFocus=f'{a*e:.4f}',
                SiriusMajor=a, SiriusMinor=f'{b:.4f}', SiriusAaxis=aa, SiriusPeriod=p, SiriusParallax=plx,
                SiriusAxis=f'{axis:.3f}', SiriusTotal=f'{mass:.3f}', SiriusRatio=f'{aa/a:.4f}',
                SiriusA=f'{mass-mb:.3f}', SiriusB=f'{mb:.3f}', SiriusTA=int(ta), SiriusTB=int(tb),
                SiriusLA=la, SiriusLB=lb, SiriusRA=f'{ra:.2f}', SiriusRB=f'{rb:.5f}',
                SiriusKm=int(round(rb*R_SUN,-1)), SiriusDensity=f'{rho/1e9:.1f}e9',
                SiriusWD=f'{rb*R_SUN/1e4:.4f}', SiriusSlope=f'{log(la)/log(mass-mb):.2f}',
                SiriusPower=round((tb/ta)**4), SolarTemperature=T_SUN,
                HrSun=f'{14*log(40000/T_SUN,16):.4f}',
                HrXA=f'{14*log(40000/ta,16):.4f}', HrYA=f'{log10(la):.4f}',
                HrXB=f'{14*log(40000/tb,16):.4f}', HrYB=f'{log10(lb):.4f}')


def binaries():
    row, = table('pulsar', 'x_A_s x_B_s P_d sin_i '
                            'sigma_x_A_s sigma_x_B_s sigma_P_d sin_i_err_minus sin_i_err_plus', 1)
    x,y,p,s = map(number, row[:4])
    a = C*(x+y)/s
    m = 4*pi**2*a**3/GM_SUN/(p*86400)**2
    result = dict(PulseA=x, PulseB=y, PulsePeriod=f'{p:.8f}', PulseSin=s, PulseAxis=f'{a/1e8:.2f}e8',
                  PulseTotal=f'{m:.2f}', PulseRatio=f'{y/x:.3f}', PulseMA=f'{m*y/(x+y):.2f}',
                  PulseMB=f'{m*x/(x+y):.2f}')
    row, = table('hd209458', 'P_d K_ms M_sun R_sun i_deg Rp_J '
                              'sigma_P_d sigma_K_ms sigma_i_deg sigma_Rp_J', 1)
    p,k,m,r,i,rp = map(number, row[:6])
    t,inc = p*86400,radians(i)
    planet = k/sin(inc)*(t*(m*GM_SUN)**2/(2*pi))**(1/3)/G
    a = (m*GM_SUN*t**2/(4*pi**2))**(1/3)
    ratio = a/(r*R_SUN*1000)
    b, radius = ratio*cos(inc), rp*71492/(r*R_SUN)
    duration = t/pi*asin(sqrt((1+radius)**2-b**2)/(ratio*sin(inc)))
    result.update(HdPeriod=p, HdSpeed=k, HdM=m, HdR=r, HdInclination=i, HdPlanet=rp,
                  HdSeconds=f'{t/1e5:.3f}e5', HdSin=f'{sin(inc):.4f}', HdMass=f'{planet/1e27:.2f}e27',
                  HdJupiter=f'{planet/1.898e27:.2f}', HdAxis=f'{a/1e9:.2f}e9', HdScale=f'{ratio:.2f}',
                  HdRatio=f'{radius:.3f}', HdImpact=f'{b:.2f}', HdDepth=f'{100*radius**2:.1f}',
                  HdTime=f'{duration/3600:.1f}')
    return result


def orion():
    rows = table('orion', 'HR V_mag B_minus_V Teff_K log_L_sun', 2)
    by_hr = {}
    for hr, v, colour, t, l in rows:
        by_hr[hr] = (number(v), number(v)+number(colour), number(t), number(l))
    values = {}
    for key, hr in [('Rigel','1713'), ('Betel','2061')]:
        v,b,t,l = by_hr[hr]
        values.update({key+'V':v, key+'B':f'{b:.2f}', key+'Colour':f'{b-v:.2f}',
                       key+'X':f'{14*log(40000/t,16):.4f}', key+'Y':f'{l:.2f}'})
    values['BetelT'] = int(by_hr['2061'][2])
    for k,band in enumerate('VB'):
        ratio = 10**(-.4*(by_hr['2061'][k]-by_hr['1713'][k]))
        values['Flux'+band] = f'{ratio:.2f}'
        values['Bar'+band] = f'{ratio:.6f}'
    return values


def photometry():
    row, = table('limb','lambda_nm c0 c1 c2 c3 c4 c5',1)
    coeff = list(map(number,row[1:]))
    def excited(t):
        kt = K*t*1000
        thermal = H/sqrt(2*pi*ME*kt)
        return 4e6*exp(-10.2*EV/kt)/(1+exp(-13.6*EV/kt)/(1e20*thermal**3))
    temps = sorted([i/2 for i in range(12,41)] + [9.25,9.75,10.25])
    return dict(LimbWave=row[0], **{'Limb'+k:v for k,v in zip('ABCDEF', row[1:])}, LimbHalf=f'{sum(c/2**i for i,c in enumerate(coeff)):.3f}',
                HydrogenCurve=' '.join(f'({t},{excited(t):.5f})' for t in temps),
                HydrogenMarks=','.join(f'{t}/{excited(t):.5f}' for t in (6,10,15)),
                HydrogenLow=f'{100*excited(6):.1f}', HydrogenMid=f'{excited(10):.1f}',
                HydrogenHigh=f'{excited(15):.1f}')


def spectrum_sequence():
    rows = table('pickles', 'wavelength_A O5V B3V A0V F5V G2V K5V M2V', 301)
    wave, *fluxes = zip(*[list(map(number, r)) for r in rows])
    if list(wave) != list(range(3800,5301,5)):
        raise ValueError('Unexpected spectral sampling')
    result = {}
    for key, flux in zip('OBAFGKM', fluxes):
        if min(flux) <= 0:
            raise ValueError('Nonpositive template flux')
        # Local upper envelope, for displaying line contrasts only.
        result['Spec'+key] = ' '.join(
            f'({wave[i]/10-390:.1f},{flux[i]/sorted(flux[i-20:i+21])[36]:.5f})'
            for i in range(20,281))
    return result


def overlap(k, d):
    """Intersection area of uniform discs with radii 1 and k <= 1."""
    if d >= 1+k:
        return 0.
    if d <= 1-k:
        return pi*k*k
    alpha = acos(min(1,(d*d+1-k*k)/(2*d)))
    beta = acos(max(-1,min(1,(d*d+k*k-1)/(2*d*k))))
    return alpha+k*k*beta-d*sin(alpha)


def eclipses():
    # At t=0 the larger star is nearer. Surface brightness ratio J2/J1.
    k, separation, ratio = .5, 4, .4
    samples = []
    intervals = 400
    for j in range(intervals+1):
        phase = j/intervals
        d = separation*abs(sin(2*pi*phase))
        behind = 1 if .25 < phase < .75 else ratio
        light = 1-behind*overlap(k,d)/(pi*(1+ratio*k*k))
        samples.append(light)
    return dict(EclipseCycle=' '.join(f'({j/intervals},{light:.6f})' for j,light in enumerate(samples)),
                EclipseK=k, EclipseSep=separation, EclipseRatio=ratio,
                EclipseMain=f'{samples[intervals//2]:.3f}', EclipseSecondary=f'{samples[0]:.3f}')


def transit():
    # Uniform brightness. k and b are illustrative and independent of HD 209458.
    k, b = .2, .45
    outer, inner = [sqrt(r*r-b*b) for r in (1+k,1-k)]
    points = []
    for j in range(16):
        x = outer+(inner-outer)*j/15
        d = hypot(x,b)
        area = overlap(k, d)
        points.append(f'({x:.5f},{3-55*area/pi:.5f})')
    return dict(Transit=' '.join(points), ContactOuter=f'{outer:.5f}', ContactInner=f'{inner:.5f}')


if __name__ == '__main__':
    macros('stellar-results', {**orion(), **bessel(), **sirius(), **binaries(), **photometry(), **transit(), **eclipses(), **spectrum_sequence()})
