# Spacetime Visualizations — notes for AI agents

Shared rules for all projects are in `../AGENTS.md`. This file adds project-specific ones.

## What this is

Interactive three.js pages showing spacetime physics: gravitational redshift (Schwarzschild),
warped-space visualizations, the observable universe, and real galaxy maps. The owner's top priority is
**mathematical rigor and scientific accuracy**. The owner's ideas and links are in `Goals and Links/`.

## Current state (2026-11-15)

- `galaxy-map.html` (titled "Galaxy Redshift and Void Explorer Map" since 2026-12-06; file name kept so links work): working prototype, a 3D map of ~823,800 galaxies (CfA2 north + 6dFGS south + 2MRS whole sky + SDSS
  northern cap to z = 0.25), with the published Boötes Void drawn and a "focus" slice through it.
  **Void work (owner's plan, 2026-11-30):** phase 1 done (SDSS + Boötes Void). Phase 2 done: SDSS density contrast δ in two
  tiers (`data/build_density_field.py`), drawn as void surfaces (naive surface nets, threshold slider) and, in Boötes focus,
  a δ-coloured slice with the surfaces clipped to the slab. Phase 3 done: our VoidFinder run (`data/build_voidfinder.py`)
  and the published Douglass et al. 2023 catalog in `data/voids.js`, drawn as instanced spheres (maximal spheres or all
  holes), clipped to the focus slab in Boötes focus; ours reproduces the published statistics closely (see
  `data/README.md`). Phase 4 done (owner's request 2026-11-30): a draggable section cut (TransformControls arrow,
  orientation presets, position/thickness sliders) that clips galaxies, voids and surfaces; on the cut: δ colours,
  linear-theory void-outflow arrows (`data/build_void_physics.py`, optional "relative to the cut's average flow"), and
  bubble walls by three rules (flat Laguerre; soap, p ∝ 1/R; expansion push by outflow; the last two labelled
  experimental), drawn either on the cut or as a 3D foam through the slab (multi-label surface nets on a voxel grid,
  walls tinted per void pair, gold points at triple junctions; owner's request 2026-11-30). Walls take their voids from
  their own "from our / published voids" choice, so void spheres can be switched off while walls stay; a foam-test
  panel (Plateau's laws, Kelvin, Weaire–Phelan). Finding so far: the void network is only
  slightly more foam-like than random points. 21 physics self-tests pass.
  Void finding runs in Python build scripts; the page loads results.
  **Void Explorer (owner's request 2026-12-05):** all void controls moved into one expandable "Void Explorer" panel;
  the old "Focus on the Boötes Void" slice was replaced by selecting a void (Boötes in both catalogs, then our 15
  largest). Selecting one centres and orbits the view on its maximal sphere, shows galaxies within R_max + 50 Mpc
  (slider), turns the section cut off (it can be switched back on to slice through the void; clocks outside the slab
  hide), hides other spheres, and draws: its "crystal", computed exactly (2026-12-05 rework, owner's request: no voxel
  jaggedness or junction dots). Every wall is a plane (flat rule) or an Apollonius sphere (soap, expansion), so
  corners are closed-form three-wall intersections, edges are exact segments or circle arcs (kept where the arc's
  middle is owned), and faces are cycles of edges filled on the wall surface; enclosed neighbours become bubbles.
  Euler V − E + F = 2 is checked: always 2 for the flat rule; 2 for Boötes (ours) under the soap rule; other curved
  cases can differ (wrap-around topology or a missed edge, stated on the page). Corners can snap to the nearest
  galaxy (≤ 8 Mpc, each used once; edges and faces bend to follow). "All walls nearby" = exact cells of the voids
  centred in the region. Boötes (ours #11), flat: 38 corners, 57 edges, 21 faces; 35 snapped, median shift 3.8 Mpc.
  Proper clocks at the crystal's corners and at the centre, dτ/dt ≈ 1 + Φ/c² − v²/2c²,
  with a "local" reference (region's mean, uniform potential tilt and mean drift removed; equivalence principle) or
  the cosmic mean; galaxy velocity arrows (linear-theory prediction, thinned to ≤ 2,500). New colour modes for the
  whole map: SDSS stellar mass (MPA–JHU) and clock rate (scale fitted to the galaxies shown). Boötes (ours #11) local
  clocks: centre +5.8 ppm (b = 1.2); raw cosmic-mean readings are all negative because of a 28 ppm per 100 Mpc
  large-scale tilt. The voxel `buildFoam` is still used for the section cut's "3D foam in the slab".
  Crystals are cut off at the region's edge (maximal sphere + margin), treated as an exact spherical wall (index −1):
  under the curved rules the locally largest void's cell is unbounded (the published Boötes under the soap rule
  produced sheets hundreds of Mpc long before this). With the bound, Boötes (both catalogs) × 3 rules × margins
  30/50 all give V − E + F = 2. Cut-off surfaces are drawn faint grey; their corners get no galaxy or clock.
  **Settings files (2026-12-05):** "Export settings (.txt)" saves every control, the selected void, the section cut and
  the camera as JSON in a .txt; "Load settings…" applies one. **To set the page's starting state from a file the
  owner drops into a chat, paste its JSON into `INITIAL_SETTINGS` in `galaxy-map.html`** (null = built-in defaults).
  Round trip checked: export → reload → load → export gives zero differences.
  **The owner's own settings file (2026-12-05) is now `INITIAL_SETTINGS`:** published Boötes (#13), margin 30, flat
  crystal, colour by mass, cosmic clock reference, Kirshner sphere on, catalog spheres off, δ tier detailed at −0.70.
  Owner's observation: the δ = −0.7 surface and Kirshner's sphere fit Boötes better than the sphere crystals.
  Checked: in the region, 96% of δ < −0.7 voxels lie inside Kirshner's sphere; the density minimum is ~43 Mpc from
  the catalog sphere's centre.
  **Other void definitions (2026-12-05, owner chose all five brainstormed ideas):** "What counts as a void" in the
  Explorer: Spheres + wall rule (the exact crystals above) or five experimental, voxel-based definitions on a box
  around the region, padded by 30 Mpc so cells cut by the edge find their real floors and neighbours (≤ 320k voxels,
  ~0.1–0.2 s each): density ridges (watershed of δ, basins joined across ridges below δ = −0.8, VIDE's 0.2 n̄ rule,
  slider); potential hills (catchments of Φ, persistence merging, slider, default 0%); flow sources (upstream tracing of
  v voxel to voxel, merged by persistence on Φ); clock-rate contours (isosurfaces of dτ/dt, best seen in a thin cut
  with the local reference); pressure bubbles (crystal-growth Voronoi diagram: maximal spheres grow at speed ∝ outflow,
  optionally × 1/(2 + δ), and can't pass through each other). Hills and sources follow the clock-reference choice
  (local removes the tilt and drift). The pure algorithms are in `VoidGrid` inside the physics core (self-tested);
  walls come from `buildLabelledSurface` (split out of `buildFoam`, plus Laplacian smoothing); the "Boötes cell" is the
  one holding most of the maximal sphere. "Compare all definitions" tabulates R_eff, neighbours, share of the δ <
  threshold region held, overlap (Jaccard) with it and with Kirshner's sphere. Boötes (published #13, margin 30,
  local): ridges hold 99% of the δ < −0.7 region (R_eff 36.9 h⁻¹ Mpc, 52% overlap with Kirshner); flow sources 100%
  (58%); sphere crystal 37% (29%). Corner clocks work for the cell definitions; galaxy snapping only for spheres.
  31 physics self-tests pass.
  **Control panel clean-up (2026-12-06, owner's request; follows the shared `control-panels` skill in
  `Claude Work/.claude/skills/`):** every panel group is a collapsible `<details class="section">` with its own faint
  tint (`--hue`), the Void Explorer's groups are nested `details.subsection`s, each title has a "?" tooltip
  (`data-tip`), and "Expand all / Collapse all" sit at the top. Default open: Distance, Which galaxies, Section cut,
  Void Explorer (only "Zoom in on one void" inside), Display; closed: the other subsections, Settings, Physics notes;
  on phones only the first section starts open. Segmented controls get a collapsed "How … works" panel from
  `CONTROL_EXPLANATIONS` (keep it in step with the methods); the method text moved out of the Void Explorer's live
  note, which now keeps only the numbers. Settings files save every `#controls details[id]` open state.
  Fixed: `hidden` option rows (definition sliders, snap) were still shown because `label { display: block }` overrode
  it; a global `[hidden] { display: none !important }` rule now wins.
  "Compare all definitions ↗" opens a pop-out (`#data-popout`, `openPopout`/`closePopout`) beside the panel, with ✕,
  Esc, Recompute and a line naming the settings used; it closes when the selection changes (owner's request
  2026-12-06: the table had overflowed the side panel and couldn't be closed).
  The foam tests moved into the same pop-out (a "foam" view; the "definitions" view holds the comparison).
  Display now starts with Show galaxies and Point size. The selected void's maximal sphere is drawn in its catalog's
  colour (orange ours, blue published); the label now says so.
  **Boötes check (2026-12-06, `data/check_bootes_split.py`):** Kirshner's sphere (31 h⁻¹ Mpc) and published void #13
  look different because VoidFinder splits that underdense region into several voids: 97% of the sphere lies in
  published voids, #13 34%, #9 20%, #120 18%, #203 11%. #13's maximal sphere is 19.3 h⁻¹ Mpc (R_eff 25.9), its centre
  16.5 h⁻¹ Mpc from Kirshner's, and 77% of #13 lies inside the sphere. Coordinates were re-checked (B1950 → ICRS
  precession and cz → distance agree). **Boötes complex (added 2026-12-06):** selectable for both
  catalogs: the voids holding ≥ 10% of Kirshner's sphere (`bootesComplexMembers`; published #13, #9, #120, #203 =
  34/20/18/11%, matching the Python check; ours #11, #48, #7). The region is centred on Kirshner's sphere, whose
  radius stands in for the maximal radius; `voidSelection.members` lists the members and `index` is the largest. The
  crystal draws all member cells (internal walls show the catalog's split; each closes, V − E + F = 2), clocks go on
  all members' corners, and the Spheres and Pressure definitions count the members as one cell. With it, the sphere
  crystal holds 91% of the δ < −0.7 region (37% for #13 alone).
  **Sampling fix (same day):** the golden-angle spiral used to spread points through a ball was biased (its points
  leaned ~3 h⁻¹ Mpc to one side, which first gave wrong complex shares). Both it and the local clock reference fit now
  use `VoidGrid.evenPointsInBall` (R3 low-discrepancy sequence, self-tested). Local clock numbers shifted slightly:
  Boötes (ours #11, b = 1.2, margin 50) centre +5.0 ppm (was +5.8), tilt 25.8 ppm per 100 Mpc (was ~28). 33 self-tests.
  **Cosmic web filaments (added 2026-12-06, owner's request):** Void Explorer subsection "Cosmic web filaments"
  (`#sub-filaments`, segmented `#filament-method`: off / hessian / morse / physarum; `filamentState`,
  `updateFilaments(force)`, rebuilt only when `filamentKey()` changes, so unrelated selection rebuilds keep a finished
  swarm). Pure algorithms are in the physics core as `CosmicWeb` (11 self-tests; 44 in all):
  `gaussianBlur` (masked, normalised), `symmetricEigenvalues`, `filamentShape`, `hessianFilamentSignature`,
  `morseSmaleSkeleton`, `seededRandom`, `createPhysarum`/`physarumStep`.
  - Hessian (NEXUS+/MMF-style): ln(1 + δ) (1 + δ ≥ 0.05) blurred to total σ = 8, 11.3, 16 h⁻¹ Mpc; signature
    |λ2/λ1|(1 − |λ3/λ1|)|λ2|σ², max over scales, zeroed where δ ≤ 0 (the log made fake ridges inside Boötes);
    surface at the top "share" (default 6%) of the region's volume.
  - Morse–Smale (DisPerSE-style, on the grid, not a Delaunay tessellation): steepest-ascent peaks, highest pass per
    adjacent pair, merge tree highest pass first, persistence in ln(1 + δ) (default 0.15); cancelled peaks' arcs carry
    kept arcs on (`carries`); loop-closing passes need δ > 0. Arcs with their pass in the region are drawn whole.
    Boötes #13, margin 50: ~6 raw peaks inside the region, 23 arcs, 13 peaks: sparse because the grid is 8 h⁻¹ Mpc smoothed.
  - Physarum (MCPM-style): grid ≤ 140k voxels (~3 Mpc), 24k agents, 360 steps (trace counted after 80), seeded; food =
    volume-limited SDSS galaxies (z < 0.114, same M_r cut as the detailed tier; a magnitude-limited sample over-fed the
    near side), weighted by stellar mass. Animated with requestAnimationFrame, so it stalls while the tab is hidden.
  - Notes report the volume and Σ(1 + δ) share and, for comparison, what the densest voxels of the same volume hold
    (Boötes #13: densest 6% holds 14%; Hessian tubes 11%; swarm 10% at 4%). Limited by the 8 h⁻¹ Mpc smoothing.
    Possible next steps: run MCPM/DisPerSE directly on galaxies (finer), nodes/walls classification as full NEXUS+.
  **Next (owner):** interface clean-up before pushing (void commits are local only); brainstorm new wall-drawing
  rules and void definitions in the Explorer; more ways to navigate the space.
  Owner's target depth z ≈ 0.24: SDSS is uniform only to z ≈ 0.11, so deeper voids are large-scale only.
- `gravitational-redshift.html` (added 2026-11-16): working prototype. Radial light from A to B around a 12 km
  star or, above Buchdahl's limit (~3.6 M☉), a black hole. Views: warped cube grid and Flamm's paraboloid. All 16 physics self-tests pass.
  The owner asked to see this first version before more controls are added.
- `two-body-problem.html` (added 2026-11-20): work in progress (labelled so on the page and the index, owner's request). Two 12 km stars on a line, exact static Weyl /
  Israel–Khan solution. Light A → B along the line, clocks along the path, reference frames. Three views, including a
  rigorous true-length surface (two-star Flamm); the default grid is "each star's warp, added" (a stated drawing
  convention, owner's request 2026-11-21 for consistent visuals) with four anchors; the Flamm-style grid (the one-star
  page's grid built from that surface, five anchors) is kept as another style. All 34 physics self-tests pass (the checker takes ~10 s: it solves two surfaces).
- `milky-way-andromeda.html` (added 2026-11-20, owner's request after the two-star grid kept breaking): working
  prototype. Weak-field two-galaxy page. 12 physics self-tests pass.
- `index.html`: a landing page that links to each diagram.
- `expanding-gas.html` (added 2026-11-21): working prototype. Exact Oppenheimer–Snyder dust ball run as an expansion; light
  from the centre to far away, redshift split into three steps, compared with a still (pressure-supported) ball and with
  gravity off. All 19 physics self-tests pass.
- **Owner's overall goal (2026-11-21):** rebuild, piece by piece, every way the CMB's light has been red- or blueshifted
  from the recombination-era plasma until now, each piece as a simple visual experiment. `expanding-gas.html` is the first piece.
- Planned next: the observable-universe sphere (centre = now, edge = recombination).

## Files that matter

| Path | Purpose |
|---|---|
| `index.html` | Landing page |
| `galaxy-map.html` | Galaxy Redshift and Void Explorer Map: four surveys, voids, Void Explorer (physics core + three.js view) |
| `data/sdss-galaxies.js` | SDSS galaxies as packed base64 binary columns; built by `data/fetch_sdss.py` then `data/build_sdss.py` (run after the other surveys) |
| `data/published-voids.js` | Voids from the literature (Boötes so far); built by `data/build_published_voids.py` |
| `data/check_bootes_void.py` | Checks the Boötes Void's underdensity in SDSS |
| `data/void-physics.js` | Linear-theory outflow velocity grid, per-void outflow, foam-test results; built by `data/build_void_physics.py` |
| `data/voids.js` | Sphere-fitting void catalogs: ours and Douglass et al. 2023 (CC BY 4.0); built by `data/build_voidfinder.py` |
| `data/density-field.js` | SDSS density-contrast grids (two tiers), one byte per cell; built by `data/build_density_field.py` |
| `milky-way-andromeda.html` | Milky Way and Andromeda in weak-field gravity: light, clocks, observers, warped grid |
| `expanding-gas.html` | Expanding dust ball (Oppenheimer–Snyder): light from the centre, redshift in three steps |
| `two-body-problem.html` | Two static stars (Weyl / Israel–Khan double Schwarzschild): light between them, clocks, observer frames |
| `gravitational-redshift.html` | Schwarzschild gravitational redshift: warped grid, Flamm's paraboloid, animated wave |
| `data/cfa2-galaxies.js` | CfA2 galaxy data, generated; don't edit by hand |
| `data/2mrs-galaxies.js` | 2MRS galaxy data (journal/VizieR copy), CfA2 and 6dFGS duplicates removed; built by `data/build_2mrs.py` (run last) |
| `data/2mrs-redshift-sources.md` | Generated list of every paper behind the 2MRS redshifts shown (required citation) |
| `data/6dfgs-galaxies.js` | 6dFGS galaxy data, CfA2 duplicates removed; built by `data/build_6dfgs.py` (run after `build_cfa2.py`) |
| `data/build_cfa2.py` | Builds it from `data/raw/cfa2.dat` (`uv run data/build_cfa2.py`) |
| `data/README.md` | Data source, checks, terms |
| `physics/reference-values.{json,md}` | Astropy-computed reference values; generated, don't edit |
| `.claude/skills/spacetime-physics/` | **Read this skill before any physics work**: rules, equations, pitfalls, tools |
| `.claude/skills/{astropy,uncertainty-and-units,citation-verification}/` | Vendored Kalaris Labs skills (MIT) |
| `CREDITS.md` | Every data source, paper and tool used. **Update it when you add one.** |

## Rules for this project

1. Follow the `spacetime-physics` skill: equations with sources, a pure physics core between the
   `PHYSICS CORE START/END` markers, self-tests against independent values, honest labelling of exaggerations.
2. Run `node .claude/skills/spacetime-physics/scripts/check_physics.mjs <page>.html` after any physics change.
3. Never type a reference value by hand: add it to `reference_values.py` and regenerate.
4. Credit everything: add each new data set, paper, library or skill to `CREDITS.md`, and data sources
   to the page footer too. Any page using 6dFGS data must say it is from the Final Release of 6dFGS and cite Jones et al. 2004 and 2009.
   Any page using 2MRS data must cite Huchra et al. 2012 and link to `data/2mrs-redshift-sources.md`; use the
   journal/VizieR copy, not the files from the 2MRS site (they ask not to be redistributed).
   Any page using CfA data must credit the **Smithsonian Astrophysical Observatory**
   and link to https://lweb.cfa.harvard.edu/~dfabricant/huchra/zcat/ . That was the owner's condition
   for publishing it.
5. Third-party files of unknown license stay out of git (see `.gitignore`), e.g. `docs/Spacetime_warp_3D_grid.png`
   and `data/raw/`.
6. The owner has approved publishing the CfA data (with the credit and link above). Still ask before every `git push`.

## Viewing

- Live: https://dansternofbeyer.github.io/spacetime-visualizations/ (GitHub Pages from `main`, root). Every push
  to `main` updates it. Footer license and credits links point to the GitHub-rendered files, because Pages
  serves `.md` and `LICENSE` raw.

- Double-click any page. The data loads with a plain `<script>` tag, so it works without a server.
- The Claude desktop app's browser pane opens local files as snapshots without their data files. To preview there,
  use the `spacetime-static` server in `../.claude/launch.json` (http://localhost:8737).

## Decisions made: expanding gas page

- Owner's experiment (2026-11-21): a 300 km cube of heavy gas, light from the centre, the gas expanding. Built as a **sphere**
  (owner agreed: the uniform ball has an exact solution, a cube doesn't) of **pressure-free dust** (owner agreed). The
  300 km box is drawn around the starting gas for scale.
- Inside: Friedmann dust, a(τ) with a = 1 at emission; χ = areal radius at a = 1, edge at χ = R0, K = (1 − ε²)/R0².
  Outside: Schwarzschild. Controls: mass, R0 (areal radius at emission), edge speed v0 measured by a static observer at the
  edge (slider in units of the escape speed √(r_s/R0); |v0| ≤ 0.95c). Mass capped so R0 ≥ 1.25 r_s.
- Integration: RK4 in χ inside (exit at χ = R0 exactly), in far-away time t outside. Animation clock = far-away t; inside
  the gas, "now" is gas time τ matched at the edge via dτ/dt = (1 − r_s/R)/ε.
- Redshift split (a stated choice of observers): 1. gas observers a_exit, 2. moving edge → static observer at the edge
  (ε − u^r)/√(1 − r_s/R), 3. static at the edge → infinity. Light colour = wavelength measured locally (gas inside,
  static outside), so it jumps bluer at the edge.
- **Result to remember** (it corrected a wrong first guess in chat): the net redshift is purely gravitational. With gravity
  off it is exactly 0 (step 1 is then the Doppler factor √((1+v)/(1−v)), undone by step 2). An expanding ball gives *less*
  redshift than a still one (well fading while the light climbs, ISW-like); a ball falling in gives more.
  5 M☉, 150 km, escape speed: +5.28% vs +8.20% still.
- Checks: `reference_values.py` computes the same values from the exact cycloid / Einstein–de Sitter solutions in conformal
  time, and the still ball by a numerical TOV integration.
- Control panel (2026-12-06, owner's request) follows the shared `control-panels` skill: tinted collapsible sections
  `section-gas` (open), `section-light` (open), `section-show` "What's drawn" (open), `section-notes` "Physics notes"
  (closed), each with a "?" tooltip; Expand all / Collapse all; a "How … works" panel under the edge-speed presets
  (`CONTROL_EXPLANATIONS["speed-presets"]`, hidden when the slider is off a preset). On phones only `section-gas` starts open.
  `section-settings` "Settings" (closed): Export settings (.txt) / Load settings… save every control, every section's
  open state and the camera; `INITIAL_SETTINGS` (null) sets the starting view; `SETTINGS_APPLY_FIRST = ["radius-slider"]`
  because the radius caps the mass.
  Panels sit above the 3D label layer (z-index 2).

## Decisions made: gravitational redshift page

- Units are real: km and solar masses (IAU 2015 nominal GM☉). The body radius is fixed at 12 km.
- The animation clock is the distant observer's coordinate time t. The wave is sampled evenly in the tortoise
  coordinate r*, and its colour is the wavelength a static observer measures locally.
- The "speed of light" slider is **playback speed only**. Changing c physically is the same as changing the mass,
  since only r_s = 2GM/c² appears. This is explained on the page.
- Warped grid: laid out evenly in the ruler coordinate ρ = R + ℓ(R, r), anchored at the body's surface (or the horizon),
  drawn at areal r. A selector (owner's choice, 2026-11-16) switches the anchor to "far away" (r_a = where z = 0.01),
  which pulls lines toward the mass (the look of the reference image) but leaves a hole around heavy black holes.
  A third option, "at the observer", anchors at the reference frame's observer (follows the camera in the camera
  frame, rebuilding when it moves by more than 1%; equals "far away" in the far-away frame). A fourth, "at the camera",
  anchors at the camera's distance in any frame.
  The grid is nested (owner asked for no maximum distance, 2026-11-16): 20 km spacing out to 160 km, then spacing
  and reach double per level until z falls to 0.01 (`visibleExtentKm`, capped at 5000 km). Lines unique to a level
  fade out over the outer half of its reach. ρ → r is inverted with a lookup table.
- Layout (2026-11-17, owner's request): everything sits in the Flamm line's plane (z = 0). The beam (A → B), O and the
  radar scale run along +x (O shares the beam's radial line), the rulers along −x. In the grid view they are drawn
  0.4 km toward +z so they don't sit on the grid's x-axis line. Clocks skip the x axis (grid row k = 0; Flamm spokes are
  offset by half a step).
- 2026-11-17 tweaks: clock rate labels are percentages; a labelled clock line runs along −z (right angles to the cut,
  6 clocks per side, out to 240 km in the grid view, 140 km on Flamm's surface). Grid-view rulers lie flat (sideways
  rulers along z), and with the Flamm line on, a copy of each ruler is laid along the curve (full length) with faint
  links up to the 3D ones. A camera readout line (radius, clock %, sky factor) shows in the camera frame. A and B reach 200 km.
- Section cut (2026-11-17): optional; drops grid lines, flat-grid lines and grid clocks on the z > 0 side of the
  Flamm line's plane (z = 0), so the default camera looks at the cut face. Beam, rulers, O and labels are not cut.
- Optional Flamm embedding line in the grid view: the paraboloid's profile in the x–y plane at the same areal r,
  with markers under the x-axis grid vertices; arc length between markers equals their ρ spacing.
- Line brightness (owner's request, 2026-11-16), for the grid and Flamm's paraboloid: lines are invisible where space
  is nearly flat (z ≤ 0.01) and fully bright at the z the user picks with a slider (0.02–2, default 0.2, log scale),
  and nothing else cuts them off: grid and Flamm's surface both reach out to where z = 0.01. Faded lines are darkened, not alpha-blended:
  LineMaterial has no per-vertex alpha, and additive blending made a glowing wall.
- Measuring sticks (2026-11-16): 5 km rulers end to end from the surface, opposite the beam, out to r = 100 km, each
  with a sideways ruler at its middle. Grid view: radial ones are drawn shorter by ~sqrt(1 − r_s/r), sideways ones keep
  their length. Flamm view: all keep their length. Drawn without depth test (renderOrder 900) so the grid can't hide them.
- Reference frame (2026-11-16): far away (∞), a static observer O at a chosen radius (marker + its own clock), or a
  static observer at the camera (its distance from the centre; from the axis in the Flamm view). Clock labels and rim
  colours are relative to that observer (warm = slower, cool = faster), playback follows its clock, and readouts add
  "Redshift A → observer". Lengths and wave colours are deliberately unchanged: static observers share the same
  space slices, and the wave colours are local measurements. Built for static observers only.
- Radar distance and "what observers see" (2026-11-16): in observer frames a double scale along O's radial line
  (cyan = radar every 10 km on the observer's clock, orange = rulers every 10 km). Readouts: the body's apparent
  radius from far away (R/sqrt(1 − r_s/R), or the 2.598 r_s shadow when R < 1.5 r_s), the sky overhead seen by the
  observer (×sqrt(1 − r_s/r_O), small-angle, static observer only), and rulers vs radar down to the surface.
  The sky factor and shadow are checked against numerical ray tracing / minimisation in reference_values.py, but
  still need a published citation before the page is promoted. The owner may want a ray-traced view next.
  Remaining ideas, in the suggested order: a fog hemisphere
  (density = 1/sqrt(1 − r_s/r) − 1, which equals z), then a free-fall (Gullstrand–Painlevé "river") view.
- Proper-time clocks: at every second grid vertex in the plane through the centre (Flamm view: rings × 8 spokes),
  plus larger clocks at A and B. Hands turn at dτ/dt; a far clock turns once per 100 µs of t, on the light's playback.
  Clocks are drawn last with depthTest off and per-frame back-to-front renderOrder, and are hidden by a ray test when
  behind the central body. With depth testing they flickered (z-fighting at ~300 km, and grid lines through each vertex).
  The camera's near plane is 1 km for the same reason.
  This is one stated choice among several (see pitfalls.md); the alternatives are Gullstrand–Painlevé flow lines
  or drawing in proper distance.
- Wave length on screen is exaggerated by about 1.3 × 10¹⁰ (stated on the page); everything else is true scale.
- Control panel (2026-12-06, owner's request) follows the shared `control-panels` skill: tinted collapsible sections
  `section-mass` "Central mass", `section-beam` "Light beam", `section-playback` "Speed of light (playback)",
  `section-space` "How space is drawn", `section-frame` "Reference frame", `section-clocks` "Clocks and rulers" (all open),
  `section-settings` "Settings" and `section-notes` "Physics notes" (closed), each with a "?" tooltip; Expand all /
  Collapse all. "How … works" panels (`CONTROL_EXPLANATIONS`) under `view-mode`, `anchor-mode` (shown only in the grid
  view, like the group) and `frame-mode`, worded from the Physics notes. On phones only `section-mass` starts open
  (and the panel starts hidden, as before). Settings: Export settings (.txt) / Load settings… save every control, every
  section's open state and the camera; `INITIAL_SETTINGS` (null) sets the starting view; `SETTINGS_APPLY_FIRST =
  ["mass-slider"]` because the mass sets the A, B and O slider limits. The camera is restored last, since switching the
  view resets it. Panels sit above the 3D label layer (z-index 2).

## Decisions made: two body problem page

- Physics (owner's choice, 2026-11-20, from four options: weak-field sum, Weyl/Israel–Khan, Majumdar–Papapetrou,
  numerical relativity): the **exact static Weyl / Israel–Khan double Schwarzschild solution**. U = U₁ + U₂ exactly
  (rod potentials); γ has a closed form, checked against a numerical integration of its field equations. The bodies
  are held apart by a strut (conical singularity on the axis between them, γ = γ₀ there). The page draws it, gives its
  force next to Newton's, and says plainly that nothing real holds the stars still.
- Owner's goals for the page: (1) light reddens climbing out of star 1's well and blues falling into star 2's;
  (2) proper clocks along the path from A to B; (3) observers at different spots see time and redshift differently.
  Built for these: the "Along the beam" plot (clock rate and wavelength are one curve), a labelled row of clocks
  above the path, the reddest point (maximum of U on the axis), "Who measures what" table, O presets.
- Each star's outside is a Schwarzschild rod of its mass (exact for one star alone and for two black holes; tidal
  deformation of stars left out). Surface = where the star's own isolated Schwarzschild radius ½(R⁺+R⁻)+m equals 12 km.
  Masses 0.2–3.5 M☉ (below Buchdahl for one star). No black holes yet: in Weyl coordinates a horizon is a line segment.
- Distance control is the **ruler gap** between the facing surfaces along the axis (includes e^γ₀); the Weyl centre
  distance d is solved by bisection. A and B are fractions of that gap.
- Drawing is in Weyl coordinates (scene x = Weyl z, origin halfway between the rod centres; rho = distance from the
  x axis). A 12 km star appears as a spheroid with semi-axes R − m (along) and sqrt(R(R − 2m)) (across); heavier stars
  look smaller. Labels give the true radius.
- Anchored (geodesic) grid (owner's request, 2026-11-20; one of three grid styles): the one-star page's anchor options,
  generalised. Anchor = a point on the line (star 1's facing surface, the reddest point, star 2's facing surface, O's
  spot on the line, or far out = the grid's left end). Grid points keep their flat direction from the anchor and are
  placed at their flat distance in ruler length along spatial geodesics (Riemann normal coordinates). Geodesics from an
  axis point stay in a meridian plane, so `PhysicsCore.geodesicFan` (241 headings, 1 km steps, RK4 of
  dz/ds = e^(−f)cosψ, dρ/ds = e^(−f)sinψ, dψ/ds = e^(−f)(f_ρ cosψ − f_z sinψ), f = γ − U, γ' from its field
  equations) covers all space by rotation; ~0.1–0.2 s per rebuild. Paths stop at a star, so each star casts a shadow
  (left empty); with the far anchor the shadow behind star 1 is large. Grid clocks ride on the moved vertices.
  Checked against SciPy geodesics in Schwarzschild coordinates (one star) and with numerical potentials (two stars).
  Not the same picture as the one-star page with one star (that one is anchored on a sphere). Anchors between the stars
  sit on the strut (0.2% excess angle). Not built yet: anchors off the line (O anywhere, camera), which need 3D geodesics.
- Views: "Grid with ruler bands" (straight Weyl-coordinate lines, 20 km apart, with alternating bands every 5 km of true
  length, counted from the grid's middle planes; replaces the one-star page's warped ruler-coordinate grid, which has no
  unique two-body version) and "Clock-rate landscape" (plane through both stars sunk by 100 km × (1 − dτ/dt): a graph,
  not an embedding; Flamm's paraboloid has no exact two-body version). In an observer frame the landscape shows O's level.
- True-length surface (rebuilt 2026-11-20; conventions revised the same day after the owner reported holes and
  wiggles with widely separated stars): the plane through both stars embedded in flat 3D with true edge lengths.
  Lengths fix the curvature (static vacuum: R_ij = ∇_i∇_j N / N, plane curvature K = −∇N·∇ln c / N) but not the
  bending in the extra direction. Conventions now: (1) along the whole line, cos(tilt) = clock rate vs the fastest
  clock on that piece (far clock beyond the stars, reddest point's clock between them) — the owner's proper-time idea;
  (2) the least bent shape (smoothness weight SURFACE_SMOOTHNESS = 1e-3). Both exact Flamm for one star. One node on
  the line is held (gauge). The earlier pinned far edge (total-mass Flamm at 1000 km) was dropped: it fought the line
  rule when the stars were far apart, leaving domes and 1–3% length errors. Without (2), nearly flat regions (between
  far-apart stars) bent freely into 1–2 km bumps, which wrecked the downhill directions (holes, wiggles).
  Mesh: prolate spheroidal, graded to ~3 km next to the stars (SURFACE_MESH_SPACING), ~2,000–3,000 nodes. Solver:
  Levenberg–Marquardt, PCG with a banded Cholesky preconditioner (smoothness rows: diagonal only, to stay positive
  definite — keeping their in-band part broke CG), ~5–11 s, run a 30 ms slice per frame. Accuracy: lengths 0.014%
  RMS (default) / 0.03% (0.53 + 3.5 M☉, 300 km); agrees with an independent Python/SciPy rebuild to 0.04 km
  (self-tests); convergence: 0.25 km (default) to 0.4–0.8 km (300 km gap, far corners). Things tried and rejected
  (numbers in the session history): free edge + staged smoothing with L-BFGS (too slow, inexact), pinning a point
  (L1 = reddest point), height = function of the potential (2–3% length errors; needs each star's own mass near it),
  "always tilt toward faster clocks" (~10% of edges violate it), pinned far edge (see above).
- Flamm-style grid (owner's request, 2026-11-20; now the default grid): the one-star page's construction on the true-
  length surface. Drawing coordinates = the surface seen from above, turned about the line; each grid point slides
  along its downhill line until its true distance from the anchor equals its drawn distance (exactly ρ = r_a + ℓ(r_a, r)
  for one star; self-tests). Anchors: far (z∞ = 0.01 level, capped 900 km), each star's surface, the reddest point's
  level, O's level, the camera's level (redone when the camera moves 5%). `rasterizeSurface` (1 km, with a smooth slope
  field), `flammGridPoint`, map on a 2 km raster filled a few rows per frame (~1 s). Stars are drawn as their rims
  turned about the line; beam, strut, clocks in the same coordinates. Known: a crease where downhill lines part between
  the stars (the plane through the reddest point), and a tear there with the "stars' surfaces" anchor; slight
  unevenness right next to the stars (mesh scale ~3 km). Points exactly on the line start 0.2 km off it so they pass
  the reddest point's flat saddle. Starting camera steps back for wide gaps. While the surface is computing, the
  straight ruler-band grid stands in.
- Default grid since 2026-11-21: "each star's warp, added" (owner asked for "consistent visuals", similar to the one-star
  page's crowding grid, not necessarily driven by the true-length surface). The flat grid stands for ruler distance; for
  each star alone a flat point at distance ρ from its centre moves along its radial line to areal r with
  ρ = r_a + ℓ(r_a, r) (`PhysicsCore.oneStarWarpRadius`, `schwarzschildRulerDistance`, self-tests); the two moves are
  added. Stars sit in the flat grid so the flat gap between facing surfaces = the true ruler gap (so the line keeps true
  ruler spacing). Physical points (clocks, O, A/B off the line) go through the nearer star's own relation
  (`addedFlatPointOfWeyl`, `addedWeylPointOfFlat`). Convention check in the view note: the two stars' pictures of the
  same point halfway between them differ by ~2.4 km for the default stars (far anchor), ~9 km with the observer anchor
  (O is at different distances from the two centres). Safeguards: the anchor is pulled in when a compact star's surface
  would land at a flat distance below R/4 (far anchor above ~2.1 M☉); both moves are scaled down only if the line between
  the stars would fold (3.5 + 3.5 M☉ under ~10 km gap: 86–95%). Fold check over the plane (Jacobian > 0) passed for
  masses 0.53–3.5 M☉, gaps 5–300 km, all anchors. The drawn gap between facing surfaces doesn't depend on the anchor.
  Rejected before this: a first version added each star's map in Weyl coordinates (the line held 12% too much ruler length).
- Other grid styles kept: Flamm-style (above), straightest paths (geodesics) from a point on the line, and straight with
  ruler bands.
- Light runs only along the axis (straight by symmetry): c dt = e^(γ₀−2U) dz, ruler dℓ = e^(γ₀−U) dz. Wave sampled evenly in
  L = ∫e^(γ₀−2U)dz. Same wave exaggeration and colour method as the one-star page.
- Not carried over from the one-star page (possible next steps): measuring sticks, radar distances, sky/apparent-size
  readouts, grid anchors, the Flamm line, black holes, light off the axis. Possible extra: exact Flamm-style surfaces of
  revolution for slices across the line (they show the strut as a region near the line that can't be embedded).
- Control panel (2026-12-06, owner's request) follows the shared `control-panels` skill: tinted collapsible sections
  `section-stars` "The two stars", `section-beam` "Light beam", `section-playback` "Speed of light (playback)",
  `section-space` "How space is drawn", `section-frame` "Reference frame", `section-clocks` "Clocks" (all open),
  `section-settings` "Settings" and `section-notes` "Physics notes" (closed), each with a "?" tooltip; Expand all /
  Collapse all. "How … works" panels (`CONTROL_EXPLANATIONS`) under `view-mode`, `grid-style`, the three anchor groups
  (`added-anchor-mode`, `flamm-anchor-mode`, `anchor-mode`) and `frame-mode`, worded from the Physics notes and the
  decisions above; an explanation takes its group's `*-only` class, so it shows only when the group does. The O presets
  have no explanation (they are positions, not methods) and no saved state (no button stays active). On phones only
  `section-stars` starts open (and the panel starts hidden, as before). Settings: Export settings (.txt) / Load settings…
  save every control, every section's open state and the camera; `INITIAL_SETTINGS` (null) sets the starting view;
  `SETTINGS_APPLY_FIRST = ["mass1-slider", "mass2-slider", "gap-slider"]` because the stars set O's slider range.
  The camera is restored last, since switching the view resets it. Panels sit above the 3D label layer (z-index 2).

## Decisions made: Milky Way and Andromeda page

- Owner's direction (2026-11-20): use the two-body idea at galaxy scale (relationships between massive, distant
  objects), on a new page; keep the two-star page as the strong-field case.
- Physics: weak-field metric ds² = −(1+2Φ/c²)c²dt² + (1−2Φ/c²)dx², Φ = Φ_MW + Φ_M31 (|Φ|/c² ≤ ~3×10⁻⁶, so errors
  ~10⁻¹²). Still snapshot: during the 2.5 Myr crossing the galaxies close by ~0.3 kpc. No strut, no embedding problem.
- Mass models: Patel, Besla & Sohn 2017 Table 2 (MWa/MWb 1.0/1.5e12, M31a/M31b 1.5/2.0e12): NFW halo truncated at R_vir
  (halo mass = M_vir − disc − bulge, r_s = R_vir/c), Miyamoto–Nagai disc, Hernquist bulge. Their adiabatic contraction
  is NOT included: MWa then gives v_c(8.29 kpc) = 200 km/s vs measured ~239 (stated on the page). Discs in the plane of
  the line (orientations simplified). Distance default 761 kpc (Li et al. 2021).
- Grid: the one-star page's construction per galaxy (areal-gauge radial stretch, dℓ = (1 + G m(r)/(r c²)) dr with m the
  spherically averaged mass, disc monopole by Gauss–Legendre), moves added (linear). Anchors: far (2 Mpc), galaxies'
  centres, observer, camera. Moves are ~0.01–0.2 pc, drawn × the exaggeration slider (default 3×10⁵; at 10⁵ the bending
  is only ~3%, since halo mass is spread out). The same factor exaggerates the light's colour change, clock hand speed
  differences and the landscape depth; readouts are true.
- Redshift: gravitational (−3.75e-7 A→B by default) shown separately from Andromeda's Doppler (−109.3 km/s,
  van der Marel 2012), which is ~1000× larger. Shapiro delay ~2.4 yr, extra ruler length ~0.37 pc (isotropic coords).
- Not included: cosmic expansion (Local Group is bound), central black holes, galaxies' real orientations, M33/LMC.
- Control panel (2026-12-06, owner's request) follows the shared `control-panels` skill: tinted collapsible sections
  `section-galaxies` "The two galaxies", `section-beam` "Light beam" (includes the playback slider), `section-space`
  "How space is drawn", `section-frame` "Reference frame", `section-clocks` "Clocks" (all open), `section-settings`
  "Settings" and `section-notes` "Physics notes" (closed), each with a "?" tooltip; Expand all / Collapse all.
  "How … works" panels (`CONTROL_EXPLANATIONS`) under `view-mode`, `anchor-mode` (shown only in the grid view, like the
  group) and `frame-mode`, worded from the Physics notes. The mass-model groups have none (same method, different
  Patel et al. parameters) and nor do the O presets (positions; no button stays active, so nothing is saved for them).
  On phones only `section-galaxies` starts open (and the panel starts hidden, as before). Settings: Export settings
  (.txt) / Load settings… save every control, every section's open state and the camera; `INITIAL_SETTINGS` (null)
  sets the starting view; `SETTINGS_APPLY_FIRST = ["separation-slider"]` because the distance sets O's slider range.
  The camera is restored last, since switching the view resets it. Panels sit above the 3D label layer (z-index 2).

## Known issues and open questions

- The recombination redshift (1089.92) comes from Planck 2018 VI Table 2. Verify it with `citation-verification`
  before using it on a page.
- `README.md` has no screenshot yet.
