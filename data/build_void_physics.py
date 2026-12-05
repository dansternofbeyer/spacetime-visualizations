# /// script
# requires-python = ">=3.11"
# dependencies = ["astropy==7.2.0", "numpy>=1.26", "scipy>=1.13"]
# ///
"""
Builds data/void-physics.js: the physics behind the map's experimental "bubble" views of cosmic voids.

1. Void outflow (established physics). In linear perturbation theory the peculiar velocity field follows
   from the density contrast (Peebles 1980, The Large-Scale Structure of the Universe, §14):
       ∇·v = −a H f δ_m,   so in Fourier space   v(k) = i a H f δ_m(k) k / k².
   Galaxies trace matter with a bias b (δ_g = b δ_m), so with β = f / b:  v(k) = i H β δ_g(k) k / k².
   With distances in h⁻¹ Mpc, H₀ = 100 h km/s/Mpc gives v directly in km/s. The field is computed per unit β
   from the detailed SDSS density grid (data/build_density_field.py); the page multiplies by β = f / b.
   Check: for each void, the outflow measured at its effective radius is compared with the spherical
   linear-theory prediction v_r(R) = −(1/3) H β R Δ(<R), Δ being the mean density contrast inside R.

1b. Gravitational potential and clock rates (established physics, weak-field cosmological perturbation theory).
   In the Newtonian gauge, ds² = −(1 + 2Φ/c²) c² dt² + a²(1 − 2Φ/c²) dx², and Poisson's equation at a ≈ 1 reads
       ∇²Φ = (3/2) Ω_m H₀² δ_m,   so   Φ(k) = −(3/2) Ω_m H₀² δ_m(k) / k².
   A clock moving with peculiar velocity v ticks at dτ/dt ≈ 1 + Φ/c² − v²/(2c²) relative to cosmic time t (the time of
   an observer at rest in a region of mean density, Φ = 0). In voids Φ > 0, so clocks there run slightly fast.
   Stored per galaxy-tracer δ_g (Φ_g); the page divides by the bias b. The zero point is the mean over the padded
   FFT box (δ is 0 outside the survey there), i.e. the cosmic mean, to the accuracy the survey volume allows.
   Check: the finite-difference Laplacian of the computed Φ against (3/2) Ω_m H₀² δ_g in the survey interior.

2. Foam tests (comparisons, not established void physics). Treating voids as the cells of a foam whose walls
   are the bisector planes between void centres (the Voronoi tessellation of maximal-sphere centres), measure:
     - the angles at which walls meet along their shared edges (Plateau: three films at 120°),
     - the angles between edges meeting at a vertex (Plateau: four borders at arccos(−1/3) ≈ 109.47°),
     - faces per cell and the spread of cell volumes,
   and compare with: random (Poisson) points, Kelvin's foam (Voronoi of the BCC lattice: 14 faces per cell)
   and the Weaire–Phelan foam (Voronoi of the A15 lattice: 13.5 faces per cell on average). Mean faces per
   cell for Poisson points is 48π²/35 + 2 ≈ 15.54 (Meijering 1953); the script checks it reproduces these.
   Real soap foams obey Plateau's laws exactly because their films are curved to balance tension; flat-walled
   tessellations only approximate them, so the comparison is about the spread of angles around 120°/109.47°
   (the mean dihedral angle is 120° for any tessellation where three faces meet at each edge).

Run from the project root (after data/build_voidfinder.py):
    uv run data/build_void_physics.py
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from astropy.cosmology import Planck18
from scipy import fft
from scipy.ndimage import map_coordinates
from scipy.spatial import ConvexHull, Voronoi

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_density_field import TIERS, build_footprint, build_tier, distance_h_inverse_mpc, read_sdss  # noqa: E402
from build_voidfinder import inside_survey  # noqa: E402

# ===== Paths and settings =====

DATA_FOLDER = Path(__file__).resolve().parent
OUTPUT_FILE = DATA_FOLDER / "void-physics.js"
HUBBLE_KM_S_PER_H_INVERSE_MPC = 100.0
VELOCITY_STEP_KM_S = 6.0                  # int8 storage step (±762 km/s per unit β)
VELOCITY_DOWNSAMPLE = 2                   # 4 → 8 h⁻¹ Mpc cells for the page
SPEED_OF_LIGHT_KM_S = 299792.458
POTENTIAL_STEP = 1e-8                     # int16 storage step for Φ/c² (±3.3e-4)
SPHERE_DIRECTIONS = 200
RANDOM_SEED = 2
POISSON_REALIZATIONS = 5
LATTICE_CELLS = 7                         # lattice copies per side for Kelvin / Weaire–Phelan
INTERIOR_SPACINGS = 2.0                   # generators this many mean spacings inside the survey count as interior
DIHEDRAL_BINS = np.arange(40, 182, 2)     # degrees
VERTEX_BINS = np.arange(40, 182, 2)
PLATEAU_DIHEDRAL = 120.0
PLATEAU_VERTEX = math.degrees(math.acos(-1 / 3))


# ===== Part 1: linear-theory velocity field =====

def velocity_field_per_unit_beta(delta, cell):
    """v = i H δ k / k² (per unit β), on a grid padded ×2 so the FFT's periodic copies don't interfere."""
    shape = np.array(delta.shape)
    padded = [fft.next_fast_len(int(2 * n)) for n in shape]
    delta_k = fft.rfftn(delta, s=padded, workers=-1)
    kx = 2 * np.pi * fft.fftfreq(padded[0], d=cell)[:, None, None]
    ky = 2 * np.pi * fft.fftfreq(padded[1], d=cell)[None, :, None]
    kz = 2 * np.pi * fft.rfftfreq(padded[2], d=cell)[None, None, :]
    k_squared = kx ** 2 + ky ** 2 + kz ** 2
    k_squared[0, 0, 0] = 1.0
    common = 1j * HUBBLE_KM_S_PER_H_INVERSE_MPC * delta_k / k_squared
    common[0, 0, 0] = 0
    components = []
    for k_axis in (kx, ky, kz):
        component = fft.irfftn(common * k_axis, s=padded, workers=-1)[:shape[0], :shape[1], :shape[2]]
        components.append(component.astype(np.float32))
    return components


def potential_over_c_squared(delta, cell, omega_matter):
    """Φ/c² from Poisson's equation, Φ(k) = −(3/2) Ω_m H₀² δ(k)/k², on the same ×2-padded grid as the velocities."""
    shape = np.array(delta.shape)
    padded = [fft.next_fast_len(int(2 * n)) for n in shape]
    delta_k = fft.rfftn(delta, s=padded, workers=-1)
    kx = 2 * np.pi * fft.fftfreq(padded[0], d=cell)[:, None, None]
    ky = 2 * np.pi * fft.fftfreq(padded[1], d=cell)[None, :, None]
    kz = 2 * np.pi * fft.rfftfreq(padded[2], d=cell)[None, None, :]
    k_squared = kx ** 2 + ky ** 2 + kz ** 2
    k_squared[0, 0, 0] = 1.0
    potential_k = -1.5 * omega_matter * HUBBLE_KM_S_PER_H_INVERSE_MPC ** 2 * delta_k / k_squared
    potential_k[0, 0, 0] = 0
    potential = fft.irfftn(potential_k, s=padded, workers=-1)[:shape[0], :shape[1], :shape[2]]
    return (potential / SPEED_OF_LIGHT_KM_S ** 2).astype(np.float64)


def poisson_check(potential, delta, usable, cell, omega_matter):
    """Slope and correlation of the finite-difference ∇²(Φ/c²) against (3/2) Ω_m H₀² δ / c², inside the survey."""
    laplacian = np.zeros_like(potential)
    for axis in range(3):
        laplacian += (np.roll(potential, 1, axis) + np.roll(potential, -1, axis) - 2 * potential) / cell ** 2
    expected = 1.5 * omega_matter * HUBBLE_KM_S_PER_H_INVERSE_MPC ** 2 * delta / SPEED_OF_LIGHT_KM_S ** 2
    interior = usable.copy()
    for axis in range(3):
        interior &= np.roll(usable, 1, axis) & np.roll(usable, -1, axis)
    measured, predicted = laplacian[interior], expected[interior]
    slope = float(np.sum(measured * predicted) / np.sum(predicted ** 2))
    return slope, float(np.corrcoef(measured, predicted)[0, 1])


def growth_rate(redshift):
    """f ≈ Ω_m(z)^0.55 (Linder 2005), with Astropy's Planck 2018 Ω_m(z)."""
    return float(Planck18.Om(redshift) ** 0.55)


def fibonacci_directions(count):
    index = np.arange(count) + 0.5
    polar = np.arccos(1 - 2 * index / count)
    azimuth = np.pi * (1 + 5 ** 0.5) * index
    return np.column_stack([np.cos(azimuth) * np.sin(polar), np.sin(azimuth) * np.sin(polar), np.cos(polar)])


def sample_grid(grid, points, lower, cell):
    coordinates = ((points - lower) / cell - 0.5).T
    return map_coordinates(grid, coordinates, order=1, mode="constant", cval=np.nan)


def void_outflows(void_block, velocity, usable, delta, lower, cell):
    """Mean outward velocity on each void's effective sphere, and the linear-theory prediction from Δ(<R)."""
    centres = np.column_stack([void_block["maximal"][axis] for axis in ("x", "y", "z")])
    radii = np.array(void_block["maximal"]["effectiveRadius"])
    directions = fibonacci_directions(SPHERE_DIRECTIONS)
    usable_float = usable.astype(np.float32)
    delta_filled = np.where(usable, delta, np.nan).astype(np.float32)
    measured, predicted = [], []
    for centre, radius in zip(centres, radii):
        surface = centre + radius * directions
        inside = sample_grid(usable_float, surface, lower, cell) > 0.5
        if inside.mean() < 0.5:
            measured.append(np.nan)
            predicted.append(np.nan)
            continue
        radial = sum(sample_grid(component, surface, lower, cell) * directions[:, axis] for axis, component in enumerate(velocity))
        measured.append(float(np.nanmean(radial[inside])))
        # Mean δ inside the sphere from random points (volume-weighted).
        random = np.random.default_rng(len(measured))
        offsets = random.normal(size=(600, 3))
        offsets *= (radius * random.uniform(size=600) ** (1 / 3) / np.linalg.norm(offsets, axis=1))[:, None]
        values = sample_grid(delta_filled, centre + offsets, lower, cell)
        predicted.append(float(-HUBBLE_KM_S_PER_H_INVERSE_MPC * radius * np.nanmean(values) / 3))
    return np.array(measured), np.array(predicted)


# ===== Part 2: foam statistics from a Voronoi tessellation =====

def voronoi_foam_statistics(points, interior, spacing):
    """Dihedral angles at edges, edge angles at vertices, faces per cell and cell volumes, for interior cells only."""
    voronoi = Voronoi(points)
    tolerance = 1e-6 * spacing
    # Merge Voronoi vertices that coincide (lattices are degenerate: Qhull splits them).
    keys = np.round(voronoi.vertices / tolerance).astype(np.int64)
    _, merged_index, merged_inverse = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    merged_inverse = merged_inverse.ravel()
    vertices = voronoi.vertices[merged_index]

    faces = []          # (cell a, cell b, [vertex indices])
    for (cell_a, cell_b), ridge in zip(voronoi.ridge_points, voronoi.ridge_vertices):
        if -1 in ridge:
            continue
        polygon = [int(merged_inverse[index]) for index in ridge]
        cleaned = [vertex for position, vertex in enumerate(polygon) if vertex != polygon[position - 1]]
        cleaned = list(dict.fromkeys(cleaned))
        if len(cleaned) < 3:
            continue
        corners = vertices[cleaned]
        area_vector = sum(np.cross(corners[i], corners[(i + 1) % len(corners)]) for i in range(len(corners)))
        if np.linalg.norm(area_vector) / 2 < (1e-4 * spacing) ** 2:
            continue
        faces.append((int(cell_a), int(cell_b), cleaned))

    faces_per_cell = {}
    for cell_a, cell_b, _ in faces:
        faces_per_cell[cell_a] = faces_per_cell.get(cell_a, 0) + 1
        faces_per_cell[cell_b] = faces_per_cell.get(cell_b, 0) + 1

    edges = {}
    for face_index, (_, _, polygon) in enumerate(faces):
        for position in range(len(polygon)):
            a, b = polygon[position], polygon[(position + 1) % len(polygon)]
            edges.setdefault((min(a, b), max(a, b)), []).append(face_index)

    dihedral_angles = []
    edge_directions_at_vertex = {}
    for (a, b), face_indices in edges.items():
        cells = {cell for face_index in face_indices for cell in faces[face_index][:2]}
        if len(face_indices) != 3 or not all(interior[cell] for cell in cells):
            continue
        direction = vertices[b] - vertices[a]
        length = np.linalg.norm(direction)
        if length < 1e-4 * spacing:
            continue
        direction /= length
        midpoint = (vertices[a] + vertices[b]) / 2
        in_plane = []
        for face_index in face_indices:
            centroid = vertices[faces[face_index][2]].mean(axis=0)
            towards_face = centroid - midpoint
            towards_face -= np.dot(towards_face, direction) * direction
            in_plane.append(towards_face / np.linalg.norm(towards_face))
        basis_u = in_plane[0]
        basis_w = np.cross(direction, basis_u)
        angles = sorted(math.atan2(np.dot(vector, basis_w), np.dot(vector, basis_u)) % (2 * math.pi) for vector in in_plane)
        gaps = [angles[1] - angles[0], angles[2] - angles[1], 2 * math.pi - (angles[2] - angles[0])]
        dihedral_angles += [math.degrees(gap) for gap in gaps]
        edge_directions_at_vertex.setdefault(a, []).append(direction)
        edge_directions_at_vertex.setdefault(b, []).append(-direction)

    vertex_angles = []
    for directions in edge_directions_at_vertex.values():
        if len(directions) != 4:
            continue
        for i in range(4):
            for j in range(i + 1, 4):
                vertex_angles.append(math.degrees(math.acos(np.clip(np.dot(directions[i], directions[j]), -1, 1))))

    interior_cells = [cell for cell in range(len(points)) if interior[cell]]
    volumes = []
    for cell in interior_cells:
        region = voronoi.regions[voronoi.point_region[cell]]
        if -1 in region or len(region) < 4:
            continue
        corners = np.unique(vertices[[merged_inverse[index] for index in region]], axis=0)
        volumes.append(ConvexHull(corners).volume)
    volumes = np.array(volumes)
    face_counts = np.array([faces_per_cell.get(cell, 0) for cell in interior_cells])

    dihedral_angles = np.array(dihedral_angles)
    vertex_angles = np.array(vertex_angles)
    return {
        "cells": int(len(interior_cells)),
        "meanFacesPerCell": float(face_counts.mean()),
        "cellVolumeSpread": float(volumes.std() / volumes.mean()),
        "dihedralMean": float(dihedral_angles.mean()),
        "dihedralRmsFrom120": float(np.sqrt(np.mean((dihedral_angles - PLATEAU_DIHEDRAL) ** 2))),
        "vertexAngleMean": float(vertex_angles.mean()) if len(vertex_angles) else None,
        "vertexRmsFrom109": float(np.sqrt(np.mean((vertex_angles - PLATEAU_VERTEX) ** 2))) if len(vertex_angles) else None,
        "dihedralHistogram": np.histogram(dihedral_angles, bins=DIHEDRAL_BINS, density=True)[0].round(5).tolist(),
        "vertexHistogram": np.histogram(vertex_angles, bins=VERTEX_BINS, density=True)[0].round(5).tolist(),
        "dihedralCount": int(len(dihedral_angles)),
        "vertexCount": int(len(vertex_angles)),
    }


def combine_statistics(results):
    """Averages several realizations (Poisson): means of scalars, mean histograms."""
    combined = {}
    for key in results[0]:
        values = [result[key] for result in results]
        if isinstance(values[0], list):
            combined[key] = np.mean(values, axis=0).round(5).tolist()
        else:
            combined[key] = float(np.mean(values)) if key not in ("cells", "dihedralCount", "vertexCount") else int(np.sum(values))
    return combined


def lattice_points(kind):
    if kind == "bcc":
        basis = np.array([[0, 0, 0], [0.5, 0.5, 0.5]])
    else:   # A15 (Cr3Si / β-W): the Weaire–Phelan foam is the Voronoi tessellation of these points
        basis = np.array([[0, 0, 0], [0.5, 0.5, 0.5],
                          [0.25, 0, 0.5], [0.75, 0, 0.5], [0.5, 0.25, 0], [0.5, 0.75, 0], [0, 0.5, 0.25], [0, 0.5, 0.75]])
    cells = np.array([[i, j, k] for i in range(LATTICE_CELLS) for j in range(LATTICE_CELLS) for k in range(LATTICE_CELLS)])
    points = (cells[:, None, :] + basis[None, :, :]).reshape(-1, 3)
    centre = LATTICE_CELLS / 2
    interior = np.all(np.abs(points - centre) < centre - 2, axis=1)
    spacing = (1 / len(basis)) ** (1 / 3)
    return points, interior, spacing


def survey_interior(points, spacing, footprint, maximum_distance):
    directions = fibonacci_directions(26)
    interior = np.array([
        bool(np.all(inside_survey(point + INTERIOR_SPACINGS * spacing * np.vstack([[0, 0, 0], directions]), footprint, maximum_distance)))
        for point in points])
    return interior


# ===== Main =====

def main():
    random = np.random.default_rng(RANDOM_SEED)
    ra, dec, redshift, magnitude = read_sdss()
    footprint = build_footprint(ra, dec)
    tier = TIERS[0]
    maximum_distance = distance_h_inverse_mpc(tier["maximumRedshift"])
    density = build_tier(tier, ra, dec, redshift, magnitude, footprint)
    delta = np.where(density["usable"], density["delta"], 0.0)
    lower, cell, usable = density["lower"], tier["cellSize"], density["usable"]

    # ----- velocity field -----
    velocity = velocity_field_per_unit_beta(delta, cell)
    speed = np.sqrt(sum(component ** 2 for component in velocity))
    print(f"velocity per unit β: rms {np.sqrt(np.mean(speed[usable] ** 2)):.0f} km/s, max {speed[usable].max():.0f} km/s")

    voids_text = (DATA_FOLDER / "voids.js").read_text()
    catalogs = json.loads(voids_text[voids_text.index("{"):voids_text.rindex("}") + 1])
    outflow = {}
    for key in ("ours", "published"):
        measured, predicted = void_outflows(catalogs[key], velocity, usable, delta, lower, cell)
        valid = np.isfinite(measured) & np.isfinite(predicted)
        slope = float(np.sum(measured[valid] * predicted[valid]) / np.sum(predicted[valid] ** 2))
        correlation = float(np.corrcoef(measured[valid], predicted[valid])[0, 1])
        print(f"[{key}] outflow per unit β: median {np.nanmedian(measured):.0f} km/s; vs spherical prediction: slope {slope:.2f}, r = {correlation:.2f} ({valid.sum()} voids)")
        outflow[key] = {"perUnitBeta": [None if not np.isfinite(value) else round(float(value), 1) for value in measured],
                        "sphericalPrediction": [None if not np.isfinite(value) else round(float(value), 1) for value in predicted],
                        "slope": round(slope, 3), "correlation": round(correlation, 3), "voidsMeasured": int(valid.sum())}

    # ----- gravitational potential -----
    omega_matter = float(Planck18.Om0)
    potential = potential_over_c_squared(delta, cell, omega_matter)
    slope, correlation = poisson_check(potential, delta, usable, cell, omega_matter)
    print(f"Φ/c² per unit 1/b: range {potential[usable].min():.2e} .. {potential[usable].max():.2e}; "
          f"Poisson check: slope {slope:.3f}, r = {correlation:.4f}")

    # Downsample for the page and pack as int8 (−128 = outside the survey).
    factor = VELOCITY_DOWNSAMPLE
    trimmed = [n - n % factor for n in usable.shape]
    def block_mean(array):
        cut = array[:trimmed[0], :trimmed[1], :trimmed[2]]
        return cut.reshape(trimmed[0] // factor, factor, trimmed[1] // factor, factor, trimmed[2] // factor, factor).mean(axis=(1, 3, 5))
    coarse_usable = block_mean(usable.astype(np.float32)) >= 0.5
    packed = []
    for component in velocity:
        quantized = np.clip(np.round(block_mean(component) / VELOCITY_STEP_KM_S), -127, 127).astype(np.int8)
        quantized[~coarse_usable] = -128
        packed.append(quantized)
    velocity_bytes = np.stack(packed, axis=-1).tobytes(order="C")
    import base64
    potential_packed = np.clip(np.round(block_mean(potential) / POTENTIAL_STEP), -32767, 32767).astype("<i2")
    potential_packed[~coarse_usable] = -32768
    potential_output = {
        "cellSizeHInverseMpc": cell * factor,
        "originHInverseMpc": [round(float(value), 3) for value in lower],
        "shape": [int(n // factor) for n in trimmed],
        "step": POTENTIAL_STEP,
        "omegaMatter": round(omega_matter, 5),
        "order": "C order over (i, j, k), int16 Φ_g/c² in units of step (per unit 1/b); −32768 = outside",
        "poissonCheck": {"slope": round(slope, 4), "correlation": round(correlation, 4)},
        "base64": base64.b64encode(potential_packed.tobytes(order="C")).decode("ascii"),
    }
    sample_redshift = 0.08
    velocity_output = {
        "cellSizeHInverseMpc": cell * factor,
        "originHInverseMpc": [round(float(value), 3) for value in lower],
        "shape": [int(n // factor) for n in trimmed],
        "stepKmPerS": VELOCITY_STEP_KM_S,
        "order": "C order over (i, j, k), three int8 components (vx, vy, vz) per cell, equatorial axes; −128 = outside",
        "growthRateAtMedianRedshift": round(growth_rate(sample_redshift), 4),
        "medianRedshift": sample_redshift,
        "base64": base64.b64encode(velocity_bytes).decode("ascii"),
    }

    # ----- foam tests -----
    survey_volume = float(usable.sum() * cell ** 3)
    foam = {}
    for key in ("ours", "published"):
        centres = np.column_stack([catalogs[key]["maximal"][axis] for axis in ("x", "y", "z")])
        spacing = (survey_volume / len(centres)) ** (1 / 3)
        interior = survey_interior(centres, spacing, footprint, maximum_distance)
        foam[key] = voronoi_foam_statistics(centres, interior, spacing)
        effective = np.array(catalogs[key]["maximal"]["effectiveRadius"])
        foam[key]["voidVolumeFraction"] = float(np.sum(4 / 3 * np.pi * effective ** 3) / survey_volume)
        foam[key]["meanSpacingHInverseMpc"] = float(spacing)

    # Poisson points in the same survey volume and number.
    count = len(catalogs["ours"]["maximal"]["x"])
    spacing = (survey_volume / count) ** (1 / 3)
    bounds_lower, bounds_upper = lower, lower + np.array(usable.shape) * cell
    poisson_results = []
    for _ in range(POISSON_REALIZATIONS):
        points = []
        while len(points) < count:
            trial = random.uniform(bounds_lower, bounds_upper, size=(count * 4, 3))
            points += list(trial[inside_survey(trial, footprint, maximum_distance)])
        points = np.array(points[:count])
        poisson_results.append(voronoi_foam_statistics(points, survey_interior(points, spacing, footprint, maximum_distance), spacing))
    foam["poisson"] = combine_statistics(poisson_results)

    for kind, label in (("bcc", "kelvin"), ("a15", "weairePhelan")):
        points, interior, spacing = lattice_points(kind)
        foam[label] = voronoi_foam_statistics(points, interior, spacing)

    print("foam tests (faces/cell, volume spread, dihedral rms from 120°, vertex rms from 109.47°):")
    for key, result in foam.items():
        print(f"   {key:13s} {result['meanFacesPerCell']:6.2f}  {result['cellVolumeSpread']:.3f}  "
              f"{result['dihedralRmsFrom120']:6.2f}°  {result['vertexRmsFrom109'] if result['vertexRmsFrom109'] is None else round(result['vertexRmsFrom109'], 2)}°  "
              f"(dihedral mean {result['dihedralMean']:.2f}°, {result['cells']} cells)")

    # Self-checks against exact values: Kelvin 14 faces, Weaire–Phelan 13.5, Poisson ≈ 15.54.
    assert abs(foam["kelvin"]["meanFacesPerCell"] - 14) < 1e-9, foam["kelvin"]["meanFacesPerCell"]
    assert abs(foam["weairePhelan"]["meanFacesPerCell"] - 13.5) < 0.05, foam["weairePhelan"]["meanFacesPerCell"]
    assert abs(foam["poisson"]["meanFacesPerCell"] - (48 * math.pi ** 2 / 35 + 2)) < 0.5, foam["poisson"]["meanFacesPerCell"]
    for result in foam.values():
        assert abs(result["dihedralMean"] - 120) < 1e-6, result["dihedralMean"]

    output = {
        "velocity": velocity_output,
        "potential": potential_output,
        "outflow": outflow,
        "foam": {"bins": {"dihedral": DIHEDRAL_BINS.tolist(), "vertex": VERTEX_BINS.tolist()},
                 "plateau": {"dihedral": PLATEAU_DIHEDRAL, "vertex": round(PLATEAU_VERTEX, 4)},
                 "poissonMeanFacesExact": round(48 * math.pi ** 2 / 35 + 2, 4),
                 "results": foam},
    }
    header = ("// Void outflow velocities (linear theory) and foam tests (Plateau's laws, Kelvin, Weaire–Phelan), built by\n"
              "// data/build_void_physics.py (see it for the method). Do not edit by hand.\n")
    OUTPUT_FILE.write_text(header + "const VOID_PHYSICS = " + json.dumps(output, separators=(",", ":")) + ";\n")
    print(f"wrote {OUTPUT_FILE} ({OUTPUT_FILE.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
