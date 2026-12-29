"""Rebuild the volume's numerical results offline, or check without writing."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from common import ROOT, DATA

HERE = Path(__file__).resolve().parent
DEST = ROOT / 'generated'
RECORD = DATA / 'snapshots.json'
JOBS = ('solar_system planetary_orbits observations optics gravity star_fields stars structure_data '
        'stellar_tracks cluster_isochrones pulsar relativity relativity_curves gw150914 '
        'galactic_data dynamics_data cosmology_data early_data '
        'sky_atlas asterisms reading_sky moon_atlas').split()
VIEWS = {
    'lunar.png': ('lunar_views', []),
    'venus.pdf': ('venus_views', []),
    'halley-tail.png': ('comet_tail', ['halley.csv']),
    'jacobi.pdf': ('jacobi_view', []),
    'solar-cutaway.pdf': ('solar_cutaway', []),
    'stellar-fuel.pdf': ('stellar_fuel', ['mist_tracks.csv']),
    'accretion.png': ('accretion_disk', []),
    'galaxy.png': ('galaxy_views', []),
    'velocity-field.pdf': ('velocity_field', ['NGC3198.csv']),
    'lens-images.png': ('lens_images', []),
    'lens-galaxy.png': ('lens_images', []),
    'shear-field.png': ('shear_field', []),
    'shear-field.tex': ('shear_field', []),
    'cosmic-shells.pdf': ('cosmic_shells', []),
}
OPTIONAL = {
    'eclipse-maps.tex': ('eclipse_maps', ['ne_110m_coastline.geojson', 'eclipse_path_1973.csv',
                                         'eclipse_elements_1973.csv', 'eclipse_geometry_1973.csv',
                                         'eclipse_geometry_2011.csv', 'lunar_parallax.csv',
                                         'concorde_1973.csv']),
    'stellar-hr.png': ('stellar_hr', []),
    **VIEWS,
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def same(path, old):
    if not old.is_file():
        return False
    if path.read_bytes() == old.read_bytes():
        return True
    if path.suffix != '.png':
        return False
    # The routine iris plots must also be updatable with just the standard library.
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return False
    try:
        with Image.open(path) as a, Image.open(old) as b:
            if a.size != b.size or a.mode != b.mode:
                return False
            extrema = ImageChops.difference(a, b).getextrema()
            return all(hi <= 1 for lo, hi in extrema)
    except OSError:
        # A damaged old PNG should be replaced on the next build.
        return False


def build(tmp, args):
    def run(job, *inputs):
        subprocess.run([sys.executable, '-B', str(HERE / (job+'.py')), *inputs],
                       check=True, env=dict(os.environ, AST_OUTPUT=str(tmp)))

    snapshots = {}
    active = {}
    if args.maps:
        active['eclipse-maps.tex'] = []
    if args.views:
        active.update({name: [] for name in VIEWS})
    if args.hr_dir:
        active['stellar-hr.png'] = [args.hr_dir / f for f in ('hip.tsv','mdwarf.tsv','wd.tsv')]
    stored = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    for name, (job, inputs) in OPTIONAL.items():
        paths = [HERE / (job+'.py'), HERE / 'common.py', *(DATA / f for f in inputs)]
        if name.endswith('.pdf'):
            paths.append(HERE / 'vector_view.py')
        if job == 'accretion_disk':
            paths.append(HERE / 'relativity_curves.py')
        if job == 'comet_tail':
            paths.append(HERE / 'planetary_orbits.py')
        if job == 'jacobi_view':
            paths.append(HERE / 'gravity.py')
        if job == 'stellar_fuel':
            paths.extend([HERE / 'stellar_tracks.py', HERE / 'stars.py'])
        if job in ('lens_images', 'velocity_field'):
            paths.extend([HERE / 'dynamics_data.py', HERE / 'lab_plane.py'])
        record = {str(p.relative_to(ROOT)): digest(p) for p in paths}
        old = DEST / name
        if name in active:
            new = tmp / name
            # lens_images and shear_field each write two files in one pass.
            if not new.exists():
                run(job, *active[name])
            # Keep the exact saved encoding if its image agrees.
            record['output'] = digest(old if same(new, old) else new)
            print('Recomputed:', name)
        else:
            record['output'] = digest(old) if old.is_file() else None
            if stored.get(name) != record:
                flag = {'eclipse_maps': '--maps', 'stellar_hr': '--hr-dir DIR'}.get(job, '--views')
                raise SystemExit(f'{name}: missing or stale snapshot. Rebuild with {flag}')
            print('SHA-256 only:', name)
        snapshots[name] = record

    for job in JOBS:
        run(job)
    files = {p.name: p for p in tmp.iterdir()}
    expected = set(files) | set(OPTIONAL)
    unexpected = {p.name for p in DEST.glob('*') if not p.name.startswith('.')} - expected
    if unexpected:
        raise SystemExit('Unexpected generated files: ' + ', '.join(sorted(unexpected)))
    changes = {DEST / name: p.read_bytes() for name, p in files.items()
               if not same(p, DEST / name)}
    if stored != snapshots:
        changes[RECORD] = (json.dumps(snapshots, indent=2, sort_keys=True)+'\n').encode()
    for path in sorted(changes):
        print('Stale:' if args.check else 'Updating:', path.relative_to(ROOT))
    if changes and args.check:
        raise SystemExit(1)
    if changes:
        DEST.mkdir(exist_ok=True)
        for path, content in changes.items():
            path.write_bytes(content)
    print(f'{len(files)} files recomputed, {len(changes)} files updated.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail on differences, write nothing')
    parser.add_argument('--maps', action='store_true', help='recompute maps with NumPy and contourpy')
    parser.add_argument('--views', action='store_true',
                        help='recompute vector and raster views with NumPy and Pillow')
    parser.add_argument('--hr-dir', type=Path, help='VizieR TSV directory, requires NumPy and Pillow')
    with tempfile.TemporaryDirectory() as directory:
        build(Path(directory), parser.parse_args())
