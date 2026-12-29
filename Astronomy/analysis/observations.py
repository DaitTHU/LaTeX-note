"""Geometry from catalogue entries, calendar times and lunar eclipse readings."""
from datetime import date, datetime, timedelta
from math import acos, cos, degrees, radians, sin, sqrt

from common import macros, number, table
from star_fields import angle, catalogue
from solar_system import EARTH_RADIUS_KM


def direction(lat,lon):
    a,b = radians(lat),radians(lon)
    return cos(a)*cos(b), cos(a)*sin(b), sin(a)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def lunar():
    row, = table('lunar_parallax','lat_A lon_A lat_B lon_B south_deg peak_south_min end_south_min peak_lon_deg peak_lon_min '
                 'end_lon_deg end_lon_min peak_min_UT end_min_UT photo_min_UT offset_diameters '
                 'moon_arcmin umbra_arcmin sun_radius_arcmin',1)
    (lat,lon,lat2,lon2,south,da,db,pa,ma,pb,mb,start,end,t,offset,size,shadow,sun) = map(number,row)
    alpha = pa+ma/60
    beta = pb+mb/60
    phase = (t-start)/(end-start)
    dec = -south-(da+(db-da)*phase)/60
    sub = alpha+(beta-alpha)*phase
    earth = EARTH_RADIUS_KM
    b = [earth*(v-u) for u,v in zip(direction(lat,lon),direction(lat2,lon2))]
    n = direction(dec,sub)
    length = sqrt(dot(b,b))
    along = dot(b,n)
    proj = sqrt(length**2-along**2)
    theta = radians(size/60)
    dist = proj/(offset*theta)
    check = earth/radians((shadow/2+sun)/60)
    # 在月球距离处，半影外半径与本影半径之差约为太阳视直径。
    penumbra = shadow + 4*sun
    return dict(LatA=abs(lat), LonA=lon, LatB=lat2, LonB=lon2, SubLat=f'{abs(dec):.1f}',
                MoonStart=f'{int(pa)};{ma}', MoonEnd=f'{int(pb)};{mb}',
                MoonElapsed=f'{t-start:.1f}', MoonSpan=f'{end-start:.1f}', MoonLon=f'{sub:.1f}',
                Baseline=r',\,'.join(f'{v:.0f}' for v in b), MoonDir=r',\,'.join(f'{v:.3f}' for v in n),
                BaselineKm=int(round(length,-1)), Along=int(round(-along,-1)), Across=int(round(proj,-1)),
                MoonBias=round(100*(length/proj-1)), MoonSize=size, MoonOffset=offset,
                MoonParallax=f'{offset*theta:.4f}', MoonDist=f'{dist/1e5:.1f}e5',
                MoonRadius=f'{proj/(2*offset*1e3):.1f}e3', ShadowSize=shadow,
                ShadowRadius=shadow/2, PenumbraSize=penumbra, SunSize=sun, MoonCheck=f'{check/1e5:.1f}e5',
                MoonPred=f'{proj/(check*theta):.1f}')


def stars():
    stars = {s['HR']:(angle(s['Dec']),angle(s['RA'])*15) for s in catalogue()}
    def separation(a,b):
        return degrees(acos(dot(direction(*stars[a]),direction(*stars[b]))))
    def dms(value):
        deg,rem = divmod(round(abs(value)*3600),3600)
        return f'{deg};{rem//60:02d};{rem%60:02d}'
    (d1,a1),(d2,a2) = stars['1713'],stars['2061']
    short,long = separation('4295','4301'),separation('4301','424')
    mins,sec = divmod(round((a2-a1)*240,1),60)
    return dict(RigelAlt=dms(50+d1), BetelAlt=dms(50+d2), RigelDec=dms(d1), BetelDec=dms(d2),
                OrionMin=int(mins), OrionSec=f'{sec:.1f}', OrionRA=f'{a2-a1:.4f}',
                OrionSep=f'{separation("1713","2061"):.2f}', DipperSep=f'{short:.2f}',
                PoleSep=f'{long:.2f}', PoleRatio=f'{long/short:.2f}')


def lines():
    values = dict(table('lines','line air_nm',6))
    factor = 1.05
    result = dict(Balmer=','.join(v+'/\\'+k for k,v in values.items() if not k.startswith('Na')),
                  SpectralFactor=factor, SpectralZ=f'{factor-1:.4f}')
    for key in ('alpha','beta'):
        v = number(values[key])
        result[key.title()+'Lab'] = values[key]
        result[key.title()+'Shift'] = f'{v*(factor-1):.2f}'
        result[key.title()+'Received'] = f'{v*factor:.2f}'
    for key,tag in [('NaD2','Blue'), ('NaD1','Red')]:
        result['Sodium'+tag] = values[key]
        result['Sodium'+tag+'Label'] = f'{number(values[key]):.3f}'
    return result


def almanac():
    sol, first, term, last = table('almanac','event date_Beijing time_Beijing',4)
    def day(row):
        return date.fromisoformat(row[1])
    def label(dt):
        return f'{dt.month} 月 {dt.day} 日'
    def time(row):
        return datetime.fromisoformat(row[1]+'T'+row[2])
    def clock(row):
        dt = time(row)
        return f'{dt.hour} 时 {dt.minute:02d} 分'
    if not day(sol) < day(first) < day(term) == day(last):
        raise ValueError('Check the leap month argument')
    h,m = divmod(int((time(last)-time(term)).total_seconds()/60),60)
    return dict(FirstMoon=label(day(first)), NextMoon=label(day(last)), Dashu=label(day(sol)),
                FirstTime=clock(first), LastTime=clock(last),
                TermTime=clock(term), LeapLast=label(day(last)-timedelta(days=1)),
                LeapTime=f'{h} 小时 {m} 分', LeapDays=(day(last)-day(first)).days)


if __name__ == '__main__':
    values = {**lunar(), **stars(), **lines(), **almanac()}
    for tag in ('MoonStart','MoonEnd','RigelAlt','BetelAlt','RigelDec','BetelDec'):
        values[tag] = r'\ang{' + values[tag] + '}'
    macros('observations',values)
