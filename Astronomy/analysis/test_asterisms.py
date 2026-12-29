"""Offline checks for the Chinese and Western cross-indices."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from math import cos, hypot, radians, sin
import re
import unittest

from asterisms import dm, hms, load_data, mansion_arcs, mansions, plates, polar, western
from common import table


class AsterismChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stars, cls.bright, cls.members, cls.groups = load_data()
        cls.book = {g['id']: g for g in cls.groups}
        cls.order = mansions(cls.groups, cls.members)

    def test_regions_and_missing_data(self):
        self.assertEqual(len({g['zone'] for g in self.groups}), 32)
        self.assertEqual(sum(g['zone'] == '近南极星区' for g in self.groups), 23)
        self.assertEqual(sum('(附' in g['name'] for g in self.groups), 12)
        self.assertEqual({g['name'] for g in self.groups if not g['rep']},
                         {'天稷*', '天庙*', '东瓯*', '军门*', '土司空*', '器府*'})
        self.assertEqual((self.book['260']['zone'], self.book['260']['rep']['hr']),
                         ('奎宿', '188'))
        self.assertEqual(self.book['264']['zone'], '轸宿')
        self.assertIsNone(self.book['264']['rep'])
        # Counts in the printed list are not inferred from line vertices.
        self.assertEqual((self.book['102']['n'], len(self.book['102']['ids'])), ('2', 4))
        self.assertEqual(self.book['307']['rep']['name'], '诸王六')
        self.assertEqual(self.book['307']['zone'], '毕宿')

    def test_attached_stars(self):
        # The plotting line for Bi ends in Fu Er (HIP 21683), a separate
        # subfigure. The same distinction is needed for Jing and Zhen.
        ids = Counter(k for g in self.groups for k in g['ids'])
        self.assertEqual(ids, Counter(self.members.keys()))
        for no, count in [('001', 8), ('010', 8), ('031', 4)]:
            self.assertEqual(len(self.book[no]['ids']), count)
        self.assertNotIn('21683', self.book['001']['ids'])
        self.assertEqual(self.book['294']['ids'], {'21683'})
        con = {row[0] for row in table('atlas_constellations', 'abbr Chinese Latin', 88)}
        self.assertTrue(all(obj['con'] in con for obj in self.members.values()))
        for g in self.groups:
            if g['rep']:
                self.assertIn('ra', g['rep'])
                self.assertIn('dec', g['rep'])

    def test_mansion_degrees(self):
        self.assertEqual(len(self.order), 28)
        self.assertAlmostEqual(sum(row[2] for row in self.order), 360, places=10)
        widths = {g['zone']: w for g, _, w in self.order}
        # Independently subtract catalogue transit times, including passage
        # from alpha Peg to gamma Peg across the 24 h boundary.
        self.assertAlmostEqual(widths['室宿'], (3600+13*60+14.2-4*60-45.7)/240)
        self.assertAlmostEqual(widths['觜宿'], (5*60+45.5-8.3)/240)
        self.assertAlmostEqual(widths['井宿'], (2*3600+9*60+35.7-57.6)/240)
        self.assertEqual(self.order[7][1]['code'], 'φ Sgr')
        self.assertEqual(self.order[7][1]['hr'], '7039')
        self.assertEqual(min(widths, key=widths.get), '觜宿')
        self.assertEqual(max(widths, key=widths.get), '井宿')
        self.assertLess(self.bright['1409']['ra'], self.bright['1713']['ra'])
        self.assertLess(self.bright['1713']['ra'], self.bright['1879']['ra'])

    def test_mansion_ring(self):
        sectors, rays, symbols = mansion_arcs(self.order)
        self.assertEqual((len(sectors), len(rays), len(symbols)), (28, 28, 4))

        def fields(s):
            return re.findall(r'\{([^}]+)\}', s)

        starts = []
        for i, (group, star, width) in enumerate(self.order):
            quadrant, _, left, right, label = fields(sectors[i])
            self.assertEqual((int(quadrant), label), (i//7, group['name'][0]))
            start, end = float(left), float(right)
            starts.append(start)
            self.assertAlmostEqual(start-end, width, delta=1e-6)
            direction, radius = map(float, fields(rays[i])[1:])
            self.assertEqual(direction, start)
            x, y = polar(star)
            self.assertAlmostEqual(radius*cos(radians(start)), x, delta=6e-7)
            self.assertAlmostEqual(radius*sin(radians(start)), y, delta=6e-7)
            # The opposite edge must meet the next ray, also across 0h.
            x, y = polar(self.order[(i+1) % 28][1])
            self.assertAlmostEqual(x/hypot(x,y), cos(radians(end)), places=7)
            self.assertAlmostEqual(y/hypot(x,y), sin(radians(end)), places=7)
        for j, name in enumerate(('东方苍龙', '北方玄武', '西方白虎', '南方朱雀')):
            index, start, end, title = fields(symbols[j])
            self.assertEqual((int(index), title.replace(' ', '')), (j, name))
            self.assertAlmostEqual(float(start)-float(end),
                                   sum(w for _, _, w in self.order[7*j:7*j+7]), delta=1e-6)
            self.assertAlmostEqual((float(start)-starts[7*j])/360,
                                   round((float(start)-starts[7*j])/360))

    def test_bright_star_identifications(self):
        selected = {hr for hr, s in self.stars.items() if s['v'] <= 2.4}
        self.assertEqual(len(selected), 83)
        self.assertTrue(selected.issubset(self.bright))
        for hr, name, code in [('1497', '诸王六', 'τ Tau'), ('1910', '天关', 'ζ Tau'),
                               ('5993', '钩钤一', 'ω1 Sco'), ('5997', '钩钤二', 'ω2 Sco'),
                               ('6084', '心宿一', 'σ Sco'), ('6134', '心宿二', 'α Sco'),
                               ('8571', '造父一', 'δ Cep'),
                               ('2491', '天狼', 'α CMa'), ('5958', '', 'T CrB')]:
            self.assertEqual((self.bright[hr]['name'], self.bright[hr]['code']), (name, code))
        self.assertEqual(western('α2 Lib'), r'$\alpha^2$~Lib')
        self.assertEqual(western('35 Ari'), '35~Ari')

    def test_coordinate_rounding(self):
        for hr, ra, dec, _ in table('bright_stars', 'HR RA Dec V'):
            if hr not in self.bright:
                continue
            h, m, s = [Decimal(v) for v in re.findall(r'[\d.]+', ra)]
            seconds = int((3600*h+60*m+s).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            self.assertEqual(hms(self.bright[hr]['ra']),
                             f'{seconds//3600:02d} {seconds//60%60:02d} {seconds%60:02d}')
            d, m, s = [Decimal(v) for v in re.findall(r'[\d.]+', dec)]
            mins = int((60*d+m+s/60).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            self.assertEqual(dm(self.bright[hr]['dec']), f'${dec[0]}${mins//60:02d} {mins%60:02d}')
        self.assertEqual(hms(360-0.5/240), '00 00 00')
        self.assertEqual(dm(-1/120), '$-$00 01')

    def test_polar_map_and_plate_links(self):
        for ra, north, east in [(0, 4.5, 0), (90, 0, 4.5), (180, -4.5, 0), (270, 0, -4.5)]:
            x, y = polar(dict(ra=ra, dec=0))
            self.assertAlmostEqual(x, east)
            self.assertAlmostEqual(y, north)
        for g in self.groups:
            if g['hip'] or g['name'].endswith(('左垣', '右垣')):
                for i in g['ids']:
                    self.assertLess(hypot(*polar(self.members[i])), 7)
        for key, p in [('DSO:NGC6231', '5'), ('DSO:NGC6475', '5'), ('DSO:NGC2632', '3'),
                       ('21881', '2'), ('11767', 'N')]:
            self.assertIn('fig:atlas-' + p + ']', plates(self.members[key]))
