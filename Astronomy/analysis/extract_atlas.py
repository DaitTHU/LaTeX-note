"""Optional re-extraction of the displayed spectra and Fig. 2 measurements."""
import csv
from pathlib import Path
import re
import sys

from common import DATA

PICKLES = {1:'O5V', 5:'B3V', 9:'A0V', 16:'F5V', 26:'G2V', 36:'K5V', 40:'M2V'}


def spectra(directory):
    from struct import iter_unpack
    columns = []
    for i in PICKLES:
        raw = (directory / f'pickles_uk_{i}.fits').read_bytes()
        # Only the two-column, big-endian, single-precision TRDS files.
        cards = [raw[j:j+80].decode('ascii') for j in range(2880, 5760, 80)]
        fields = {s[:8].strip(): s[10:].split('/')[0].strip(" '") for s in cards}
        expected = dict(XTENSION='BINTABLE', NAXIS1='8', NAXIS2='4771', TFORM1='1E',
                        TFORM2='1E', TTYPE1='WAVELENGTH', TTYPE2='FLUX',
                        TUNIT1='angstroms', TUNIT2='flam')
        if any(fields.get(k) != v for k, v in expected.items()):
            raise ValueError(f'Unexpected FITS format for {i}')
        samples = list(iter_unpack('>ff', raw[5760:5760+8*4771]))
        if [v for v,_ in samples] != list(range(1150,25001,5)):
            raise ValueError('Unexpected wavelength grid')
        columns.append([f for v,f in samples if 3800 <= v <= 5300])
    with (DATA/'pickles.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['wavelength_A', *PICKLES.values()])
        writer.writerows(zip(range(3800,5301,5), *columns))


def periastron(source):
    from pypdf import PdfReader
    page = PdfReader(source).pages[13]
    form = page['/Resources']['/XObject']['/Fm2']
    content = form['/Resources']['/XObject']['/Im2'].get_data()
    paths = ' '.join(content.decode('ascii').split()).split('407.52 227.52 m')[-1]
    # Centres of filled markers followed by the two sets of vertical error bars.
    points = re.findall(r'([\d.]+) ([\d.]+) m S', paths)
    bars = re.findall(r'([\d.]+) ([\d.]+) m ([\d.]+) ([\d.]+) l [\d.]+ [\d.]+ m [\d.]+ [\d.]+ l', paths.split('f*')[-1])
    if len(points) != 27 or len(bars) != 54:
        raise ValueError('Unexpected figure paths')
    with (DATA/'b1913_plot.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['x','y','lower','upper'])
        for p, hi, lo in zip(points,bars[:27],bars[27:]):
            if p != hi[:2] or p != lo[:2] or hi[2] != p[0] or lo[2] != p[0]:
                raise ValueError('Unmatched marker')
            writer.writerow([*p,lo[3],hi[3]])


if __name__ == '__main__':
    spectra(Path(sys.argv[1]))
    periastron(sys.argv[2])
