"""Independent checks on the four historical examples and two reference tables."""
import re
import unittest
from datetime import date, timedelta
from math import acos, cos, degrees, radians, sin

from common import table
from reading_sky import (conversions, deep_sky, history_fields, mean_star, pair_chart,
                         shen_shang, twilight)
from star_fields import bsc, distance, horizon, messier, plate


def coordinates(path):
    return [(float(x), float(y)) for x, y in re.findall(r'\(([^,]+),([^)]+)\)', path)]


def vector(point):
    a, d = map(radians, point[:2])
    return cos(a)*cos(d), sin(a)*cos(d), sin(d)


def separation(p, q):
    return degrees(acos(sum(x*y for x, y in zip(vector(p), vector(q)))))


class HistoricalSkyChecks(unittest.TestCase):
    def test_precession(self):
        # ERFA t_pmat06, JD 2400000.5 + 50123.9999. See data/audit.md.
        year = 2000 + (2450124.4999-2451545)/365.25
        first = (.9999995505176007047, .0008695404617348208406, .0003779735201865589104)
        for hr in (424, 1903, 6134):
            expected = sum(x*y for x, y in zip(first, vector(bsc()[hr])))
            self.assertAlmostEqual(vector(mean_star(hr, year))[0], expected, places=13)
        for year in (-999, 760):
            self.assertAlmostEqual(distance(mean_star(1903, year), mean_star(6134, year)),
                                   separation(bsc()[1903], bsc()[6134]), places=10)

    def test_fire(self):
        # Due south at transit, west of the meridian at equinoctial twilight.
        self.assertAlmostEqual(horizon(35, -15, 0)[1], 40.)
        self.assertAlmostEqual(horizon(0, 0, 90)[0], 270.)
        track = [twilight(i) for i in range(90, 181)]
        self.assertAlmostEqual(track[0][1], 40.1, places=1)
        self.assertAlmostEqual(track[-1][1], 5.0, places=1)
        self.assertTrue(all(a < b and u > v for (a, u), (b, v) in zip(track, track[1:])))

    def test_shen_shang(self):
        # Count minutes independently by sampling the upward components.
        v = pair_chart()
        for lat, limit, overlap in [(35, 0, 2), (20, 0, 39), (35, 5, -51), (20, 5, -6)]:
            def above(hr, minute):
                a, d = map(radians, mean_star(hr, 760))
                p = radians(lat)
                return (sin(d)*sin(p) + cos(d)*cos(p)*cos(radians(minute/4)-a)
                        >= sin(radians(limit)))
            start = next(m for m in range(480, 780) if above(6134, m))
            end = next(m for m in range(480, 780) if not above(1903, m))
            self.assertAlmostEqual(end-start, overlap, delta=1)
            (_, t), (u, _) = shen_shang(lat, limit)
            self.assertEqual(round(60*(t-u)), overlap)
            if limit == 0:
                self.assertEqual(v['GapNorth' if lat == 35 else 'GapSouth'], overlap)

    def test_pair_dome(self):
        v = pair_chart()
        lat = v['PairLat']
        self.assertEqual((lat, v['PairAlt']), (20, 5))
        hour = shen_shang(lat, v['PairAlt'])[1][0]
        for star, hr in [('Shen', 1903), ('Shang', 6134)]:
            a, d = mean_star(hr, 760)
            ha = float(v[star+'HA'])
            self.assertAlmostEqual(a+ha, hour*15, delta=8e-6)
            self.assertAlmostEqual(d, float(v[star+'Dec']), delta=1e-7)
            az, alt = horizon(lat, d, ha)
            if star == 'Shang':
                self.assertLess(ha, 0)
                self.assertAlmostEqual(az, float(v['PairAz']), delta=1e-6)
                self.assertAlmostEqual(alt, v['PairAlt'], delta=1e-6)
            else:
                self.assertTrue(0 < alt < v['PairAlt'])
                self.assertGreater(ha, 0)

    def test_altitude_bands(self):
        v = pair_chart()
        for star, hr in [('Shen', 1903), ('Shang', 6134)]:
            position = mean_star(hr, 760)
            dec = position[1]
            self.assertEqual(float(v[star+'Polar']), round(90+dec, 1))
            bands = re.findall(r'\\astPairBand\{(\d+)\}\{([^}]+)\}\{([^}]*)\}', v[star+'Bands'])
            self.assertEqual([int(h) for h, _, _ in bands], list(range(5, 90, 5)))
            for label, path, base in [('0', v[star+'Horizon'], None)] + bands:
                level = int(label)
                points = coordinates(path)
                times, lats = zip(*points)
                # The zenith has RA equal to local sidereal time. Its angular
                # distance from the star is constant on the whole contour.
                for t, lat in points:
                    self.assertTrue(-2 <= t <= 22 and -90 <= lat <= 90)
                    self.assertAlmostEqual(separation((15*t, lat), position), 90-level, delta=1e-5)
                self.assertAlmostEqual(max(lats), dec+90-level, delta=1e-6)
                self.assertAlmostEqual(min(lats), -90+abs(dec+level), delta=1e-6)
                if level:
                    self.assertEqual(base, r'\astPairBase' if level < -dec else '')
                if level < -dec:  # The cap contains the south pole and spans the time seam.
                    self.assertEqual((times[0], times[-1]), (-2, 22))
                    self.assertEqual(lats[0], lats[-1])
                    self.assertEqual(list(times), sorted(times))
                else:
                    self.assertTrue(-2 < min(times) < max(times) < 22)
                    points.append(points[0])
                # Check interpolated heights too, including the closing segment.
                for (t, a), (u, b) in zip(points, points[1:]):
                    zenith = (15*(t+u)/2, (a+b)/2)
                    self.assertAlmostEqual(separation(zenith, position), 90-level, delta=.026)

    def test_pair_crossings(self):
        v = pair_chart()
        for site, hour in [('North', 10), ('South', 22)]:
            (t, lat), = coordinates(v['Pair'+site+'XY'])
            sign = 1 if site == 'North' else -1
            self.assertAlmostEqual(lat, sign*float(v['TipHorizon']), delta=.05)
            self.assertEqual(v['Pair'+site+'Time'], rf'{hour}^{{\raHour}}26^{{\raMinute}}')
            self.assertEqual(round(60*(t % 24)), 60*hour+26)
            for star in ('Shen', 'Shang'):
                points = coordinates(v[star+'Horizon'])
                self.assertTrue(any(abs(x-t) < 1e-6 and abs(y-lat) < 1e-6 for x, y in points))

        # At 60 S both stars rise and set. The second shared interval
        # straddles 0 h and must be continuous on the unwrapped chart.
        def crossings(star):
            path = coordinates(v[star+'Horizon'])
            return [t+(u-t)*(-60-a)/(b-a) for (t, a), (u, b) in zip(path, path[1:])
                    if (a < -60) != (b < -60)]

        shen_rise, shen_set = crossings('Shen')
        shang_set, shang_rise = crossings('Shang')
        self.assertTrue(shen_rise < 0 < shang_set < shang_rise < shen_set)
        self.assertAlmostEqual(60*(shang_set-shen_rise), 128, delta=.5)
        self.assertAlmostEqual(60*(shen_set-shang_rise), 285, delta=.5)

    def test_overlap_latitudes(self):
        v = pair_chart()
        # The two events must change order inside the printed rounding interval.
        for name, limit in [('Horizon', 0), ('High', 5)]:
            lat = float(v['Tip'+name])
            (_, end), (rise, _) = shen_shang(lat-.05, limit)
            self.assertLess(rise, end)
            (_, end), (rise, _) = shen_shang(lat+.05, limit)
            self.assertGreater(rise, end)

    def test_tang(self):
        rows = table('mars_643', 'date_julian time_ut1 ra_deg dec_deg', 57)
        # Only March, April and May: same month lengths in both calendars.
        self.assertEqual([r[:2] for r in rows],
                         [[(date(643, 3, 8)+timedelta(days=i)).isoformat(), '16:00']
                          for i in range(57)])
        values = history_fields()
        for idx, hr, key, cycle in [(24, 6084, 'Heart', 53), (40, 5993, 'Hook', 9),
                                    (40, 5997, 'HookB', 9)]:
            day = int(rows[idx][0][-2:])
            y = 643+4800
            jdn = day + (153+2)//5 + 365*y + y//4 - 32083  # Julian April
            self.assertEqual(jdn, 1955980+idx)
            self.assertEqual((jdn+49) % 60, cycle)
            p = tuple(map(float, rows[idx][2:]))
            self.assertEqual(values['Tang'+key], f'{separation(p, bsc()[hr]):.1f}')
        self.assertEqual(values['TangPeakDay'], 26)

    def test_catalogue(self):
        targets = {m: p for m, p, _ in messier()}
        self.assertEqual(len(targets), 16)
        self.assertAlmostEqual(targets[42][1], -5.45)
        crab = targets[1]
        self.assertAlmostEqual(crab[0], 83.625)
        self.assertLess(crab[0], bsc()[1910][0])
        self.assertGreater(crab[1], bsc()[1910][1])
        self.assertAlmostEqual(separation(crab, bsc()[1910]), 1.14, places=2)
        guide = deep_sky()
        self.assertEqual(guide['GuidePair'], 37)
        self.assertEqual(guide['GuideField'], 52)
        self.assertEqual(guide['GuideCluster'], 120)
        self.assertAlmostEqual(float(guide['GuideGalaxy']), 99000)
        self.assertEqual(guide['GuideRatio'], 820)
        for row, (m, p) in zip(guide['GuideObjects'].splitlines(), targets.items()):
            self.assertIn('[fig:atlas-'+plate(*p)+']', row)
            self.assertIn(r'{M\,'+str(m)+'}', row)

    def test_units(self):
        values = conversions()
        self.assertEqual(values['RefAU'], 149597870700)
        self.assertAlmostEqual(float(values['RefParsec']), 3.261564, places=6)
        self.assertAlmostEqual(float(values['RefMas']), 4.74047, places=5)
        self.assertAlmostEqual(float(values['RefSigma'])*1e8, 5.670374419, places=7)
        # Both printed values were independently rounded to five decimals.
        c = .299792458  # km per microsecond
        self.assertAlmostEqual(float(values['RefSolTime'])*c,
                               float(values['RefSolLength']), delta=.5e-5*(1+c))
