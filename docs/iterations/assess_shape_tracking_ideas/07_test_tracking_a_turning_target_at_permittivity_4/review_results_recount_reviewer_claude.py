"""reviewer-claude, 21 December 2026: independent recount of activity 07's results. No fit, no forward solve.

Reads only the raw records of results/bem/turning_target_c4/2026-12-20/, the saved 19 November fits, activity 03's
clean run and git's history. It shares no code with the driver, summarise_results.py or plot_tracking.py: curve
evaluation, the band-64 crop, area error (missing plus excess over true area, 16384 samples, an invalid ring filled
even-odd as in the scorer), polygon validity, the reading rule, the GPU-alone rule and every count are written again.

The trace keeps no outline per step, so its area errors are checked where an outline exists: its first row against
the start (cropped under noise), each stage's last row against that stage's saved outline, and its last row against
the returned outline.

    python docs/iterations/assess_shape_tracking_ideas/07_test_tracking_a_turning_target_at_permittivity_4/review_results_recount_reviewer_claude.py
"""
import json
from pathlib import Path
import statistics

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/"results/bem/turning_target_c4/2026-12-20"
RUN03 = ROOT/"results/bem/turning_target/2026-12-20"
SAVED = ROOT/"results/bem/stage_scheduling/2026-11-19"
INPUTS = ROOT/"development_results/TG-002/inputs"
LENGTH, LINE, SAMPLES, CROP, STORED = .05, .05, 16384, 64, 192
CASES, FRAMES, ARMS, SETS = ("asymmetric", "hook", "c_shape"), range(6), ("previous", "cold"), ("clean", "d0")
STEP = {1: 5, 2: 5, 3: 15, 4: 15, 5: 45}


def say(*parts):
    print(*parts, flush=True)


def read(path):
    return json.loads(Path(path).read_text())


def coeffs(record):
    return np.array(record["real"])+1j*np.array(record["imag"])


def pad(c, band=STORED):
    b = len(c)//2
    return c[b-band:b+band+1] if b >= band else np.pad(c, (band-b, band-b))


def crop(c, keep=CROP):
    out = pad(c).copy()
    out[np.abs(np.arange(-STORED, STORED+1)) > keep] = 0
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
        return "missed"
    return "held" if start <= LINE else "corrected"


def truth_of(scene, frame):
    return coeffs(read(INPUTS/scene/"truth.json" if frame == 0 else RUN/f"frames/{scene}/{frame}/truth.json"))


def attempt_of(folder, rec):
    return folder/f"attempt-{rec['attempt']:03}"


def alone(rec):
    """My own rule: no compute process but the driver's own ID, before or after the fit."""
    pid = str(rec["driver_pid"])
    others = [r for r in rec["gpu_compute_before"]+rec["gpu_compute_after"] if r.split(",")[0].strip() != pid]
    return not others


def trace_rows(rec):
    return read(RUN/rec["trace"])["rows"] if rec.get("trace") else None


def first_within(rows):
    """(units, seconds, accepted steps so far, stays within after it) at the first row within 5%."""
    steps = 0
    for i, r in enumerate(rows):
        steps += r["iteration"] > 0
        if r["area_error"] <= LINE:
            return r["work_units"], r["seconds"], steps, all(x["area_error"] <= LINE for x in rows[i:])
    return None


def check_trace(rec, folder, start, truth, noisy):
    """The trace's area errors where an outline exists: first row, each stage's last row, last row."""
    rows = trace_rows(rec)
    attempt = attempt_of(folder, rec)
    entry = crop(start) if noisy else pad(start)
    first = abs(rows[0]["area_error"]-area_error(entry, truth))
    stages = read(attempt/"stages.json")["stages"]
    worst = 0.
    for s in stages:
        mine = [r for r in rows if r["stage"] == s["stage"]]
        if mine:
            worst = max(worst, abs(mine[-1]["area_error"]-area_error(coeffs(s["curve"]), truth)))
    final = coeffs(rec["final_curve"]) if rec.get("usable") else coeffs(read(attempt/"returned_outline.json"))
    last = abs(rows[-1]["area_error"]-area_error(final, truth))
    rises = all(b["work_units"] >= a["work_units"] and b["seconds"] >= a["seconds"] for a, b in zip(rows, rows[1:]))
    return first, worst, last, rises


# ---------------------------------------------------------------- every slot
say("== Every slot, recounted (start -> end area error %, my reading, then the record's)")
rows, fits = {}, []
for ds in SETS:
    for scene in CASES:
        for frame in FRAMES:
            for arm in ARMS:
                folder = RUN/f"{ds}/sequence/{scene}/{frame}/{arm}"
                rec = read(folder/"record.json")
                truth = truth_of(scene, frame)
                key = (ds, scene, frame, arm)
                if rec.get("reading") == "unavailable":
                    rows[key] = dict(rec=rec, reading="unavailable", end=None)
                    say(f"{ds:5s} {scene:10s} f{frame} {arm:8s} unavailable ({rec['outcome']})")
                    continue
                if rec.get("frame0") == "given":
                    rows[key] = dict(rec=rec, reading="given", end=0., start=0.)
                    say(f"{ds:5s} {scene:10s} f{frame} {arm:8s} given, end {100*area_error(coeffs(rec['final_curve']), truth):.4f}%")
                    continue
                if rec.get("frame0") == "fitted":
                    cold = read(RUN/f"{ds}/sequence/{scene}/0/cold/record.json")
                    same = rec["final_curve"] == cold["final_curve"] and rec["contrast"] == cold["contrast"]
                    rows[key] = dict(rec=rec, reading="fitted", end=area_error(coeffs(rec["final_curve"]), truth))
                    say(f"{ds:5s} {scene:10s} f{frame} {arm:8s} fitted: equals the cold frame-0 endpoint {same}, "
                        f"end {100*rows[key]['end']:.4f}%")
                    continue
                if rec.get("archive"):
                    start = coeffs(read(INPUTS/"start.json"))
                    saved = read(ROOT/rec["archive"])
                    same = coeffs(saved["stages"][-1]["curve"]).tolist() == coeffs(rec["final_curve"]).tolist()
                else:
                    start = coeffs(rec["start"]["curve"])
                    same = None
                s = area_error(start, truth)
                final = coeffs(rec["final_curve"]) if rec.get("usable") else None
                e = None if final is None else area_error(final, truth)
                mine = reading(s, e)
                extra = ""
                if arm == "previous" and frame >= 1:
                    before = rows[(ds, scene, frame-1, "previous")]["rec"]
                    built = pad(coeffs(before["final_curve"]), len(start)//2)
                    extra = (f"; start = last answer {np.max(np.abs(start-built)) == 0}, "
                             f"contrast carried {rec['start']['contrast'] == before['contrast']}")
                if not rec.get("archive"):
                    fits.append(key)
                    mine_alone = alone(rec)
                    extra += f"; GPU alone {mine_alone} (rec {rec['gpu_alone']})"
                    if rec.get("trace"):
                        f0, fs, fl, rises = check_trace(rec, folder, start, truth, ds == "d0")
                        extra += f"; trace vs outlines: first {f0:.1e}, stage ends {fs:.1e}, last {fl:.1e}, rises {rises}"
                else:
                    extra += f"; archive final = saved last stage {same}"
                rows[key] = dict(rec=rec, start=s, end=e, reading=mine, folder=folder)
                say(f"{ds:5s} {scene:10s} f{frame} {arm:8s} {100*s:7.3f} -> " + ("  gap  " if e is None else f"{100*e:8.4f}")
                    + f" {mine} (rec {rec['reading']}) | {rec['outcome']} | units {rec.get('work_units')} | "
                    f"{rec.get('seconds', 0):.1f} s | steps {rec.get('accepted_steps')} | contrast {rec['contrast']:.4f}{extra}")

# ---------------------------------------------------------------- first within 5%
say("\n== First within 5%, from each trace (units, seconds, accepted steps so far, stays within after)")
within = {}
for key in [k for k in rows if rows[k].get("rec", {}).get("trace")]:
    ds, scene, frame, arm = key
    rec = rows[key]["rec"]
    w = first_within(trace_rows(rec))
    within[key] = w
    alone_text = "alone" if rec.get("gpu_alone") or rec.get("archive") else "shared"
    say(f"{ds:5s} {scene:10s} f{frame} {arm:8s} " + ("never" if w is None else
        f"{w[0]:5d} units, {w[1]:6.2f} s, {w[2]:3d} steps, stays {w[3]}") + f" | {alone_text}"
        + f" | record first_within_s {rec.get('first_within_s')}")


def pick(ds, arm, scenes, frames, alone_only=False):
    out = []
    for (d, s, f, a), w in within.items():
        rec = rows[(d, s, f, a)]["rec"]
        if d in ds and a == arm and s in scenes and f in frames and w is not None:
            if not alone_only or rec.get("gpu_alone") or rec.get("archive"):
                out.append(w)
    return out


say("\n== The 'within 5%' claims")
moving = range(1, 6)
c5 = pick(("clean", "d0"), "previous", CASES, (1, 2), alone_only=True)
say(f"5-degree steps, carried, GPU alone: units {sorted(set(w[0] for w in c5))}, seconds {min(w[1] for w in c5):.2f}-{max(w[1] for w in c5):.2f}, steps {sorted(set(w[2] for w in c5))}")
c5all = pick(("clean", "d0"), "previous", CASES, (1, 2))
say(f"5-degree steps, carried, all: units {sorted(set(w[0] for w in c5all))}, steps {sorted(set(w[2] for w in c5all))}")
c15 = pick(("clean", "d0"), "previous", CASES, (3, 4))
say(f"15-degree steps, carried, all: units {sorted(w[0] for w in c15)}, steps {sorted(w[2] for w in c15)}")
for ds in SETS:
    for scene in CASES:
        cw = pick((ds,), "cold", (scene,), FRAMES)
        pw = pick((ds,), "previous", (scene,), moving)
        say(f"{ds:5s} {scene:10s}: carried {min(w[0] for w in pw) if pw else '-'}-{max(w[0] for w in pw) if pw else '-'} units over {len(pw)} fits; "
            f"cold {min(w[0] for w in cw) if cw else 'never'}-{max(w[0] for w in cw) if cw else ''} units over {len(cw)} fits")
pa = pick(("clean", "d0"), "previous", CASES, moving, alone_only=True)
pa = [w for w in pa if w[0] != 2356]
ca = pick(("clean", "d0"), "cold", ("asymmetric", "hook"), FRAMES, alone_only=True)
say(f"GPU alone, carried (without the 2356-unit fit): {min(w[1] for w in pa):.2f}-{max(w[1] for w in pa):.2f} s; "
    f"cold on asymmetric and hook: {min(w[1] for w in ca):.2f}-{max(w[1] for w in ca):.2f} s over {len(ca)} fits")
ratios = []
for (ds, scene, frame, arm), w in within.items():
    if arm == "previous" and scene != "c_shape" and w is not None and within.get((ds, scene, frame, "cold")):
        ratios.append((within[(ds, scene, frame, "cold")][0]/w[0], ds, scene, frame))
say(f"cold over carried units to first within, asymmetric and hook: {min(ratios)[0]:.2f} to {max(ratios)[0]:.2f}; "
    + ", ".join(f"{ds} {s} f{f} {r:.2f}" for r, ds, s, f in sorted(ratios, key=lambda x: (x[1], x[2], x[3]))))
never = [k for k, w in within.items() if w is None and k[3] == "previous"]
say(f"carried fits never within 5%: {never}")
stayed = [(k, w[3]) for k, w in within.items() if w is not None and not w[3]]
say(f"fits that left 5% again after first reaching it: {stayed}")

# ---------------------------------------------------------------- readings and claims
say("\n== Readings and claims")
for ds in SETS:
    for scene in CASES:
        seq = [rows[(ds, scene, f, "previous")]["reading"] for f in moving]
        largest = None
        for f, r in zip(moving, seq):
            if r in ("held", "corrected"):
                largest = STEP[f]
            else:
                break
        ends = [rows[(ds, scene, f, "previous")]["end"] for f in moving if rows[(ds, scene, f, "previous")]["reading"] in ("held", "corrected")]
        say(f"{ds:5s} {scene:10s} carried readings {seq}; largest step tracked {largest}; tracked ends "
            f"{100*min(ends):.4f}-{100*max(ends):.4f}%; cold readings {[rows[(ds, scene, f, 'cold')]['reading'] for f in FRAMES]}")
for ds in SETS:
    for scene in CASES:
        cheaper = all(rows[(ds, scene, f, "previous")]["rec"].get("work_units") is not None
                      and rows[(ds, scene, f, "previous")]["rec"]["work_units"] < rows[(ds, scene, f, "cold")]["rec"]["work_units"]
                      for f in moving)
        say(f"{ds:5s} {scene:10s} carried used fewer units than cold on every moving frame: {cheaper}")
tracked = [rows[k] for k in rows if k[3] == "previous" and k[2] >= 1 and rows[k]["reading"] in ("held", "corrected")]
say(f"contrast of every tracked carried fit: {min(r['rec']['contrast'] for r in tracked):.4f}-{max(r['rec']['contrast'] for r in tracked):.4f}")
noisy_stops = [(k, rows[k]["rec"]["outcome"], rows[k]["rec"]["work_units"]) for k in rows if k[0] == "d0" and k[3] == "previous" and k[2] >= 1 and rows[k]["reading"] in ("held", "corrected")]
say(f"noisy tracked carried stops: {sorted(set(o for _, o, _ in noisy_stops))}; units at the noise stop "
    f"{min(u for _, o, u in noisy_stops if o == 'NOISE_DISCREPANCY_REACHED')}-{max(u for _, o, u in noisy_stops if o == 'NOISE_DISCREPANCY_REACHED')}")
say(f"noisy cold stops, asymmetric and hook: {sorted(set(rows[k]['rec']['outcome'] for k in rows if k[0] == 'd0' and k[3] == 'cold' and k[1] != 'c_shape'))}")

say("\n== Seconds per work unit, GPU alone, and setup (elapsed minus fit seconds)")
rate = []
for key in fits:
    rec = rows[key]["rec"]
    if rec.get("gpu_alone") and rec.get("work_units"):
        rate.append((1000*rec["seconds"]/rec["work_units"], key, rec["outcome"], rec["elapsed_s"]-rec["seconds"]))
for ms, key, outcome, setup in sorted(rate):
    say(f"  {ms:6.2f} ms/unit  setup {setup:5.1f} s  {key} {outcome}")
say(f"setup over fits with the GPU alone: {min(r[3] for r in rate):.1f} to {max(r[3] for r in rate):.1f} s, median {statistics.median(r[3] for r in rate):.1f} s")
say(f"fits in use: {len(fits)}; with the GPU alone by my rule: {sum(alone(rows[k]['rec']) for k in fits)}; by the record: {sum(bool(rows[k]['rec']['gpu_alone']) for k in fits)}")

# ---------------------------------------------------------------- reruns, and wall stops left alone
say("\n== Reruns: first try against rerun")
for ds in SETS:
    for scene in CASES:
        for frame in FRAMES:
            folder = RUN/f"{ds}/sequence/{scene}/{frame}/previous"
            if not (folder/"record_first_try.json").is_file():
                continue
            first, now = read(folder/"record_first_try.json"), read(folder/"record.json")

            def text(r):
                if r.get("reading") == "unavailable":
                    return "unavailable"
                end = None if not r.get("usable") else 100*area_error(coeffs(r["final_curve"]), truth_of(scene, frame))
                return (f"{100*r['start_area_error']:.2f} -> " + ("gap" if end is None else f"{end:.3f}") +
                        f" {r['reading']}, {r['outcome']}, {r['work_units']} units, attempt {r['attempt']}, alone {alone(r)}")
            say(f"{ds:5s} {scene:10s} f{frame}: first {text(first)} || rerun {text(now)}")
say("Wall stops on a shared GPU among the fits in use, not rerun:")
for key in fits:
    rec = rows[key]["rec"]
    if rec["outcome"] == "TRIAL_WALL_LIMIT" and not rec["gpu_alone"]:
        say(f"  {key}: {rows[key]['reading']}, {rec['work_units']} units, {rec['seconds']:.1f} s")
say("Wall stops among first tries:")
for ds in SETS:
    for scene in CASES:
        for frame in FRAMES:
            p = RUN/f"{ds}/sequence/{scene}/{frame}/previous/record_first_try.json"
            if p.is_file() and read(p).get("outcome") == "TRIAL_WALL_LIMIT":
                say(f"  {ds} {scene} f{frame}: alone {alone(read(p))}")

# ---------------------------------------------------------------- noisy hook frame 3
say("\n== Noisy hook frame 3, the rerun")
folder = RUN/"d0/sequence/hook/3/previous"
rec = read(folder/"record.json")
attempt = attempt_of(folder, rec)
outline = coeffs(read(attempt/"returned_outline.json"))
z = points(outline, 4096)
ring = Polygon(np.c_[z.real, z.imag])
rows_h = trace_rows(rec)
say(f"returned outline valid {valid(outline)}, simple ring {ring.exterior.is_simple}; area error of the outline (filled even-odd) "
    f"{100*area_error(outline, truth_of('hook', 3)):.3f}%; last trace row {100*rows_h[-1]['area_error']:.3f}% at {rows_h[-1]['stage']}; "
    f"best trace row {100*min(r['area_error'] for r in rows_h):.3f}%; entry after crop {rec.get('entry_after_noise_cleanup')}")
stages = read(attempt/"stages.json")["stages"]
say("stage ends: " + ", ".join(f"{s['stage']} {100*area_error(coeffs(s['curve']), truth_of('hook', 3)):.2f}% valid {valid(coeffs(s['curve']))}" for s in stages))

# ---------------------------------------------------------------- noisy c_shape base check
say("\n== Noisy c_shape frame-0 base check, stage by stage")
rec = read(RUN/"d0/sequence/c_shape/0/cold/record.json")
saved = read(SAVED/"noisy_tg002/warmup_n1d0/c_shape__c4.json")
today = read(attempt_of(RUN/"d0/sequence/c_shape/0/cold", rec)/"stages.json")["stages"]
for i, s in enumerate(saved["stages"]):
    t = today[i] if i < len(today) else None
    loss = "none" if s["final_loss"] is None else f"{s['final_loss']:.6e}"
    say(f"  {s['stage']:16s} saved {s['accepted_steps']:3d} steps loss {loss} | " +
        ("—" if t is None else f"today {t['stage']:14s} {t['accepted_steps']:3d} steps loss {t['final_loss']:.6e} stop {t['stop']}"))
say(f"base check record: {({k: rec['noisy_base_check'][k] for k in ('same_stages', 'same_outcome', 'area_error_difference', 'same_settings', 'same_declared_noise', 'seconds', 'saved_seconds', 'passed')})}; GPU alone {alone(rec)}")
for scene in ("asymmetric", "hook"):
    b = read(RUN/f"d0/sequence/{scene}/0/cold/record.json")["noisy_base_check"]
    say(f"  {scene}: same stages {b['same_stages']}, outcome {b['same_outcome']}, difference {b['area_error_difference']}, passed {b['passed']}")

# ---------------------------------------------------------------- attempts and checks
say("\n== Attempts and checks")
tickets = sorted((RUN/"attempts").glob("*.json"))
kinds = {}
for p in tickets:
    t = read(p)
    slot = t["slot"]
    folder = RUN/slot
    kind = ("base" if slot.startswith("checks") else
            "rerun" if (folder/"record_first_try.json").is_file() and read(folder/"record.json").get("attempt") == t["attempt"] else
            "noisy c_shape after the pause" if slot.startswith("d0/sequence/c_shape") and t["attempt"] > 54 else "first pass")
    kinds[kind] = kinds.get(kind, 0)+1
say(f"{len(tickets)} tickets: {kinds}")
for name in ("base_driver_c857eea12", "base"):
    b = read(RUN/"checks"/name/"record.json")
    say(f"base check {name}: passed {b['passed']}, same stages {b['same_stages']}, outcome {b['same_outcome']}, "
        f"difference {b['area_error_difference']}, {b['seconds']:.1f} s")
f0 = read(RUN/"checks/frame0/qualification.json")
say(f"frame-0 control: passed {f0['passed']}, largest relative difference {max(f0['sealed_relative']):.2e}")
quals = [read(RUN/f"frames/{s}/{f}/qualification.json") for s in CASES for f in range(1, 6)]
say(f"{len(quals)} frames: all passed {all(q['passed'] for q in quals)}, worst refinement {max(max(q['refinement_relative']) for q in quals):.2e}, "
    f"{min(q['elapsed_s'] for q in quals):.0f} to {max(q['elapsed_s'] for q in quals):.0f} s")
n = read(RUN/"checks/noise/record.json")
say(f"noise check: passed {n['passed']}, realised {100*min(r['realized_min'] for r in n['rows']):.2f}% to {100*max(r['realized_max'] for r in n['rows']):.2f}%")
t = read(RUN/"checks/truths/record.json")
say(f"truth check: passed {t['passed']}, {sum(r['equal'] for r in t['rows'])} of {len(t['rows'])} equal")

# ---------------------------------------------------------------- activity 03, for comparison 3
say("\n== Activity 03 at 13.3: carried ends, frames 1-4")
for scene in ("asymmetric", "hook"):
    ends = [read(RUN03/f"sequence/{scene}/{f}/previous/record.json")["area_error"] for f in range(1, 5)]
    say(f"{scene}: {', '.join(f'{100*e:.4f}%' for e in ends)}")
