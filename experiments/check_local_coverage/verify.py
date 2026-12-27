"""Independent arithmetic checks of the saved raw records, CSV and binomial decisions."""
from collections import Counter
import csv
import gzip
import json
from math import exp, log, pi, sqrt

import numpy as np
from scipy.stats import binom, chi2, norm

from .design import OUT


def checked(row, source):
    """Reconstruct scalar errors analytically and solve directly in the original units."""
    check = row["local"]
    q = np.array(check["q"])
    H = np.array(check["H"])
    r = q[2]
    A = pi*(r*r-sum(q[3:5]**2)-2*sum(q[5:7]**2))
    assert abs(A-check["area"]) < 1e-14
    assert abs(exp(q[7])-check["permittivity"]) < 1e-10
    truth = source["truth"]
    c2 = np.square(truth["real"])+np.square(truth["imag"])
    true_area = pi*(c2[4]-c2[2]-2*c2[1]+2*c2[5])
    assert source["model"] == ("exact" if c2[5] == 0 else "omitted")
    gradient = np.r_[0., 0., 2*r, -2*q[3:5], -4*q[5:7], 0.]*pi/A
    expected = {}
    for k, error, g in (("area", log(A/true_area), gradient),
                        ("permittivity", q[7]-log(truth["permittivity"]), np.eye(8)[7])):
        sd = sqrt(g@np.linalg.solve(H, g))
        assert np.isclose(sd, check["sd_log_"+k], rtol=1e-7, atol=1e-12)
        expected[k] = error/sd
    assert check["minimum"]
    assert check["predicted_drop"] <= 1e-6 and check["predicted_drop_fine"] <= 1e-6
    limit = chi2.ppf(.95, 2*len(source["traces"])*5)
    assert row["candidate"] == (max(row["end"]["S"], row["end"]["S_fine"]) <= limit)
    assert row["trusted"] == (row["candidate"] and not row["distrust"])
    return expected


def verify():
    summary = json.loads((OUT/"summary.json").read_text())
    cells = {k: json.loads((OUT/(k+".json")).read_text()) for k in summary["cells"]}
    assert len(cells) == 18
    counts, hits, seen = Counter(), Counter(), set()
    for path in sorted((OUT/"records").glob("*.jsonl.gz")):
        with gzip.open(path, "rt") as stream:
            for line in stream:
                row = json.loads(line)
                key = (row["cell"], row["arm"])
                unique = (*key, row["draw"])
                assert unique not in seen and 0 <= row["draw"] < 100
                seen.add(unique)
                counts[key] += 1
                assert row["minimum"] >= row["candidate"] >= row["trusted"]
                if not row["minimum"]:
                    continue
                expected = checked(row, cells[key[0]])
                for selection in ("minimum", "candidate", "trusted"):
                    if not row[selection]:
                        continue
                    counts[key+(selection,)] += 1
                    for k, z in expected.items():
                        for level in (50, 80, 90, 95, 99):
                            if (abs(z) <= 1.96 if level == 95 else 2*norm.sf(abs(z)) >= 1-level/100):
                                hits[key+(selection, level, k)] += 1
    assert len(seen) == 3600
    for cell in cells:
        for arm in ("local", "search"):
            assert counts[cell, arm] == 100
    totals = 0
    with (OUT/"coverage.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["metric"] not in ("area", "permittivity"):
                continue
            key = row["cell"], row["arm"], row["selection"]
            assert int(row["reported"]) == counts[key]
            expected = hits[key+(int(row["level"]), row["metric"])]
            assert int(row["hit"]) == expected and float(row["returned_and_hit"]) == expected/100
            totals += 1
    assert totals == 36*3*5*2
    primary = summary["primary"]
    assert len(primary) == 12
    stopped = False
    for i, t in enumerate(primary):
        key = (t["cell"], "local", "minimum")
        n, hit = counts[key], hits[key+(95, t["quantity"])]
        assert (t["n"], t["hit"]) == (n, hit)
        p = binom.cdf(hit, n, .95) if n else 1.
        assert np.isclose(p, t["p"], rtol=1e-9, atol=1e-14)
        stopped |= p > .05/(12-i)
        assert t["reject"] == (not stopped)
    print(f"Verified {len(seen)} distinct records, {totals} scalar rate rows and 12 primary decisions.")


if __name__ == "__main__":
    verify()
