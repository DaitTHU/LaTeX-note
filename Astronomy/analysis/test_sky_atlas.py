"""Offline checks on the projections, plotted objects and cross-index."""
from math import cos, degrees, hypot, pi, radians, sin
import re
import unittest

from common import table
import sky_atlas as sky


class AtlasChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.charts = {k: sky.full_plate(k) for k in sky.PLATES}

    def test_callout_targets(self):
        # Check the positions sent to TikZ, independently of the chosen
        # text offsets. A diamond and a star use different starting shapes.
        kinds = set()
        for chart in self.charts.values():
            stars = {(sky.names()[hr][0], sky.xy(*pos)) for hr, pos in chart.points.items()
                     if hr in sky.names()}
            for note in chart.notes:
                if not note.startswith(r'\atlasCallout'):
                    continue
                kind, _, name, origin, radius = re.findall(r'\{([^{}]+)\}', note)
                kinds.add(kind)
                if kind == 'object':
                    self.assertEqual(origin, sky.xy(*chart.point(*sky.deep_sky()[name])))
                    self.assertEqual(float(radius), 1.25)
                else:
                    self.assertIn((name, origin), stars)
        self.assertEqual(kinds, {'label', 'object'})

    def test_primary_map_and_overlap(self):
        self.assertEqual(sky.plate(-.01, -44.99), '6')
        self.assertEqual(sky.plate(360, 0), '1')
        for ra in range(0, 360, 60):
            self.assertEqual(sky.plate(ra, 0), str(1 + ra//60))
            # At each four-way junction all four fields must cover the star,
            # even though the index refers to the polar plate only.
            for dec, cap in ((45, 'N'), (-45, 'S')):
                self.assertEqual(sky.plate(ra, dec), cap)
                for key in (cap, sky.plate(ra-1, 0), sky.plate(ra, 0)):
                    chart = self.charts[key]
                    self.assertTrue(chart.inside(*chart.point(ra, dec), pad=2))
        for ra in range(360):
            for dec in range(-90, 91):
                chart = self.charts[sky.plate(ra, dec)]
                self.assertTrue(chart.inside(*chart.point(ra, dec)))

    def test_stars_and_objects(self):
        self.assertEqual(len(sky.stars()), 5079)
        self.assertEqual(set(sky.stars()), {hr for hr, (_, _, v) in sky.bsc().items()
                                            if v <= 6 and hr != 5958})
        for hr, (a, d, _) in sky.stars().items():
            chart = self.charts[sky.plate(a, d)]
            self.assertIn(hr, chart.points)
            if hr in sky.names():
                self.assertIn(sky.names()[hr][0], chart.tags)
        self.assertEqual(len(sky.deep_sky()), 17)
        for name, pos in sky.deep_sky().items():
            self.assertEqual([k for k, c in self.charts.items() if name in c.tags],
                             [sky.plate(*pos)])
        self.assertTrue({'M7', 'NGC 6231'} <= self.charts['5'].tags)
        self.assertTrue({'M44', '鬼宿三', '鬼宿四'} <= self.charts['3'].tags)

    def test_constellations(self):
        self.assertEqual(len(sky.constellations()), 88)
        self.assertEqual(len(sky.centres()), 89)
        for name, pos in sky.centres().items():
            self.assertIn(sky.constellations()[name[:3]][0],
                          self.charts[sky.plate(*pos)].tags)
        self.assertIn('Ser', self.charts['4'].tags)
        self.assertIn('Ser', self.charts['5'].tags)
        entries = table('atlas_centres', 'RA_h Dec_deg area_sqdeg rank code')
        areas = [float(area) for a, d, area, rank, name in entries if name not in ('SER1', 'SER2')]
        self.assertAlmostEqual(sum(areas), 4*pi*degrees(1)**2, delta=.1)
        self.assertEqual(len(sky.boundaries()), 597)
        for section in sky.boundaries():
            self.assertGreaterEqual(len(section), 2)
            for a, b in zip(section, section[1:]):
                self.assertLess(sky.distance(a, b), 1.00001)

    def test_great_circles_and_zodiac(self):
        self.assertEqual(sky.ecliptic(0), (0, 0))
        self.assertAlmostEqual(sky.ecliptic(90)[1], 23.4393)
        for t in range(360):
            pos = sky.galactic_equator(t)
            self.assertAlmostEqual(sky.distance(pos, (192.85948, 27.12825)), 90)
            a, d = sky.ecliptic(*sky.ecliptic(t, 7), inverse=True)
            self.assertLess(sky.distance((a, d), (t, 7)), 1e-9)
        arcs = sky.zodiac()
        self.assertEqual(len(arcs), 13)
        self.assertAlmostEqual(sum(b-a for name, a, b in arcs), 360)
        self.assertEqual([(name, round(a), round(b)) for name, a, b in arcs[8:10]],
                         [('Sco', 241, 248), ('Oph', 248, 266)])
        bands = [sky.belt(mid) for mid in range(45, 360, 90)]
        for name, _, _ in arcs:
            self.assertEqual(sum(name in c.tags for c in bands), 1)
        for hr, (a, d, _) in sky.stars().items():
            if abs(sky.ecliptic(a, d, inverse=True)[1]) <= 10:
                self.assertTrue(any(hr in c.points for c in bands))

    def test_sky_as_seen_from_beijing(self):
        # J2000.0 noon at Greenwich, plus the elapsed days from that epoch.
        for month, doy in ((1, 15), (4, 106), (7, 197), (10, 289)):
            theta = (280.46061837 + 360.98564736629*(doy-1+1/24) + 116.4) % 360
            self.assertAlmostEqual(15*sky.sidereal(month), theta, delta=.0001)
        for ra, dec, xy in [(60, 40, (0, 0)), (150, 0, (-90, 0)),
                            (330, 0, (90, 0)), (0, 90, (0, 50))]:
            u, v = sky.horizon(ra, dec, 4)
            self.assertAlmostEqual(u, xy[0])
            self.assertAlmostEqual(v, xy[1])
        for key, month in sky.SEASONS.items():
            chart = sky.seasonal(month)
            for hr in sky.BEARINGS[key]:
                self.assertIn(sky.names()[hr][0], chart.tags)
                x, y = chart.points[hr]
                self.assertLess(hypot(x, y), sky.RADIUS)

    def test_chapter_fields_and_comparisons(self):
        # The same polar field rotates by 30 degrees after two sidereal hours.
        chart = sky.north_fields()
        t = radians(30)
        for hr in (424, 4301, 5191):
            x, y = chart.points[hr]
            u, v = sky.project(*sky.stars()[hr][:2], 279, 90)
            self.assertAlmostEqual((x*cos(t)-y*sin(t))/chart.scale, u)
            self.assertAlmostEqual((x*sin(t)+y*cos(t))/chart.scale, v)
        ref = sky.stars()[1497][:2]
        self.assertGreater(sky.project(*ref, 85, 0)[1], 21.5)
        self.assertEqual(sky.values()['AtlasGap'], '6.62')
        self.assertEqual(sum(mark for a, d, mark in sky.mars_markers()), 21)
        for pos in [ref, *(p[:2] for p in sky.mars_markers())]:
            lon, lat = sky.ecliptic(*pos, inverse=True)
            self.assertTrue(63 <= lon <= 89 and -2 <= lat <= 4)
        for key in sky.PAIRS:
            east, west = (sky.comparison(key, mode) for mode in (False, True))
            self.assertEqual(east.points, west.points)
            self.assertTrue(set(sky.PAIRS[key][-1]) <= east.points.keys())


if __name__ == '__main__':
    unittest.main()
