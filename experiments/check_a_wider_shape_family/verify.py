"""Recount from raw records, using polynomial curves and direct information solves."""
from collections import Counter, defaultdict
from csv import DictReader
import gzip
import json
import math

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import chi2

from . import design as D, run

ROOT = D.OUT
N, M = 512, 8192
U = np.exp(2j*np.pi*np.arange(M)/M)
BASIC = [np.ones(M), np.full(M, 1j), U, 1/U, 1j/U, 1/U**2, 1j/U**2]
BASIS = {length: np.column_stack([*BASIC, *extra, np.zeros(M)])[::M//N]
         for length, extra in [(8, []), (10, [U**2, 1j*U**2])]}


def close(a, b):
    assert math.isclose(a, b, rel_tol=1.e-7, abs_tol=1.e-9), (a, b)


def curve(truth):
    coeff = np.asarray(truth["real"])+1j*np.asarray(truth["imag"])
    t = U[::2]
    z = np.polynomial.polynomial.polyval(t, coeff)/t**(len(coeff)//2)
    area = np.sum((z.conj()*np.roll(z, -1)).imag)/2
    modes = np.arange(len(coeff))-len(coeff)//2
    exact = np.pi*np.sum(modes*np.abs(coeff)**2)
    assert abs(area/exact-1.) < 5e-6
    return z, exact, truth["permittivity"]


def scalar_hits(check, truth, scored):
    q, H = np.asarray(check["q"]), np.asarray(check["H"])
    weights = np.array([0., 0., 1., -1., -1., -2., -2.]+([2., 2.] if len(q) == 10 else [])+[0.])
    square = sum(weights*q*q)
    grad = 2*weights*q/square
    g_eps = np.eye(len(q))[-1]
    flags = {}
    for what, err, g in (("area", math.log(np.pi*square/truth[1]), grad),
                         ("permittivity", q[-1]-math.log(truth[2]), g_eps)):
        sd = math.sqrt(g@np.linalg.solve(H, g))
        close(err, scored[what]["error"])
        close(sd, scored[what]["sd"])
        flags[what] = abs(err) <= 1.96*sd
    return flags


def check_by_bisection(q, target, sd, mult, scored):
    """Cross-check the primary cell using signs of the distance derivative.

    This check is specific to the recorded shapes. It requires a bracket
    and one winding. Neither is a general guarantee for another curve.
    """
    a, b = complex(*q[3:5]), complex(*q[5:7])
    c = complex(*q[7:9]) if len(q) == 10 else 0.

    def curve_and_normal(t):
        u = np.exp(1j*t)
        inv = u.conj()
        return (complex(*q[:2])+q[2]*u+a*inv+b*inv**2+c*u**2,
                q[2]*u-a*inv-2*b*inv**2+2*c*u**2)

    def derivative(t):
        points, normal = curve_and_normal(t)
        return ((points-target)*normal.conj()).imag

    grid = np.arange(N)*(2*np.pi/N)
    samples, _ = curve_and_normal(grid)
    tree = cKDTree(np.column_stack([samples.real, samples.imag]))
    nearest = grid[tree.query(np.column_stack([target.real, target.imag]))[1]]
    lo, hi = nearest-2*np.pi/N, nearest+2*np.pi/N
    assert np.all(derivative(lo) <= 0) and np.all(derivative(hi) >= 0)
    for _ in range(30):
        mid = (lo+hi)/2
        negative = derivative(mid) < 0
        lo, hi = np.where(negative, mid, lo), np.where(negative, hi, mid)
    t = (lo+hi)/2
    steps = np.diff(np.unwrap(np.r_[t, t[0]]))
    assert steps.min() > 0 and abs(steps.sum()-2*np.pi) < 1.e-9
    distances = abs(curve_and_normal(t)[0]-target)
    peak = np.max(distances/np.interp(t, grid, sd, period=2*np.pi))
    assert abs(peak-scored["maximum"]) < 1.e-7
    assert abs(1000*distances.max()-scored["worst_error_mm"]) < 1.e-7
    assert (peak <= mult) == (scored["maximum"] <= scored["multiplier"])


def band_check(check, truth, scored, *, primary=False):
    """Rebuild widths without using the solver's geometry or covariance routine.

    A true point beyond every disk cannot lie on a normal segment.
    The last term bounds both centre and radius changes between samples.
    The converse need not hold.
    """
    q, H = np.asarray(check["q"]), np.asarray(check["H"])
    a, b = complex(*q[3:5]), complex(*q[5:7])
    c = complex(*q[7:9]) if len(q) == 10 else 0.
    z = complex(*q[:2])+q[2]*U+a/U+b/U**2+c*U**2
    v = q[2]*U-a/U-2*b/U**2+2*c*U**2
    speed_bound = q[2]+abs(a)+2*abs(b)+2*abs(c)
    s = v[::M//N]
    B = ((s/abs(s)).conj()[:, None]*BASIS[len(q)]).real
    J = np.linalg.solve(H, B.T).T
    sd = np.sqrt(np.sum(B*J, axis=1))
    cosines = np.sum(J*np.roll(B, -1, axis=0), axis=1)/(sd*np.roll(sd, -1))
    length = np.arccos(np.clip(cosines, -1., 1.)).sum()
    mult = math.sqrt(2*math.log(length/(np.pi*.05)))
    close(mult, scored["multiplier"])
    close(1e3*mult*np.average(sd, weights=abs(s)), scored["half_width_mm"])
    if primary:
        assert not scored["problem"]
        check_by_bisection(q, truth[0], sd, mult, scored)
    if scored["problem"]:
        return "projection unresolved"
    radius = mult*np.interp(np.arange(M), np.arange(N)*(M//N), sd, period=M)
    xy = lambda x: np.column_stack([x.real, x.imag])
    dist, idx = cKDTree(xy(z)).query(xy(truth[0]))
    error = scored["worst_error_mm"]/1000
    # Nearest sampled distances exceed exact ones by at most the arc allowance.
    if dist.max() > error+speed_bound*np.pi/M+1.e-9:
        raise ValueError("Stored projection too small")
    if scored["maximum"] <= mult:
        return "sampled hit"
    point = truth[0][np.argmax(dist/radius[idx])]
    slope_bound = mult*abs(sd-np.roll(sd, -1)).max()*N/(2*np.pi)
    clearance = (abs(z-point)-radius).min()-(speed_bound+slope_bound)*np.pi/M
    return "outside disks" if clearance > 1.e-9 else "miss without witness"


def check_sources():
    for file in ("at_interruption.sha256", "sha256.txt"):
        path = ROOT/file
        if not path.exists() and file == "at_interruption.sha256":
            continue
        for line in path.read_text().splitlines():
            checksum, name = line.split()
            assert run.digest(ROOT/name) == checksum, name
    run.check_prior()
    if (ROOT/"interrupted_default.json.gz").exists():
        assert run.read_record(("plus2", "search", 0))["records"]["default"]["status"] == "interrupted"


def read_old():
    prior = {}
    for name in D.REUSED:
        with gzip.open(D.prior.OUT/"records"/(name+"_local.jsonl.gz"), "rt") as source:
            for x in map(json.loads, source):
                prior[name, x["draw"]] = x
    return prior


def verify():
    check_sources()
    old = read_old()
    truths = {}
    for name in (*D.REUSED, *D.FRESH):
        source = ROOT if name in D.FRESH else D.prior.OUT
        truth = json.loads((source/(name+".json")).read_text())["truth"]
        truths[name] = curve(truth)
    with gzip.open(ROOT/"scores.jsonl.gz", "rt") as f:
        pairs = [json.loads(line) for line in f]
    assert len(pairs) == 800
    todo = set(D.settings())
    stats = defaultdict(Counter)
    geometry = defaultdict(Counter)
    actual = Counter()
    phases = 0
    for pair in pairs:
        key = name, arm, draw = (pair["name"], pair["arm"], pair["draw"])
        todo.remove(key)
        group = name+"_"+arm
        original = run.read_record(key)["records"]
        phases += len(original)
        for phase in original.values():
            actual.update(phase["work"])
            actual["cpu_seconds"] += phase["cpu"]
        default_cpu = original.get("default", {}).get("cpu", 0.)
        if name in D.REUSED:
            original["A"] = old.pop((name, draw))
        flags = {}
        for family in ("A", "C"):
            raw, scored = original[family], pair[family]
            assert all(raw[k] == scored[k] for k in ("minimum", "candidate", "trusted", "status"))
            if not raw["minimum"]:
                assert not raw["candidate"] and not raw["trusted"]
                flags[family] = {}
                continue
            assert raw["cpu"]+default_cpu <= 120.05
            check = raw["local"]
            assert check["minimum"] and min(check["weakest"], check["weakest_fine"]) > 1e-4
            assert max(check["predicted_drop"], check["predicted_drop_fine"]) <= 1e-6
            assert raw["candidate"] == (max(check["S"], check["S_fine"]) <= chi2.ppf(.95, check["count"]))
            assert raw["trusted"] == (raw["candidate"] and not raw["distrust"])
            flags[family] = scalar_hits(check, truths[name], scored)
            result = band_check(check, truths[name], scored["band"], primary=group == "plus2_local")
            flags[family]["band"] = result == "sampled hit"
            geometry[group+"_"+family][result] += 1
        for subset in ("minimum", "candidate", "trusted"):
            returned = {f for f in flags if original[f][subset]}
            for what in ("area", "permittivity", "band"):
                tally = stats[group, subset, what]
                hits = {f for f in returned if flags[f][what]}
                tally["both_returned"] += int(len(returned) == 2)
                for f in ("A", "C"):
                    tally[f+"_n"] += int(f in returned)
                    tally[f+"_hits"] += int(f in hits)
                    tally[f+"_shared"] += int(f in hits and len(returned) == 2)
                    tally[f+"_only"] += int(hits == {f})
    assert not todo and not old and phases == 1300
    summary = json.loads((ROOT/"report.json").read_text())
    for name, value in actual.items():
        close(value, summary["work"][name])
    with (ROOT/"coverage.csv").open() as table:
        rows = list(DictReader(table))
    expected = {(g, subset, metric, f) for g, subset, metric in stats for f in ("A", "C")}
    for row in rows:
        k = row["cell"], row["selection"], row["quantity"]
        f = row["family"]
        expected.remove((*k, f))
        t = stats[k]
        assert int(row["total"]) == 100
        for field, suffix in (("hits", f+"_hits"), ("returned", f+"_n"),
                              ("both_returned", "both_returned"), ("hits_on_shared", f+"_shared"),
                              ("paired_gains_C", "C_only"), ("paired_losses_C", "A_only")):
            assert int(row[field]) == t[suffix], (k, f, field)
    assert not expected and len(rows) == 144
    assert stats["plus2_local", "minimum", "band"]["both_returned"] == 100
    primary = stats["plus2_local", "candidate", "band"]
    n = primary["A_only"]+primary["C_only"]
    tail = sum(math.comb(n, i) for i in range(primary["C_only"], n+1))/2**n
    assert math.isclose(summary["primary"]["p_one_sided"], tail, rel_tol=1.e-12)
    assert summary["primary"]["reject_at_five_percent"] == (tail < .05)
    return dict(pairs=len(pairs), phases=phases, rows=len(rows), exact_tail=tail,
                band_check={k: dict(v) for k, v in geometry.items()})


if __name__ == "__main__":
    evidence = verify()
    run.prior_run.write(ROOT/"verification.json", evidence)
    print(json.dumps(evidence, indent=2))
