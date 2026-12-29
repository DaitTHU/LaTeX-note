"""Independent checks on the lunar plates and Solar System tables."""
from math import asin, cos, degrees, pi, radians, sin, sqrt
import unittest

from common import G, table
from moon_atlas import (NAME_COLUMNS, PLANET_COLUMNS, crater_rim, landing_data, landing_examples,
                        maps, planet_tables, project, satellite_data, satellite_density,
                        satellite_rows, well_data)
from planetary_orbits import elements


class MoonAtlasChecks(unittest.TestCase):
    def test_plate_orientation(self):
        self.assertEqual(project(0, 0), ('Near', 0., 0., 1.))
        self.assertEqual(project(0, 180), ('Far', 0., 0., 1.))
        self.assertAlmostEqual(project(0, 90)[1], 1.)
        self.assertAlmostEqual(project(0, 270)[1], -1.)
        # Approximate crater centres read on the 1719-pixel Clementine disks.
        centres = {'Plato': ('Near', 770, 185), 'Tycho': ('Near', 740, 1450),
                   'Tsiolkovskiy': ('Far', 235, 1160)}
        positions = {name: project(float(d), float(a)) for _, name, _, d, a, _ in
                     table('moon_atlas_names', NAME_COLUMNS)}
        for name, (side, px, py) in centres.items():
            face, x, y, _ = positions[name]
            self.assertEqual(face, side)
            self.assertAlmostEqual(859.5*(1+x), px, delta=10)
            self.assertAlmostEqual(859.5*(1-y), py, delta=10)

    def test_crater_rims(self):
        radius = float(satellite_data()[0][6])
        for _, _, kind, d, a, diameter in table('moon_atlas_names', NAME_COLUMNS):
            if kind != 'AA':
                continue
            lat, lon, size = float(d), float(a), float(diameter)/(2*radius)
            _, x, y, z = project(lat, lon)
            # Invert the projection. The dot product with the crater centre
            # is constant even for the foreshortened rim of Schrödinger.
            for u, v in crater_rim(lat, lon, size):
                w = sqrt(1-u*u-v*v)
                self.assertAlmostEqual(x*u + y*v + z*w, cos(size), places=12)
        with self.assertRaises(ValueError):
            list(crater_rim(0, 89, radians(2)))

    def test_landing_sites(self):
        plates = maps()
        self.assertEqual(plates['LunarNearPoints'].count(r'\astLunarSite'), 12)
        self.assertEqual(plates['LunarFarPoints'].count(r'\astLunarSite'), 2)
        points = {tag: (radians(float(d)), radians(float(a)))
                  for tag, _, _, d, a, *_ in landing_data()}
        d4, a4 = points['C4']
        d6, a6 = points['C6']
        self.assertTrue(a4 < pi < a6)
        h = sin((d6-d4)/2)**2 + cos(d4)*cos(d6)*sin((a6-a4)/2)**2
        arc = 2*asin(sqrt(h))
        result = landing_examples()
        self.assertEqual(result['AtlasSiteAngle'], f'{degrees(arc):.2f}')
        self.assertEqual(result['AtlasSiteDistance'], f'{1737.4*arc:.0f}')
        self.assertEqual(result['AtlasApolloX'], '0.398')
        self.assertEqual(result['AtlasApolloY'], '0.012')

    def test_planets(self):
        result = planet_tables()
        known = well_data()
        for data in table('moon_atlas_planets', PLANET_COLUMNS):
            radius, _, mass, *_ = known[data[0]]
            rho = 1e12*float(mass)/(4*pi*float(radius)**3/3)
            self.assertAlmostEqual(rho, float(data[6]), delta=float(data[7]))
        self.assertEqual(result['AtlasSaturnVolume'], '10.9')
        for line, (_, initial, _) in zip(result['AtlasElementRows'].splitlines(), elements().values()):
            _, _, inc, longitude, peri, node = initial
            _, _, i, n, w, m = [float(s) for s in line.split('$')[1::2]]
            self.assertGreaterEqual(i, 0)
            # Plane normal and perihelion longitude must survive i -> -i.
            for func in (cos, sin):
                self.assertAlmostEqual(sin(radians(i))*func(radians(n)),
                                       sin(radians(inc))*func(radians(node)), delta=2e-6)
            self.assertAlmostEqual((n+w-peri+180) % 360 - 180, 0, delta=.001)
            self.assertAlmostEqual((n+w+m-longitude+180) % 360 - 180, 0, delta=.0015)

    def test_satellite_densities(self):
        lines = satellite_rows()
        for data in satellite_data():
            name, gm, radius = data[1], float(data[3]), float(data[6])
            line, = [s for s in lines.splitlines() if f' & {name} & ' in s]
            density = satellite_density(data)
            if name == 'Nereid':
                self.assertIsNone(density)
                self.assertEqual(line.count('---'), 2)
                continue
            mass_kg = gm*1e9/G
            volume_m3 = 4*pi*(radius*1000)**3/3
            if name == 'Charon':
                # Brozović & Jacobson (2024) report 1.705 ± 0.006 g/cm^3.
                self.assertIn('$1.705$', line)
                self.assertAlmostEqual(density, 1.705, delta=.006)
            else:
                self.assertAlmostEqual(mass_kg/volume_m3, 1000*density, delta=1000*float(data[10]))
            if name == 'Io':
                self.assertIn('$1.769$', line)


if __name__ == '__main__':
    unittest.main()
