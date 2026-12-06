# /// script
# dependencies = ["numpy"]
# ///
"""check_bootes_split.py — how the published VoidFinder catalog (Douglass et al. 2023) divides Kirshner et al.'s
(1987) Boötes Void sphere among its voids, and how empty that sphere is in our density field.
Run: uv run data/check_bootes_split.py  (needs data/raw/douglass2023, which is not in git).
Result (2026-12-06): 97% of Kirshner's sphere lies in published voids, split #13 34%, #9 20%, #120 18%,
#203 11%; 77% of void #13 lies inside the sphere; centres 16.5 h^-1 Mpc apart; the sphere's mean δ is −0.59."""
import json, math, base64, numpy as np
from pathlib import Path
data = Path("/Users/garyschmid/Desktop/Claude Work/Spacetime Visualizations/data")
raw = data / "raw/douglass2023"
maximal = np.loadtxt(raw / "VoidFinder-nsa_v1_0_1_Planck2018_comoving_maximal.txt")
holes = np.loadtxt(raw / "VoidFinder-nsa_v1_0_1_Planck2018_comoving_holes.txt")
# Kirshner centre, h^-1 Mpc (Planck18 flat LCDM, h-independent comoving distance in h^-1 Mpc)
om = 0.30966 + 0.0014; ol = 1 - om
z = 15500 / 299792.458
zs = np.linspace(0, z, 20001); E = np.sqrt(om * (1 + zs) ** 3 + ol)
D = 2997.92458 * np.trapezoid(1 / E, zs)
ra, dec = math.radians(222.946), math.radians(45.796)
K = np.array([D * math.cos(dec) * math.cos(ra), D * math.cos(dec) * math.sin(ra), D * math.sin(dec)])
R = 31.0
print("Kirshner centre", K.round(1), "distance", round(D, 1), "h^-1 Mpc")
rng = np.random.default_rng(1)
pts = rng.normal(size=(200000, 3)); pts /= np.linalg.norm(pts, axis=1)[:, None]
pts = K + pts * (R * rng.random(200000) ** (1 / 3))[:, None]
# which void holes contain each point
near = np.linalg.norm(holes[:, :3] - K, axis=1) < R + holes[:, 3]
H = holes[near]
owner = np.full(len(pts), -1)
for h in H:
    inside = np.sum((pts - h[:3]) ** 2, axis=1) < h[3] ** 2
    owner[inside & (owner < 0)] = int(h[4])
ids, counts = np.unique(owner, return_counts=True)
print("share of Kirshner sphere in each published void:")
for i, c in sorted(zip(ids, counts), key=lambda x: -x[1]):
    if i < 0: print(f"  in no void: {c/len(pts):.0%}"); continue
    m = maximal[maximal[:, 4] == i][0]
    print(f"  void #{i}: {c/len(pts):.0%}  maximal R {m[3]:.1f}, Reff {m[9]:.1f}, centre {np.linalg.norm(m[:3]-K):.1f} from Kirshner centre, edge flag {int(m[5])}")
# void 13 total volume and share inside Kirshner sphere
v = holes[holes[:, 4] == 13]
lo, hi = v[:, :3].min(0) - v[:, 3].max(), v[:, :3].max(0) + v[:, 3].max()
s = lo + (hi - lo) * rng.random((400000, 3))
inv = np.zeros(len(s), bool)
for h in v: inv |= np.sum((s - h[:3]) ** 2, axis=1) < h[3] ** 2
vol = inv.mean() * np.prod(hi - lo)
inK = np.linalg.norm(s[inv] - K, axis=1) < R
print(f"void #13: {len(v)} holes, volume {vol:.0f} (h^-1 Mpc)^3 -> Reff {(3*vol/4/math.pi)**(1/3):.1f}; {inK.mean():.0%} of it lies inside Kirshner's sphere")
print("void #13 extent along each axis:", (s[inv].max(0) - s[inv].min(0)).round(0))
# density field: delta < -0.7 inside Kirshner sphere
t = (data / "density-field.js").read_text(); j = json.loads(t[t.index("{"):t.rindex("}") + 1])
tier = j["tiers"][0]; b = np.frombuffer(base64.b64decode(tier["base64"]), np.uint8).reshape(tier["shape"])
dmin, dmax = j["encoding"]["densityMinimum"], j["encoding"]["densityMaximum"]
def delta_of(byte):  # match PhysicsCore.densityContrastFromByte: log spacing between min and max of 1+delta
    return np.exp(np.log(dmin) + (byte - 1) / 254 * (np.log(dmax) - np.log(dmin))) - 1
print("check decode byte 128 ->", round(float(delta_of(128)), 4), "(expected -0.6)")
o, c = np.array(tier["originHInverseMpc"]), tier["cellSizeHInverseMpc"]
g = ((pts - o) / c - 0.0).astype(int)
bytes_ = b[g[:, 0], g[:, 1], g[:, 2]]
d = np.where(bytes_ > 0, delta_of(bytes_.astype(float)), np.nan)
print(f"Kirshner sphere: mean delta {np.nanmean(d):.2f}; {np.mean(d < -0.7):.0%} of it has delta < -0.7")
inside13 = np.isin(owner, [13])
print(f"inside void #13 part of Kirshner sphere: mean delta {np.nanmean(d[inside13]):.2f}; outside any void: {np.nanmean(d[owner<0]):.2f}")
