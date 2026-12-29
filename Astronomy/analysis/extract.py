"""Create compact catalogue extracts. See data/README.md for queries and file names."""
import csv
import json
import sys
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path
from zipfile import ZipFile

from common import DATA
from star_fields import angle


def ecliptic(star):
    a, d, tilt = map(radians, (15*angle(star['RA']), angle(star['Dec']), 23.4393))
    x, y, z = cos(d)*cos(a), cos(d)*sin(a), sin(d)
    y, z = y*cos(tilt) + z*sin(tilt), z*cos(tilt) - y*sin(tilt)
    return degrees(atan2(y, x)) % 360, degrees(atan2(z, hypot(x, y)))


def mars_field(star):
    lon, lat = ecliptic(star)
    return 63 < lon < 89 and -2 < lat < 4 and float(star['V']) <= 6.5


def save(dest, name, columns, rows):
    with (dest / (name+'.csv')).open('w', encoding='utf-8', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows(rows)


def asteroids(source, dest):
    fields = 'pdes class epoch a e i om w ma H'
    rows = []
    for group, count in [('MBA', 1400), ('TJN', 400)]:
        result = json.loads((source / (group + '.json')).read_text(encoding='utf-8'))
        if (result['fields'] != fields.split() or len(result['data']) != count
                or any(row[1] != group for row in result['data'])):
            raise ValueError(f'Unexpected SBDB response for {group}')
        rows.extend(result['data'])
    save(dest, 'asteroids', fields, rows)


def bright(path, dest):
    stars = json.loads(path.read_text(encoding='utf-8'))
    save(dest, 'bright_stars', 'HR RA Dec V',
         ((s['HR'], s['RA'], s['Dec'], s['V']) for s in stars
          if float(s['V']) <= 6 or mars_field(s)))


def gaia(catalog, m45, m67, dest):
    groups = {}
    for row in catalog.read_text(encoding='utf-8').splitlines():
        fields = row.split()
        if len(fields) > 1 and fields[1] in ('Pleiades', 'NGC2682'):
            groups.setdefault(fields[1], set()).add(fields[0])
    for name, stars in [('Pleiades', m45), ('NGC2682', m67)]:
        rows = [line.split() for line in stars.read_text(encoding='utf-8').splitlines()]
        save(dest, name, 'Source Gmag BP_RP',
             (row for row in rows if len(row) == 3 and row[0] in groups[name]))


def sparc(path, dest):
    with ZipFile(path) as archive:
        for galaxy in ['NGC3198', 'DDO154']:
            rows = archive.read(galaxy + '_rotmod.dat').decode('ascii').splitlines()
            save(dest, galaxy, 'R_kpc Vobs_kms err_kms Vgas_kms Vdisk_kms Vbul_kms',
                 (line.split()[:6] for line in rows if line and line[0].isdigit()))


if __name__ == '__main__':
    if sys.argv[1] == '--asteroids':
        asteroids(Path(sys.argv[2]), DATA)
        sys.exit()
    source = Path(sys.argv[1])
    bright(source / 'bsc5-short.json', DATA)
    gaia(source / 'members.tsv', source / 'm45.tsv', source / 'm67.tsv', DATA)
    sparc(source / 'Rotmod_LTG.zip', DATA)
