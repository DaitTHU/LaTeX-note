"""Compare two optional local downloads to the saved extracts, without network access."""
import argparse
from calendar import month_abbr
from pathlib import Path
import re

from common import table
from star_fields import messier


def horizons(path):
    data = path.read_text(encoding='utf-8')
    for item in ('Mars Barycenter (4)', 'Earth (399)', 'GEOCENTRIC', 'DE441',
                 'Mixed Julian/Gregorian', 'R.A.___(ICRF)', 'DEC____(ICRF)'):
        if item not in data:
            raise ValueError(f'Missing Horizons field {item}')
    result = []
    for line in data.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
        stamp, _, _, ra, dec, _ = [s.strip() for s in line.split(',')]
        day, time = stamp.split()
        year, month, d = day.split('-')
        result.append([f'{year}-{list(month_abbr).index(month):02d}-{d}', time, ra, dec])
    if result != table('mars_643', 'date_julian time_ut1 ra_deg dec_deg', 57):
        raise ValueError('Horizons ephemeris differs from mars_643.csv')


def seds(path):
    data = path.read_text(encoding='latin-1')
    rows = {int(n): fields.split()[:9] for n, fields in
            re.findall(r'</a>(\d{3})\s+([^\n]+)', data)}
    for i, _, row in messier():
        if rows.get(i) != row[1:10]:
            raise ValueError(f'M{i} differs from SEDS: {rows.get(i)} / {row[1:10]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('horizons', type=Path)
    parser.add_argument('seds', type=Path)
    args = parser.parse_args()
    horizons(args.horizons)
    seds(args.seds)
    print('Matched 57 Horizons positions and 16 SEDS records through the diameter column.')
