# /// script
# requires-python = ">=3.11"
# dependencies = ["astropy==7.2.0", "numpy>=1.26", "scipy>=1.13"]
# ///
"""
Builds data/published-voids.js: voids as described in the literature, for the galaxy map to draw.

For now this is the Boötes Void as given in the abstract of Kirshner, Oemler, Schechter & Shectman
(1987), ApJ 314, 493: "a large, roughly spherical void of radius 62 Mpc centered at alpha = 14 h 50,
delta = + 46 deg, v = 15,500 km/s".

Two things the abstract doesn't state, and the assumptions made here:
  - Epoch of the centre: taken as B1950 (FK4), the standard for 1980s papers, and converted to ICRS.
    The two differ by about 0.3 degrees here, small next to the void's ~11 degree angular radius.
  - Hubble constant behind "62 Mpc": taken as H0 = 50 km/s/Mpc, common at the time, which gives
    31 h^-1 Mpc. Thompson & Gregory (2011, arXiv:1109.1268) quote ~34 h^-1 Mpc for the same
    remeasurement, so the radius is uncertain at the ~10% level until checked against the full paper.
The map stores radii in h^-1 Mpc so they rescale correctly when the viewer changes H0.

Later phases add published void catalogs (e.g. Douglass et al. 2023) to this file.

Run from the project root:
    uv run data/build_published_voids.py
"""

import json
from pathlib import Path

import astropy.units as u
from astropy.coordinates import FK4, SkyCoord

OUTPUT_FILE = Path(__file__).resolve().parent / "published-voids.js"

ASSUMED_HUBBLE_CONSTANT_OF_PAPER = 50.0   # km/s/Mpc, see the note above


def bootes_void():
    centre = SkyCoord(ra="14h50m", dec="+46d", frame=FK4(equinox="B1950", obstime="B1950")).icrs
    radius_published_mpc = 62.0
    radius_h_inverse_mpc = radius_published_mpc * ASSUMED_HUBBLE_CONSTANT_OF_PAPER / 100.0
    return {
        "name": "Boötes Void",
        "raDegrees": round(float(centre.ra.deg), 3),
        "decDegrees": round(float(centre.dec.deg), 3),
        "czKmPerS": 15500,
        "radiusHInverseMpc": radius_h_inverse_mpc,
        "shape": "roughly spherical",
        "reference": "Kirshner, Oemler, Schechter & Shectman (1987), ApJ 314, 493",
        "notes": ("Centre published as 14h50m, +46° (taken as B1950, converted to ICRS); v = 15,500 km/s; "
                  "radius 62 Mpc, taken as H0 = 50, i.e. 31 h⁻¹ Mpc (Thompson & Gregory 2011 quote ~34 h⁻¹ Mpc)."),
    }


def main():
    voids = [bootes_void()]
    header = (
        "// Voids as published in the literature, built by data/build_published_voids.py (see it for sources and\n"
        "// assumptions). Radii in h^-1 Mpc so they rescale with the map's H0. Do not edit by hand.\n"
    )
    OUTPUT_FILE.write_text(header + "const PUBLISHED_VOIDS = " + json.dumps(voids, ensure_ascii=False, indent=1) + ";\n")
    for void in voids:
        print(json.dumps(void, ensure_ascii=False))


if __name__ == "__main__":
    main()
