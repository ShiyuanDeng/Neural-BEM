"""Build truth contours for a paired experiment. Requires Python 3 and NumPy."""
import argparse
import csv
import hashlib
from pathlib import Path
import numpy as np

SPLIT_ID = {"smoke": 1, "dev": 2, "validation": 3, "test": 4, "shift": 5}
FAMILIES = ("smooth", "concave_star", "narrow_notch", "fine_lobes")
N = 512


def make_shape(split, seed, index):
    rng = np.random.Generator(np.random.PCG64([seed, SPLIT_ID[split], index]))
    family = "rounded_box" if split == "shift" else FAMILIES[index % len(FAMILIES)]
    t = 2 * np.pi * np.arange(N) / N
    u, v, w = rng.uniform(0, 2 * np.pi, 3)
    a = t - u
    if family == "smooth":
        r = 1 + rng.uniform(.065, .10)*np.cos(2*a) + rng.uniform(.02, .04)*np.sin(3*a + v)
    elif family == "concave_star":
        m = rng.integers(4, 7)
        r = 1 + rng.uniform(.19, .28)*np.cos(m*a) + rng.uniform(.03, .065)*np.sin(2*a + v)
    elif family == "narrow_notch":
        notch = np.exp((np.cos(a) - 1) / rng.uniform(.12, .24)**2)
        r = 1 - rng.uniform(.33, .46)*notch + .08*np.cos(2*a + v) + .03*np.cos(3*a + w)
    elif family == "fine_lobes":
        m = rng.integers(8, 12)
        r = (1 + rng.uniform(.055, .095)*np.cos(m*a)
             + rng.uniform(.055, .10)*np.cos(2*a + v) + .03*np.sin(3*a + w))
    else:
        p, aspect = rng.uniform(4, 9), rng.uniform(1.1, 1.75)
        r = (abs(np.cos(a)/aspect)**p + abs(np.sin(a))**p)**(-1/p)

    # A positive radial graph sampled in angular order is simple and CCW.
    if not np.all(np.isfinite(r) & (r > 0)):
        raise ValueError("Invalid radial graph")
    xy = np.column_stack((r*np.cos(t), r*np.sin(t)))
    nxt = np.roll(xy, -1, axis=0)
    cross = xy[:, 0]*nxt[:, 1] - xy[:, 1]*nxt[:, 0]
    area = cross.sum()/2
    centroid = ((xy + nxt)*cross[:, None]).sum(axis=0)/(6*area)
    return family, (xy - centroid)*np.sqrt(np.pi/area)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split", required=True, choices=list(SPLIT_ID))
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--seed", type=int, default=20261231)
    p.add_argument("--out", type=Path, required=True, help="New output directory")
    args = p.parse_args()
    if not 1 <= args.count < 2**32 or not 0 <= args.seed < 2**32:
        p.error("count must be positive and seed nonnegative, both below 2**32")
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("shape_id", "family", "split", "geometry_file", "seed",
                         "index", "vertices", "numpy_version", "sha256"))
        for i in range(args.count):
            family, xy = make_shape(args.split, args.seed, i)
            sid = f"{args.split}-{args.seed}-{i:06d}"
            path = args.out / (sid + ".csv")
            np.savetxt(path, xy, delimiter=",", header="x,y", comments="", fmt="%.16g")
            writer.writerow((sid, family, args.split, path.name, args.seed, i, N,
                             np.__version__, hashlib.sha256(path.read_bytes()).hexdigest()))
    print(f"Wrote {args.count} truth contours to {args.out}")


if __name__ == "__main__":
    main()
