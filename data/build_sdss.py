# /// script
# requires-python = ">=3.11"
# dependencies = ["astropy==7.2.0", "numpy>=1.26", "scipy>=1.13"]
# ///
"""
Builds data/sdss-galaxies.js from the SDSS main galaxy sample downloaded by data/fetch_sdss.py.

SDSS has ~680,000 galaxies, too many for the plain-text arrays the other surveys use, so this file
stores them as packed binary columns encoded in base64 inside a .js file. A <script> tag can load
that even when the page is opened by double-clicking (fetch() of a local binary file would be blocked).

Binary layout (little-endian, column after column, `count` rows each):
    raDegrees    float32    J2000 right ascension
    decDegrees   float32    J2000 declination
    czKmPerS     int32      c * z with c = 299,792.458 km/s, rounded to 1 km/s
    rMagnitude   uint16     Petrosian r, extinction-corrected, in millimagnitudes (0 = not available)
    logMass      uint16     log10(stellar mass / solar masses) × 1000, MPA-JHU (0 = not available)

Steps: read data/raw/sdss/*.csv, drop galaxies already in the CfA2, 6dFGS or 2MRS files (within 20"
and 300 km/s; the earlier survey's entry is kept, as for the other surveys), sort by right ascension
(it compresses better), write the file.

Run from the project root, after the other three build scripts:
    uv run data/build_sdss.py
"""

import base64
import csv
import json
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord

# ===== Paths and settings =====

DATA_FOLDER = Path(__file__).resolve().parent
RAW_FOLDER = DATA_FOLDER / "raw" / "sdss"
EARLIER_SURVEY_FILES = [DATA_FOLDER / name for name in ("cfa2-galaxies.js", "6dfgs-galaxies.js", "2mrs-galaxies.js")]
OUTPUT_FILE = DATA_FOLDER / "sdss-galaxies.js"

SPEED_OF_LIGHT_KM_S = 299792.458
CROSS_MATCH_RADIUS = 20 * u.arcsec
CROSS_MATCH_VELOCITY_KM_S = 300
MILLIMAGNITUDES_PER_MAGNITUDE = 1000


def read_sdss():
    ra, dec, redshift, magnitude, log_mass = [], [], [], [], []
    for path in sorted(RAW_FOLDER.glob("ra_*.csv")):
        lines = path.read_text().splitlines()[1:]   # skip the "#Table1" line
        for record in csv.DictReader(lines):
            ra.append(float(record["ra"]))
            dec.append(float(record["dec"]))
            redshift.append(float(record["z"]))
            magnitude.append(float(record["r0"]) if record["r0"] else np.nan)
            value = float(record["logMass"]) if record.get("logMass") else np.nan
            log_mass.append(value if 5 < value < 13 else np.nan)     # MPA-JHU uses −9999 for "not measured"
    return np.array(ra), np.array(dec), np.array(redshift), np.array(magnitude), np.array(log_mass)


def read_earlier_surveys():
    ra, dec, cz = [], [], []
    for path in EARLIER_SURVEY_FILES:
        text = path.read_text()
        data = json.loads(text[text.index("{"):text.rindex("}") + 1])
        ra += data["raDegrees"]
        dec += data["decDegrees"]
        cz += data["czKmPerS"]
    return np.array(ra), np.array(dec), np.array(cz)


def find_duplicates(ra, dec, cz):
    earlier_ra, earlier_dec, earlier_cz = read_earlier_surveys()
    survey = SkyCoord(ra=ra * u.deg, dec=dec * u.deg)
    earlier = SkyCoord(ra=earlier_ra * u.deg, dec=earlier_dec * u.deg)
    nearest_index, separation, _ = survey.match_to_catalog_sky(earlier)
    velocity_difference = np.abs(cz - earlier_cz[nearest_index])
    return (separation < CROSS_MATCH_RADIUS) & (velocity_difference < CROSS_MATCH_VELOCITY_KM_S)


def pack_columns(ra, dec, cz, magnitude, log_mass):
    millimagnitudes = np.where(np.isnan(magnitude), 0, np.round(magnitude * MILLIMAGNITUDES_PER_MAGNITUDE))
    log_mass_milli = np.where(np.isnan(log_mass), 0, np.round(log_mass * 1000))
    columns = [
        ra.astype("<f4"),
        dec.astype("<f4"),
        cz.astype("<i4"),
        np.clip(millimagnitudes, 0, 65535).astype("<u2"),
        np.clip(log_mass_milli, 0, 65535).astype("<u2"),
    ]
    return b"".join(column.tobytes() for column in columns)


def write_javascript(count, packed_bytes):
    header = (
        "// SDSS main galaxy sample (z <= 0.25), built by data/build_sdss.py from data/raw/sdss/*.csv.\n"
        "// Data: Sloan Digital Sky Survey DR17 SkyServer (Abdurro'uf et al. 2022, ApJS 259, 35); main galaxy\n"
        "// sample selection: Strauss et al. 2002, AJ 124, 1810. Stellar masses: MPA-JHU (galSpecExtra; Kauffmann et al.\n"
        "// 2003, Brinchmann et al. 2004, Salim et al. 2007). Galaxies already in the CfA2, 6dFGS or 2MRS files\n"
        "// have been removed. Packed binary columns, base64-encoded; layout described in data/build_sdss.py.\n"
        "// Do not edit by hand.\n"
    )
    metadata = {
        "count": count,
        "columns": [
            {"name": "raDegrees", "type": "float32"},
            {"name": "decDegrees", "type": "float32"},
            {"name": "czKmPerS", "type": "int32"},
            {"name": "rMillimagnitudes", "type": "uint16"},
            {"name": "logMassMilli", "type": "uint16"},
        ],
    }
    encoded = base64.b64encode(packed_bytes).decode("ascii")
    OUTPUT_FILE.write_text(
        header
        + "const SDSS_GALAXIES_PACKED = " + json.dumps(metadata, separators=(",", ":"))[:-1]
        + ',"base64":"' + encoded + '"};\n'
    )


def main():
    ra, dec, redshift, magnitude, log_mass = read_sdss()
    cz = np.round(redshift * SPEED_OF_LIGHT_KM_S).astype(np.int64)
    duplicate = find_duplicates(ra, dec, cz)
    keep = ~duplicate
    order = np.argsort(ra[keep], kind="stable")
    ra, dec, cz, magnitude, log_mass = (column[keep][order] for column in (ra, dec, cz, magnitude, log_mass))
    write_javascript(len(ra), pack_columns(ra, dec, cz, magnitude, log_mass))

    print(f"read {len(duplicate):,} SDSS galaxies; dropped {duplicate.sum():,} already in CfA2/6dFGS/2MRS; kept {len(ra):,}")
    print(f"z {cz.min() / SPEED_OF_LIGHT_KM_S:.4f} .. {cz.max() / SPEED_OF_LIGHT_KM_S:.4f}; "
          f"median {np.median(cz) / SPEED_OF_LIGHT_KM_S:.4f}; magnitudes missing: {np.isnan(magnitude).sum():,}; "
          f"stellar masses missing: {np.isnan(log_mass).sum():,}, median log M* = {np.nanmedian(log_mass):.2f}")
    print(f"wrote {OUTPUT_FILE} ({OUTPUT_FILE.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
