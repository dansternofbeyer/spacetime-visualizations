# /// script
# requires-python = ">=3.11"
# dependencies = ["truststore>=0.10"]
# ///
"""
Downloads the SDSS Legacy main galaxy sample (z <= 0.25) from the SDSS DR17 SkyServer into data/raw/sdss/.

Selection (Strauss et al. 2002 main galaxy sample, as stored in DR17):
  - SpecObj (science-primary spectra only), class = 'GALAXY', zWarning = 0 (no redshift problems)
  - legacy_target1 has any of the main-sample bits GALAXY (0x40), GALAXY_BIG (0x80),
    GALAXY_BRIGHT_CORE (0x2000000)
  - 0 < z <= 0.25
Columns: ra, dec (J2000 degrees), z, zErr, logMass = log10 stellar mass in solar masses (MPA-JHU, median of the
likelihood, table galSpecExtra: Kauffmann et al. 2003; Brinchmann et al. 2004; Salim et al. 2007; Kroupa IMF;
−9999 or blank when not measured), r0 = Petrosian r magnitude corrected for Galactic extinction
(blank for the ~0.7% of spectra whose photometric object is not in PhotoObj; LEFT JOIN keeps them).

The public SkyServer limits rows per query, so the sky is fetched in right-ascension strips.
Uses the operating system's certificate store (via truststore) for HTTPS. Run from the project root:
    uv run data/fetch_sdss.py
"""

import urllib.parse
import urllib.request
from pathlib import Path

import truststore

# Verify HTTPS certificates against the operating system's trust store (macOS keychain),
# which Python's bundled certificate list may not match.
truststore.inject_into_ssl()

SKYSERVER_URL = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch"
OUTPUT_FOLDER = Path(__file__).resolve().parent / "raw" / "sdss"
MAIN_SAMPLE_TARGET_BITS = 0x40 | 0x80 | 0x2000000
MAXIMUM_REDSHIFT = 0.25
# Strips chosen so each query stays well under the SkyServer row limit.
RIGHT_ASCENSION_STRIPS = [(0, 120), (120, 145), (145, 165), (165, 185), (185, 205), (205, 225), (225, 250), (250, 360)]


def strip_query(ra_start, ra_end):
    return (
        "SELECT s.ra, s.dec, s.z, s.zErr, g.lgm_tot_p50 AS logMass, p.petroMag_r - p.extinction_r AS r0 "
        "FROM SpecObj s LEFT JOIN PhotoObj p ON p.objID = s.bestObjID "
        "LEFT JOIN galSpecExtra g ON g.specObjID = s.specObjID "
        f"WHERE s.class = 'GALAXY' AND s.zWarning = 0 AND (s.legacy_target1 & {MAIN_SAMPLE_TARGET_BITS}) > 0 "
        f"AND s.z > 0 AND s.z <= {MAXIMUM_REDSHIFT} AND s.ra >= {ra_start} AND s.ra < {ra_end}"
    )


def fetch_strip(ra_start, ra_end):
    parameters = urllib.parse.urlencode({"cmd": strip_query(ra_start, ra_end), "format": "csv"})
    with urllib.request.urlopen(f"{SKYSERVER_URL}?{parameters}", timeout=900) as response:
        text = response.read().decode("utf-8")
    if not text.startswith("#Table1"):
        raise RuntimeError(f"SkyServer error for RA {ra_start}-{ra_end}: {text[:300]}")
    return text


def main():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    total = 0
    for ra_start, ra_end in RIGHT_ASCENSION_STRIPS:
        text = fetch_strip(ra_start, ra_end)
        path = OUTPUT_FOLDER / f"ra_{ra_start:03d}_{ra_end:03d}.csv"
        path.write_text(text)
        rows = len(text.strip().splitlines()) - 2   # "#Table1" line and the header
        total += rows
        print(f"RA {ra_start:3d}-{ra_end:3d}: {rows:7,d} galaxies -> {path.name}")
    print(f"total {total:,} galaxies")


if __name__ == "__main__":
    main()
