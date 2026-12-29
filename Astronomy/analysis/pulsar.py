"""Orthographic projection of a conical radio beam and the corresponding light curve."""
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin, tan
from common import macros

# Colatitudes relative to spin north, then beam half-angle.
MAGNETIC, EARTH, OPENING = map(radians, (42, 51, 16))
VIEW = radians(17)      # camera elevation above the spin equator
AZIMUTH = radians(-44)  # azimuth of sight line, measured from projected horizontal
LENGTH = 4.1            # distance to circular beam section, in diagram units


def direction(theta, azimuth):
    """Right, up and depth towards viewer in an orthonormal screen basis."""
    x, y, z = sin(theta)*cos(azimuth), sin(theta)*sin(azimuth), cos(theta)
    return x, y*sin(VIEW)+z*cos(VIEW), z*sin(VIEW)-y*cos(VIEW)


def separation(phase):
    """Angular separation of beam axis and fixed sight line, phase in cycles."""
    return acos(cos(MAGNETIC)*cos(EARTH) + sin(MAGNETIC)*sin(EARTH)*cos(2*pi*phase))


def contact():
    return acos((cos(OPENING)-cos(MAGNETIC)*cos(EARTH)) /
                (sin(MAGNETIC)*sin(EARTH)))/(2*pi)


def parameters():
    x, y, z = direction(MAGNETIC, AZIMUTH)
    sx, sy, _ = direction(EARTH, AZIMUTH)
    # The projected end cap has its small semiaxis along the projected beam.
    axis = LENGTH*hypot(x,y)
    radius = LENGTH*tan(OPENING)
    half = contact()
    points = []
    for k in range(-40,41):
        phase = half*k/40
        # Taper the illustrative emission smoothly to zero at the beam rim.
        flux = (cos(separation(phase))-cos(OPENING))/(cos(separation(0))-cos(OPENING))
        points.append(f'({phase:.6f},{max(flux,0)**2:.5f})')
    values = dict(BeamAngle=degrees(atan2(y,x)), BeamLength=axis, BeamDepth=z,
                  BeamRadius=radius, BeamTangent=degrees(acos(-radius*z/axis)),
                  BeamOrbit=LENGTH*sin(MAGNETIC), BeamHeight=LENGTH*cos(MAGNETIC)*cos(VIEW),
                  BeamMinor=LENGTH*sin(MAGNETIC)*sin(VIEW), BeamAzimuth=degrees(AZIMUTH),
                  BeamHalf=half, SightAngle=degrees(atan2(sy,sx)))
    return {key: f'{value:.6f}' for key, value in values.items()} | {'PulseShape': ' '.join(points)}


if __name__ == '__main__':
    macros('pulsar', parameters())
