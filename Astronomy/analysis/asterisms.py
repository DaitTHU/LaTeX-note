"""Chinese asterisms, mansion widths and the bright-star cross-index.

The regular build is offline.  For re-extraction from the four pinned originals
see data/asterisms_notes.md.  Stellarium and HYG data adapted under CC BY-SA 4.0.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re

from common import DATA, OUTPUT, macros, table
from star_fields import angle, catalogue, plate

SOURCES = {
    'index.json': 'c2f5398613788763ba23b7932bb4543ef208440f7f4fa16022d4fe4619a0d1b8',
    'desc.md': '5e7dcba6da2c2001edd90276c416a782b53d7ef5ad3a1f684d4096fe682da400',
    'hyg.csv': 'd9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd',
    'all.json': 'e2ce465a19d98d868ac6117c9d612df2683c273c87ea70b426eb92d7b9e4834e',
}
GREEK = dict(zip(('Alp Bet Gam Del Eps Zet Eta The Iot Kap Lam Mu Nu Xi Omi Pi '
                  'Rho Sig Tau Ups Phi Chi Psi Ome').split(), 'αβγδεζηθικλμνξοπρστυφχψω'))
# Additional sight lines and examples cited in the text or on the finder charts.
EXTRA = {264, 403, 542, 1165, 1497, 1910, 4554, 4660, 5993, 5997, 8085, 8571}
BRIGHT = 'HR chinese bayer proper spectrum'
GROUPS = 'region name primary added source_id defining_HIP lines'
MEMBERS = 'id HR RA_h Dec_deg mag con designation native'
# All other line endpoints use the Hipparcos identifier in HYG. Retain the
# missing ones by ID only, without assigning the measurements of a companion.
UNLOCATED = {'55203': 'UMa', '78727': 'Sco', '115125': 'Aqr',
             '5350358584482202880': 'Car'}
CLUSTERS = {'DSO:NGC6231': ('Sco', 'NGC 6231'), 'DSO:NGC6475': ('Sco', 'M7'),
            'DSO:NGC2632': ('Cnc', 'M44')}


def designation(h):
    """Bayer or Flamsteed designation with the associated constellation."""
    if h['bayer']:
        letter, _, num = h['bayer'].partition('-')
        return GREEK[letter] + num + ' ' + h['con']
    if h['flam']:
        return h['flam'] + ' ' + h['con']
    return ''


def write_input(directory, name, fields, rows):
    with (directory / ('asterism_' + name + '.csv')).open(
            'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)


def extract(path, dest):
    """Keep the printed counts independent of the plotting polyline data."""
    for source, digest in SOURCES.items():
        if hashlib.sha256((path / source).read_bytes()).hexdigest() != digest:
            raise ValueError('Recheck catalogue revision for ' + source)
    data = json.loads((path / 'index.json').read_text(encoding='utf-8'))
    section = (path / 'desc.md').read_text(encoding='utf-8').split(
        '### The list of Xingguans')[1].split('###')[0]
    stars = {s['HR']: s for s in catalogue()}
    bsc = {s['HR']: s for s in json.loads((path / 'all.json').read_text(encoding='utf-8'))}
    for hr, s in stars.items():
        for column in ('RA', 'Dec', 'V'):
            if s[column] != bsc[hr]['Vmag' if column == 'V' else column]:
                raise ValueError('Different Bright Star Catalogue records for HR ' + hr)
    with (path / 'hyg.csv').open(encoding='utf-8', newline='') as f:
        hyg = {s['hip']: s for s in csv.DictReader(f) if s['hip']}
    by_hr = {s['hr']: s for s in hyg.values() if s['hr']}

    lunar = data['lunar_system']
    defining = dict(zip([s['native'] + '宿' for s in lunar['names']],
                        lunar['defining_stars']))
    selection = {hr for hr, s in stars.items() if float(s['V']) <= 2.4}
    selection.update(str(hr) for hr in EXTRA)
    selection.update(hyg[str(i)]['hr'] for i in defining.values())

    def native(key):
        if key.startswith('DSO:'):
            ref = key.replace('DSO:NGC', 'NGC ')
        else:
            ref = ('Gaia DR3 ' if len(key) > 8 else 'HIP ') + key
        return data['common_names'][ref][0]['native']

    bright = []
    for hr in sorted(selection, key=int):
        h = by_hr.get(hr)
        if hr == '4731':
            name, code, proper = '十字架二', 'α2 Cru', ''
        elif hr == '5958':
            name, code, proper = '', 'T CrB', ''
        else:
            # Alpha Centauri B shares its traditional name with A.
            name = native('71683' if hr == '5460' else h['hip'])
            code, proper = designation(h), h['proper']
        bright.append([hr, name, code, proper, bsc[hr]['SpType']])
    write_input(dest, 'bright', BRIGHT, bright)

    figures = {item['common_name']['native']: item for item in data['constellations']}
    nodes, groups = set(), []
    for row in section.splitlines():
        if not row.startswith('|<notr>'):
            continue
        fields = re.sub(r'<[^>]+>', '', row).strip('|').split('|')
        name, _, _, count, added = (i.strip() for i in fields)
        if not count:
            region = name
            continue
        key = name.rstrip('*')
        if key == '土司空':
            # Index 260 has the Cetus star. Index 264, labelled 奎宿 in
            # index.json, is actually the empty outline (see the audit).
            key = '土司空' if region == '奎宿' else '土司空(奎宿)'
        if key not in figures:
            key += '(' + region + ')'
        item = figures.pop(key)
        for polyline in item['lines']:
            nodes.update(str(i) for i in polyline)
        lines = ';'.join(' '.join(map(str, p)) for p in item['lines'])
        groups.append([region, name, count, added, item['id'].split()[-1],
                       defining.get(name, ''), lines])
    if figures or len(groups) != 318:
        raise ValueError('Unmapped Chinese asterism')
    write_input(dest, 'groups', GROUPS, groups)

    members = []
    for key in sorted(nodes):
        name = native(key)
        if key not in hyg:
            con = UNLOCATED[key] if key in UNLOCATED else CLUSTERS[key][0]
            members.append([key, '', '', '', '', con, '', name])
            continue
        h = hyg[key]
        hr, con = h['hr'], h['con']
        # Reuse the volume's coordinates and keep no second copy of its names.
        position = ['', '', ''] if hr in stars else [h[c] for c in ('ra', 'dec', 'mag')]
        label = ['', ''] if hr in selection else [designation(h), name]
        members.append([key, hr, *position, con, *label])
    write_input(dest, 'members', MEMBERS, members)


def load_data():
    from sky_atlas import deep_sky
    stars = {s['HR']: dict(ra=15 * angle(s['RA']), dec=angle(s['Dec']), v=float(s['V']))
             for s in catalogue()}
    bright = {hr: dict(hr=hr, name=name, code=code, proper=proper, spectrum=spectrum,
                       **stars[hr]) for hr, name, code, proper, spectrum in
              table('asterism_bright', BRIGHT, 120)}
    objects = deep_sky()
    members = {}
    for key, hr, ra, dec, mag, con, code, name in table('asterism_members', MEMBERS, 1406):
        if hr in stars:
            if ra or dec or mag:
                raise ValueError('Repeated position for HR ' + hr)
            pos = stars[hr]
        elif ra and dec and mag:
            pos = dict(ra=15 * float(ra), dec=float(dec), v=float(mag))
        elif key in CLUSTERS:
            a, d = objects[CLUSTERS[key][1]]
            pos = dict(ra=a, dec=d)
        elif key in UNLOCATED:
            pos = {}
        else:
            raise ValueError('No position for ' + key)
        if hr in bright:
            if name or code:
                raise ValueError('Repeated name for HR ' + hr)
            name, code = bright[hr]['name'], bright[hr]['code']
        if not code:
            if key in CLUSTERS:
                code = key.replace('DSO:NGC', 'NGC ')
            else:
                code = 'HR ' + hr if hr else 'HIP ' + key
        members[key] = dict(key=key, hr=hr, name=name.partition('[')[0],
                            code=code, con=con, **pos)

    groups = []
    for zone, name, n, plus, number, hip, lines in table('asterism_groups', GROUPS, 318):
        paths = [line.split() for line in lines.split(';') if line]
        # A connecting line may lead to another asterism's main star. Include
        # only points with a matching native name. Twelve States is a composite.
        base = name.partition('(')[0]
        ids = {key for path in paths for key in path if
               members[key]['name'].startswith(base) or base == '十二国'}
        if bool(ids) != ((n, plus) != ('/', '/')):
            raise ValueError('No matching star for ' + name)
        if hip and (hip not in ids or members[hip]['name'] != name + '一'):
            raise ValueError('Check determinative star for ' + name)
        # Prefer an easily located bright representative. Keep uncertainty marks.
        rep = min((members[i] for i in ids),
                  key=lambda s: (s.get('v', math.inf), s['key']), default=None)
        groups.append(dict(zone=zone, name=name, n=n, plus=plus, id=number, ids=ids,
                           paths=paths, hip=hip, rep=rep))
    if (len(bright) != 120 or len(members) != 1406
            or len({g['id'] for g in groups}) != len(groups)):
        raise ValueError('Repeated identifier')
    return stars, bright, members, groups


SYMBOLS = ('东方苍龙', '北方玄武', '西方白虎', '南方朱雀')


def mansions(groups, members):
    designated = [g for g in groups if g['hip']]
    if ''.join(g['name'][0] for g in designated) != '角亢氐房心尾箕斗牛女虚危室壁奎娄胃昴毕觜参井鬼柳星张翼轸':
        raise ValueError('Check mansion order')
    stars = [members[g['hip']] for g in designated]
    widths = [(b['ra'] - a['ra']) % 360 for a, b in zip(stars, stars[1:] + stars[:1])]
    if min(widths) <= 0 or not math.isclose(sum(widths), 360):
        raise ValueError('The determinative stars do not give a full revolution')
    return list(zip(designated, stars, widths))


def save(name, lines):
    header = ['% Generated by analysis/asterisms.py. See data/asterisms_notes.md.',
              '% Adapted data: Stellarium Chinese and HYG v4.1, CC BY-SA 4.0.']
    if name in ('mansions', 'groups', 'bright'):
        lines = [r'\newcommand{\ast' + name.title() + 'IndexRows}{%'] + lines + ['}']
    (OUTPUT / ('asterism-' + name + '.tex')).write_text(
        '\n'.join(header + lines) + '\n', encoding='utf-8')


def sky_name(s):
    # Use the traditional character for Fu in the two names with a CJK
    # Extension C character unavailable in the volume's regular fonts.
    return s.replace('𫓧', '鈇')


def western(code):
    tex = ('alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi '
           'omicron pi rho sigma tau upsilon phi chi psi omega').split()
    letters = dict(zip(GREEK.values(), ['\\' + c for c in tex]))
    letters['ο'] = 'o'
    if code[0] not in letters:
        return code.replace(' ', '~')
    greek, con = code.split()
    sup = '^' + greek[1:] if len(greek) > 1 else ''
    return '$' + letters[greek[0]] + sup + '$~' + con


def hms(ra):
    # Nearest second of time, including carries across minute/hour boundaries.
    # The source resolution is 0.1 s. Restore the integer units first so
    # values ending in .5 are not rounded down by binary conversions.
    tenths = round(ra * 2400)
    hour, part = divmod((tenths + 5) // 10 % 86400, 3600)
    minute, second = divmod(part, 60)
    return f'{hour:02d} {minute:02d} {second:02d}'


def dm(dec):
    arcsec = round(abs(dec) * 3600)
    degree, minute = divmod((arcsec + 30) // 60, 60)
    sign = '-' if dec < 0 else '+'
    return f'${sign}${degree:02d} {minute:02d}'


def plates(star):
    code = plate(star['ra'], star['dec'])
    return r'\hyperref[fig:atlas-' + code + ']{' + code + '}'


def target(tag, content):
    return r'\phantomsection\label{ast:' + tag + '}' + content


def row(cells):
    return ' & '.join(cells) + r' \\'


def make_tables(bright, members, groups, ordered):
    result = []
    for i, (group, s, w) in enumerate(ordered):
        if i and i % 7 == 0:
            result.append(r'\addlinespace[.42em]')
        name = r'\hyperref[ast:hr-' + s['hr'] + ']{' + s['name'] + '}'
        # 2400 tenths of a second of time per degree, rounded half up.
        hundredths = (round(2400 * w) + 12) // 24
        result.append(row([SYMBOLS[i//7] if i % 7 == 0 else '', group['name'][0],
                           name, western(s['code']), s['hr'], hms(s['ra']),
                           f'{hundredths / 100:.2f}', plates(s)]))
    save('mansions', result)
    result = []
    group_of = {}
    previous = None
    for g in groups:
        zone = g['zone'].replace('近南极星区', '南极区')
        if previous is None or g['zone'] != previous['zone']:
            if previous is not None:
                result.append(r'\addlinespace[.4em]')
            heading = r'\astZone{' + zone + '}'
        else:
            heading = r'\astZoneOnNewPage{' + zone + '}{' + previous['id'] + '}{' + g['id'] + '}'
        previous = g
        for key in g['ids']:
            hr = members[key]['hr']
            if hr in bright:
                group_of[hr] = g['id']
        name = target('group-' + g['id'], sky_name(g['name'].rstrip('*')))
        s = g['rep']
        if s is None:
            cells = ['---'] * 6
        else:
            rep = sky_name(s['name'])
            if s['hr'] in bright:
                rep = r'\hyperref[ast:hr-' + s['hr'] + ']{' + rep + '}'
            con = ' '.join(sorted({members[key]['con'] for key in g['ids']}))
            cells = [g['n'], g['plus'], rep, western(s['code']), con, plates(s)]
        result.append(row([heading, name, *cells]))
    save('groups', result)
    south = sum(g['zone'] == '近南极星区' for g in groups)
    attached = sum('(附' in g['name'] for g in groups)
    historical = len(groups) - south - attached
    minutes = {g['name']: (round(2400 * w) + 300) // 600 for g, _, w in ordered}
    macros('asterism-counts', dict(TraditionalGroups=historical, AttachedGroups=attached,
                                   SouthernGroups=south, BrightCount=len(bright),
                                   JingMinutes=minutes['井宿'], GuiMinutes=minutes['鬼宿']))
    result = []
    group_of.update({'4731': group_of['4730'], '5460': group_of['5459']})
    # Added stars are named in common_names but absent from the line figures.
    for hr, s in bright.items():
        if '增' in s['name']:
            group_of[hr], = [g['id'] for g in groups if g['name'] == s['name'].split('增')[0]]
    for s in sorted(bright.values(), key=lambda item: item['ra']):
        name = s['name'] or '---'
        if s['hr'] in group_of:
            name = r'\hyperref[ast:group-' + group_of[s['hr']] + ']{' + name + '}'
        result.append(row([target('hr-' + s['hr'], plates(s)), name, western(s['code']),
                           s['proper'] or '---', s['hr'], hms(s['ra']), dm(s['dec']),
                           f"${s['v']:.2f}$", s['spectrum']]))
    save('bright', result)


def polar_radius(s):
    """North-polar azimuthal equidistant chart. One cm per 20 degrees."""
    return (90 - s['dec']) / 20


def polar(s):
    r, a = polar_radius(s), math.radians(s['ra'])
    return r * math.sin(a), r * math.cos(a)


def xy(s):
    x, y = polar(s)
    return f'({x:.4f},{y:.4f})'


def make_chart(stars, members, groups, ordered):
    # These paths join primary stars only. A segment leading to an attached
    # group is dropped, not shortened to a different star.
    stems, ring = [], []
    colour = {g['id']: 'mansion' + str(i // 7) for i, (g, s, w) in enumerate(ordered)}
    present = set()
    for g in groups:
        if g['hip']:
            ink = colour[g['id']]
            ring.append(r'\draw[sunFace,line width=.52pt] ' + xy(members[g['hip']])
                        + rf' coordinate (mark{g["name"][0]}) circle[radius=2.35pt];')
        elif g['name'].endswith(('左垣', '右垣')):
            ink = 'mansionWall'
        else:
            continue
        present.update(g['ids'])
        for path in g['paths']:
            if all(i in g['ids'] for i in path):
                stems.append(r'\draw[' + ink + ',line width=.65pt] ' +
                             '--'.join(xy(members[i]) for i in path) + ';')
            elif len(path) != 2:
                raise ValueError('Check attached asterism in ' + g['name'])
    used_hr = {members[key]['hr'] for key in present}
    back = [r'\fill[white,opacity=.54] ' + xy(star) + ' circle[radius=.46pt];'
            for hr, star in stars.items() if star['v'] <= 4 and star['dec'] >= -49.9
            and hr != '5958' and hr not in used_hr]
    foreground = [
        r'\fill[white] ' + xy(members[key]) + f" circle[radius={max(.59, 1.4-.15*members[key]['v']):.2f}pt];"
        for key in sorted(present)]
    save('map', back + stems + foreground + ring)

    # The clock runs clockwise. Angles here are counterclockwise from the
    # x-axis. Keep each arc continuous even at the 24h meridian.
    sectors, guides, symbols = mansion_arcs(ordered)
    save('widths', guides + sectors + symbols)


def mansion_arcs(ordered):
    sectors, guides, symbols = [], [], []
    for j, label in enumerate(SYMBOLS):
        seven = ordered[7*j:7*(j+1)]
        first = (270 - seven[0][1]['ra']) % 360 - 180
        last = first - sum(w for _, _, w in seven)
        symbols.append(rf'\astSymbolArc{{{j}}}{{{first:.6f}}}{{{last:.6f}}}{{{" ".join(label)}}}')
        for i, (g, star, w) in enumerate(seven):
            start = 90 - star['ra']
            end = start - w
            radius = polar_radius(star)
            guides.append(rf'\astMansionRay{{{j}}}{{{start:.6f}}}{{{radius:.6f}}}')
            tone = 31 if i % 2 == 0 else 15
            sectors.append(rf'\astMansionArc{{{j}}}{{{tone}}}{{{start:.6f}}}'
                           rf'{{{end:.6f}}}{{{g["name"][0]}}}')
    return sectors, guides, symbols


def build():
    stars, bright, members, groups = load_data()
    ordered = mansions(groups, members)
    make_chart(stars, members, groups, ordered)
    make_tables(bright, members, groups, ordered)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', type=Path, metavar='SOURCE_DIR')
    parser.add_argument('--dest', type=Path, default=DATA)
    args = parser.parse_args()
    if args.extract:
        extract(args.extract, args.dest)
    else:
        build()
