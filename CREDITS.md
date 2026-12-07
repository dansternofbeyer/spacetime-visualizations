# Credits

This project stands on other people's data, science and software. Thank you to all of them.
The project's own code is MIT licensed (see `LICENSE`); everything listed here keeps its own license and terms.

## Data

- **CfA Redshift Survey / CfA Redshift Catalog (ZCAT)**, John P. Huchra and collaborators,
  **Smithsonian Astrophysical Observatory** / Harvard-Smithsonian Center for Astrophysics.
  https://lweb.cfa.harvard.edu/~dfabricant/huchra/zcat/
  Used in `galaxy-map.html` (via `data/cfa2-galaxies.js`, built from the CfA2 catalog file `cfa2.dat`).
  The ZCAT pages ask users to credit the Smithsonian Astrophysical Observatory and the appropriate authors.
  - Huchra, Davis, Latham & Tonry (1983), "A survey of galaxy redshifts. IV. The data", ApJS 52, 89. First CfA survey.
  - de Lapparent, Geller & Huchra (1986), "A slice of the universe", ApJ 302, L1. The 1986 slice shown in the map.
  - Geller & Huchra (1989), "Mapping the Universe", Science 246, 897. The Great Wall.

- **6dF Galaxy Survey (6dFGS), Final Release**, D. H. Jones et al. Used in `galaxy-map.html`
  (via `data/6dfgs-galaxies.js`), obtained from **NASA's HEASARC** (table `sixdfgs`, from CDS catalog VII/259):
  https://heasarc.gsfc.nasa.gov/W3Browse/galaxy-catalog/sixdfgs.html
  As the survey requests, these data come from the Final Release of 6dFGS and we cite:
  - Jones, D. H. et al. (2004), "The 6dF Galaxy Survey: samples, observational techniques and the first data release",
    MNRAS 355, 747.
  - Jones, D. H. et al. (2009), "The 6dF Galaxy Survey: final redshift release (DR3) and southern large-scale structures",
    MNRAS 399, 683.
  - The **High Energy Astrophysics Science Archive Research Center (HEASARC)**, NASA Goddard Space Flight Center,
    hosts the copy we used. The table is derived from CDS (Strasbourg) catalog VII/259.

- **2MASS Redshift Survey (2MRS)**, J. P. Huchra, L. M. Macri et al. (2012), "The 2MASS Redshift Survey—Description and
  Data Release", ApJS 199, 26. Used in `galaxy-map.html` (via `data/2mrs-galaxies.js`). We use the catalog **as
  published with the paper** and distributed by **CDS VizieR** (J/ApJS/199/26, doi:10.26093/cds/vizier.21990026),
  retrieved from the VizieR mirror at IDIA (vizier.idia.ac.za). 2MRS home page: http://tdc-www.harvard.edu/2mrs/
  - As the 2MRS team asks, redshifts measured by 2MRS are cited as Huchra et al. (2012), and every other redshift
    is cited by its own bibliographic code. All 411 source papers behind the redshifts we show are listed in
    [`data/2mrs-redshift-sources.md`](data/2mrs-redshift-sources.md).
  - 2MRS is built on the **Two Micron All Sky Survey (2MASS)**, a joint project of the University of Massachusetts
    and the Infrared Processing and Analysis Center/California Institute of Technology, funded by NASA and the NSF.
  - VizieR acknowledgement: this research has made use of the VizieR catalogue access tool, CDS, Strasbourg, France
    (doi:10.26093/cds/vizier). The original description of the VizieR service was published in
    Ochsenbein, Bauer & Marcout (2000), A&AS 143, 23.

- **Sloan Digital Sky Survey (SDSS)**, Legacy main galaxy sample, used in `galaxy-map.html` (via `data/sdss-galaxies.js`),
  retrieved from the **SDSS DR17 SkyServer**. SDSS considers all data in its public data releases to be in the public domain.
  We cite the DR17 paper, Abdurro'uf et al. (2022), ApJS 259, 35; the main galaxy sample selection, Strauss et al. (2002),
  "Spectroscopic Target Selection in the Sloan Digital Sky Survey: The Main Galaxy Sample", AJ 124, 1810; and the survey,
  York et al. (2000), AJ 120, 1579. SDSS galaxies are named with IAU designations ("SDSS Jhhmmss.ss+ddmmss.s"), as SDSS asks.
  SDSS-I/II acknowledgement: Funding for the SDSS and SDSS-II has been provided by the Alfred P. Sloan Foundation, the
  Participating Institutions, the National Science Foundation, the U.S. Department of Energy, the National Aeronautics and
  Space Administration, the Japanese Monbukagakusho, the Max Planck Society, and the Higher Education Funding Council for
  England. The SDSS Web Site is http://www.sdss.org/. The SDSS is managed by the Astrophysical Research Consortium for the
  Participating Institutions (full list: https://classic.sdss.org/dr7/coverage/credits.php).

## Published voids

- **R. P. Kirshner, A. Oemler, P. L. Schechter & S. A. Shectman** (1987), "A survey of the Boötes void", ApJ 314, 493.
  Centre, velocity and radius of the Boötes Void drawn in `galaxy-map.html`. Discovery: Kirshner et al. (1981), ApJ 248, L57.
- **D. Thompson & S. A. Gregory** (2011), "An Historical View: The Discovery of Voids in the Galaxy Distribution",
  arXiv:1109.1268. The ~34 h⁻¹ Mpc radius used to judge the uncertainty of the Boötes Void's size.

- **K. A. Douglass, D. Veyrat & S. BenZvi** (2023), "Updated Void Catalogs of the SDSS DR7 Main Sample", ApJS 265, 7,
  doi:10.3847/1538-4365/acabcf. Their VoidFinder catalog (Planck 2018), "VAST void catalogs for SDSS DR7", v1.3.1,
  Zenodo doi:10.5281/zenodo.11043278, **CC BY 4.0**, is shown in `galaxy-map.html` as the "Published (2023)" catalog and
  is the benchmark for our own run. The algorithm itself: F. Hoyle & M. S. Vogeley (2002), ApJ 566, 641, building on
  H. El-Ad & T. Piran (1997), ApJ 491, 421. Software: VAST, the Void Analysis Software Toolkit (Douglass et al.).
- **SDSS stellar masses** (Void Explorer "colour by stellar mass"): the MPA–JHU catalogue served by SDSS as table
  `galSpecExtra` (median of the likelihood, Kroupa IMF): G. Kauffmann et al. (2003), MNRAS 341, 33; J. Brinchmann et al.
  (2004), MNRAS 351, 1151; S. Salim et al. (2007), ApJS 173, 267.
- **Clocks and the gravitational potential** (Void Explorer): the weak-field (Newtonian-gauge) perturbed FLRW metric and
  Poisson's equation, e.g. C.-P. Ma & E. Bertschinger (1995), ApJ 455, 7, and Peebles (1980). The "timescape" proposal
  mentioned for contrast: D. L. Wiltshire (2007), New J. Phys. 9, 377.
- **Void outflow and bubble physics** (`galaxy-map.html` section cut, `data/build_void_physics.py`):
  P. J. E. Peebles (1980), *The Large-Scale Structure of the Universe* (Princeton), linear-theory velocity field;
  E. V. Linder (2005), Phys. Rev. D 72, 043529, growth rate f ≈ Ω_m^0.55; I. Zehavi et al. (2011), ApJ 736, 59, galaxy
  bias by luminosity (the default b = 1.2); F. Aurenhammer (1987), SIAM J. Comput. 16, 78, power (Laguerre) diagrams.
- **Foam tests:** J. Plateau (1873), *Statique expérimentale et théorique des liquides soumis aux seules forces
  moléculaires*, Plateau's laws; W. Thomson (Lord Kelvin) (1887), Phil. Mag. 24, 503, Kelvin's foam; D. Weaire &
  R. Phelan (1994), Phil. Mag. Lett. 69, 107, the Weaire–Phelan structure; J. L. Meijering (1953), Philips Res. Rep. 8,
  270, the mean of 48π²/35 + 2 faces per Poisson–Voronoi cell used as a check.
- **Other void definitions in the Void Explorer:** M. C. Neyrinck (2008), MNRAS 386, 2101,
  doi:10.1111/j.1365-2966.2008.13180.x (ZOBOV: watershed zones of the density field); P. M. Sutter et al. (2015),
  Astronomy and Computing 9, 1, doi:10.1016/j.ascom.2014.10.002 (VIDE: joining zones across ridges below 0.2 n̄);
  L. Vincent & P. Soille (1991), IEEE Trans. PAMI 13, 583, doi:10.1109/34.87344 (watersheds on digital grids);
  H. Edelsbrunner, D. Letscher & A. Zomorodian, "Topological persistence and simplification" (FOCS 2000,
  doi:10.1109/sfcs.2000.892133; Discrete Comput. Geom. 28, 511, 2002) (persistence merging); K. Kobayashi &
  K. Sugihara (2002), Future Generation Computer Systems 18, 681, doi:10.1016/s0167-739x(02)00033-x (crystal Voronoi
  diagram, used for the pressure bubbles). References checked against Crossref.
- **Cosmic web filaments in the Void Explorer:** M. A. Aragón-Calvo, B. J. T. Jones, R. van de Weygaert &
  J. M. van der Hulst (2007), A&A 474, 315, doi:10.1051/0004-6361:20077880 (Multiscale Morphology Filter: Hessian
  eigenvalue signatures); M. Cautun, R. van de Weygaert & B. J. T. Jones (2013), MNRAS 429, 1286,
  doi:10.1093/mnras/sts416 (NEXUS+: filtering the log density); M. Cautun et al. (2014), MNRAS 441, 2923,
  doi:10.1093/mnras/stu768 (evolution of the cosmic web, background); T. Sousbie (2011), MNRAS 414, 350,
  doi:10.1111/j.1365-2966.2011.18394.x (DisPerSE: persistent Morse–Smale skeleton); J. Jones (2010), Artificial Life
  16, 127, doi:10.1162/artl.2010.16.2.16202 (Physarum agent model); O. Elek, J. N. Burchett, J. X. Prochaska &
  A. G. Forbes (2022), Artificial Life 28, 22, doi:10.1162/artl_a_00351 (Monte Carlo Physarum Machine);
  J. N. Burchett et al. (2020), ApJL 891, L35, doi:10.3847/2041-8213/ab700c (MCPM applied to SDSS galaxies);
  O. K. Smith (1961), Commun. ACM 4, 168, doi:10.1145/355578.366316 (eigenvalues of a symmetric 3×3 matrix). The page's
  versions are simplified (see the "How … works" panels). References checked against Crossref.
- **Methods behind the density-contrast view:** volume-limited samples and smoothed density fields as used throughout
  void studies (e.g. Hoyle & Vogeley 2002, ApJ 566, 641; Douglass, Veyrat & BenZvi 2023, ApJS 265, 7, whose SDSS DR7
  volume limit, z < 0.114 and M_r − 5 log h < −20.09, our detailed tier follows closely). Void surfaces use the
  "surface nets" method of S. F. F. Gibson (1998), "Constrained Elastic Surface Nets", MICCAI 1998, LNCS 1496, 888.

## Science (equations and parameter values)

- **Planck Collaboration** (2020), "Planck 2018 results. VI. Cosmological parameters", A&A 641, A6,
  arXiv:1807.06209. Cosmological parameters (H₀, Ωₘ, Ω_Λ, recombination redshift), used via Astropy's `Planck18`.
- **D. W. Hogg** (1999), "Distance measures in cosmology", arXiv:astro-ph/9905116. Comoving distance and lookback time.
- **A. G. Riess et al.** (2022), "A Comprehensive Measurement of the Local Value of the Hubble Constant…" (SH0ES),
  ApJL 934, L7. The H₀ = 73.04 preset.
- **C. M. Will** (2014), "The Confrontation between General Relativity and Experiment", Living Rev. Relativ. 17, 4.
  Benchmarks for light deflection and Mercury's perihelion.
- **N. Ashby** (2003), "Relativity in the Global Positioning System", Living Rev. Relativ. 6, 1. GPS orbit and clock rates.
- **R. V. Pound & G. A. Rebka** (1960), Phys. Rev. Lett. 4, 337. Gravitational redshift on Earth.
- **E. M. Standish**, "Keplerian Elements for Approximate Positions of the Major Planets", JPL Solar System Dynamics.
  Mercury's orbit.
- Textbooks used for the Schwarzschild and FLRW equations: S. Carroll, *Spacetime and Geometry* (2004);
  J. Hartle, *Gravity* (2003); C. Misner, K. Thorne & J. Wheeler, *Gravitation* (1973).
- **L. Flamm** (1916), "Beiträge zur Einsteinschen Gravitationstheorie", Physikalische Zeitschrift 17, 448;
  English translation in Gen. Relativ. Gravit. (2015), doi:10.1007/s10714-015-1908-2. Flamm's paraboloid in
  `gravitational-redshift.html`, and the one-star check of the true-length surface in `two-body-problem.html`. (The 1916 original isn't indexed online; the translation's DOI was verified.)
- **J. R. Oppenheimer & H. Snyder** (1939), "On Continued Gravitational Contraction", Phys. Rev. 56, 455,
  doi:10.1103/PhysRev.56.455. The uniform dust ball used (run as an expansion) in `expanding-gas.html`.
- **K. Schwarzschild** (1916), "Über das Gravitationsfeld einer Kugel aus inkompressibler Flüssigkeit…",
  Sitzungsber. Preuss. Akad. Wiss. Berlin, 424; English translation by S. Antoci, arXiv:physics/9912033.
  The constant-density static star (the "held still" comparison in `expanding-gas.html`).
- **E. F. Bunn & D. W. Hogg** (2009), "The kinematic origin of the cosmological redshift", Am. J. Phys. 77, 688,
  doi:10.1119/1.3129103, arXiv:0808.1081. Why splitting a redshift into "Doppler" and "gravitational" is a choice of observers.
- **H. A. Buchdahl** (1959), "General Relativistic Fluid Spheres", Phys. Rev. 116, 1027, doi:10.1103/PhysRev.116.1027.
  The R > 9/8 r_s limit where `gravitational-redshift.html` switches from a star to a black hole.
- **H. Weyl** (1917), "Zur Gravitationstheorie", Ann. Phys. 54, 117, doi:10.1002/andp.19173591804
  (English translation in Gen. Relativ. Gravit. 44, 779 (2012)). Static axisymmetric (Weyl) metrics, `two-body-problem.html`.
- **R. Bach & H. Weyl** (1922), "Neue Lösungen der Einsteinschen Gravitationsgleichungen", Math. Z. 13
  (EuDML 167694), with Weyl's addendum "Das statische Zweikörperproblem". The first static two-body solution.
  (Page ranges differ between catalogues; no DOI was found.)
- **W. Israel & K. A. Khan** (1964), "Collinear particles and Bondi dipoles in general relativity", Nuovo Cimento 33, 331,
  doi:10.1007/BF02750196. The double Schwarzschild solution used in `two-body-problem.html`.
- **P. S. Letelier & S. R. Oliveira** (1998), "Superposition of Weyl solutions: the equilibrium forces",
  Class. Quantum Grav. 15, 421, arXiv:gr-qc/9710122. The strut and its force.
- **J. B. Griffiths & J. Podolský** (2009), *Exact Space-Times in Einstein's General Relativity*, Cambridge University Press,
  ch. 10 (static axially symmetric space-times).
- **J. Nocedal & S. J. Wright** (2006), *Numerical Optimization*, 2nd ed., Springer: ch. 10 (Levenberg–Marquardt), which
  solves the true-length surface in `two-body-problem.html`.
- **A. Patel, G. Besla & S. T. Sohn** (2017), "Orbits of massive satellite galaxies – I", MNRAS 464, 3825,
  arXiv:1609.04823. Table 2: the Milky Way and Andromeda mass models in `milky-way-andromeda.html`.
- **S. Li, A. G. Riess et al.** (2021), "A Sub-2% Distance to M31…", ApJ 920, 84, arXiv:2107.08029. 761 ± 11 kpc.
- **R. P. van der Marel et al.** (2012), "The M31 Velocity Vector. II", ApJ 753, 8, arXiv:1205.6864. Radial velocity
  −109.3 ± 4.4 km/s.
- **T. Sawala et al.** (2025), Nature Astronomy. About even odds of a Milky Way–Andromeda merger within 10 Gyr.
- **P. McMillan** (2011), "Mass models of the Milky Way", MNRAS 414, 2446. The Sun's distance (8.29 kpc).
- **J. Navarro, C. Frenk & S. White** (1996); **M. Miyamoto & R. Nagai** (1975); **L. Hernquist** (1990): the halo, disc
  and bulge profiles in `milky-way-andromeda.html`.
- **C. Wyman, P.-P. Sloan & P. Shirley** (2013), "Simple Analytic Approximations to the CIE XYZ Color Matching
  Functions", Journal of Computer Graphics Techniques 2(2), https://jcgt.org/published/0002/02/01/.
  Turns wavelengths into on-screen colours in `gravitational-redshift.html` and `two-body-problem.html`.
- Physical constants: CODATA 2018 and IAU 2015 nominal values, via Astropy.

## Software used in the pages

- **three.js** r160 (MIT), https://threejs.org. 3D rendering, OrbitControls, CSS2DRenderer, TransformControls (the
  galaxy map's section-cut arrow), and the fat-line add-ons (Line2, LineSegments2, LineMaterial).
- **KaTeX** 0.16.11 (MIT), https://katex.org. Equation typesetting.
- Both are loaded from the **jsDelivr** CDN.

## Software used to compute and check values (not shipped in the pages)

- **Astropy** 7.2 (BSD-3-Clause), https://www.astropy.org. Coordinate conversion (B1950 → ICRS), constants,
  units and cosmology. Astropy asks to be cited as:
  Astropy Collaboration (2013), A&A 558, A33; (2018), AJ 156, 123; (2022), ApJ 935, 167.
- **NumPy** (BSD-3-Clause): Harris et al. (2020), Nature 585, 357.
- **SciPy** (BSD-3-Clause): Virtanen et al. (2020), Nature Methods 17, 261.
- **uv** by Astral (MIT/Apache-2.0). Runs the Python scripts with pinned dependencies.
- **Node.js**. Runs the physics self-test checker.

## Agent skills

- **Kalaris Labs, research-agent-skills** (MIT), https://github.com/KalarisLabs/research-agent-skills.
  The `astropy`, `uncertainty-and-units` and `citation-verification` skills in `.claude/skills/`
  (copied unchanged; see `.claude/skills/VENDORED.md`).

## Built with

- Code written with **Claude Code** (Anthropic), working with Dan Sternof Beyer.

## Reference material kept locally (not published)

- `docs/Spacetime_warp_3D_grid.png`: reference image of a warped 3D grid. Its source is unknown, so it's left
  out of git until its origin and license are known.
- Inspiration links in `Goals and Links/` (Sketchfab "gravity warping space-time" model, the abyssal-garden
  project, 3Blue1Brown's manim). Nothing from them is used in the code.
