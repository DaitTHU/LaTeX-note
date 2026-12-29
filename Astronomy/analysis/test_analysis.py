"""Independent checks of selected measurements and numerical methods."""
import math
import unittest
from importlib.util import find_spec
from decimal import Decimal

import cosmology_data as cosmo
from common import DATA, GM_SUN, number, table
from gravity import boundaries
from dynamics_data import lab_plane
from relativity import chirp, decay, shapiro
from relativity_curves import DISK_INCLINATION, DISK_OUTER, PATCH_RADIUS, disk_markers, star
from solar_system import calendar, mars, tycho, kepler, venus_phases, galilean, earth_orbits, well_dimensions
from planetary_orbits import asteroids, planets, halley
from optics import X1, airy, optics, Iris, CURVATURE_RADIUS, OPEN_CM, STOPPED_CM, WAVE_NM
from galactic_data import globular, DIRECT, PLATES, V1
from stars import bessel, sirius, eclipses, spectrum_sequence
from structure_data import lane


class Checks(unittest.TestCase):
    def test_pulse_contacts(self):
        from pulsar import AZIMUTH, EARTH, MAGNETIC, OPENING, contact, direction, separation
        sight = direction(EARTH, AZIMUTH)
        half = contact()
        self.assertTrue(0 < half < .25)
        for phase in (-half, half):
            axis = direction(MAGNETIC, AZIMUTH+2*math.pi*phase)
            self.assertAlmostEqual(sum(x*y for x,y in zip(axis,sight)), math.cos(OPENING))
        self.assertAlmostEqual(separation(1), abs(MAGNETIC-EARTH))
        self.assertGreater(separation(.5), OPENING)
        self.assertLess(separation(.5), math.pi-OPENING)

    def test_evolution_radii(self):
        from stellar_tracks import fuel_stages, tracks
        ms, giant, helium, shells, wd = fuel_stages(tracks()[1])
        self.assertTrue(wd < ms < helium < giant < shells)
        # Spot check at EEP 600 using rounded L and Teff independently.
        self.assertAlmostEqual(giant, math.sqrt(1862.86)*(5772/3161)**2, delta=.1)
        self.assertAlmostEqual(wd, .0185, delta=.0001)

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_lunar_phases(self):
        import numpy as np
        from lunar_views import view, incidence
        x,y,z,disk = view(480)
        for angle in range(0,360,45):
            lit = np.mean(incidence(x[disk],z[disk],angle)>0)
            self.assertAlmostEqual(lit, (1-math.cos(math.radians(angle)))/2, delta=.001)
        a,b,c,mask = view(480, polar=True)
        np.testing.assert_allclose([a,b,c], [x,z,-y])
        np.testing.assert_array_equal(mask,disk)

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_solar_cutaway(self):
        import numpy as np
        from solar_cutaway import section, R_BASE
        # Labels from left to right, then endpoints of the diffusion and flow arrows.
        cut,r,_ = section(np.array([-.56,-.227,-.147,-.011,.582,.625,.813,.835,.676]),
                          np.array([.55,.33,.042,-.073,.244,.278,.293,.242,.12]))
        self.assertEqual(cut.tolist(), [False]+[True]*8)
        self.assertTrue(r[3] < r[2] < r[4] < R_BASE < r[1] < 1)
        self.assertTrue(R_BASE < r[5] < r[6] < 1 and R_BASE < r[8] < r[7] < 1)

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_projected_velocities(self):
        import numpy as np
        from velocity_field import projected
        # Both sides of the SPARC R=6.74 kpc ring and a third point at phi=60 deg.
        r = 6.74
        x = np.array([-r,r,r/2,0,0])
        y = np.array([0.,0.,r*math.sqrt(3)/4,r/2,0])
        np.testing.assert_allclose(projected(x,y), np.array([-144,144,72,0,0])*math.sqrt(3)/2)
        np.testing.assert_allclose(projected(x,y,0), 0)
        self.assertTrue(np.isnan(projected(0.,23.)))

    @unittest.skipUnless(find_spec('numpy'), 'optional vector renderer')
    def test_isovelocities(self):
        import numpy as np
        from velocity_field import INTERVAL, TILT, isovelocities, projected, rotation
        radii, speeds = rotation()
        i = np.deg2rad(TILT)
        curves = list(isovelocities(radii, speeds*np.sin(i)))
        self.assertEqual([v for v,_,_ in curves], list(range(INTERVAL,150,INTERVAL)))
        for v,r,phi in curves:
            # Invert the projection independently at points on both branches.
            self.assertAlmostEqual(phi[0], 0, places=6)
            self.assertAlmostEqual(r[-1], radii[-1])
            x, y = r*np.cos(phi), r*np.sin(phi)*np.cos(i)
            # The last point lies exactly on the disk edge, where rounding
            # the radius outwards would put it outside the model.
            np.testing.assert_allclose(projected(x[:-1],y[:-1]),v,atol=1e-9)
            np.testing.assert_allclose(projected(-x[:-1],-y[:-1]),-v,atol=1e-9)

    @unittest.skipUnless(find_spec('numpy'), 'optional vector renderer')
    def test_jacobi_contours(self):
        import numpy as np
        from jacobi_view import LEVELS, WINDOW, contours, twice_u
        for case, level in LEVELS.items():
            self.assertEqual(len(list(contours(level))), 2 if case=='Closed' else 1)
            for v in np.arange(5)/5:
                for x,y in contours(level+v*v):
                    # A curve clipped at the frame is inside the allowed region.
                    residual = twice_u(x,y)-level-v*v
                    self.assertGreaterEqual(residual.min(), -1e-10)
                    np.testing.assert_allclose(residual[y<WINDOW[3]-1e-8],0,atol=1e-8)

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_lens_parity(self):
        import numpy as np
        from lens_images import source_position, OFFSETS
        for offset in OFFSETS:
            outer = (offset+math.hypot(offset,2))/2
            x = np.array([outer,-1/outer])
            u,v = source_position(x,0.)
            np.testing.assert_allclose(u,offset,atol=1e-12)
            np.testing.assert_allclose(v,0.)
            _,dy = source_position(x,1e-6)
            if offset:
                self.assertTrue(dy[0]>0>dy[1])
        np.testing.assert_allclose(source_position(.6,.8), (0.,0.))

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_shear_field(self):
        import numpy as np
        from shear_field import catalogue, source_offsets, tangential_count, SHEAR
        # A cluster to the left stretches the vertical axis. Above, it stretches the horizontal.
        x,y = np.eye(2)
        for angle,scale in [(0,[1.2,.8]), (math.pi/2,[.8,1.2])]:
            np.testing.assert_allclose(source_offsets(x,y,angle,SHEAR), np.diag(scale), atol=1e-14)
        np.testing.assert_allclose(source_offsets(x,y,.8,0), np.eye(2), atol=1e-14)
        # Compare the two diagonal entries of each transformed ellipse's shape matrix.
        galaxies = catalogue()
        for g in (0,SHEAR):
            count = 0
            for x,y,_,angle,q,*_ in galaxies:
                theta = angle-math.atan2(y,x)
                c,s = math.cos(theta),math.sin(theta)
                axes = np.diag([1/(1+g),1/(1-g)]) @ np.array([[c,-s],[s,c]])
                rr,tt = np.diag(axes @ np.diag([1,q*q]) @ axes.T)
                count += int(tt>rr)
            self.assertEqual(tangential_count(galaxies,g), count)

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_cosmic_sections(self):
        import numpy as np
        from cosmic_shells import section, FORESHORTENING, EARLIER
        # The two ends of the projected semiaxes lie on the same sphere.
        q = FORESHORTENING
        for radius in (1,EARLIER):
            x,y = radius*np.array([[-.6,.8*q],[.8,.6*q]])
            r,z = section(x,y)
            np.testing.assert_allclose(r, radius)
            np.testing.assert_allclose(z, [0,-radius*math.sqrt(1-q*q)], atol=1e-14)

    def test_disk_images(self):
        # Independent angular integral of the null radial first integral.
        # Substitute w = w_turn*(1-s*s) to remove the endpoint singularity.
        inc = math.radians(DISK_INCLINATION)
        for k, (_, x, y) in enumerate(disk_markers()):
            b = math.hypot(x,y)
            lo, hi = 0., 1/3
            for _ in range(60):
                turn = (lo+hi)/2
                if turn**2*(1-2*turn) < 1/b**2:
                    lo = turn
                else:
                    hi = turn

            def angle(limit):
                n = 10000
                def integrand(s):
                    t = 1-s*s
                    return 2/math.sqrt(1+t-2*turn*(1+t+t*t))
                return math.fsum(integrand(limit*(j+.5)/n) for j in range(n))*limit/n

            phi = angle(1)+angle(math.sqrt(1-1/(PATCH_RADIUS*turn)))
            self.assertAlmostEqual(phi, math.atan2(b*math.cos(inc),-y*math.sin(inc))+k*math.pi,
                                   places=6)
            # The primary ray reaches the disk directly. On the other ray the
            # first equatorial crossing must lie beyond the disk's outer edge.
            if k:
                self.assertLess(phi-math.pi, angle(1)-angle(math.sqrt(1-1/(DISK_OUTER*turn))))

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_disk_transfer(self):
        import numpy as np
        from accretion_disk import intersections, rays
        table = rays(14)
        points = [(x,y) for _,x,y in disk_markers()] + [(-10,0),(10,0),(0,0)]
        radius, az, shift, order = intersections(table, *np.array(points).T)
        self.assertEqual(order.tolist(), [0,1,0,0,-1])
        np.testing.assert_allclose(radius[:2], PATCH_RADIUS, atol=.0001)
        self.assertAlmostEqual(az[1]-az[0], 2*math.pi)
        self.assertAlmostEqual(radius[2],radius[3])
        self.assertGreater(shift[2],shift[3])
        face = intersections(table, np.array([10.,0.]), np.array([0.,10.]), 0)
        self.assertAlmostEqual(face[0][0],face[0][1])
        self.assertAlmostEqual(face[2][0],face[2][1])

    def test_galaxy_projections(self):
        from io import StringIO
        values = {}
        globular(StringIO(), (DATA/'mwgc.dat').read_text(), values)
        x, y, z = [float(values['ExampleG'+axis]) for axis in 'XYZ']
        self.assertEqual((x,y,z), (3.3,3.0,15.3))
        self.assertAlmostEqual(float(values['SgrDistance']),8.178)
        self.assertLess(math.hypot(x-8.178,y),8.178)
        self.assertGreater(z,8.178)

    def test_eclipse_season(self):
        data = calendar()
        centre = float(data['SeasonCentre'])
        self.assertLess(centre, float(data['FixedNodeHalf']))
        self.assertAlmostEqual(centre, 173.3, places=1)
        self.assertAlmostEqual(float(data['SeasonWindow'])/centre, 17/180, places=6)
        moons = [float(item.split('/')[0]) for item in data['SeasonPhases'].split(',')
                 if item.endswith('/1')]
        for first, second in zip(moons, moons[1:]):
            self.assertAlmostEqual(second-first, 29.5306, places=4)

    def test_io_light_time(self):
        data = mars()
        distances = [float(pair.split(',')[1][:-1]) for pair in data['IoDelay'].split()]
        self.assertEqual(len(distances), 101)
        self.assertEqual(distances, distances[::-1])
        self.assertEqual(distances[0], 0)
        self.assertEqual(max(distances), 2)
        radius = float(data['JupiterCircle'])
        self.assertAlmostEqual(distances[25]+radius-1, math.hypot(radius,1), places=6)

    def test_shapiro_delay(self):
        for label, inc in [('Low',30), ('Mid',60), ('High',85)]:
            values = dict(tuple(map(float,pt[1:-1].split(',')))
                          for pt in shapiro()['Shapiro'+label].split())
            self.assertEqual(values[0], values[1])
            self.assertEqual(values[.5], 0)
            self.assertEqual(max(values, key=values.get), .25)
            self.assertAlmostEqual(math.exp(-values[.25]), 1-math.sin(math.radians(inc)), places=6)
            self.assertLess(values[.75], 0)

    def test_lab_plane(self):
        data = lab_plane()
        self.assertEqual(len(data), 1331)
        profile = {v: t for (lon,v),t in data.items() if lon == 30}
        self.assertEqual(max(profile, key=profile.get), 22)
        self.assertAlmostEqual(profile[22], 109.1125)
        self.assertAlmostEqual(profile[110], 35.2425)
        self.assertAlmostEqual(profile[120], 4.545)
        self.assertLess(min(data.values()), 0)

    def test_mars_sightlines(self):
        data = mars()
        direction = []
        for point in data['MarsSight'].split(','):
            _, u, e, m, angle = map(float, point.split('/'))
            # Project both heliocentric radii perpendicular to the sightline.
            projected = float(data['MarsCircle'])*math.sin(math.radians(m-angle))
            self.assertAlmostEqual(projected, math.sin(math.radians(e-angle)), places=7)
            direction.append(angle)
        self.assertEqual(direction[3], 0)
        self.assertEqual(direction, [-v for v in direction[::-1]])
        self.assertEqual([a < b for a,b in zip(direction,direction[1:])],
                         [True,False,False,False,False,True])
        self.assertAlmostEqual(direction[1], float(data['StationAngle']), delta=.05)

    def test_spectra(self):
        curves = spectrum_sequence()
        for line in (410,434,486):
            def depth(key):
                data = curves['Spec'+key].split()
                x,y = map(float, data[2*(line-390)].strip('()').split(','))
                self.assertEqual(x+390, line)
                return 1-y
            self.assertEqual(max('OBAFGKM', key=depth), 'A')

    def test_binary_eclipses(self):
        values = eclipses()
        light = [float(pt.split(',')[1][:-1]) for pt in values['EclipseCycle'].split()]
        self.assertEqual(light, light[::-1])
        # The secondary contributes 0.4 times the brightness over 1/4 the area.
        self.assertAlmostEqual(light[0], 1/1.1, places=6)
        self.assertEqual(light[100], 1.)
        self.assertAlmostEqual(light[200], .85/1.1, places=6)
        self.assertEqual(values['EclipseMain'], '0.773')
        self.assertEqual(values['EclipseSecondary'], '0.909')

    def test_periastron_plot(self):
        data = decay()
        points = data['DecayMarks'].split(',')
        self.assertEqual(len(points), 27)
        x, y, _, _ = map(float, points[-1].split('/'))
        self.assertAlmostEqual(1975+x, 2006.6, delta=.02)
        self.assertAlmostEqual(y, -43.6, delta=.03)
        # The thirty-year point is 150 steps after the reference epoch.
        shift = float(data['DecayCurve'].split()[150].split(',')[1][:-1])
        self.assertAlmostEqual(shift, -38.52, delta=.1)
        self.assertEqual(round(-shift), data['DecayTime'])

    def test_venus_phases(self):
        values = venus_phases()
        q = values['VenusQ']
        phases = [s.split('/') for s in values['VenusPhases'].split(',')]
        self.assertEqual([int(row[-1]) for row in phases], [26, 50, 79, 96])
        for _, longitude, distance, cosine, _ in phases:
            s = float(distance)
            self.assertAlmostEqual(s*s, 1 + q*q - 2*q*math.cos(math.radians(float(longitude))), places=6)
            self.assertAlmostEqual(float(cosine), (s*s + q*q - 1)/(2*s*q), places=6)

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_venus_disks(self):
        import numpy as np
        from venus_views import geometry, illumination
        for _,_,_,cs in geometry():
            x,_,_,disk,mu = illumination(520,cs)
            self.assertAlmostEqual(np.mean(mu[disk]>0), (1+cs)/2, delta=.001)
            self.assertGreater(np.sum((mu>0) & disk & (x>0)), np.sum((mu>0) & disk & (x<0)))

    @unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'optional image renderer')
    def test_dust_tail(self):
        import numpy as np
        from comet_tail import dust
        from planetary_orbits import halley_elements
        ages = [0,10,20,28]
        # With zero pressure the grain follows the nucleus. At beta=1 it coasts freely.
        np.testing.assert_allclose(dust(ages,0), 0, atol=1.5e-6)
        a,e,period = halley_elements()
        E = -.15
        M = E-e*math.sin(E)
        travel = -M/(1-e*math.cos(E))
        coast = (a*(math.cos(E)-1-travel*math.sin(E)),
                 a*math.sqrt(1-e*e)*(math.sin(E)+travel*math.cos(E)))
        np.testing.assert_allclose(np.ravel(dust(-M*period/(2*math.pi),1)), coast, atol=1e-12)
        x,y = dust(ages,.5)
        self.assertTrue(np.all((x[1:]>0) & (y[1:]<0)))
        np.testing.assert_allclose((x,y), dust(ages,.5,512), atol=1e-6)

    def test_satellites(self):
        moons = galilean()
        points = [list(map(float, s.split('/')[1:])) for s in moons['GalileanPositions'].split(',')]
        start, half, full = points[0]
        self.assertAlmostEqual(start, -half)
        self.assertAlmostEqual(start, full)
        self.assertAlmostEqual(start, -.422/math.sqrt(2), places=6)
        for row in moons['GalileanRows'].splitlines():
            mu = float(row.split('&')[-1].strip(' \\'))
            self.assertAlmostEqual(mu, 1.267, delta=.004)
        earth = earth_orbits()
        self.assertEqual((earth['LowMinutes'], earth['LowGravity']), (93, '0.89'))
        r = (earth['SyncHeight'] + earth['EarthRadius'])*1000
        self.assertAlmostEqual(2*math.pi*math.sqrt(r**3/3.986e14), 86164, delta=220)
        # At the radius used for the drawing, gravity and centripetal acceleration agree.
        ratio = float(earth['SyncRatio'])
        centripetal = (2*math.pi/86164)**2*earth['EarthRadius']*1000*ratio
        self.assertAlmostEqual(earth['SurfaceGravity']/ratio**2, centripetal, delta=1e-6)
        self.assertTrue(0 < ratio*math.sin(math.radians(7)) < 1)

    def test_mars_transfer(self):
        values = kepler()
        # Independent SI calculation of the transfer period and Mars arrival longitude.
        a = (1 + float(values['TransferRatio']))*149597870700/2
        days = math.pi*math.sqrt(a**3/GM_SUN)/86400
        self.assertEqual(round(days), values['TransferDays'])
        self.assertAlmostEqual(float(values['TransferAngle']) + 360*days/686.980, 180, delta=.01)
        # Vis-viva in the heliocentric frame, energy conservation in the geocentric frame.
        radius = 149597870700
        speed = math.sqrt(GM_SUN*(2/radius - 1/a))/1000
        self.assertAlmostEqual(float(values['TransferSpeed']), speed, delta=.005)
        excess = speed - math.sqrt(GM_SUN/radius)/1000
        self.assertAlmostEqual(float(values['ExcessSpeed']), excess, delta=.005)
        earth = earth_orbits()
        v2 = earth['SurfaceGravity']/1000*earth['EarthRadius']**2/(earth['EarthRadius'] + earth['LowHeight'])
        burn = math.sqrt(2*v2 + excess**2) - math.sqrt(v2)
        self.assertAlmostEqual(float(values['DepartureBurn']), burn, delta=.005)
        # h = r_p v_p and the asymptotic impact parameter is h/v_inf.
        perigee_speed = math.sqrt(v2) + burn
        self.assertAlmostEqual(float(values['PerigeeSpeed']), perigee_speed, delta=.005)
        b_over_rp = perigee_speed/excess
        turn = math.atan(v2/(b_over_rp*excess**2))
        self.assertAlmostEqual(float(values['DepartureBend']), math.degrees(turn), delta=.05)
        self.assertAlmostEqual(float(values['DepartureEcc']), 1/math.sin(turn), delta=.00001)
        self.assertAlmostEqual(values['ExhaustSpeed']*math.log(float(values['DepartureMassRatio'])),
                               burn, delta=.01)
        self.assertEqual(values['DeparturePropellant'], round(100*(1-math.exp(-burn/values['ExhaustSpeed']))))

    def test_circular_aperture(self):
        self.assertAlmostEqual(X1, 3.8317059702, places=9)
        self.assertEqual(airy(0), 1)
        self.assertLess(airy(1), 1e-28)
        self.assertAlmostEqual(airy(0.5) + airy(-0.5), 0.73503, places=5)
        values = optics()
        self.assertEqual((values['AiryWideAngle'], values['AiryNarrowAngle']), ('1.26', '2.52'))

    def test_changed_iris_png_without_pillow(self):
        from unittest.mock import patch
        from build import DEST, same

        with patch.dict('sys.modules', {'PIL': None}):
            self.assertFalse(same(DEST / 'iris-open.png', DEST / 'iris-stopped.png'))

    def test_iris_diffraction(self):
        # Integrate over the pupil area in polar coordinates, independently of
        # the boundary quadrature. The radial integral of r cos(k r) is analytic.
        def area_amplitude(diameter, theta, angle):
            radius = CURVATURE_RADIUS*OPEN_CM/diameter
            q = math.pi*diameter*1e-2*math.radians(theta/3600)/(WAVE_NM*1e-9)
            total = area = 0
            for i in range(12000):
                phi = (i+.5)*math.tau/12000
                a = math.remainder(phi, math.pi/6)
                r = math.sqrt(radius**2 - ((radius-1)*math.sin(a))**2) - (radius-1)*math.cos(a)
                x = q*r*math.cos(phi-angle)
                total += r*r*(.5 if x == 0 else math.sin(x)/x - 2*(math.sin(x/2)/x)**2)
                area += r*r/2
            return total/area

        for diameter in (OPEN_CM, STOPPED_CM):
            iris = Iris(diameter)
            self.assertEqual(iris.amplitude(0), 1)
            self.assertLess(abs(iris.null_arcsec()/(X1*iris.unit)-1), .01)
            self.assertAlmostEqual(area_amplitude(diameter, iris.null_arcsec(), 0), 0, delta=1e-7)

        iris = Iris(STOPPED_CM)
        # Check the outer pattern on a ray, between two rays and close to a corner.
        for theta, phi in [(30, 0), (30, math.pi/12), (83, math.pi/4)]:
            q = theta/iris.unit
            field = iris.amplitude(q*math.cos(phi), q*math.sin(phi))
            self.assertAlmostEqual(field, area_amplitude(STOPPED_CM, theta, phi), delta=1e-7)
        q = 30/iris.unit
        self.assertAlmostEqual(iris.amplitude(q), iris.amplitude(q*math.cos(math.pi/6), q*.5))
        between = iris.amplitude(q*math.cos(math.pi/12), q*math.sin(math.pi/12))
        self.assertGreater(iris.amplitude(q)**2, 5*between**2)

    def test_retrograde(self):
        m = mars()
        self.assertEqual((m['MarsEastLon'], m['MarsWestLon']), ('85.3','67.8'))
        self.assertEqual(len(m['MarsDirect'].split(','))+len(m['MarsReverse'].split(',')), 21)
        self.assertTrue(m['MarsFirst'].endswith(m['MarsEast']))
        self.assertTrue(m['MarsLast'].startswith(m['MarsWest']))

        self.assertEqual(m['MarsBackSpan'], 74)
        self.assertEqual(m['MarsEast'], '(85.293,0.460)')

    def test_kepler(self):
        # Ch. XLII gives the Sun in Pisces and Capricorn, Mars in Leo and Libra.
        result = tycho()
        self.assertIn(r'\ang{159;22;37}', result['TychoRows'])
        self.assertIn(r'\ang{182;8;30}', result['TychoRows'])
        # Check the intersection using the second line of sight.
        x,y = map(float,result['TychoPlotP'].split(','))
        earth = math.radians(115 + 1276/3600)
        self.assertAlmostEqual(math.degrees(math.atan2(y-math.sin(earth), x-math.cos(earth))) % 360,
                               182 + 510/3600, delta=0.0001)
        rows = kepler()['KeplerRows'].splitlines()
        self.assertEqual([r.split()[0] for r in rows], '水星 金星 地球 火星 木星 土星 天王星 海王星'.split())
        self.assertIn('木星 & 5.20287 & 11.86179 & 0.9990', rows[4])
        self.assertIn('海王星 & 30.06984 & 164.78584 & 0.9987', rows[7])

    def test_orbit_map(self):
        jd, groups = asteroids()
        self.assertEqual(jd, 2461200.5)
        self.assertEqual((len(groups['MBA']), len(groups['TJN'])), (1357, 320))
        # Horizons heliocentric geometric vectors, ecliptic J2000, au (see data/audit.md).
        self.assertLess(math.dist(groups['MBA']['4'], (2.2690281474, -.5440517025)), 1e-8)
        self.assertLess(math.dist(groups['TJN']['624'], (-5.044328954, -.8021940405)), 1e-8)
        bodies = planets(jd)
        self.assertLess(math.dist(bodies['地球'].position(), (-.2139334904, -.9922247184)), .0001)
        self.assertLess(math.dist(bodies['木星'].position(), (-2.7896145213, 4.4692506861)), .004)

    def test_halley(self):
        data = halley()
        points = [tuple(map(float, p.strip('()').split(','))) for p in data['HalleyPoints'].split()]
        self.assertEqual(len(points), 24)
        # Horizons QR and AD are independent of the drawing's rounded labels.
        q, far = .5871034488173393, 35.29856783146212
        a, b = (far + q)/2, math.sqrt(q*far)
        for k, (x, y) in enumerate(points):
            u, v = (x + a - q)/a, y/b
            self.assertAlmostEqual(math.hypot(u, v), 1, delta=2e-7)
            E = math.atan2(v, u)
            phase = E - (1 - q/a)*math.sin(E)
            self.assertAlmostEqual(math.remainder(phase-k*math.pi/12, 2*math.pi), 0, delta=4e-7)
        self.assertAlmostEqual(float(data['HalleyRatio']), far/q, delta=.05)

    def test_wells(self):
        bodies = well_dimensions()
        # Check against tabulated escape speeds (km/s) and the lunar GM.
        for body, speed in [('Earth', 11.19), ('Jupiter', 60.20), ('Saturn', 36.09)]:
            self.assertAlmostEqual(math.sqrt(2*.0098*bodies[body][1]), speed, delta=.01)
        self.assertAlmostEqual(bodies['Moon'][1], 4902.800118/1737.4/.0098, delta=.001)
        self.assertLess(bodies['Mercury'][0], bodies['Ganymede'][0])
        self.assertGreater(bodies['Mercury'][1], bodies['Ganymede'][1])

    def test_bessel_originals(self):
        result = bessel()
        self.assertEqual(result['BesselMean'], '0.31475')
        self.assertEqual(result['BesselD'], '3.19')
        self.assertEqual(result['BesselDErr'], '0.21')
        # Bessel 1840, AN 402, has 0.0756 in both occurrences.
        self.assertEqual(result['TempModelA'], '0.3584 - 0.0756 k')
        self.assertEqual(result['TempA'], '0.2702')

    def test_cepheid_selection(self):
        self.assertEqual(len(V1), 36)
        self.assertEqual(sum(bool(row[-1]) for row in PLATES), 11)
        self.assertNotIn(4150.3, dict(V1))
        self.assertEqual(dict(V1)[4114.4], 19.0)
        self.assertEqual(len(DIRECT), 36)
        self.assertFalse({'5565','7483'} & {row[0] for row in DIRECT})

    def test_jacobi(self):
        from gravity import collinear, twice_u, LEVELS
        x = collinear()[0]
        self.assertAlmostEqual(x, .6090351100, places=9)
        critical = twice_u(x,0)
        self.assertTrue(LEVELS['Open'] < critical < LEVELS['Closed'])
        self.assertAlmostEqual(math.sqrt(critical-LEVELS['Open']), .19223223, places=7)
        for level, count in [(3.72,3),(3.56,2)]:
            loops = list(boundaries(level))
            self.assertEqual(len(loops),count)
            for loop in loops:
                for x,y in loop:
                    u = .5*(x*x+y*y)+.9/math.dist((x,y),(-.1,0))+.1/math.dist((x,y),(.9,0))
                    self.assertAlmostEqual(2*u, level, places=11)

    def test_sirius(self):
        s = sirius()
        self.assertAlmostEqual(float(s['SiriusA'])+float(s['SiriusB']),
                               (7.4957/.3789)**3/50.1284**2, delta=.001)
        radius = math.sqrt(.02448*(5772/25369)**4)*695700
        self.assertLessEqual(abs(s['SiriusKm']-radius),5)

    def test_lane_emden(self):
        # The regular solution at n = 1 is sin(x)/x.
        r, _, m = lane(1)[-1]
        self.assertAlmostEqual(r, math.pi, delta=1e-6)
        self.assertAlmostEqual(m, math.pi, delta=1e-6)

    def test_tov_step(self):
        for s in (1/3,1):
            r,m,_ = star(s,.6)
            fine_r,fine_m,_ = star(s,.6,.00025)
            self.assertAlmostEqual(r,fine_r,delta=1e-5)
            self.assertAlmostEqual(m,fine_m,delta=1e-5)

    def test_chirp(self):
        readings = table('gw150914_frequency','time_ms frequency_Hz')
        pairs = [(float(t)/1000,float(f)**(-8/3)) for t,f in readings]
        result = chirp()
        for n,key in [(5,'GwEarly'),(9,'GwMass')]:
            # Pairwise differences remove the intercept independently of fit().
            diffs = [(x-a,y-b) for x,y in pairs[:n] for a,b in pairs[:n]]
            slope = sum(u*v for u,v in diffs)/sum(u*u for u,v in diffs)
            mass = (-5*slope/256/math.pi**(8/3))**.6/4.9255e-6
            self.assertEqual(result[key],round(mass))

    def test_hubble(self):
        entries = table('hubble_1929','object d_Mpc v_kms group')
        rows = [(Decimal(x),Decimal(y)) for _,x,y,_ in entries]
        cross = sum(x*y for x,y in rows)
        norm = sum(x*x for x,y in rows)
        self.assertEqual(cross,Decimal('12513.695'))
        self.assertEqual(norm,Decimal('29.517795'))
        self.assertAlmostEqual(cosmo.slope(cosmo.HUBBLE), float(cross/norm))

    def test_missing_photometry(self):
        self.assertEqual(sum(t==135.6 for t,*_ in cosmo.LIGHT),3)
        self.assertEqual(sum(row[1] is None for row in cosmo.LIGHT),2)
        self.assertEqual(sum(row[3] is None for row in cosmo.LIGHT),1)
        for bad in ('','NaN','inf'):
            with self.assertRaises(ValueError):
                number(bad)

    def test_flat_matter_universe(self):
        for z in (.1, .5, 2):
            expected = 2*(1+z-math.sqrt(1+z))
            self.assertAlmostEqual(cosmo.distance(z,1,0),expected,delta=1e-9)
