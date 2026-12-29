"""Write the LAB spectral slice and rotation curves for section 5.2.

Run lab_plane.py on lab1deg.fit for LAB and extract.py on Rotmod_LTG.zip for SPARC.

McClure-Griffiths & Dickey 2016 Table 1:
https://content.cld.iop.org/journals/0004-637X/831/2/124/revision1/apjaa3b0at1_mrt.txt
SPARC: Lelli, McGaugh & Schombert 2016, Table 2:
https://astroweb.case.edu/SPARC/Rotmod_LTG.zip

The resulting TeX file ships with the atlas. No downloads are needed to typeset it.
"""
import math
from statistics import mean, stdev
from lab_plane import HEADER, LONGITUDES, VELOCITIES
from common import DATA, OUTPUT, macros, number, table

# Parameters shared by the rendered images and their vector overlays.
TILT = 60
INTERVAL = 30  # km/s between isovelocity curves
LENS_RADIUS = .14
OFFSETS = (.9, .35, 0.)  # source positions in Einstein radii


def curve(stream, name, points):
    stream.write("\\def\\astDyn" + name + "{plot coordinates {\n")
    for k in range(0, len(points), 5):
        stream.write("  " + " ".join(f"({x:.5f},{y:.4f})" for x, y in points[k:k+5]) + "\n")
    stream.write("}}\n")


def lab_plane():
    """Calibrate native LAB samples. Keep negative noise in the line profile."""
    rows = table('lab_plane', ' '.join(HEADER), len(VELOCITIES))
    plane = {}
    for v, (velocity, *raw) in zip(VELOCITIES, rows):
        if v != int(velocity):
            raise ValueError('Unexpected LAB velocity grid')
        for lon, value in zip(LONGITUDES, raw):
            temperature = 70 + .0025*int(value)
            if int(value) == 31000 or abs(temperature+1) < .01:
                raise ValueError('Missing LAB sample')
            plane[lon, v] = temperature
    return plane


def lab_plot(stream):
    plane = lab_plane()
    curve(stream, 'Profile', [(plane[30,v],v) for v in VELOCITIES])
    peak = max(VELOCITIES, key=lambda v: plane[30,v])
    stream.write(r'\def\astLABMax{' + f'{plane[30,peak]:.4f}' + '}\n')
    # Equally spaced temperature scale. The colour key uses the same palette.
    stream.write(r'\def\astLABImage{' + '\n')
    for (lon,v), t in plane.items():
        colour = round(max(0, min(140,t)))
        stream.write(rf'\fill[lab{colour}] ({lon-2.5},{v-1}) rectangle ++(5,2);'+'\n')
    stream.write('}\n')
    return peak


def milky_way(stream, data, peak):
    r0, v0, slope, intercept = map(number,table('galaxy_model','R0_kpc V0_kms slope intercept',1)[0])
    def transform(lon,v):
        proj = math.sin(math.radians(lon))
        return r0*proj, v + v0*proj
    pairs = [list(map(number, line.split()[:2])) for line in data if line and line[0].isdigit()]
    if len(pairs) != 748 or pairs[0] != [18.412, 134.17]:
        raise ValueError('Unexpected terminal velocity table')
    curve(stream, "Terminal", pairs)
    curve(stream, "Galaxy", [transform(lon,v) for lon,v in pairs])
    values = dict(LABPeak=peak, SolarR=r0, SolarV=int(v0), HIModel='--'.join(
        f'({r},{v0*(intercept+slope*r/r0):.5f})' for r in (3,8)))
    for tag, lon in [('A',29.982),('B',66.968)]:
        v, = [speed for l,speed in pairs if l == lon]
        r,speed = transform(lon,v)
        values['HILon'+tag] = lon
        values['HIObs'+tag] = v
        values['HIR'+tag] = f'{r:.2f}'
        values['HIV'+tag] = f'{speed:.1f}'
        if tag == 'A':
            values['HIPoint'] = f'{r:.5f},{speed:.5f}'
    coma = table('coma','velocity_kms possible_interloper',8)
    speeds = [number(v) for v,_ in coma]
    reduced = [number(v) for v,flag in coma if flag=='0']
    if len(reduced) != 7 or coma[-1][1] != '1':
        raise ValueError('Check the flagged final Coma galaxy')
    values.update(ComaSample=r',\ '.join(v for v,_ in coma), ComaMean=f'{mean(speeds):g}',
                  ComaStd=round(stdev(speeds)), ComaReduced=round(stdev(reduced)))
    macros('velocity-results', values)


def rotation_samples(galaxy):
    data = table(galaxy, 'R_kpc Vobs_kms err_kms Vgas_kms Vdisk_kms Vbul_kms',
                 43 if galaxy == 'NGC3198' else 12)
    points = [tuple(map(number, row)) for row in data]
    if any(bulge or err < 0 for _,_,err,_,_,bulge in points):
        raise ValueError('Expected bulgeless galaxy and non-negative errors')
    return points


def disk(stream, galaxy, name):
    points = rotation_samples(galaxy)
    stream.write("\\def\\astDyn" + name + "Points{%\n")
    for k, (r, v, error, gas, disk_v, _) in enumerate(points):
        # A negative error-bar endpoint allowed by a noisy measurement is clipped at the frame.
        stream.write(f"  {r}/{v}/{error}" + ("," if k < len(points)-1 else "") + "%\n")
    stream.write("}\n")
    for upsilon, tag in [(0.5, "Half"), (1, "One")]:
        curve(stream, name + tag, [
            (r, math.sqrt(gas * abs(gas) + upsilon * vd * abs(vd)))
            for r, _, _, gas, vd, _ in points])


    return {r:(v, gas, vd) for r,v,_,gas,vd,_ in points}


def example(spiral, dwarf):
    rows = []
    values = dict(FieldTilt=TILT, FieldStep=INTERVAL, LensRadius=LENS_RADIUS,
                  LensOffset=OFFSETS[0], LensOffsets=','.join(
                      f'{u:g}/{letter}' for u,letter in zip(OFFSETS,'cde')))
    for tag, r in [('Inner',6.74), ('Outer',44.08)]:
        v, gas, stellar = spiral[r]
        rows.append(f'{r} & {v:g} & {gas:.2f} & {stellar:.2f}' + r'\\')
        upsilon = (v**2 - gas*abs(gas))/(stellar*abs(stellar))
        values[tag+'Ratio'] = f'{upsilon:.2f}'
        if tag == 'Inner':
            inner = upsilon
    bar = math.sqrt(gas**2 + .5*stellar**2)
    halo = r*(v**2-bar**2)/4.301e-6
    values.update(DiskRows='\n'.join(rows), DiskR=r, DiskBar=f'{bar:.1f}',
                  DiskPrediction=round(math.sqrt(gas**2+inner*stellar**2)),
                  HaloMass=f'{halo/1e11:.2f}')
    values['DwarfR'] = 4.94
    v, gas, stellar = dwarf[values['DwarfR']]
    values.update(DwarfSpeed=v, DwarfBar=f'{math.sqrt(gas**2+.5*stellar**2):.1f}')
    macros('disk-results', values)


if __name__ == "__main__":
    with (OUTPUT / "dynamics_data.tex").open("w", encoding="utf-8") as stream:
        stream.write("% Generated by dynamics_data.py from LAB, terminal velocities and SPARC.\n")
        peak = lab_plot(stream)
        milky_way(stream, (DATA / "apjaa3b0at1_mrt.txt").read_text(encoding="ascii").splitlines(), peak)
        example(disk(stream, "NGC3198", "Spiral"), disk(stream, "DDO154", "Dwarf"))
