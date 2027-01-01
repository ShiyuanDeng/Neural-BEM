# Fresh synthetic contours

Run from this folder with Python 3 and NumPy. Use a new directory each time. A small development set takes one command.

```sh
python3 make_shapes.py --split dev --count 32 --seed 20261231 --out truth/dev-v1
```

**What you get.** Each CSV contains 512 ordered, counterclockwise, dimensionless `x,y` vertices. Connect the last point to the first. The polygon has centroid (0, 0) and area π. Multiply the vertices by the chosen equivalent-area radius in metres, then apply any desired rotation and translation. The vertex parameter need not be arc length or the angle about the final centroid. Resample as needed for the forward simulator. Keep the original polygon for scoring and check convergence at a finer truth discretization where needed.

**Families.** `smoke`, `dev`, `validation` and `test` cycle through mildly asymmetric smooth outlines, concave stars with 4–6 tips, single narrow indentations, and fine lobes of order 8–11. Use a multiple of four for equal counts. The `shift` split uses rounded rectangles with variable aspect ratio, orientation and corner sharpness. Each curve starts as a positive radial graph. These tests cover simple shapes and cannot establish performance on holes, disconnected targets or arbitrary reentrant curves.

**Reproducibility.** Each geometry uses an independent PCG64 stream keyed by the unsigned 32-bit `seed`, fixed split ID and zero-based index. The default seed is 20261231. Increasing the count preserves all earlier contours for the same split and seed. Repeating a seed with the same split and indices is a replay. Keep the script, NumPy version and original manifest. A new test cohort needs a fresh precommitted seed.

**Manifest.** `manifest.csv` records `shape_id`, `family`, `split`, relative `geometry_file`, seed, index, vertex count, NumPy version and the SHA-256 digest of the geometry file. Use the shape ID as the pairing and resampling unit across methods, transformations, contrasts and noise draws.

**Separation of roles.** These are truth geometries only. The local simulator must supply media, measurements, instrument model and noise. Keep the truth directory and identifiers away from the policy and inverse fit. Do not supply the true centre, size, family or harmonics through initialization or stopping logic. Hide geometry-specific keys behind opaque case IDs. Vary position and size independently where they are unknown. Freeze designs before any held-out measurements or results are exposed.
