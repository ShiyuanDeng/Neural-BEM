"""Independent check of reported misses using only saved geometry, information and scores.

A curve inside the interpolated normal band must also lie in the union of disks
of the same radius centred along the fit. Find a true point outside every such
disk. The bound is sufficient only. Failure to find a witness proves nothing.
"""
from collections import Counter
import gzip
import json
from math import pi

import numpy as np
from scipy.spatial import cKDTree

from .design import OUT

M = 8192
N = 512
U = np.exp(2j*pi*np.arange(M)/M)
BASIS = np.column_stack([np.ones(M), np.full(M, 1j), U, 1/U, 1j/U, 1/U**2, 1j/U**2, np.zeros(M)])


def geometry(row, truth):
    """Build the curves directly and get neighbouring correlations without a Cholesky factor."""
    q = np.asarray(row["local"]["q"])
    centre, a, b = complex(*q[:2]), complex(*q[3:5]), complex(*q[5:7])
    z = centre + q[2]*U + a/U + b/U**2
    tangent = 1j*(q[2]*U - a/U - 2*b/U**2)
    normal = -1j*tangent/abs(tangent)
    velocity_bound = q[2]+abs(a)+2*abs(b)
    sample = slice(0, M, M//N)
    B = (normal[sample, None].conj()*BASIS[sample]).real
    weights = np.linalg.solve(np.asarray(row["local"]["H"]), B.T).T
    sd = np.sqrt(np.sum(weights*B, axis=1))
    corr = np.sum(weights*np.roll(B, -1, axis=0), axis=1)/(sd*np.roll(sd, -1))
    length = np.arccos(corr.clip(-1, 1)).sum()
    multiplier = np.sqrt(2*np.log(length/(pi*.05)))
    radius = multiplier*np.interp(np.arange(M), np.arange(N)*(M//N), sd, period=M)
    slope_bound = multiplier*abs(sd-np.roll(sd, -1)).max()*N/(2*pi)
    c = np.asarray(truth["real"])+1j*np.asarray(truth["imag"])
    # The same 4096 true points evaluated independently by Horner's rule.
    t = U[::2]
    true = np.polynomial.polynomial.polyval(t, c)/t**3
    return z, normal, radius, true, multiplier, (velocity_bound+slope_bound)*pi/M


def witness(geometry):
    """Lower bound in metres for the worst sampled true point's clearance from all disks."""
    z, normal, radius, true, multiplier, allowance = geometry
    coordinates = lambda vector: np.column_stack((vector.real, vector.imag))
    distance, idx = cKDTree(coordinates(z)).query(coordinates(true))
    j = np.argmax(distance/radius[idx])
    # Every parameter lies within pi/M of one of these disk centres in angle.
    # Subtract upper bounds on the change of position and of interpolated radius.
    return float((abs(z-true[j])-radius).min()-allowance)


def verify():
    with gzip.open(OUT/"scores.jsonl.gz", "rt") as stream:
        scored = {(s["cell"], s["draw"]): s for s in map(json.loads, stream)}
    results = {}
    for file in sorted((OUT/"records").glob("*.jsonl.gz")):
        cell, arm = file.name.split(".")[0].rsplit("_", 1)
        truth = json.loads((OUT/(cell+".json")).read_text())["truth"]
        counts = Counter()
        with gzip.open(file, "rt") as stream:
            for raw in map(json.loads, stream):
                if not raw["minimum"]:
                    continue
                band = scored[cell, raw["draw"]][arm]["band"]
                g = geometry(raw, truth)
                assert np.isclose(g[4], band["multiplier"], rtol=1e-8, atol=1e-10)
                counts["checked"] += 1
                if band["problem"]:
                    counts["unresolved"] += 1
                elif band["maximum"] > band["multiplier"]:
                    counts["misses"] += 1
                    if witness(g) > 1e-9:
                        counts["outside_all_disks"] += 1
        results[cell+"_"+arm] = dict(counts)
    for model in ("exact", "omitted"):
        for arm in ("local", "search"):
            total = Counter()
            for k, value in results.items():
                if k.endswith(model+"_"+arm):
                    total.update(value)
            print(model, arm, dict(total))
    for key in ("1_many_omitted_local", "2_middle_omitted_local", "2_many_omitted_local"):
        print(key, results[key])
    return results


if __name__ == "__main__":
    verify()
