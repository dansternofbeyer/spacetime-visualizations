# Data

## SDSS main galaxy sample (`sdss-galaxies.js`)

- **Stellar masses (added 2026-12-05):** `fetch_sdss.py` also takes `lgm_tot_p50` from DR17 `galSpecExtra` (MPA–JHU,
  joined on `specObjID`), available for 680,106 of 681,347 galaxies; `build_sdss.py` packs it as a fifth column
  (log M* × 1000, uint16, 0 = missing). Median log M*/M☉ = 10.69; typical uncertainty ±0.1 dex. The file is now 14.2 MB.

- **Source:** Sloan Digital Sky Survey Legacy main galaxy sample (Strauss et al. 2002), from the DR17 SkyServer SQL service
  (https://skyserver.sdss.org/dr17/). Downloaded 2026-11-30 with `uv run data/fetch_sdss.py`.
- **Selection:** `SpecObj` (science-primary spectra), `class = 'GALAXY'`, `zWarning = 0`, any main-sample target bit
  (GALAXY, GALAXY_BIG, GALAXY_BRIGHT_CORE), 0 < z ≤ 0.25: 681,347 galaxies. Magnitude: Petrosian r corrected for Galactic
  extinction (missing for 4,544 whose photometric object isn't in `PhotoObj`; 3,975 of those remain after duplicates).
- **Raw files** (in `raw/sdss/`, not in git, ~34 MB): one CSV per right-ascension strip.
- **Built by:** `uv run data/build_sdss.py` (after the CfA2, 6dFGS and 2MRS builds). Drops 16,116 galaxies already in those
  surveys (within 20″ and 300 km/s), leaving 665,231, and stores them as packed binary columns in base64 (12.4 MB, about
  7.5 MB compressed), because plain-text arrays would be several times larger. The layout is described in the script.
- **Terms:** SDSS considers data in its public releases to be in the public domain, and asks for the SDSS-I/II
  acknowledgement and the data-release paper (see `CREDITS.md`). Older DR7 pages also restrict commercial use without
  ARC approval; this project is non-commercial.
- **Known limits:** about 8,000 deg², mostly the northern Galactic cap; r ≤ 17.77, so beyond z ≈ 0.11 only luminous galaxies
  remain; ~6% of targets missed where two galaxies are closer than 55″ (fibre collisions).

## SDSS density contrast (`density-field.js`)

- **Built by:** `uv run data/build_density_field.py` from the SDSS CSVs (no extra downloads). See the script for the method.
- **Two tiers,** both volume-limited, ΛCDM distances in h⁻¹ Mpc, equatorial Cartesian grids:
  - detailed: z < 0.114, M_r < −20.92 (no K-correction), 169,205 galaxies, 4 h⁻¹ Mpc cells, Gaussian σ = 8 h⁻¹ Mpc;
  - large-scale: z < 0.24, M_r < −22.70, 28,572 galaxies, 10 h⁻¹ Mpc cells, σ = 20.9 h⁻¹ Mpc (the mean galaxy separation).
- **Method:** counts and survey coverage smoothed with the same kernel and divided (normalized convolution); n̄(d) measured
  in 30 h⁻¹ Mpc shells; cells with < 60% kernel coverage dropped. Footprint from the full SDSS sample on a ~1° grid (8,273 deg²).
- **Checks** (printed, and stored in the file): mean δ +0.022 / +0.035; δ at the Boötes Void's published centre −0.76 / −0.47;
  volume with δ < −0.5: 18.6% / 4.8%.
- **Encoding:** one byte per cell; 0 = outside the survey, 1–255 = ln(1+δ) spread evenly over [ln 0.02, ln 8]. The page's
  decoder is self-tested against values printed by the script. 5.4 MB, ~0.6 MB compressed.

## Void outflow and foam tests (`void-physics.js`)

- **Built by:** `uv run data/build_void_physics.py` (about 20 s; after the void catalogs). See the script for the method.
- **Potential (added 2026-12-05):** Φ_g/c² from Poisson's equation, Φ(k) = −(3/2) Ω_m H₀² δ_g(k)/k² (Ω_m = 0.30966, a = 1),
  same padded FFT as the velocities, stored per unit 1/b on the 8 h⁻¹ Mpc grid as int16 in steps of 10⁻⁸. Range −7.5×10⁻⁵
  to +4.0×10⁻⁵. Check: finite-difference Laplacian against (3/2) Ω_m H₀² δ inside the survey: slope 0.991, r = 0.9999.
  Used for the Void Explorer's clocks, dτ/dt ≈ 1 + Φ/c² − v²/2c².
- **Outflow:** linear-theory peculiar velocity from the detailed δ grid by FFT (grid padded ×2), per unit β = f/b, stored on
  an 8 h⁻¹ Mpc grid as int8 in 6 km/s steps. rms 925 km/s per unit β (about 440 km/s for b = 1.2). Check: each void's mean
  outflow at its effective radius against v = −⅓ H β R Δ(<R): slope 0.99, r = 0.98 (ours, 1,109 voids); 0.93, 0.92 (published).
- **Foam tests:** Voronoi tessellation of void maximal-sphere centres (cells ≥ 2 mean spacings inside the survey), random
  points in the same volume (5 sets), BCC (Kelvin) and A15 (Weaire–Phelan) lattices. Asserted checks: Kelvin 14 faces,
  Weaire–Phelan 13.5 ± 0.05, Poisson 15.54 ± 0.5, mean dihedral angle exactly 120°. Results (faces, volume spread, rms
  off 120°, rms off 109.47°): ours 15.38, 0.25, 20.2°, 32.5°; published 15.35, 0.27, 19.9°, 31.6°; random 15.51, 0.41,
  24.3°, 35.8°; Kelvin 14.00, 0.00, 7.4°, 14.2°; Weaire–Phelan 13.51, 0.01, 5.8°, 7.3°.

## Sphere-fitting void catalogs (`voids.js`)

- **Ours:** `uv run data/build_voidfinder.py` (about 1–2 minutes) runs a VoidFinder-style search (Hoyle & Vogeley 2002) on
  the detailed-tier volume-limited SDSS sample: 169,205 galaxies, 155,111 wall and 14,094 field (third-neighbour distance
  > 5.96 h⁻¹ Mpc); 187,933 empty 5 h⁻¹ Mpc start cells; 91,710 distinct holes inside the survey; 1,109 voids (35,327
  member holes). Coordinates and radii in h⁻¹ Mpc, equatorial Cartesian.
- **Published:** Douglass, Veyrat & BenZvi (2023) VoidFinder, Planck 2018, from Zenodo record 11043278 (v1.3.1, CC BY 4.0):
  `VoidFinder-nsa_v1_0_1_Planck2018_comoving_maximal.txt` and `…_holes.txt` in `raw/douglass2023/` (not in git; download
  from https://zenodo.org/records/11043278). Same frame and units as ours (checked against their RA/Dec columns). The
  record's `NSA_main_mask.pickle` was not downloaded: Python pickles can run code when loaded.
- **Comparison** (stored in the file): 1,109 vs 1,163 voids; median effective radius 15.43 vs 15.47 h⁻¹ Mpc; median
  maximal sphere 11.85 vs 11.92 h⁻¹ Mpc; 95% of our maximal-sphere centres lie inside a published void and 90% of theirs
  inside ours. The Boötes Void's published centre is inside one void in each: effective radius 25.5 (ours) and
  25.9 h⁻¹ Mpc (published), against the 31–34 h⁻¹ Mpc radius of Kirshner et al. (1987).

## Published voids (`published-voids.js`)

- Built by `uv run data/build_published_voids.py`, which documents each void's source and assumptions.
- **Boötes Void:** Kirshner et al. (1987), ApJ 314, 493 abstract: radius 62 Mpc, centre 14h50m +46°, v = 15,500 km/s.
  Assumed B1950 (converted to ICRS 222.946°, +45.796°) and H₀ = 50 (radius 31 h⁻¹ Mpc); Thompson & Gregory (2011) give
  ~34 h⁻¹ Mpc. Check against the full paper when possible.
- **Check:** `uv run data/check_bootes_void.py` measures SDSS galaxy density in the published sphere (volume-limited sample,
  M_r < −20.1, z < 0.08): δ ≈ −0.71 against the surrounding shell, −0.80 in the inner half.

## 2MASS Redshift Survey (`2mrs-galaxies.js`)

- **Source:** the journal-published 2MRS catalog, Huchra et al. 2012, ApJS 199, 26, as distributed by CDS VizieR
  (J/ApJS/199/26, doi:10.26093/cds/vizier.21990026). On 2026-11-15 the main CDS server and the CfA VizieR mirror
  were unreachable, so the tables came from the official mirror at vizier.idia.ac.za.
- **Why the journal copy:** the 2MRS team's own download (http://tdc-www.harvard.edu/2mrs/) asks users not to
  redistribute its files. The owner chose to use the version published with the paper and redistributed by CDS,
  so that the local copy and the published site are identical (decision of 2026-11-15).
- **Raw files** (in `raw/`, not in git): `2mrs_table3.tsv` (main catalog, 44,599 rows; columns ID, RAJ2000,
  DEJ2000, Kcmag, cz, e_cz, n_cz, r_cz, CAT) and `2mrs_table4.tsv` (593 references). To get them again:
  `curl -o data/raw/2mrs_table3.tsv "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/ApJS/199/26/table3&-out.max=unlimited&-out=ID,RAJ2000,DEJ2000,Kcmag,cz,e_cz,n_cz,r_cz,CAT&-oc.form=d&-out.form=|"`
  and the same with `table4` and `-out.all`.
- **Built by:** `uv run data/build_2mrs.py` (after the CfA2 and 6dFGS builds). It keeps the 43,532 galaxies with
  redshifts and drops 27,623 already in CfA2 or 6dFGS (within 20″ and 300 km/s), leaving 15,910. It also writes
  `2mrs-redshift-sources.md`, listing the source paper of every redshift shown (411 papers).
- **Terms:** the 2MRS README asks that 2MRS redshifts be cited as Huchra et al. and all others by their own
  bibcodes; both are done (page footer, `CREDITS.md`, `2mrs-redshift-sources.md`). VizieR data came with the
  rights URI https://cds.unistra.fr/vizier-org/licences_vizier.html, which didn't load on 2026-11-15; recheck it.
- **Known limits:** selected by Ks ≤ 11.75 over the whole sky with |b| > 5° (8° toward the Galactic bulge);
  the most uniform of the three surveys but the shallowest (median cz ≈ 9,700 km/s for the galaxies kept).

## 6dF Galaxy Survey, Final Release (`6dfgs-galaxies.js`)

- **Source:** 6dFGS Final Redshift Release (DR3), Jones et al. 2004 (MNRAS 355, 747) and 2009 (MNRAS 399, 683),
  via NASA HEASARC: https://heasarc.gsfc.nasa.gov/W3Browse/galaxy-catalog/sixdfgs.html (listed on
  https://data.nasa.gov/dataset/6dfgs-galaxy-survey-final-redshift-release-catalog).
- **Raw file** (in `raw/`, not in git, downloaded 2026-11-15):
  `heasarc_sixdfgs.tdat.gz`, 6,230,830 bytes, 124,647 rows, HEASARC TDAT format. To get it again:
  `curl -o data/raw/heasarc_sixdfgs.tdat.gz https://heasarc.gsfc.nasa.gov/FTP/heasarc/dbase/tdat_files/heasarc_sixdfgs.tdat.gz`
- **Built by:** `uv run data/build_6dfgs.py` (run after `build_cfa2.py`). It keeps redshift quality 3–4 (6dFGS)
  and 9 (redshifts from other catalogs), which is every row in the HEASARC table, and drops 217 galaxies already in
  the CfA2 file (within 20″ and 300 km/s), keeping the CfA2 entry. 124,430 galaxies remain. Positions are J2000.
- **Terms:** listed on data.nasa.gov as a U.S. government work. The survey asks that any use say the data come from
  the Final Release of 6dFGS and cite both Jones et al. papers. Every page using it does so in its footer, and
  `CREDITS.md` does too.
- **Known limits:** southern sky only, |b| > 10°. Selected mainly in the near-infrared (K ≤ 12.65), unlike CfA2's
  blue selection, so the two halves of the map have different depths. Includes some quasars at very high cz,
  which the map's velocity slider hides.

## CfA2 Redshift Survey (`cfa2-galaxies.js`)

- **Source:** CfA Redshift Catalog (ZCAT), J. Huchra et al., Harvard-Smithsonian Center for Astrophysics.
  Page: https://lweb.cfa.harvard.edu/~dfabricant/huchra/zcat/
- **Raw files** (in `raw/`, downloaded 2026-11-15):
  - `cfa2.dat`: the CfA2 survey catalog, 2,164,478 bytes, 18,217 lines, fixed-width ZCAT format
  - `zcom.htm`: the catalog's format and usage description
  - `zcomtablesref.pdf`: the format tables (its embedded fonts don't extract as text)
  These raw files are kept out of git (their license isn't stated). To get them again:
  `curl -o data/raw/cfa2.dat https://lweb.cfa.harvard.edu/~dfabricant/huchra/zcat/cfa2.dat`
- **Built by:** `uv run data/build_cfa2.py`, which converts B1950 (FK4) positions to ICRS (J2000) with Astropy
  and flags the 1986 slice (8h ≤ RA < 17h, 26.5° ≤ Dec < 32.5°, B1950).
- **Checks:** the converted positions of NGC 4486 (M87) and NGC 4874 (Coma) match their published J2000
  positions to within about 1″. 1,095 galaxies fall in the 1986 slice, close to the ~1,100 in de Lapparent,
  Geller & Huchra (1986), ApJ 302, L1.
- **License / terms:** none stated. The site asks that the Smithsonian Astrophysical Observatory and the
  authors be credited, and that people citing the catalog follow its README. **The owner approved publishing this
  data (2026-11-15)** on condition that every page using it credits the Smithsonian Astrophysical Observatory
  and links back to the ZCAT page above. (The ZCAT documentation says velocities with negative source codes
  were private when it was written. The owner judged this not to apply, so no check was made.)
- **Known limits:** positions are in redshift space (peculiar velocities distort them), the survey is limited
  to about magnitude 15.5, and velocities are heliocentric. The page's Physics notes explain each one.
