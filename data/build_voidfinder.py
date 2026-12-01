# /// script
# requires-python = ">=3.11"
# dependencies = ["astropy==7.2.0", "numpy>=1.26", "scipy>=1.13"]
# ///
"""
Finds cosmic voids in SDSS by sphere-fitting, following the VoidFinder method (Hoyle & Vogeley 2002,
ApJ 566, 641; as implemented in VAST by Douglass et al. 2023, ApJS 265, 7). Writes data/voids.js with
our voids and, for comparison, the published Douglass et al. (2023) VoidFinder catalog (Planck 2018).

Steps, all in h⁻¹ Mpc comoving (Planck 2018 ΛCDM), equatorial Cartesian frame:
  1. Galaxies: the same volume-limited SDSS sample as the detailed density tier (z < 0.114).
  2. Wall and field galaxies: d₃ = distance to the third-nearest neighbour. Galaxies with
     d₃ > mean(d₃) + 1.5 σ(d₃) are "field" galaxies, which can sit inside voids; the rest are "wall"
     galaxies, which bound them.
  3. Start points: centres of grid cells (CELL_SIZE) with no wall galaxy, inside the survey.
  4. Grow each start point into the largest empty sphere it can reach ("hole"): move the centre straight
     away from the nearest wall galaxy until a second one touches the sphere, then away from the
     midpoint of those two until a third touches, then perpendicular to their plane until a fourth does.
     Moving this way keeps every galaxy already touching on the sphere, so the sphere only grows.
  5. Keep holes that lie entirely inside the survey (centre and 26 points on the sphere inside the footprint
     and distance range), then remove duplicates (many start points converge on the same hole).
  6. Voids: going from the largest hole down, a hole of radius ≥ 10 h⁻¹ Mpc becomes a new void's
     "maximal sphere" unless it overlaps an existing maximal sphere by more than 10% of its own volume.
     Every other hole joins a void if it overlaps exactly one maximal sphere by at least 50% of its own
     volume; otherwise it is dropped.
  7. Effective radius of each void: the radius of a sphere with the same volume as the union of its holes
     (Monte Carlo estimate).

Run from the project root (needs data/raw/sdss and data/raw/douglass2023):
    uv run data/build_voidfinder.py
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_density_field import (  # noqa: E402  (shared survey geometry with the density-field build)
    MINIMUM_DISTANCE_H_INVERSE_MPC, build_footprint, cartesian_to_equatorial, distance_h_inverse_mpc,
    equatorial_to_cartesian, footprint_index, read_sdss, volume_limited_sample,
)

# ===== Paths and settings =====

DATA_FOLDER = Path(__file__).resolve().parent
OUTPUT_FILE = DATA_FOLDER / "voids.js"
PUBLISHED_FOLDER = DATA_FOLDER / "raw" / "douglass2023"
PUBLISHED_MAXIMAL = PUBLISHED_FOLDER / "VoidFinder-nsa_v1_0_1_Planck2018_comoving_maximal.txt"
PUBLISHED_HOLES = PUBLISHED_FOLDER / "VoidFinder-nsa_v1_0_1_Planck2018_comoving_holes.txt"

MAXIMUM_REDSHIFT = 0.114
CELL_SIZE = 5.0                         # h⁻¹ Mpc, as in VoidFinder
FIELD_GALAXY_SIGMAS = 1.5
MINIMUM_MAXIMAL_RADIUS = 10.0           # h⁻¹ Mpc
MAXIMAL_OVERLAP_LIMIT = 0.10            # a new maximal sphere may overlap an existing one by at most this fraction
MEMBER_OVERLAP_REQUIRED = 0.50          # a hole joins a void if it overlaps its maximal sphere by at least this
DUPLICATE_TOLERANCE = 0.5               # h⁻¹ Mpc: holes this close in centre and radius are the same hole
EFFECTIVE_RADIUS_SAMPLES = 20000
RANDOM_SEED = 1


# ===== Survey geometry =====

def unit_directions_26():
    directions = [np.array([a, b, c], float) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
    return np.array([direction / np.linalg.norm(direction) for direction in directions])


SPHERE_TEST_DIRECTIONS = unit_directions_26()


def inside_survey(points, footprint, maximum_distance):
    ra, dec, distance = cartesian_to_equatorial(points)
    ra_index, sin_dec_index = footprint_index(ra, dec)
    return footprint[ra_index, sin_dec_index] & (distance > MINIMUM_DISTANCE_H_INVERSE_MPC) & (distance < maximum_distance)


def hole_inside_survey(centre, radius, footprint, maximum_distance):
    points = np.vstack([centre, centre + radius * SPHERE_TEST_DIRECTIONS])
    return bool(np.all(inside_survey(points, footprint, maximum_distance)))


# ===== Growing one hole =====

def first_contact(centre, direction, anchor, candidates):
    """
    Moving the centre along `direction` keeps it equidistant from the galaxies already touching (anchor
    among them). Returns (t, index) for the candidate that touches first, i.e. the smallest t > 0 with
    |centre + t·direction − g| = |centre + t·direction − anchor|.
    """
    offset_to_candidates = candidates - centre
    numerator = np.sum(offset_to_candidates ** 2, axis=1) - np.sum((anchor - centre) ** 2)
    denominator = 2 * (candidates - anchor) @ direction
    with np.errstate(divide="ignore", invalid="ignore"):
        travel = np.where(denominator > 1e-9, numerator / denominator, np.inf)
    travel[numerator < -1e-6] = np.inf            # already inside: can't happen for wall galaxies, ignore
    best = int(np.argmin(travel))
    return travel[best], best


def grow_hole(start, wall_points, wall_tree, search_padding=15.0):
    """Returns (centre, radius) of the grown hole, or None if it runs off without meeting four galaxies."""
    radius, nearest = wall_tree.query(start)
    centre = start.astype(float).copy()
    touching = [nearest]

    for step in range(3):
        anchor = wall_points[touching[0]]
        if step == 0:
            direction = centre - anchor
        elif step == 1:
            midpoint = (wall_points[touching[0]] + wall_points[touching[1]]) / 2
            direction = centre - midpoint
        else:
            first, second, third = (wall_points[index] for index in touching)
            direction = np.cross(second - first, third - first)
            if np.dot(direction, centre - first) < 0:
                direction = -direction
        length = np.linalg.norm(direction)
        if length < 1e-9:
            return None
        direction /= length

        # Look at nearby wall galaxies; if the grown sphere turns out to contain one we didn't look at,
        # widen the search and try again.
        search_radius = 2 * radius + search_padding
        for _ in range(4):
            candidate_indices = np.array(wall_tree.query_ball_point(centre, search_radius), dtype=int)
            candidate_indices = candidate_indices[~np.isin(candidate_indices, touching)]
            if len(candidate_indices) == 0:
                return None
            travel, best = first_contact(centre, direction, anchor, wall_points[candidate_indices])
            if not np.isfinite(travel):
                return None
            new_centre = centre + travel * direction
            new_radius = np.linalg.norm(new_centre - anchor)
            if new_radius + np.linalg.norm(new_centre - centre) <= search_radius:
                break
            search_radius *= 2
        else:
            return None
        centre, radius = new_centre, new_radius
        touching.append(int(candidate_indices[best]))
    return centre, radius


# ===== Holes → voids =====

def overlap_volume(centre_a, radius_a, centre_b, radius_b):
    distance = np.linalg.norm(centre_a - centre_b)
    if distance >= radius_a + radius_b:
        return 0.0
    if distance <= abs(radius_a - radius_b):
        return 4 / 3 * math.pi * min(radius_a, radius_b) ** 3
    return (math.pi * (radius_a + radius_b - distance) ** 2
            * (distance ** 2 + 2 * distance * (radius_a + radius_b) - 3 * (radius_a - radius_b) ** 2) / (12 * distance))


def sphere_volume(radius):
    return 4 / 3 * math.pi * radius ** 3


def group_holes_into_voids(centres, radii):
    order = np.argsort(-radii)
    maximal = []           # indices into centres/radii
    for index in order:
        if radii[index] < MINIMUM_MAXIMAL_RADIUS:
            break
        too_much_overlap = any(
            overlap_volume(centres[index], radii[index], centres[other], radii[other]) > MAXIMAL_OVERLAP_LIMIT * sphere_volume(radii[index])
            for other in maximal)
        if not too_much_overlap:
            maximal.append(index)

    void_of_hole = np.full(len(radii), -1)
    for void_index, index in enumerate(maximal):
        void_of_hole[index] = void_index
    maximal_tree = cKDTree(centres[maximal])
    largest_maximal = radii[maximal].max()
    for index in order:
        if void_of_hole[index] >= 0:
            continue
        nearby = maximal_tree.query_ball_point(centres[index], radii[index] + largest_maximal)
        qualifying = [void_index for void_index in nearby
                      if overlap_volume(centres[index], radii[index], centres[maximal[void_index]], radii[maximal[void_index]])
                      >= MEMBER_OVERLAP_REQUIRED * sphere_volume(radii[index])]
        if len(qualifying) == 1:
            void_of_hole[index] = qualifying[0]
    return maximal, void_of_hole


def effective_radii(centres, radii, void_of_hole, void_count, random):
    result = np.zeros(void_count)
    for void_index in range(void_count):
        members = np.flatnonzero(void_of_hole == void_index)
        member_centres, member_radii = centres[members], radii[members]
        lower = (member_centres - member_radii[:, None]).min(axis=0)
        upper = (member_centres + member_radii[:, None]).max(axis=0)
        samples = random.uniform(lower, upper, size=(EFFECTIVE_RADIUS_SAMPLES, 3))
        inside_any = np.zeros(len(samples), dtype=bool)
        for centre, radius in zip(member_centres, member_radii):
            inside_any |= np.sum((samples - centre) ** 2, axis=1) < radius ** 2
        volume = inside_any.mean() * np.prod(upper - lower)
        result[void_index] = (3 * volume / (4 * math.pi)) ** (1 / 3)
    return result


# ===== Published catalog =====

def read_published():
    maximal = np.loadtxt(PUBLISHED_MAXIMAL)
    holes = np.loadtxt(PUBLISHED_HOLES)
    return {
        "maximalCentres": maximal[:, 0:3], "maximalRadii": maximal[:, 3], "effectiveRadii": maximal[:, 9],
        "holeCentres": holes[:, 0:3], "holeRadii": holes[:, 3], "holeVoid": holes[:, 4].astype(int),
    }


def fraction_inside_holes(points, hole_centres, hole_radii):
    tree = cKDTree(hole_centres)
    largest = hole_radii.max()
    inside = 0
    for point in points:
        candidates = tree.query_ball_point(point, largest)
        if any(np.sum((hole_centres[i] - point) ** 2) < hole_radii[i] ** 2 for i in candidates):
            inside += 1
    return inside / len(points)


def void_containing(point, hole_centres, hole_radii, hole_void):
    inside = np.sum((hole_centres - point) ** 2, axis=1) < hole_radii ** 2
    voids = sorted(set(hole_void[inside].tolist()))
    return voids


# ===== Output =====

def rounded(values, digits=1):
    return [round(float(value), digits) for value in np.ravel(values)]


def void_block(maximal_centres, maximal_radii, effective, hole_centres, hole_radii, hole_void):
    return {
        "maximal": {"x": rounded(maximal_centres[:, 0]), "y": rounded(maximal_centres[:, 1]), "z": rounded(maximal_centres[:, 2]),
                    "radius": rounded(maximal_radii, 2), "effectiveRadius": rounded(effective, 2)},
        "holes": {"x": rounded(hole_centres[:, 0]), "y": rounded(hole_centres[:, 1]), "z": rounded(hole_centres[:, 2]),
                  "radius": rounded(hole_radii, 2), "void": [int(value) for value in hole_void]},
    }


def main():
    random = np.random.default_rng(RANDOM_SEED)
    ra, dec, redshift, magnitude = read_sdss()
    footprint = build_footprint(ra, dec)
    maximum_distance = distance_h_inverse_mpc(MAXIMUM_REDSHIFT)

    chosen, absolute_limit = volume_limited_sample(ra, dec, redshift, magnitude, MAXIMUM_REDSHIFT)
    points = equatorial_to_cartesian(ra[chosen], dec[chosen], distance_h_inverse_mpc(redshift[chosen]))
    points = points[inside_survey(points, footprint, maximum_distance)]

    # Wall / field split from the third-nearest-neighbour distance.
    third_neighbour = cKDTree(points).query(points, k=4)[0][:, 3]
    field_limit = third_neighbour.mean() + FIELD_GALAXY_SIGMAS * third_neighbour.std()
    wall_points = points[third_neighbour <= field_limit]
    wall_tree = cKDTree(wall_points)
    print(f"{len(points):,} galaxies (M_r < {absolute_limit:.2f}); field limit d₃ > {field_limit:.2f} h⁻¹Mpc; "
          f"{len(wall_points):,} wall, {len(points) - len(wall_points):,} field")

    # Start points: empty grid cells inside the survey.
    lower = points.min(axis=0)
    shape = np.ceil((points.max(axis=0) - lower) / CELL_SIZE).astype(int) + 1
    occupied = np.zeros(shape, dtype=bool)
    occupied[tuple(np.floor((wall_points - lower) / CELL_SIZE).astype(int).T)] = True
    empty_cells = np.argwhere(~occupied)
    starts = lower + (empty_cells + 0.5) * CELL_SIZE
    starts = starts[inside_survey(starts, footprint, maximum_distance)]
    print(f"{len(starts):,} empty start cells")

    centres, radii = [], []
    for number, start in enumerate(starts):
        grown = grow_hole(start, wall_points, wall_tree)
        if grown is not None and hole_inside_survey(grown[0], grown[1], footprint, maximum_distance):
            centres.append(grown[0])
            radii.append(grown[1])
        if number % 20000 == 0:
            print(f"   grown {number:,} / {len(starts):,}")
    centres, radii = np.array(centres), np.array(radii)

    # Remove duplicate holes.
    key = np.round(np.column_stack([centres, radii]) / DUPLICATE_TOLERANCE).astype(np.int64)
    _, unique_index = np.unique(key, axis=0, return_index=True)
    centres, radii = centres[unique_index], radii[unique_index]
    print(f"{len(radii):,} distinct holes inside the survey")

    maximal, void_of_hole = group_holes_into_voids(centres, radii)
    kept = void_of_hole >= 0
    hole_centres, hole_radii, hole_void = centres[kept], radii[kept], void_of_hole[kept]
    effective = effective_radii(hole_centres, hole_radii, hole_void, len(maximal), random)
    maximal_centres, maximal_radii = centres[maximal], radii[maximal]

    published = read_published()

    # ===== Comparison with the published catalog =====
    voids_text = (DATA_FOLDER / "published-voids.js").read_text()
    bootes = json.loads(voids_text[voids_text.index("["):voids_text.rindex("]") + 1])[0]
    bootes_centre = equatorial_to_cartesian(np.array(bootes["raDegrees"]), np.array(bootes["decDegrees"]),
                                            np.array(distance_h_inverse_mpc(bootes["czKmPerS"] / 299792.458)))
    our_bootes = void_containing(bootes_centre, hole_centres, hole_radii, hole_void)
    published_bootes = void_containing(bootes_centre, published["holeCentres"], published["holeRadii"], published["holeVoid"])
    checks = {
        "ourVoids": len(maximal),
        "publishedVoids": int(len(published["maximalRadii"])),
        "ourHoles": int(len(hole_radii)),
        "publishedHoles": int(len(published["holeRadii"])),
        "ourMedianEffectiveRadius": float(np.median(effective)),
        "publishedMedianEffectiveRadius": float(np.median(published["effectiveRadii"])),
        "ourMedianMaximalRadius": float(np.median(maximal_radii)),
        "publishedMedianMaximalRadius": float(np.median(published["maximalRadii"])),
        "ourMaximalCentresInsidePublishedHoles": fraction_inside_holes(maximal_centres, published["holeCentres"], published["holeRadii"]),
        "publishedMaximalCentresInsideOurHoles": fraction_inside_holes(published["maximalCentres"], hole_centres, hole_radii),
        "bootesCentreInOurVoids": our_bootes,
        "bootesCentreInPublishedVoids": published_bootes,
        "bootesOurEffectiveRadii": [float(effective[index]) for index in our_bootes],
        "bootesPublishedEffectiveRadii": [float(published["effectiveRadii"][index]) for index in published_bootes],
        "fieldLimitHInverseMpc": float(field_limit),
        "wallGalaxies": int(len(wall_points)),
        "fieldGalaxies": int(len(points) - len(wall_points)),
    }
    for name, value in checks.items():
        print(f"   {name}: {value if not isinstance(value, float) else round(value, 3)}")

    output = {
        "frame": "equatorial Cartesian, h^-1 Mpc comoving (Planck 2018 ΛCDM): x toward RA 0h, y toward RA 6h, z toward the north celestial pole",
        "ours": {"label": "Our VoidFinder (SDSS DR17, this project)", **void_block(
            maximal_centres, maximal_radii, effective, hole_centres, hole_radii, hole_void)},
        "published": {"label": "Douglass et al. (2023) VoidFinder, SDSS DR7, Planck 2018", **void_block(
            published["maximalCentres"], published["maximalRadii"], published["effectiveRadii"],
            published["holeCentres"], published["holeRadii"], published["holeVoid"])},
        "checks": {name: (round(value, 3) if isinstance(value, float) else value) for name, value in checks.items()},
    }
    header = ("// Cosmic voids found by sphere-fitting, built by data/build_voidfinder.py (see it for the method), plus the\n"
              "// published VoidFinder catalog of Douglass, Veyrat & BenZvi (2023, ApJS 265, 7; doi:10.5281/zenodo.11043278,\n"
              "// CC BY 4.0) for comparison. Coordinates and radii in h^-1 Mpc. Do not edit by hand.\n")
    OUTPUT_FILE.write_text(header + "const VOID_CATALOGS = " + json.dumps(output, separators=(",", ":")) + ";\n")
    print(f"wrote {OUTPUT_FILE} ({OUTPUT_FILE.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
