"""Extract MIST 1.2 EEP, isochrone and bolometric correction columns.
Run on the directory containing the unpacked MIST archives. See data/README.md.
"""
from pathlib import Path
import sys
from common import DATA
from extract import save


def read_track(directory, mass):
    path = directory / f"{mass * 100:05d}M.track.eep"
    lines = path.read_text().splitlines()
    if (not lines[0].rstrip().endswith("1.2")
            or lines[4].split()[3:] != ["0.00", "0.00", "0.00"]
            or float(lines[7].split()[1]) != mass):
        raise ValueError(f"Unexpected MIST grid in {path}")
    header = lines[11].split()[1:]
    columns = [header.index(name) for name in ("star_age", "log_Teff", "log_L", "star_mass")]
    # Keep the one-based EEP numbering from the MIST documentation.
    models = {}
    for eep, line in enumerate(lines[12:], start=1):
        fields = line.split()
        models[eep] = tuple(float(fields[i]) for i in columns)
    return models


BANDS = ("Gaia_G_DR2Rev", "Gaia_BP_DR2Rev", "Gaia_RP_DR2Rev")


def rows(filename, fields):
    with Path(filename).open() as stream:
        for line in stream:
            if line.startswith("#") and fields[0] in line.split():
                header = line.split()[1:]
                columns = [header.index(key) for key in (*fields, *BANDS)]
                break
        else:
            raise ValueError(f"Missing {fields[0]} header in {filename}")
        for line in stream:
            if line.startswith("#") or not line.strip():
                continue
            values = line.split()
            yield tuple(float(values[i]) for i in columns)


def extract(root, dest):
    def find(name):
        path, = root.rglob(name)
        return path
    tracks = find('00100M.track.eep').parent
    selected = []
    for mass in (1,3,7,15):
        points = read_track(tracks,mass)
        end = 1710 if mass == 1 else 707
        selected.extend((mass,i,*points[i]) for i in range(202,end+1))
    save(dest,'mist_tracks','initial_mass_sun EEP age_yr log_Teff log_L mass_sun',selected)

    iso = find('MIST_v1.2_feh_p0.00_afe_p0.0_vvcrit0.0_UBVRIplus.iso.cmd')
    grid = rows(iso, ('EEP','log10_isochrone_age_yr','log_Teff','log_g'))
    ages = {8,8.05,8.7,9.3,9.5,9.55,9.75}
    save(dest,'mist_iso','EEP log_age_yr log_Teff log_g G BP RP',
         (r for r in grid if r[0] <= 605 and round(r[1],2) in ages))

    grid = rows(find('fehp000.UBVRIplus'), ('Teff','logg','[Fe/H]','Av','Rv'))
    selected = []
    for t,g,fe,av,rv,*mag in grid:
        if fe != 0 or rv != 3.1:
            raise ValueError("Use the solar R_V = 3.1 table")
        if av in (0,.1,.15):
            selected.append((t,g,av,*mag))
    save(dest,'mist_bc','Teff_K log_g Av G BP RP',selected)


if __name__ == '__main__':
    extract(Path(sys.argv[1]),DATA)
