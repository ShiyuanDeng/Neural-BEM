"""reviewer-claude, 20 December 2026: independent recount of activity 06's results. No fit, no forward solve.

Reads only the raw records of results/bem/turning_target_noise/2026-12-20/, activity 03's frame truths and clean records,
the shared noise arrays and git's history. It shares no code with the driver or summarise_results.py: curve evaluation,
the band-64 crop, area error (missing plus excess over true area, 16384 samples, an invalid ring filled even-odd as in
the scorer), polygon validity, the reading rule and every count are written again here.

    python docs/iterations/assess_shape_tracking_ideas/06_test_tracking_under_measurement_noise/review_results_recount_reviewer_claude.py
"""
import glob
import json
import subprocess
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/"results/bem/turning_target_noise/2026-12-20"
CLEAN = ROOT/"results/bem/turning_target/2026-12-20"
LENGTH, LINE, SAMPLES, CROP, STORED = .05, .05, 16384, 64, 192
CASES, FRAMES, ARMS, DRAWS = ("asymmetric", "hook"), range(5), ("previous", "cold"), (0, 1)


def say(*parts):
    print(*parts, flush=True)


def coeffs(record):
    return np.array(record["real"])+1j*np.array(record["imag"])


def pad(c, band=STORED):
    b = len(c)//2
    if b >= band:
        return c[b-band:b+band+1]
    return np.pad(c, (band-b, band-b))


def crop(c, keep=CROP, band=STORED):
    """Zero every coefficient above |k| = keep, on the stored band."""
    out = pad(c, band).copy()
    k = np.arange(-band, band+1)
    out[np.abs(k) > keep] = 0
    return out


def points(c, count=SAMPLES):
    band = len(c)//2
    spectrum = np.zeros(count, complex)
    spectrum[np.arange(-band, band+1) % count] = c
    return np.fft.ifft(spectrum)*count


def shape(c):
    z = LENGTH*points(c)
    poly = Polygon(np.c_[z.real, z.imag])
    if not poly.is_valid:
        fixed = make_valid(poly)
        poly = unary_union([g for g in getattr(fixed, "geoms", [fixed]) if g.geom_type == "Polygon" and g.area > 0])
    return poly


def valid(c, count=4096):
    z = points(c, count)
    return Polygon(np.c_[z.real, z.imag]).is_valid


def area_error(c, truth):
    a, t = shape(c), shape(truth)
    return (t.difference(a).area+a.difference(t).area)/t.area


def reading(start, end):
    if end is None:
        return "no usable state"
    if end > LINE:
        return "miss"
    return "held" if start <= LINE else "corrected"


def read(path):
    return json.loads(Path(path).read_text())


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------- order of the rule change
say("== Order")
for sha in ("b567b6f43", "78de8fc0f", "4043a28c4", "6432ce531", "7d76d7918", "a2601f579"):
    say(f"{sha} {git('show', '-s', '--format=%cI %s', sha)[:150]}")
say("launch.state:\n  " + "\n  ".join((RUN/"launch.state").read_text().strip().split("\n")))
tickets = sorted(glob.glob(str(RUN/"attempts/*.json")))
say(f"{len(tickets)} tickets:")
for p in tickets:
    t = read(p)
    rec = Path(RUN/t["slot"]/f"attempt-{t['attempt']:03}"/"start.json")
    say(f"  {t['attempt']:3d} {t['slot']:32s} driver {t['driver_sha256'][:8]} commit {t['commit'][:9]}"
        + ("" if rec.exists() else " (no start.json)"))

# ---------------------------------------------------------------- every fit
say("\n== Every slot, recounted")
rows = {}
for d in DRAWS:
    for case in CASES:
        for frame in FRAMES:
            for arm in ARMS:
                folder = RUN/f"d{d}/sequence/{case}/{frame}/{arm}"
                rec = read(folder/"record.json")
                if rec.get("outcome") == "given":
                    rows[(d, case, frame, arm)] = dict(rec=rec, end=0., start=0., reading="given")
                    continue
                truth = coeffs(read(ROOT/rec["truth_path"]))
                start = coeffs(rec["start"]["curve"])
                s = area_error(start, truth)
                final = coeffs(rec["final_curve"]) if rec.get("usable") else None
                e = None if final is None else area_error(final, truth)
                mine = reading(s, e)
                carried = ""
                if arm == "previous" and frame >= 1:
                    before = rows[(d, case, frame-1, arm)]["rec"]
                    built = pad(coeffs(before["final_curve"]), len(start)//2)
                    carried = f"; start = last answer {np.max(np.abs(start-built)) == 0}, contrast carried {rec['start']['contrast'] == before['contrast']}"
                ratio = ""
                if rec.get("final_residual"):
                    r = np.array(rec["final_residual"]["relative"])/np.array(rec["realized_noise_relative"])
                    ratio = f"; residual/noise {r.min():.2f}-{r.max():.2f}"
                rows[(d, case, frame, arm)] = dict(rec=rec, start=s, end=e, reading=mine, valid=None if final is None else valid(final))
                say(f"d{d} {case:10s} f{frame} {arm:8s} {100*s:7.3f} -> " + ("gap" if e is None else f"{100*e:7.3f}%")
                    + f" {mine} (rec {rec['reading']}) | {rec['outcome']} {rec['seconds']:.1f} s | contrast {rec['contrast']:.4f}"
                    + f" | rule: {rec.get('entry_rule', 'exact')}{carried}{ratio}")

# ---------------------------------------------------------------- the entry, with and without the crop
say("\n== Entry of every carried fit: the runner's configuration and first state against the start, before and after the crop")
for d in DRAWS:
    for case in CASES:
        for frame in range(1, 5):
            folder = RUN/f"d{d}/sequence/{case}/{frame}/previous"
            rec = read(folder/"record.json")
            attempt = folder/f"attempt-{rec['attempt']:03}"
            start = coeffs(read(attempt/"start.json")["start"]["curve"])
            config = coeffs(read(attempt/"runner/configuration.json")["initial"])
            first = coeffs(read(attempt/"runner/entry_state.json")["curve"])
            k = np.arange(-STORED, STORED+1)
            above = np.max(np.abs(pad(start)[np.abs(k) > CROP]))
            say(f"d{d} {case:10s} f{frame}: start band {len(start)//2}; configuration - start {np.max(np.abs(config-pad(start))):.1e}; "
                f"first state - start {np.max(np.abs(first-pad(start))):.2e}; first state - cropped start {np.max(np.abs(first-crop(start))):.1e}; "
                f"largest coefficient above 64 in the start {above:.2e}; first state stage {read(attempt/'runner/entry_state.json')['stage']}")
say("\n== The two first-pass frame-2 records, before the rule")
for case in CASES:
    folder = RUN/f"d0/sequence/{case}/2/previous"
    before, after = read(folder/"record_before_cleanup_rule.json"), read(folder/"record.json")
    attempt = folder/f"attempt-{after['attempt']:03}"
    outline = coeffs(read(attempt/"returned_outline.json"))
    truth = coeffs(read(ROOT/after["truth_path"]))
    say(f"{case}: before usable {before['usable']}, reading {before['reading']}, outcome {before['outcome']}, entry {before['entry_check']}")
    say(f"  returned outline: valid {valid(outline)}, area error {100*area_error(outline, truth):.4f}%, equals the rescored final curve "
        f"{np.array_equal(outline, coeffs(after['final_curve']))}; last stage of the record {after['stages'][-1]['stage']} at "
        f"{100*after['stages'][-1]['area_error']:.4f}%; same attempt {before['attempt'] == after['attempt']}, same seconds {before['seconds'] == after['seconds']}")
    kept = sorted(p.name for p in RUN.glob(f"d0/sequence/{case}/*/previous/record_missing_predecessor_before_cleanup_rule.json"))
    say(f"  first-pass 'missing predecessor' records kept: {len(list(RUN.glob(f'd0/sequence/{case}/*/previous/record_missing_predecessor_before_cleanup_rule.json')))}")

# ---------------------------------------------------------------- summary claims
say("\n== Claims")
prev = [v for (d, c, f, a), v in rows.items() if a == "previous" and f >= 1]
cold = [v for (d, c, f, a), v in rows.items() if a == "cold"]
say(f"carried fits: {len(prev)}, readings {sorted(set(v['reading'] for v in prev))}, largest end {100*max(v['end'] for v in prev):.3f}%")
for d in DRAWS:
    p = [v for (dd, c, f, a), v in rows.items() if dd == d and a == "previous" and f >= 1]
    c = [v for (dd, cc, f, a), v in rows.items() if dd == d and a == "cold"]
    say(f"draw {d}: carried corrected {sum(v['reading'] == 'corrected' for v in p)} of {len(p)}, ends {100*min(v['end'] for v in p):.3f}-{100*max(v['end'] for v in p):.3f}%; "
        f"cold missed {sum(v['reading'] == 'miss' for v in c)} of {len(c)}, ends {100*min(v['end'] for v in c):.1f}-{100*max(v['end'] for v in c):.1f}%")
gaps = [abs(rows[(1, c, f, 'previous')]['end']-rows[(0, c, f, 'previous')]['end']) for c in CASES for f in range(1, 5)]
say(f"largest draw-to-draw difference of a carried end: {100*max(gaps):.3f} points")
ratios = []
for d in DRAWS:
    for c in CASES:
        for f in range(1, 5):
            clean = read(CLEAN/f"sequence/{c}/{f}/previous/record.json")["area_error"]
            ratios.append(rows[(d, c, f, "previous")]["end"]/clean)
            say(f"  d{d} {c} f{f}: noisy {100*rows[(d, c, f, 'previous')]['end']:.4f}% / clean {100*clean:.4f}% = {ratios[-1]:.1f}x")
say(f"noisy over clean ends: {min(ratios):.1f}x to {max(ratios):.1f}x")
for d in DRAWS:
    for c in CASES:
        say(f"growth f1 -> f4, d{d} {c}: {rows[(d, c, 4, 'previous')]['end']/rows[(d, c, 1, 'previous')]['end']:.1f}x")
outs = {}
for v in prev+cold:
    outs[(v["rec"]["arm"], v["rec"]["outcome"])] = outs.get((v["rec"]["arm"], v["rec"]["outcome"]), 0)+1
say(f"stops: {outs}; wall stops: {sum(v['rec']['seconds'] >= 120 for v in prev+cold)}")
say(f"carried contrasts {min(v['rec']['contrast'] for v in prev):.4f}-{max(v['rec']['contrast'] for v in prev):.4f}; "
    f"cold {min(v['rec']['contrast'] for v in cold):.4f}-{max(v['rec']['contrast'] for v in cold):.4f}")

# ---------------------------------------------------------------- noise
say("\n== Noise files")
for d in DRAWS:
    levels = []
    for c in CASES:
        for f in FRAMES:
            z = np.load(RUN/f"d{d}/noise/{c}/{f}.npz")
            levels += list(z["realized_relative"])
            if f == 0:
                shared = np.load(ROOT/f"results/_shared/noise/n1d{d}/{c}__c13.3.npz")
                say(f"d{d} {c} frame 0 equals the shared n1d{d} array: {np.array_equal(z['observed'], shared['observed'])}")
    say(f"draw {d}: realised noise {100*min(levels):.2f}% to {100*max(levels):.2f}%")
