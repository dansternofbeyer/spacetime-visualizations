# /// script
# requires-python = ">=3.11"
# dependencies = ["astropy==7.2.0", "numpy>=1.26", "scipy>=1.13"]
# ///
"""
Builds data/density-field.js: the galaxy density contrast δ = n / n̄ − 1 on 3D grids, from SDSS.

Method (the standard "normalized convolution" estimate of a smoothed density field):
  1. Volume-limited sample: keep only galaxies luminous enough to be seen anywhere out to z_max, so
     every part of the volume is sampled the same way. Absolute magnitude
         M_r = r − 5 log10(D_L / 10 pc),
     with Planck 2018 distances and no K-correction (the magnitudes have no colours to compute one).
  2. Footprint: the sky area SDSS covered, found from the full SDSS sample itself on a ~1° grid.
  3. Expected counts: n̄(d) × (fraction of each grid cell inside the footprint and distance range) × cell
     volume. n̄(d) is measured from the data in distance shells, which also absorbs the slow trends that
     a missing K-correction or galaxy evolution would otherwise leave (real large-scale radial gradients
     are removed too; that's the cost).
  4. Smooth counts and expected counts with the same Gaussian, then δ = smoothed counts / smoothed
     expected − 1. Cells where less than MINIMUM_COVERAGE of the smoothing kernel lies inside the survey
     are marked "outside" so survey edges aren't mistaken for voids.

Grids are in h⁻¹ Mpc (ΛCDM comoving distance with c/(100 km/s/Mpc)), in the equatorial frame
(x toward RA 0h, y toward RA 6h, z toward the north celestial pole), so the page can rescale them for any H₀.

Each cell is stored as one byte: 0 = outside the survey; 1–255 = ln(1 + δ) spread evenly between
ln(DENSITY_MINIMUM) and ln(DENSITY_MAXIMUM). The page decodes with the same constants.

Run from the project root (needs data/raw/sdss from data/fetch_sdss.py):
    uv run data/build_density_field.py
"""

import base64
import csv
import glob
import json
import math
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.cosmology import Planck18
from scipy.ndimage import gaussian_filter

# ===== Paths and settings =====

DATA_FOLDER = Path(__file__).resolve().parent
OUTPUT_FILE = DATA_FOLDER / "density-field.js"
SDSS_FAINT_LIMIT = 17.77
SPEED_OF_LIGHT_KM_S = 299792.458
H_INVERSE_MPC_PER_UNIT_INTEGRAL = SPEED_OF_LIGHT_KM_S / 100.0   # c / (100 km/s/Mpc)

FOOTPRINT_RA_STEP_DEGREES = 1.0
FOOTPRINT_SIN_DEC_STEP = math.sin(math.radians(1.0))
FOOTPRINT_MINIMUM_GALAXIES = 20          # per ~1 deg² cell; the full sample averages ~85
MINIMUM_DISTANCE_H_INVERSE_MPC = 20.0    # nearer than this, peculiar velocities dominate
RADIAL_SHELL_WIDTH_H_INVERSE_MPC = 30.0
MINIMUM_COVERAGE = 0.6                   # fraction of the smoothing kernel inside the survey
SUBSAMPLES_PER_AXIS = 2                  # for each cell's footprint fraction

DENSITY_MINIMUM = 0.02                   # 1 + δ range encoded in a byte
DENSITY_MAXIMUM = 8.0

# Two tiers: a detailed one where SDSS is dense, and a deep, coarse one to the owner's z ≈ 0.24.
TIERS = [
    {"key": "detailed", "label": "Detailed (z < 0.114)", "maximumRedshift": 0.114, "cellSize": 4.0},
    {"key": "deep", "label": "Large-scale (z < 0.24)", "maximumRedshift": 0.24, "cellSize": 10.0},
]


# ===== Reading and geometry =====

def read_sdss():
    ra, dec, redshift, magnitude = [], [], [], []
    for path in sorted(glob.glob(str(DATA_FOLDER / "raw" / "sdss" / "*.csv"))):
        for record in csv.DictReader(Path(path).read_text().splitlines()[1:]):
            ra.append(float(record["ra"]))
            dec.append(float(record["dec"]))
            redshift.append(float(record["z"]))
            magnitude.append(float(record["r0"]) if record["r0"] else np.nan)
    return map(np.array, (ra, dec, redshift, magnitude))


def distance_h_inverse_mpc(redshift):
    """ΛCDM comoving distance in h⁻¹ Mpc: (c / 100) ∫ dz/E(z). Independent of H₀."""
    return Planck18.comoving_distance(redshift).to_value(u.Mpc) * Planck18.h


def equatorial_to_cartesian(ra_degrees, dec_degrees, distance):
    ra, dec = np.radians(ra_degrees), np.radians(dec_degrees)
    return np.stack([distance * np.cos(dec) * np.cos(ra), distance * np.cos(dec) * np.sin(ra), distance * np.sin(dec)], axis=-1)


def cartesian_to_equatorial(points):
    distance = np.linalg.norm(points, axis=-1)
    ra = np.degrees(np.arctan2(points[..., 1], points[..., 0])) % 360
    dec = np.degrees(np.arcsin(np.clip(points[..., 2] / np.maximum(distance, 1e-9), -1, 1)))
    return ra, dec, distance


# ===== Footprint =====

def footprint_index(ra_degrees, dec_degrees):
    ra_index = np.floor(ra_degrees / FOOTPRINT_RA_STEP_DEGREES).astype(int) % int(360 / FOOTPRINT_RA_STEP_DEGREES)
    sin_dec_index = np.floor((np.sin(np.radians(dec_degrees)) + 1) / FOOTPRINT_SIN_DEC_STEP).astype(int)
    return ra_index, np.clip(sin_dec_index, 0, int(2 / FOOTPRINT_SIN_DEC_STEP))


def build_footprint(ra, dec):
    shape = (int(360 / FOOTPRINT_RA_STEP_DEGREES), int(2 / FOOTPRINT_SIN_DEC_STEP) + 1)
    counts = np.zeros(shape, dtype=int)
    ra_index, sin_dec_index = footprint_index(ra, dec)
    np.add.at(counts, (ra_index, sin_dec_index), 1)
    return counts >= FOOTPRINT_MINIMUM_GALAXIES


# ===== One tier =====

def volume_limited_sample(ra, dec, redshift, magnitude, maximum_redshift):
    distance_mpc = Planck18.comoving_distance(redshift).to_value(u.Mpc)
    luminosity_distance_pc = np.maximum(distance_mpc * (1 + redshift), 1e-6) * 1e6
    absolute = magnitude - 5 * np.log10(luminosity_distance_pc / 10)
    limit_distance_pc = Planck18.comoving_distance(maximum_redshift).to_value(u.Mpc) * (1 + maximum_redshift) * 1e6
    absolute_limit = SDSS_FAINT_LIMIT - 5 * np.log10(limit_distance_pc / 10)
    chosen = (redshift < maximum_redshift) & np.isfinite(magnitude) & (absolute < absolute_limit)
    return chosen, absolute_limit


def build_tier(tier, ra, dec, redshift, magnitude, footprint):
    maximum_distance = distance_h_inverse_mpc(tier["maximumRedshift"])
    chosen, absolute_limit = volume_limited_sample(ra, dec, redshift, magnitude, tier["maximumRedshift"])
    distance = distance_h_inverse_mpc(redshift[chosen])
    in_range = distance > MINIMUM_DISTANCE_H_INVERSE_MPC
    ra_inside = ra[chosen][in_range]
    dec_inside = dec[chosen][in_range]
    distance = distance[in_range]
    ra_index, sin_dec_index = footprint_index(ra_inside, dec_inside)
    in_footprint = footprint[ra_index, sin_dec_index]
    points = equatorial_to_cartesian(ra_inside[in_footprint], dec_inside[in_footprint], distance[in_footprint])

    # Smoothing length: about the mean distance between galaxies, so most cells see several of them.
    cell = tier["cellSize"]
    lower = points.min(axis=0) - 3 * cell
    upper = points.max(axis=0) + 3 * cell
    shape = np.ceil((upper - lower) / cell).astype(int)

    # Fraction of each cell inside the footprint and distance range, from SUBSAMPLES_PER_AXIS³ points per cell.
    offsets = (np.arange(SUBSAMPLES_PER_AXIS) + 0.5) / SUBSAMPLES_PER_AXIS
    coverage = np.zeros(shape, dtype=np.float32)
    cell_distance = np.zeros(shape, dtype=np.float32)
    grid_x, grid_y, grid_z = np.meshgrid(*(np.arange(n) for n in shape), indexing="ij")
    for offset_x in offsets:
        for offset_y in offsets:
            for offset_z in offsets:
                sample = np.stack([lower[0] + (grid_x + offset_x) * cell, lower[1] + (grid_y + offset_y) * cell,
                                   lower[2] + (grid_z + offset_z) * cell], axis=-1)
                sample_ra, sample_dec, sample_distance = cartesian_to_equatorial(sample)
                sample_ra_index, sample_sin_dec_index = footprint_index(sample_ra, sample_dec)
                inside = (footprint[sample_ra_index, sample_sin_dec_index]
                          & (sample_distance > MINIMUM_DISTANCE_H_INVERSE_MPC) & (sample_distance < maximum_distance))
                coverage += inside
                cell_distance += sample_distance
    coverage /= SUBSAMPLES_PER_AXIS ** 3
    cell_distance /= SUBSAMPLES_PER_AXIS ** 3

    # Mean density as a function of distance, from shells.
    survey_volume = coverage.sum() * cell ** 3
    mean_density = len(points) / survey_volume
    mean_separation = mean_density ** (-1 / 3)
    smoothing = max(2.0 * cell, mean_separation)
    shell_edges = np.arange(MINIMUM_DISTANCE_H_INVERSE_MPC, maximum_distance + RADIAL_SHELL_WIDTH_H_INVERSE_MPC, RADIAL_SHELL_WIDTH_H_INVERSE_MPC)
    point_distance = np.linalg.norm(points, axis=1)
    shell_counts, _ = np.histogram(point_distance, bins=shell_edges)
    shell_volumes, _ = np.histogram(cell_distance.ravel(), bins=shell_edges, weights=coverage.ravel() * cell ** 3)
    shell_density = np.where(shell_volumes > 0, shell_counts / np.maximum(shell_volumes, 1e-9), mean_density)
    # Light smoothing across neighbouring shells so n̄(d) follows trends, not individual structures.
    shell_density = np.convolve(np.pad(shell_density, 1, mode="edge"), np.ones(3) / 3, mode="valid")
    shell_centres = (shell_edges[:-1] + shell_edges[1:]) / 2
    expected_density = np.interp(cell_distance, shell_centres, shell_density)

    counts = np.zeros(shape, dtype=np.float32)
    cell_index = np.floor((points - lower) / cell).astype(int)
    np.add.at(counts, tuple(cell_index.T), 1)
    expected = expected_density * coverage * cell ** 3

    sigma_cells = smoothing / cell
    smoothed_counts = gaussian_filter(counts, sigma_cells, mode="constant")
    smoothed_expected = gaussian_filter(expected, sigma_cells, mode="constant")
    smoothed_coverage = gaussian_filter(coverage, sigma_cells, mode="constant")
    usable = (smoothed_coverage > MINIMUM_COVERAGE) & (coverage > 0.5)
    density_ratio = np.where(usable, smoothed_counts / np.maximum(smoothed_expected, 1e-12), np.nan)
    delta = density_ratio - 1

    return {
        "tier": tier, "delta": delta, "usable": usable, "lower": lower, "shape": shape, "smoothing": smoothing,
        "galaxies": len(points), "absoluteLimit": absolute_limit, "meanSeparation": mean_separation,
        "maximumDistance": maximum_distance,
    }


# ===== Encoding =====

def encode(delta):
    ratio = np.clip(1 + delta, DENSITY_MINIMUM, DENSITY_MAXIMUM)
    scaled = (np.log(ratio) - math.log(DENSITY_MINIMUM)) / (math.log(DENSITY_MAXIMUM) - math.log(DENSITY_MINIMUM))
    values = 1 + np.round(scaled * 254)
    return np.where(np.isnan(delta), 0, values).astype(np.uint8)


def decode(value):
    scaled = (value - 1) / 254
    return math.exp(math.log(DENSITY_MINIMUM) + scaled * (math.log(DENSITY_MAXIMUM) - math.log(DENSITY_MINIMUM))) - 1


def delta_at(result, ra_degrees, dec_degrees, cz):
    distance = distance_h_inverse_mpc(cz / SPEED_OF_LIGHT_KM_S)
    point = equatorial_to_cartesian(np.array(ra_degrees), np.array(dec_degrees), np.array(distance))
    index = tuple(np.floor((point - result["lower"]) / result["tier"]["cellSize"]).astype(int))
    return float(result["delta"][index])


# ===== Main =====

def main():
    ra, dec, redshift, magnitude = read_sdss()
    footprint = build_footprint(ra, dec)
    print(f"footprint: {footprint.sum()} cells of ~1 deg² ({footprint.sum() * FOOTPRINT_RA_STEP_DEGREES * math.degrees(FOOTPRINT_SIN_DEC_STEP):.0f} deg²)")

    voids_text = (DATA_FOLDER / "published-voids.js").read_text()
    bootes = json.loads(voids_text[voids_text.index("["):voids_text.rindex("]") + 1])[0]

    tiers_output = []
    for tier in TIERS:
        result = build_tier(tier, ra, dec, redshift, magnitude, footprint)
        delta, usable = result["delta"], result["usable"]
        values = encode(delta)
        bootes_delta = delta_at(result, bootes["raDegrees"], bootes["decDegrees"], bootes["czKmPerS"])
        checks = {
            "meanDelta": float(np.nanmean(delta)),
            "volumeFractionBelowMinus0p5": float(np.mean(delta[usable] < -0.5)),
            "volumeFractionBelowMinus0p7": float(np.mean(delta[usable] < -0.7)),
            "bootesCentreDelta": bootes_delta,
        }
        print(f"[{tier['key']}] {result['galaxies']:,} galaxies, M_r < {result['absoluteLimit']:.2f}, "
              f"mean separation {result['meanSeparation']:.1f} h⁻¹Mpc, smoothing σ = {result['smoothing']:.1f} h⁻¹Mpc, "
              f"grid {tuple(result['shape'])}, usable cells {usable.sum():,}")
        print(f"   mean δ {checks['meanDelta']:+.3f}; volume with δ < −0.5: {checks['volumeFractionBelowMinus0p5']:.1%}, "
              f"δ < −0.7: {checks['volumeFractionBelowMinus0p7']:.1%}; δ at Boötes centre: {bootes_delta:+.2f}")
        tiers_output.append({
            "key": tier["key"], "label": tier["label"], "maximumRedshift": tier["maximumRedshift"],
            "cellSizeHInverseMpc": tier["cellSize"], "smoothingHInverseMpc": round(float(result["smoothing"]), 2),
            "originHInverseMpc": [round(float(value), 3) for value in result["lower"]],
            "shape": [int(n) for n in result["shape"]],
            "galaxies": int(result["galaxies"]), "absoluteMagnitudeLimit": round(float(result["absoluteLimit"]), 3),
            "checks": {key: round(value, 4) for key, value in checks.items()},
            # C order (the last axis, z, varies fastest): index = (i * ny + j) * nz + k.
            "base64": base64.b64encode(values.tobytes(order="C")).decode("ascii"),
        })

    metadata = {
        "encoding": {"densityMinimum": DENSITY_MINIMUM, "densityMaximum": DENSITY_MAXIMUM,
                     # Known byte ↔ δ pairs, so the page's decoder can be self-tested against this script.
                     "checkValues": [{"byte": int(byte), "delta": round(decode(byte), 6)} for byte in (1, 64, 128, 200, 255)]},
        "frame": "equatorial Cartesian, h^-1 Mpc: x toward RA 0h, y toward RA 6h, z toward the north celestial pole",
        "order": "C order: index = (i * ny + j) * nz + k, cell (i, j, k) spans origin + [i, i+1] × cellSize, …",
        "tiers": tiers_output,
    }
    header = ("// SDSS galaxy density contrast δ on 3D grids, built by data/build_density_field.py (see it for the method).\n"
              "// Data: SDSS DR17 main galaxy sample, volume-limited. Do not edit by hand.\n")
    OUTPUT_FILE.write_text(header + "const DENSITY_FIELD = " + json.dumps(metadata, separators=(",", ":")) + ";\n")
    print(f"wrote {OUTPUT_FILE} ({OUTPUT_FILE.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
