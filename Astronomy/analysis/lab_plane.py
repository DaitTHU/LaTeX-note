"""Re-extract the b = 0 slice of Köppen's 1-degree LAB cube offline."""
import csv
import hashlib
from pathlib import Path
import struct
import sys

from common import DATA

CUBE_SHA256 = '174de71ce1fe89442e8ea2df69bd326a320fd03658145156c7c22d65d8ab2951'
LONGITUDES = range(20, 71, 5)
VELOCITIES = range(-80, 161, 2)
HEADER = ['v_LSR_kms', *(f'l{lon}_raw' for lon in LONGITUDES)]


def extract(source):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CUBE_SHA256:
        raise ValueError('Expected the audited lab1deg.fit (see data/README.md)')
    # The publisher's viewer uses zero-based CRPIX, with the first axis fastest.
    # (l,b,v) starts at (-180,-30,-350), in degrees and km/s.
    with (DATA/'lab_plane.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(HEADER)
        for v in VELOCITIES:
            iz = (v+350)//2
            offset = 2880 + 2*(73*(30+61*iz) + (180+LONGITUDES.start)//5)
            writer.writerow([v, *struct.unpack_from('>11h', raw, offset)])


if __name__ == '__main__':
    extract(Path(sys.argv[1]))
