"""reviewer-claude, 21 December 2026: independent recount of activity 09's results. No fit, no forward solve.

Reads only the raw records of results/bem/deforming_target_c4/2026-12-21/, activity 07's records
(results/bem/turning_target_c4/2026-12-20/), the TG-002 inputs and git's history. It shares no code with the
driver, summarise_results.py or plot_tracking.py: curve evaluation, area error (missing plus excess over the true
area, 16384 samples, an invalid ring filled even-odd), polygon validity, the reading rule, the GPU-alone rule, the
decision rules 1-5, medians, the raw coefficient rate, the cap sweep and every count are written again here.

The registered forecast goes through the slider, which this script does not import. Its column in comparison 6
is checked two ways: the forecast arm's inputs (curve hashes) against the arm's own earlier outlines, and an
approximate point version (the same normal move, applied to the latest outline's points, without the slider).

    /home/drdeng/miniconda3/envs/EMNerf/bin/python -I \
        docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target/review_results_recount_reviewer_claude.py
"""
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/"results/bem/deforming_target_c4/2026-12-21"
RUN07 = ROOT/"results/bem/turning_target_c4/2026-12-20"
INPUTS = ROOT/"development_results/TG-002/inputs"
LENGTH, LINE, SAMPLES, STORED, CAP = .05, .05, 16384, 192, 259
CASES, FRAMES, MOVING = ("asymmetric", "hook", "c_shape"), range(6), range(1, 6)
ARMS = {"clean": ("cold", "previous", "forecast", "capped", "forecast_capped"),
        "d0": ("cold", "previous", "forecast", "capped")}
SCENES = {"clean": CASES, "d0": ("asymmetric", "hook")}
NAME = dict(cold="cold", previous="carry", forecast="forecast", capped="capped", forecast_capped="f+cap")
STEP = {1: "5", 2: "5", 3: "15", 4: "15", 5: "45"}
INF = float("inf")


def say(*parts):
    print(*parts, flush=True)


def read(path):
    return json.loads(Path(path).read_text())


def coeffs(record):
    return np.array(record["real"])+1j*np.array(record["imag"])


def pad(c, band=STORED):
    b = len(c)//2
    return c[b-band:b+band+1] if b >= band else np.pad(c, (band-b, band-b))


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


def shape_of_points(z):
    poly = Polygon(np.c_[z.real, z.imag]*LENGTH)
    if not poly.is_valid:
        fixed = make_valid(poly)
        poly = unary_union([g for g in getattr(fixed, "geoms", [fixed]) if g.geom_type == "Polygon" and g.area > 0])
    return poly


def valid(c, count=4096):
    z = points(c, count)
    return Polygon(np.c_[z.real, z.imag]).is_valid


def err(a, t):
    return (t.difference(a).area+a.difference(t).area)/t.area


def area_error(c, truth):
    return err(shape(c), shape(truth))


def reading(start, end):
    if end is None:
        return "no usable state"
    if end > LINE:
        return "miss"
    return "held" if start <= LINE else "corrected"


def truth_of(scene, frame, run=RUN):
    return coeffs(read(INPUTS/scene/"truth.json" if frame == 0 else run/f"frames/{scene}/{frame}/truth.json"))


def curve_hash(record):
    return hashlib.sha256(np.asarray(coeffs(record), dtype=complex).tobytes()).hexdigest()


def alone(rec):
    """My rule: no GPU compute process but the driver's own PID in either snapshot."""
    pid = str(rec["driver_pid"])
    return not [r for r in rec["gpu_compute_before"]+rec["gpu_compute_after"] if r.split(",")[0].strip() != pid]


def med(values):
    return statistics.median([INF if v is None else v for v in values])


def pc(x, d=2):
    return "–" if x is None else ("inf" if x == INF else f"{100*x:.{d}f}")


def un(x):
    return "–" if x is None else ("inf" if x == INF else f"{x:g}")


# ---------------------------------------------------------------- every slot
say("== Every slot, recounted: start -> end area error % (mine), my reading (record's), outcome, units, fit s, setup s")
R = {}
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        for f in FRAMES:
            truth = truth_of(scene, f)
            for arm in ARMS[ds]:
                folder = RUN/f"{ds}/sequence/{scene}/{f}/{arm}"
                if not (folder/"record.json").is_file():      # noisy cold: frame 0 only, as planned
                    continue
                rec = read(folder/"record.json")
                key = (ds, scene, f, arm)
                row = dict(rec=rec, folder=folder, fitted=False)
                if rec.get("reading") == "unavailable":
                    row.update(reading="unavailable", start=None, end=None)
                    R[key] = row
                    say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} unavailable ({rec['outcome']}); attempt {rec.get('attempt')}")
                    continue
                if rec.get("shared_with"):
                    src = read(RUN/rec["shared_record"])
                    same = src.get("final_curve") == rec.get("final_curve") and src.get("contrast") == rec.get("contrast")
                    row.update(reading=src["reading"], start=src.get("start_area_error"),
                               end=None if not rec.get("final_curve") else area_error(coeffs(rec["final_curve"]), truth))
                    R[key] = row
                    say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} shared with {NAME[rec['shared_with']]}: same outline and "
                        f"contrast {same}, end {pc(row['end'], 4)}")
                    continue
                if rec.get("frame0") == "given":
                    row.update(reading="given", start=0., end=area_error(coeffs(rec["final_curve"]), truth))
                    R[key] = row
                    say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} given, end {pc(row['end'], 6)}")
                    continue
                if rec.get("frame0") == "fitted":
                    cold = read(RUN/f"{ds}/sequence/{scene}/0/cold/record.json")
                    same = rec["final_curve"] == cold["final_curve"] and rec["contrast"] == cold["contrast"]
                    row.update(reading="fitted", start=cold.get("start_area_error"),
                               end=area_error(coeffs(rec["final_curve"]), truth))
                    R[key] = row
                    say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} fitted frame 0 = cold endpoint {same}, end {pc(row['end'], 4)}")
                    continue
                if rec.get("archive") or rec.get("reused_from"):
                    end = area_error(coeffs(rec["final_curve"]), truth)
                    row.update(reading=reading(rec["start_area_error"], end), start=rec["start_area_error"], end=end)
                    R[key] = row
                    say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} {'archive' if rec.get('archive') else 'reused from 07'}: "
                        f"end {pc(end, 4)} {row['reading']} (rec {rec['reading']})")
                    continue
                start = coeffs(rec["start"]["curve"])
                s = area_error(start, truth)
                final = coeffs(rec["final_curve"]) if rec.get("usable") else None
                e = None if final is None else area_error(final, truth)
                row.update(fitted=True, start=s, end=e, reading=reading(s, e))
                R[key] = row
                setup = rec["elapsed_s"]-rec["seconds"]
                say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} {pc(s, 3):>7s} -> {pc(e, 4):>8s} {row['reading']} "
                    f"(rec {rec['reading']}, rec start {pc(rec['start_area_error'], 3)}, end {pc(rec.get('area_error'), 4)}) | "
                    f"{rec['outcome']} | {rec['work_units']} u | {rec['accepted_steps']} steps | {rec['seconds']:.1f} s | "
                    f"setup {setup:.1f} s | alone {alone(rec)} (rec {rec['gpu_alone']}) | attempt {rec['attempt']}")

mismatch = [k for k, r in R.items() if r["fitted"] and (r["reading"] != r["rec"]["reading"]
            or abs(r["start"]-r["rec"]["start_area_error"]) > 1e-6
            or (r["end"] is None) != (r["rec"].get("area_error") is None)
            or (r["end"] is not None and abs(r["end"]-r["rec"]["area_error"]) > 1e-6))]
say(f"\nfitted slots: {sum(r['fitted'] for r in R.values())}; readings, starts or ends differing from the record by more "
    f"than 1e-6: {mismatch or 'none'}")

# ---------------------------------------------------------------- starts: who fed whom
say("\n== Starts: each arm from its own last outline (carry, capped) or its own forecast (forecast, f+cap)")
problems = []
for key, r in R.items():
    ds, scene, f, arm = key
    if not r["fitted"] or arm == "cold":
        continue
    rec = r["rec"]
    start = pad(coeffs(rec["start"]["curve"]))
    if arm in ("previous", "capped"):
        before = R[(ds, scene, f-1, arm)]["rec"]
        ok = np.max(np.abs(start-pad(coeffs(before["final_curve"])))) == 0 and rec["start"]["contrast"] == before["contrast"]
        if not ok:
            problems.append(key)
        continue
    fc = read(r["folder"]/"forecast.json")
    older, latest = R[(ds, scene, f-2, arm)]["rec"], R[(ds, scene, f-1, arm)]["rec"]
    inputs = curve_hash(older["final_curve"]) == fc["older_curve_sha256"] and curve_hash(latest["final_curve"]) == fc["latest_curve_sha256"]
    same_start = np.max(np.abs(start-pad(coeffs(fc["start"])))) == 0 and rec["start"]["contrast"] == latest["contrast"] == fc["contrast"]
    fallback = np.max(np.abs(start-pad(coeffs(latest["final_curve"])))) == 0
    zero_move = older["final_curve"] == latest["final_curve"]        # two equal inputs: the forecast is the latest
    if not (inputs and same_start and (fallback == bool(fc["fallback"]) == bool(rec["forecast_fallback"])
                                       or (zero_move and fallback and not fc["fallback"]))):
        problems.append(key)
    say(f"{ds:5s} {scene:10s} f{f} {NAME[arm]:8s} inputs = own frames {f-2},{f-1} {inputs}; start = forecast.json {same_start}; "
        f"start equals latest outline {fallback} (fallback flag {fc['fallback']}); inputs equal {zero_move}; "
        f"move rms {1000*fc['move_rms_m']:.3f} mm; {fc['seconds']:.3f} s; refused: {(fc['refused'] or '')[:60]}")
say(f"start provenance problems: {problems or 'none'}")
say("c_shape's frame-2 forecasts take the given frame 0 as older: "
    + ", ".join(f"{arm} {R[('clean', 'c_shape', 0, arm)]['reading']}" for arm in ("forecast", "forecast_capped")))

# ---------------------------------------------------------------- traces
def rows_of(rec, run=RUN):
    if not rec.get("trace"):
        return None
    base = ROOT/rec["trace_root"] if rec.get("trace_root") else run
    return read(base/rec["trace"])["rows"]


def first_and_stays(rows):
    first = next((x["work_units"] for x in rows if x["area_error"] <= LINE), None)
    stays = None
    for i in range(len(rows)):
        if all(x["area_error"] <= LINE for x in rows[i:]):
            stays = rows[i]["work_units"]
            break
    return first, stays


say("\n== Traces against saved outlines (first row vs start, stage ends vs stage outlines, last row vs end), worst |difference|")
worst = [0., 0., 0.]
for key, r in R.items():
    if not r["fitted"] or not r["rec"].get("trace"):
        continue
    ds, scene, f, arm = key
    rows, rec, truth = rows_of(r["rec"]), r["rec"], truth_of(scene, f)
    entry = coeffs(rec["start"]["curve"])
    if ds == "d0":                                   # the noisy policy crops the entry to band 64 before stage 1
        c = pad(entry).copy()
        c[np.abs(np.arange(-STORED, STORED+1)) > 64] = 0
        entry = c
    worst[0] = max(worst[0], abs(rows[0]["area_error"]-area_error(entry, truth)))
    stages = read(RUN/rec["stages_file"])["stages"]
    for s in stages:
        mine = [x for x in rows if x["stage"] == s["stage"]]
        if mine and s.get("curve"):
            worst[1] = max(worst[1], abs(mine[-1]["area_error"]-area_error(coeffs(s["curve"]), truth)))
    if rec.get("usable"):
        worst[2] = max(worst[2], abs(rows[-1]["area_error"]-r["end"]))
    r["first"], r["stays"] = first_and_stays(rows)
    r["rows"] = rows
say(f"first row {worst[0]:.1e}; stage ends {worst[1]:.1e}; last row {worst[2]:.1e}")

say("\n== Unusable ends: is the returned outline valid, and what is its area error?")
for key, r in R.items():
    if r["fitted"] and r["end"] is None:
        att = r["folder"]/f"attempt-{r['rec']['attempt']:03}"
        out = coeffs(read(att/"returned_outline.json"))
        z = points(out, 4096)
        ring = Polygon(np.c_[z.real, z.imag])
        say(f"{key}: returned outline exists; valid {valid(out)}, simple ring {ring.exterior.is_simple}; area error "
            f"(filled even-odd) {pc(area_error(out, truth_of(key[1], key[2])))}%; contrast {r['rec']['contrast']:.3f}")

# ---------------------------------------------------------------- identity check
say("\n== Identity check, again: capped frame-1 rows against carry's frame-1 rows up to the cap's stop")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        cap, car = R[(ds, scene, 1, "capped")], R[(ds, scene, 1, "previous")]
        last = cap["rows"][-1]["work_units"]
        prefix = [x for x in car["rows"] if x["work_units"] <= last]
        same = len(prefix) == len(cap["rows"]) and all(
            (a["stage"], a["iteration"], a["work_units"]) == (b["stage"], b["iteration"], b["work_units"])
            for a, b in zip(cap["rows"], prefix))
        diff = max(abs(a["area_error"]-b["area_error"]) for a, b in zip(cap["rows"], prefix))
        say(f"{ds:5s} {scene:10s}: {len(cap['rows'])} rows, same rows {same}, largest area difference {diff:.1e}, "
            f"stop {cap['rec']['outcome']} at {last} units; capped end {pc(cap['end'], 4)} vs carry row {pc(prefix[-1]['area_error'], 4)}")

# ---------------------------------------------------------------- the cap
say("\n== The capped arms: units, steps, outcome, fit s, setup s, total s (forecast s added for f+cap)")
cap_rows = []
for key, r in R.items():
    if r["fitted"] and key[3] in ("capped", "forecast_capped"):
        rec = r["rec"]
        fs = rec.get("forecast_seconds") or 0.
        setup = rec["elapsed_s"]-rec["seconds"]
        cap_rows.append((key, rec["work_units"], rec["accepted_steps"], rec["outcome"], rec["seconds"], setup,
                         rec["seconds"]+setup+fs, rec["fit_units"]))
for c in cap_rows:
    say(f"  {c[0]}: {c[1]} u, {c[2]} steps, {c[3]}, fit {c[4]:.2f} s, setup {c[5]:.2f} s, total {c[6]:.2f} s, fit_units {c[7]}")
say(f"units {sorted(set(c[1] for c in cap_rows))}; steps {sorted(set(c[2] for c in cap_rows))}; outcomes "
    f"{sorted(set(c[3] for c in cap_rows))}; fit_units {sorted(set(c[7] for c in cap_rows))}")
for label, pick in (("capped, frames 1-4", lambda k: k[3] == "capped" and k[2] <= 4),
                    ("capped, all frames", lambda k: k[3] == "capped"),
                    ("f+cap, all frames", lambda k: k[3] == "forecast_capped"),
                    ("f+cap, without clean asymmetric f4-5", lambda k: k[3] == "forecast_capped" and not (k[1] == "asymmetric" and k[2] >= 4))):
    sel = [c for c in cap_rows if pick(c[0])]
    say(f"{label}: fit {min(c[4] for c in sel):.2f}-{max(c[4] for c in sel):.2f} s, setup {min(c[5] for c in sel):.2f}-"
        f"{max(c[5] for c in sel):.2f} s, total {min(c[6] for c in sel):.2f}-{max(c[6] for c in sel):.2f} s, median total "
        f"{statistics.median(c[6] for c in sel):.2f} s over {len(sel)} fits")
for ds in ("clean", "d0"):
    tracked = [R[(ds, s, f, "previous")] for s in SCENES[ds] for f in MOVING if R[(ds, s, f, "previous")]["reading"] in ("held", "corrected")]
    say(f"{ds} carry on its tracked frames: {min(t['rec']['work_units'] for t in tracked)}-{max(t['rec']['work_units'] for t in tracked)} u, "
        f"{min(t['rec']['seconds'] for t in tracked):.1f}-{max(t['rec']['seconds'] for t in tracked):.1f} s, setup "
        f"{min(t['rec']['elapsed_s']-t['rec']['seconds'] for t in tracked):.1f}-{max(t['rec']['elapsed_s']-t['rec']['seconds'] for t in tracked):.1f} s")
colds = [r for k, r in R.items() if r["fitted"] and k[3] == "cold"]
say(f"cold setup {min(r['rec']['elapsed_s']-r['rec']['seconds'] for r in colds):.2f}-{max(r['rec']['elapsed_s']-r['rec']['seconds'] for r in colds):.2f} s over {len(colds)} fits")

# ---------------------------------------------------------------- seconds per unit, walls
say("\n== Milliseconds per work unit, every fit, slowest first; fit-clock wall overruns")
rate = sorted(((1000*r["rec"]["seconds"]/r["rec"]["work_units"], k, r["rec"]["outcome"], r["rec"]["work_units"], r["rec"]["seconds"])
               for k, r in R.items() if r["fitted"]), reverse=True)
for ms, k, o, w, s in rate[:14]:
    say(f"  {ms:8.1f} ms/u  {k}  {o}  {w} u  {s:.1f} s")
say(f"  median over all {len(rate)} fits: {statistics.median(x[0] for x in rate):.1f} ms/u")
say(f"fits past 120 s on the fit clock: {[(k, round(s, 1)) for _, k, _, _, s in rate if s > 120]}")
say(f"outcome TRIAL_WALL_LIMIT: {[k for k, r in R.items() if r['fitted'] and r['rec']['outcome'] == 'TRIAL_WALL_LIMIT']}")
say(f"NUMERICAL_FAILURE: {[(k, pc(r['end'])) for k, r in R.items() if r['fitted'] and r['rec']['outcome'] == 'NUMERICAL_FAILURE']}")
say(f"GPU alone by my rule: {sum(alone(r['rec']) for r in R.values() if r['fitted'])} of {sum(r['fitted'] for r in R.values())}")
say("Run order of the clean asymmetric fits from frame 3 (attempt, slot, ms/u): " + "; ".join(
    f"{r['rec']['attempt']} f{k[2]} {NAME[k[3]]} {1000*r['rec']['seconds']/r['rec']['work_units']:.0f}"
    for k, r in sorted(R.items(), key=lambda kv: kv[1]['rec'].get('attempt') or 0)
    if r["fitted"] and k[0] == "clean" and k[1] == "asymmetric" and k[2] >= 3))

# ---------------------------------------------------------------- rules
def seq(ds, scene, arm):
    return {f: R[(ds, scene, f, arm)] for f in FRAMES}


def good(r):
    return r["reading"] in ("held", "corrected")


def ended(r):
    return r["end"] is not None and r["end"] <= LINE


def handed(r):
    return r["rec"]["work_units"] if r["fitted"] and ended(r) else None


say("\n== Rule 1")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        c = seq(ds, scene, "previous")
        largest = None
        for f in MOVING:
            if not good(c[f]):
                break
            largest = STEP[f]
        tracked_ends = [c[f]["end"] for f in MOVING if good(c[f])]
        say(f"{ds:5s} {scene:10s} {[c[f]['reading'] for f in MOVING]}; all five {all(good(c[f]) for f in MOVING)}; "
            f"largest step tracked {largest}°-sized; tracked ends up to {pc(max(tracked_ends), 3)}%")

say("\n== Rule 2 (frames 2-5): start (f2, f4 strictly lower; median <= 0.75 carry), accuracy, speed; reported: hand-over, work")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        a, b = seq(ds, scene, "forecast"), seq(ds, scene, "previous")
        F = (2, 3, 4, 5)
        st = lambda s, f: INF if s[f]["start"] is None else s[f]["start"]
        strict = all(st(a, f) < st(b, f) for f in (2, 4))
        ma, mb = med([a[f]["start"] for f in F]), med([b[f]["start"] for f in F])
        acc = all(good(a[f]) for f in F if good(b[f]))
        fa, fb = med([a[f].get("first") for f in F]), med([b[f].get("first") for f in F])
        sa, sb = med([a[f].get("stays") for f in F]), med([b[f].get("stays") for f in F])
        ha, hb = med([handed(a[f]) for f in F]), med([handed(b[f]) for f in F])
        wa = sum(a[f]["rec"].get("work_units") or 0 for f in F if a[f]["fitted"])
        wb = sum(b[f]["rec"].get("work_units") or 0 for f in F if b[f]["fitted"])
        sooner = strict and ma <= .75*mb and acc and fa < fb and sa < sb
        say(f"{ds:5s} {scene:10s} start: f2 {pc(st(a, 2))}·{pc(st(b, 2))}, f4 {pc(st(a, 4))}·{pc(st(b, 4))}, strict {strict}; "
            f"median {pc(ma, 3)}·{pc(mb, 3)} (ratio {ma/mb if mb not in (0, INF) else 'n/a'}); accuracy {acc}; first {un(fa)}·{un(fb)}; "
            f"stays {un(sa)}·{un(sb)}; SOONER {sooner} | handed {un(ha)}·{un(hb)} lower {ha < hb}; work f2-5 {wa}·{wb} "
            f"(fitted frames only; {'carry has unavailable frames' if any(b[f]['reading'] == 'unavailable' for f in F) else 'all fitted'})")

say("\n== Rule 3 (frames 1-5): on every frame carry reads held/corrected, the arm ends within 5%")
for ds in ("clean", "d0"):
    for arm in [x for x in ("capped", "forecast_capped") if x in ARMS[ds]]:
        for scene in SCENES[ds]:
            o, c = seq(ds, scene, arm), seq(ds, scene, "previous")
            kept = [f for f in MOVING if good(c[f])]
            lost = [f for f in kept if not ended(o[f])]
            say(f"{ds:5s} {scene:10s} {NAME[arm]:6s}: carry passes {kept}; lost {lost}; HANDS OVER {not lost}; ends "
                + " ".join(f"{f}:{pc(o[f]['end'], 3)}" for f in MOVING))

say("\n== Rule 4 (clean, frames 2-5): f+cap against capped")
for scene in CASES:
    a, b = seq("clean", scene, "forecast_capped"), seq("clean", scene, "capped")
    F = (2, 3, 4, 5)
    strict = all(a[f]["start"] < b[f]["start"] for f in (2, 4))
    ma, mb = med([a[f]["start"] for f in F]), med([b[f]["start"] for f in F])
    kept = all(ended(a[f]) for f in F if ended(b[f]))
    capped_hands = [f for f in F if ended(b[f])]
    more = [f for f in F if ended(a[f]) and not ended(b[f])]
    fallbacks = [f for f in F if a[f]["rec"].get("forecast_fallback")]
    say(f"{scene:10s}: f2 {pc(a[2]['start'])}·{pc(b[2]['start'])}, f4 {pc(a[4]['start'])}·{pc(b[4]['start'])} strict {strict}; "
        f"median {pc(ma, 3)}·{pc(mb, 3)}, {100*(1-ma/mb):.2f}% lower (needs 25%); capped hands over {capped_hands}; kept {kept}; "
        f"extra {more}; HELPS {strict and ma <= .75*mb and kept}; forecast fell back on {fallbacks}; ends "
        + " ".join(f"{f}:{pc(a[f]['end'], 3)}·{pc(b[f]['end'], 3)}" for f in F))

say("\n== Rule 5: frame 5 end % by arm")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        say(f"{ds:5s} {scene:10s}: " + ", ".join(f"{NAME[a]} {pc(R[(ds, scene, 5, a)]['end'])} {R[(ds, scene, 5, a)]['reading']}"
                                                for a in ARMS[ds] if (ds, scene, 5, a) in R))

# ---------------------------------------------------------------- comparison 2
say("\n== Comparison 2: carry against cold (clean, frames 1-4)")
ratios = []
for scene in CASES:
    for f in range(1, 5):
        c, k = R[("clean", scene, f, "previous")], R[("clean", scene, f, "cold")]
        if good(c):
            ratios.append((c["rec"]["work_units"]/k["rec"]["work_units"], scene, f))
cold14 = [R[("clean", s, f, "cold")] for s in CASES for f in range(1, 5)]
say(f"cold f1-4: ends {pc(min(r['end'] for r in cold14), 3)}-{pc(max(r['end'] for r in cold14), 3)}%, units "
    f"{min(r['rec']['work_units'] for r in cold14)}-{max(r['rec']['work_units'] for r in cold14)}, "
    f"{min(r['rec']['seconds'] for r in cold14):.1f}-{max(r['rec']['seconds'] for r in cold14):.1f} s, first within "
    f"{min(r['first'] for r in cold14)}-{max(r['first'] for r in cold14)} u")
say("carry/cold units on carry's tracked frames: " + ", ".join(f"{s} f{f} {x:.2f}" for x, s, f in ratios))
car = [R[("clean", s, f, "previous")] for s in CASES for f in range(1, 5) if good(R[("clean", s, f, "previous")])]
say(f"carry first within on tracked frames: {sorted(r['first'] for r in car)}")

# ---------------------------------------------------------------- comparison 5
say("\n== Comparison 5: 09 against 07, carry and cold, end % (my scorer on both runs' outlines) and first within (units)")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        for f in MOVING:
            parts = []
            for arm in ("previous", "cold"):
                for run, label in ((RUN, "09"), (RUN07, "07")):
                    rec = read(run/f"{ds}/sequence/{scene}/{f}/{arm}/record.json") if (run/f"{ds}/sequence/{scene}/{f}/{arm}/record.json").is_file() else None
                    if rec is None:
                        parts.append(f"{label} {NAME[arm]} –")
                        continue
                    if rec.get("reading") == "unavailable":
                        parts.append(f"{label} {NAME[arm]} unavailable")
                        continue
                    e = area_error(coeffs(rec["final_curve"]), truth_of(scene, f, run)) if rec.get("final_curve") else None
                    rows = rows_of(rec, run)
                    first = first_and_stays(rows)[0] if rows else None
                    parts.append(f"{label} {NAME[arm]} {pc(e)} {un(first)}u")
            say(f"{ds:5s} {scene:10s} f{f}: " + " | ".join(parts))

# ---------------------------------------------------------------- comparison 6
def equal_arc_points(c, n=8192):
    z = points(pad(c), 16*n)
    s = np.r_[0, np.cumsum(np.abs(np.diff(np.r_[z, z[0]])))]
    u = np.linspace(0, s[-1], n, endpoint=False)
    zz = np.r_[z, z[0]]
    return np.interp(u, s, zz.real)+1j*np.interp(u, s, zz.imag)


def point_forecast(older, latest, band=11, n=8192):
    """The registered normal move (equal arc, best cyclic match, normal projection, band-11 fit), applied once to
    the latest outline's points. No slider: an approximation of the arm's forecast."""
    a, b = equal_arc_points(older, n), equal_arc_points(latest, n)
    best = min(range(0, n, 8), key=lambda k: np.mean(np.abs(np.roll(a, -k)-b)**2))
    best = min(range(best-8, best+9), key=lambda k: np.mean(np.abs(np.roll(a, -k)-b)**2))
    a = np.roll(a, -best)
    t = np.roll(b, -1)-np.roll(b, 1)
    normal = -1j*t/np.abs(t)
    move = np.real((b-a)*np.conj(normal))
    theta = 2*np.pi*np.arange(n)/n
    h = np.arange(1, band+1)
    basis = np.column_stack((np.ones(n), np.cos(np.outer(theta, h)), np.sin(np.outer(theta, h))))
    fitted = basis@np.linalg.lstsq(basis, move, rcond=None)[0]
    return b+fitted*normal


say("\n== Comparison 6: start % from carry's outlines: raw 2B-A (valid?) · point version of the registered move · forecast arm's own start · carry")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        for f in (2, 3, 4, 5):
            A, B = R[(ds, scene, f-2, "previous")], R[(ds, scene, f-1, "previous")]
            fa = R[(ds, scene, f, "forecast")]
            if not (A["rec"].get("final_curve") and B["rec"].get("final_curve")) or A["reading"] == "unavailable" or B["reading"] == "unavailable":
                say(f"{ds:5s} {scene:10s} f{f}: no carry inputs; forecast arm {pc(fa['start'])}")
                continue
            truth = truth_of(scene, f)
            a, b = pad(coeffs(A["rec"]["final_curve"])), pad(coeffs(B["rec"]["final_curve"]))
            raw = 2*b-a
            ok = valid(raw)
            approx = point_forecast(a, b)
            z = approx[::2]
            approx_valid = Polygon(np.c_[z.real, z.imag]).is_valid
            pe = err(shape_of_points(approx), shape(truth))
            say(f"{ds:5s} {scene:10s} f{f}: raw {pc(area_error(raw, truth), 3)} ({'valid' if ok else 'INVALID'}) · point "
                f"{pc(pe, 3)} ({'valid' if approx_valid else 'invalid'}) · forecast arm {pc(fa['start'], 3)}"
                f"{' (fell back)' if fa['rec'].get('forecast_fallback') else ''} · carry {pc(area_error(b, truth), 3)}")

# ---------------------------------------------------------------- comparison 7
say("\n== Comparison 7: from carry's traces, the area error % of the last row with units <= w (a cap of w+12 hands it over)")
for ds in ("clean", "d0"):
    for scene in SCENES[ds]:
        for f in MOVING:
            r = R[(ds, scene, f, "previous")]
            if not r.get("rows"):
                say(f"{ds:5s} {scene:10s} f{f}: no trace")
                continue
            vals = []
            for w in (190, 247, 304, 361):
                kept = [x for x in r["rows"] if x["work_units"] <= w]
                vals.append(f"{pc(kept[-1]['area_error'], 2)}{'' if kept[-1]['area_error'] <= LINE else ' x'}")
            say(f"{ds:5s} {scene:10s} f{f}: " + " | ".join(vals) + f" || capped {pc(R[(ds, scene, f, 'capped')]['end'])}, "
                f"capped start {pc(R[(ds, scene, f, 'capped')]['start'])} vs carry start {pc(r['start'])}")

# ---------------------------------------------------------------- attempts, checks, code
say("\n== Attempts and code")
tickets = [read(p) for p in sorted((RUN/"attempts").glob("*.json"))]
used = {r["rec"]["attempt"] for r in R.values() if r["fitted"]}
say(f"{len(tickets)} tickets; production fits {len(used)}; tickets not behind a production record: "
    f"{[t['slot'] for t in tickets if t['attempt'] not in used]}; unavailable slots: "
    f"{[k for k, r in R.items() if r['reading'] == 'unavailable']}")
commits = {}
for t in tickets:
    commits[t["commit"][:9]] = commits.get(t["commit"][:9], 0)+1
say(f"ticket HEAD commits: {commits}; ticket driver hashes: {sorted(set(t['driver_sha256'][:12] for t in tickets))}")
d09 = {r["rec"].get("d09_driver_sha256", "")[:12] for r in R.values() if r["fitted"]}
c4 = {r["rec"].get("c4_driver_sha256", "")[:12] for r in R.values() if r["fitted"]}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


blob = hashlib.sha256(subprocess.run(["git", "show", "d0551a5fd:experiments/comparison/track_deforming_target_c4.py"],
                                     cwd=ROOT, capture_output=True).stdout).hexdigest()[:12]
say(f"production records' 09 driver hash {d09}; the file at d0551a5fd hashes {blob}; 07 driver hash in records {c4}")
paths = ["solvers", "experiments/benchmark", "experiments/cleaned_interface/benchmark.py", "experiments/comparison"]
for c in commits:
    diff = git("diff", "--stat", "d0551a5fd", c, "--", *paths)
    say(f"code paths changed between d0551a5fd and ticket commit {c}: {diff.splitlines()[-1] if diff else 'none'}")
frames = [read(RUN/f"frames/{s}/{f}/record.json") for s in CASES for f in MOVING]
say(f"catalog driver hashes: {sorted(set(x['driver_sha256'][:12] for x in frames))}")
quals = [read(RUN/f"frames/{s}/{f}/qualification.json") for s in CASES for f in MOVING]
say(f"{len(quals)} catalogs passed {all(q['passed'] for q in quals)}; worst N1024/N2048 {max(max(q['refinement_relative']) for q in quals):.2e}")
f0 = read(RUN/"checks/frame0/qualification.json")
say(f"frame-0 control passed {f0['passed']}, largest relative difference {max(f0['sealed_relative']):.2e}")
b = read(RUN/"checks/base/record.json")
say(f"base check passed {b['passed']}, same stages {b.get('same_stages')}, outcome {b.get('same_outcome')}, difference "
    f"{b.get('area_error_difference')}, {b['seconds']:.1f} s, {b['work_units']} u")
t = read(RUN/"checks/truths/record.json")
say(f"truth check passed {t['passed']}: " + json.dumps({k: v for k, v in t.items() if k not in ('rows', 'd09_driver_sha256')})[:300])
steps = [abs(x.get("step_area_error", 0)-x.get("turn_area_error_07", 0)) for x in t["rows"] if "turn_area_error_07" in x]
say(f"largest step vs 07 turn difference in the truth check: {max(steps) if steps else 'field not found'}")
n = read(RUN/"checks/noise/record.json")
lo, hi = min(r["realized_min"] for r in n["rows"]), max(r["realized_max"] for r in n["rows"])
say(f"noise check passed {n['passed']}; realised {100*lo:.2f}% to {100*hi:.2f}%")
realised = [x for k, r in R.items() if k[0] == "d0" and r["fitted"] for x in r["rec"]["realized_noise_relative"]]
say(f"realised noise in the noisy fit records: {100*min(realised):.2f}% to {100*max(realised):.2f}%")
fc = read(RUN/"checks/forecast/record.json")
say(f"forecast check passed {fc['passed']}; repeats table {all(r['repeats_table'] for r in fc['rows'])}")
nf = read(RUN/"checks/noisy_frame0/record.json")
say(f"noisy frame-0 check: passed {nf['passed']}, reused {nf.get('reused')}")
