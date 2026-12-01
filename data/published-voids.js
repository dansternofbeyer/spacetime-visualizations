// Voids as published in the literature, built by data/build_published_voids.py (see it for sources and
// assumptions). Radii in h^-1 Mpc so they rescale with the map's H0. Do not edit by hand.
const PUBLISHED_VOIDS = [
 {
  "name": "Boötes Void",
  "raDegrees": 222.946,
  "decDegrees": 45.796,
  "czKmPerS": 15500,
  "radiusHInverseMpc": 31.0,
  "shape": "roughly spherical",
  "reference": "Kirshner, Oemler, Schechter & Shectman (1987), ApJ 314, 493",
  "notes": "Centre published as 14h50m, +46° (taken as B1950, converted to ICRS); v = 15,500 km/s; radius 62 Mpc, taken as H0 = 50, i.e. 31 h⁻¹ Mpc (Thompson & Gregory 2011 quote ~34 h⁻¹ Mpc)."
 }
];
