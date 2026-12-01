# /// script
# requires-python = ">=3.11"
# dependencies = ["astropy==7.2.0", "numpy>=1.26", "scipy>=1.13"]
# ///
"""
Checks whether the SDSS galaxies really show the Boötes Void where Kirshner et al. (1987) put it.

Uses a volume-limited subsample (every galaxy bright enough to be seen anywhere out to z = 0.08), so the
galaxy density doesn't fall with distance just because faint galaxies drop out. Then compares the number
density inside the published sphere with a shell from 1.5 to 2.5 void radii around it.

Rough on purpose: absolute magnitudes have no K-correction and use Planck 2018 distances. Good enough to
say whether the region is strongly underdense, not to measure the void precisely.

Run from the project root (needs data/raw/sdss/*.csv from data/fetch_sdss.py):
    uv run data/check_bootes_void.py
"""

import csv
import glob
import json
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.cosmology import Planck18

DATA_FOLDER = Path(__file__).resolve().parent
SDSS_FAINT_LIMIT = 17.77              # main galaxy sample, Petrosian r
VOLUME_LIMIT_REDSHIFT = 0.08
SPEED_OF_LIGHT_KM_S = 299792.458


def read_sdss():
    ra, dec, redshift, magnitude = [], [], [], []
    for path in glob.glob(str(DATA_FOLDER / "raw" / "sdss" / "*.csv")):
        for record in csv.DictReader(Path(path).read_text().splitlines()[1:]):
            if record["r0"]:
                ra.append(float(record["ra"]))
                dec.append(float(record["dec"]))
                redshift.append(float(record["z"]))
                magnitude.append(float(record["r0"]))
    return map(np.array, (ra, dec, redshift, magnitude))


def to_cartesian(ra_degrees, dec_degrees, distance):
    ra, dec = np.radians(ra_degrees), np.radians(dec_degrees)
    return np.stack([distance * np.cos(dec) * np.cos(ra), distance * np.cos(dec) * np.sin(ra), distance * np.sin(dec)], axis=-1)


def read_bootes_void():
    text = (DATA_FOLDER / "published-voids.js").read_text()
    voids = json.loads(text[text.index("["):text.rindex("]") + 1])
    return next(void for void in voids if void["name"] == "Boötes Void")


def main():
    ra, dec, redshift, magnitude = read_sdss()
    distance = Planck18.comoving_distance(redshift).to_value(u.Mpc)
    absolute_magnitude = magnitude - 5 * np.log10(distance * (1 + redshift) * 1e6 / 10)
    limit_distance = Planck18.comoving_distance(VOLUME_LIMIT_REDSHIFT).to_value(u.Mpc)
    absolute_limit = SDSS_FAINT_LIMIT - 5 * np.log10(limit_distance * (1 + VOLUME_LIMIT_REDSHIFT) * 1e6 / 10)
    chosen = (redshift < VOLUME_LIMIT_REDSHIFT) & (absolute_magnitude < absolute_limit)
    positions = to_cartesian(ra[chosen], dec[chosen], distance[chosen])

    bootes = read_bootes_void()
    radius = bootes["radiusHInverseMpc"] / Planck18.h
    centre_distance = Planck18.comoving_distance(bootes["czKmPerS"] / SPEED_OF_LIGHT_KM_S).to_value(u.Mpc)
    centre = to_cartesian(bootes["raDegrees"], bootes["decDegrees"], centre_distance)
    separation = np.linalg.norm(positions - centre, axis=1)

    inside = np.count_nonzero(separation < radius)
    shell = np.count_nonzero((separation > 1.5 * radius) & (separation < 2.5 * radius))
    inside_volume = 4 / 3 * np.pi * radius**3
    shell_volume = 4 / 3 * np.pi * ((2.5 * radius) ** 3 - (1.5 * radius) ** 3)
    inner_half = np.count_nonzero(separation < 0.5 * radius)

    print(f"volume-limited sample: z < {VOLUME_LIMIT_REDSHIFT}, M_r < {absolute_limit:.2f} (no K-correction): {chosen.sum():,} galaxies")
    print(f"Boötes centre at {centre_distance:.1f} Mpc, radius {radius:.1f} Mpc (Planck 2018 h = {Planck18.h})")
    print(f"inside sphere: {inside} galaxies; shell 1.5-2.5 R: {shell:,} galaxies")
    print(f"density contrast, sphere vs shell: {inside / inside_volume / (shell / shell_volume) - 1:+.2f}")
    print(f"density contrast, inner half vs shell: {inner_half / (inside_volume / 8) / (shell / shell_volume) - 1:+.2f}")


if __name__ == "__main__":
    main()
