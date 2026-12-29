"""Build galactic-data.tex with Python 3 and the two input catalogues.

python3 galactic_data.py
Use the same file as star_fields.py for Hoffleit & Warren V/50 and the
2010 edition of https://physics.mcmaster.ca/~harris/mwgc.dat (Part I).
Cepheid records below are from the published tables cited in chapter 5.
"""

from math import atan2, cos, log, log10, pi, radians, sin, sqrt
from statistics import mean, median, stdev

from common import DATA, OUTPUT, fit, macros, number, table
from star_fields import angle, catalogue

LEAVITT = table('leavitt', 'HV period_d max_mag min_mag', 25)
DIRECT = [row for row in table('direct', 'ID period_d V I', 38) if row[2] and row[3]]
PLATES = table('m31_v1', 'JD_minus_2420000 plate quality multiple m_pg fainter_than', 60)
V1 = [(number(jd),number(mag)) for jd,_,_,_,mag,limit in PLATES if mag and not limit]
if len(DIRECT) != 36 or len(V1) != 36 or any(m and limit for *_,m,limit in PLATES):
    raise ValueError('Check missing bands and magnitude limits')
cal, = table('cepheid_calibration', 'R W_intercept W_slope V1_epoch_JD_minus_2420000 V1_period_d '
              'sigma_W_intercept sigma_W_slope', 1)
R, ZERO, SLOPE, EPOCH, PERIOD = map(number, cal[:5])


def fold_v1(out):
    # Epoch and period from Table III, p. 119. Retain fractional cycles.
    out.write("% Hubble (1929), Table I, p. 112. V1, two trial phases, m_pg.\n")
    out.write(r"\newcommand{\galPhases}{%" + "\n")
    for jd, mag in V1:
        phase1, phase2 = (((jd - EPOCH) / p) % 1 for p in (31, PERIOD))
        out.write(rf"  \galEpoch{{{phase1:.5f}}}{{{phase2:.5f}}}{{{mag}}}" + "\n")
    out.write("}\n")


def coordinates(star):
    """Return longitude in [-pi,pi), sin(latitude), and visual magnitude."""
    d = radians(angle(star["Dec"]))
    w = radians(15 * angle(star["RA"]) - 192.85948)
    i = radians(27.12825)
    z = sin(d)*sin(i) + cos(d)*cos(i)*cos(w)
    lon = radians(32.93192) + atan2(sin(d)*cos(i) - cos(d)*sin(i)*cos(w),
                                    cos(d)*sin(w))
    return (lon + pi) % (2*pi) - pi, z, float(star["V"])


def sky(out, catalogue, values):
    stars = [coordinates(s) for s in catalogue if "V" in s and s.get("Dec") and s.get("RA")]
    bins = [0] * 10
    for lon, z, mag in stars:
        if mag <= 5:
            bins[min(int(abs(z)*10), 9)] += 1
    count = sum(bins)
    deeper = sum(v <= 6 for _, _, v in stars)
    values.update(GalBins=','.join(map(str,bins)), GalExpected=f'{count/10:g}',
                  GalCount=count, GalDeeper=deeper, GalRatio=f'{deeper/count:.2f}',
                  GalFirst=bins[0], GalLast=bins[-1], GalContrast=f'{bins[0]/bins[-1]:.2f}')
    out.write(r"""% !TeX root = ../figures/tikz.tex
% 直接用于 galactic.tex 的排版数据。所有星点均为星表条目。
% Hoffleit & Warren V/50, HR entries with V <= 5, J2000.0.
% Hammer projection centered at l=0. Coordinates in cm with semimajor axis 4 cm.
% Galactic pole (192.85948, 27.12825), node longitude 32.93192 deg (Gaia DR1 §3.1).
\newcommand{\galStarMap}{%
""")
    for lo, hi, radius in [(4, 5, .0098), (3, 4, .015), (2, 3, .021), (1, 2, .030), (-3, 1, .041)]:
        points = []
        for lon, z, mag in stars:
            if lo < mag <= hi:
                c = sqrt(1 - z*z)
                den = sqrt(1 + c*cos(lon/2))
                x, y = -4*c*sin(lon/2)/den, 2*z/den
                points.append(f"({x:.3f},{y:.3f})circle({radius})")
        for start in range(0, len(points), 15):
            out.write(r"\fill[white] " + " ".join(points[start:start+15]) + ";\n")
    out.write("}\n")


def globular(out, catalogue_text, values):
    rows = catalogue_text.split("R_Sun")[1].split("________")[0].splitlines()[1:]
    clusters = [tuple(map(float, line.split()[-3:])) for line in rows if line.strip()]
    if len(clusters) != 157:
        raise ValueError('Expected Harris 2010 edition')
    # Sun and one real cluster in the two projections of the schematic galaxy.
    target, = (row for row in rows if row.strip().startswith("NGC 5466 "))
    gx, gy, gz = target.split()[-3:]
    centre, = table('gravity_s2', 'R0_pc stat_pc sys_pc', 1)
    values.update(ExampleGX=gx, ExampleGY=gy, ExampleGZ=gz)
    for tag, val in zip(('SgrDistance','SgrStat','SgrSys'), centre):
        values[tag] = f'{number(val)/1000:.3f}'
    med = [median(col) for col in zip(*clusters)]
    toward = sum(cos(radians(float(line.split()[-7]))) > 0 for line in rows if line.strip())
    visible = [(x,y,z) for x,y,z in clusters if -12 <= x <= 28 and abs(y) <= 20 and abs(z) <= 20]
    values.update(ClusterMed=','.join(f'{v:.1f}' for v in med), ClusterX=f'{med[0]:g}',
                  ClusterToward=toward, ClusterAway=len(clusters)-toward, ClusterShown=len(visible),
                  ClusterHigh=sum(abs(z) > 3 for _,_,z in clusters))
    out.write(r"""% Harris 1996 (2010 edition), AJ 112,1487. Original catalogue freely available at
% https://physics.mcmaster.ca/~harris/mwgc.dat. Part I, (X,Y,Z) in kpc.
% Clipped to [-12,28] x [-20,20] x [-20,20] kpc to compare two views of the same sample.
\newcommand{\galGlobular}{%
""")
    for x, y, z in visible:
        out.write(rf"  \galPoint{{{x}}}{{{y}}}{{{z}}}" + "\n")
    out.write("}\n")


def variables(out, name, data):
    out.write(r"\newcommand{\gal" + name + "}{%\n")
    for line in data:
        out.write(r"  \galObs{" + "}{".join(line) + "}\n")
    out.write("}\n")


def cepheids():
    values = {}
    row, = table('delta_cephei','period_d V A_V parallax_mas sigma_mas V_slope V_intercept '
                 'sigma_A_V sigma_V_slope sigma_V_intercept',1)
    period, v, av, plx, err, slope, zero = map(number,row[:7])
    mv = v-av-10+5*log10(plx)
    values.update(CepPeriod=period, CepV=row[1], CepExt=av, CepPlx=plx, CepErr=err,
                  CepD=round(1000/plx), CepAbs=f'{mv:.2f}', CepStd=f'{5*err/(log(10)*plx):.3f}',
                  CepSlope=slope, CepSingle=f'{mv-slope*log10(period/10):.2f}', CepZero=zero)
    periods = {row[0]: tuple(map(number, row[1:])) for row in LEAVITT}
    for key, hv in [('Short','1505'), ('Long','818'), ('Longest','821')]:
        values[key+'Period'], values[key+'Mag'], _ = periods[hv]
    values['LongestPeriod'] = f"{values['LongestPeriod']:g}"
    x = [log10(p/10) for p,_,_ in periods.values()]
    for col, tag in [(1, 'Max'), (2, 'Min')]:
        a,b = fit(x, [row[col] for row in periods.values()])
        values[tag+'Fit'] = f'({a:.2f},{b:.2f})'
        values[tag+'Line'] = ' -- '.join(f'({u},{17-a-b*(u-1):.6f})' for u in (.09,2.13))
    stars = table('benedict', 'star log_period_d M_W sigma_W', 10)
    values['Benedict'] = ','.join(f'{p}/{-number(m)}' for _,p,m,_ in stars)
    moduli = []
    for star, period, v, i in DIRECT:
        p, vm, im = map(number, (period,v,i))
        w = vm - R*(vm-im)
        absolute = ZERO + SLOPE*log10(p/10)
        mu = w-absolute
        moduli.append(mu)
        if star == '7381':
            values.update(DirectPeriod=period, DirectV=v, DirectI=i, DirectW=f'{w:.3f}',
                          DirectAbs=f'{absolute:.3f}', DirectMu=f'{mu:.3f}',
                          DirectD=round(10**((mu-10)/5)), DirectPoint=f'{log10(p):.6f},{21-w:.6f}')
    middle = median(moduli)
    values.update(DirectMedian=f'{middle:.2f}', DirectMean=f'{mean(moduli):.2f}',
                  DirectStd=f'{stdev(moduli):.2f}', DirectDistance=round(10**((middle-10)/5)),
                  DirectLine=f'{21-middle-ZERO:.6f}', DirectR=R, DirectZero=ZERO,
                  DirectSlope=-SLOPE, BenedictLine=f'{-3-ZERO:.6f}')
    (first,mag), (second,other) = V1[4], V1[12]
    if mag != other:
        raise ValueError('Select two equal-magnitude V1 observations')
    values.update(FoldMag=mag, DirectCoeff=f'{R-1:.2f}',
                  DirectSigma=f'{.05*sqrt((R-1)**2+R**2):.2f}')
    a,b = [((t-EPOCH)/PERIOD)%1 for t in (first,second)]
    values.update(FoldEpoch=cal[3], FoldPeriod=cal[4], FoldA=first, FoldB=second,
                  FoldSep=f'{second-first:.1f}', FoldError=f'{second-first-6*31:.1f}',
                  FoldSix=f'{6*PERIOD:.2f}', FoldPhaseA=f'{a:.4f}', FoldPhaseB=f'{b:.4f}',
                  FoldDiff=f'{min(abs(a-b),1-abs(a-b)):.4f}')
    return values


if __name__ == "__main__":
    values = cepheids()
    with (OUTPUT / "galactic-data.tex").open("w", encoding="utf-8") as stream:
        sky(stream, catalogue(), values)
        globular(stream, (DATA / "mwgc.dat").read_text(encoding="utf-8"), values)
        stream.write("% Leavitt 1912, Harvard Circular 173, Table I (HV, P/d, max, min).\n")
        variables(stream, "Leavitt", LEAVITT)
        stream.write("% DIRECT IV (Kaluzny et al. 1999), Table 2, M31D. ID, P/d, flux-weighted V,I.\n"
                     "% Table rows V5565 and V7483 lack I in the field, so they are omitted.\n")
        variables(stream, "Direct", DIRECT)
        fold_v1(stream)
    macros("galactic-results", values)
