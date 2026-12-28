"""Check the −4 witnesses independently with a direct covariance solve and a denser mesh."""
import csv
import json
from pathlib import Path

import numpy as np

from . import archive

OUT = Path("results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise")
M = 16384
W = np.exp(2j*np.pi*np.arange(M)/M)


def gaps(point, check):
    q = np.array(check["q"])
    x, a, b = complex(*q[:2]), complex(*q[3:5]), complex(*q[5:7])
    z = complex(*q[7:9]) if len(q) > 8 else 0.
    shape = x+q[2]*W+a/W+b/W**2+z*W**2
    upper = q[2]+abs(a)+2*abs(b)+2*abs(z)
    t = W[::M//512]
    n = q[2]*t-a/t-2*b/t**2+2*z*t**2
    columns = [np.ones(len(t)), np.full(len(t), 1j), t, 1/t, 1j/t, 1/t**2, 1j/t**2]
    if len(q) > 8:
        columns.extend((t**2, 1j*t**2))
    basis = np.column_stack([*columns, np.zeros(len(t))])
    B = ((n.conj()/abs(n))[:, None]*basis).real
    cov = np.linalg.solve(check["H"], B.T).T
    sd = np.sqrt(np.sum(B*cov, axis=1))
    cosine = np.sum(cov*np.roll(B, -1, axis=0), axis=1)/(sd*np.roll(sd, -1))
    length = np.arccos(np.clip(cosine, -1., 1.)).sum()
    width = np.sqrt(2*np.log(length/(np.pi*.05)))*sd
    radii = np.interp(np.arange(M), np.arange(512)*(M//512), width, period=M)
    slope = 512*np.max(abs(width-np.roll(width, -1)))/(2*np.pi)
    local = (abs(shape-point)-radii).min()-np.pi*(upper+slope)/M
    global_width = abs(shape-point).min()-np.pi*upper/M-width.max()
    return 1000*local, 1000*global_width


def verify():
    index = archive.hashes()
    obj = json.loads(archive.load(index, "minus4.json"))["truth"]
    c = np.array(obj["real"])+1j*np.array(obj["imag"])
    results = []
    with (OUT/"pairs.csv").open() as f:
        for r in csv.DictReader(f):
            if r["group"] != "minus4_local" or r["paired"] != "True":
                continue
            old = archive.record(index, r["group"], int(r["draw"]))
            u = np.exp(2j*np.pi*int(r["witness_index"])/4096)
            pt = sum(b*u**(i-len(c)//2) for i, b in enumerate(c))
            each = [gaps(pt, old[family]["local"]) for family in ("A", "C")]
            local, uniform = np.min(each, axis=0)
            if local <= 1e-6 or local < float(r["gap_mm"])-1e-8:
                raise ArithmeticError((r["draw"], local, r["gap_mm"]))
            results.append((local, uniform))
    stats = json.loads((OUT/"summary.json").read_text())["groups"]
    if len(results) != stats["minus4_local"]["paired"]:
        raise ValueError("Missing paired witnesses")
    change = max(abs(a[k]-a["coarse"][k]) for g in stats.values() for f in ("A", "C")
                 for sel in ("minimum_error", "candidate_error", "paired_error") for a in [g[f][sel]]
                 for k in ("mean_offset_rms_mm", "scatter_mm", "reported_mm"))
    return dict(checked=len(results), mesh=M, min_local_gap_mm=min(x for x, y in results),
                both_positive_using_widest=sum(int(y > 1e-6) for x, y in results),
                min_widest_gap_mm=min(y for x, y in results), max_change_coarse_mm=change)


if __name__ == "__main__":
    report = json.dumps(verify(), indent=2)
    print(report)
    (OUT/"verification.json").write_text(report+"\n")
