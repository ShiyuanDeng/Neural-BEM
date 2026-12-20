"""reviewer-claude, 20 December 2026: independent recount of activity 03's results. No fit, no data generation.

Reads only the raw records of results/bem/turning_target/2026-12-20/, the sealed TG-002 truths, the frame truths and
qualifications, and the saved zero-move anchors. It shares no code with the driver: curve evaluation, rigid moves,
area error (missing plus excess over true area, 16384 samples, an invalid ring filled even-odd as in the scorer),
the held/corrected/miss reading, the corrected-only range rule and every count are written again here.

    python docs/iterations/assess_shape_tracking_ideas/03_test_tracking_a_turning_target_from_a_known_first_frame/review_results_recount_reviewer_claude.py
"""
import glob
import json
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/"results/bem/turning_target/2026-12-20"
TG = ROOT/"development_results/TG-002/inputs"
LENGTH, LINE, SAMPLES = .05, .05, 16384
SCENES = ("kite", "peanut", "star", "asymmetric", "c_shape", "hook", "cross", "cog", "aphex_twin")
MOVES = [("shift", n) for n in (1, 2, 4, 8)]+[("turn", n) for n in (5, 15, 45)]
ANGLES = (0, 5, 10, 25, 40, 85)


def say(*parts):
    print(*parts, flush=True)


def coeffs(record):
    return np.array(record["real"])+1j*np.array(record["imag"])


def points(c, count=SAMPLES):
    band = len(c)//2
    spectrum = np.zeros(count, complex)
    spectrum[np.arange(-band, band+1) % count] = c
    return np.fft.ifft(spectrum)*count


def shape(c, count=SAMPLES):
    z = LENGTH*points(c, count)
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


def centroid(c, count=4096):
    z = points(c, count)
    p = Polygon(np.c_[z.real, z.imag]).centroid
    return complex(p.x, p.y)


def rigid(c, pivot, degrees=0., shift_mm=0.):
    """Turn a coefficient set about ``pivot`` and shift it along +x, written again from the definition."""
    phase = np.exp(1j*np.deg2rad(degrees))
    out = c*phase
    band = len(c)//2
    out[band] += (1-phase)*pivot+shift_mm/(1000*LENGTH)
    return out


def reading(start, end):
    if end is None:
        return "no usable state"
    if end > LINE:
        return "miss"
    return "held" if start <= LINE else "corrected"


def pad(c, band):
    out = np.zeros(2*band+1, complex)
    b = len(c)//2
    out[band-b:band+b+1] = c
    return out


# ---------------------------------------------------------------- base check, frame-zero control, frames
say("== Base check")
base = json.loads((RUN/"checks/base/record.json").read_text())
say({k: base[k] for k in ("same_stages", "same_outcome", "area_error", "saved_area_error", "area_error_difference", "passed", "elapsed_s")})
say("\n== Frame-zero control and frame qualifications")
q0 = json.loads((RUN/"checks/frame0/qualification.json").read_text())
sealed = json.loads((TG/"asymmetric/c13.3/observations.json").read_text())
gen = json.loads((RUN/"checks/frame0/observations.json").read_text())
same_freq = list(gen["frequencies_hz"]) == list(sealed["frequencies_hz"])
e = np.array(sealed["observed_real"])+1j*np.array(sealed["observed_imag"])
a = np.array(gen["observed_real"])+1j*np.array(gen["observed_imag"])
rel = np.linalg.norm(e-a, axis=0)/np.linalg.norm(e, axis=0)
say(f"frame 0 (asymmetric): passed {q0['passed']}; same frequencies {same_freq} ({len(gen['frequencies_hz'])}); "
    f"max relative difference recomputed {rel.max():.3g} over {rel.size} frequencies (recorded {max(q0['sealed_relative']):.3g}); "
    f"N1024/N2048 max {max(q0['refinement_relative']):.3g}; {q0['elapsed_s']:.1f} s")
worst = 0.
for case in ("asymmetric", "hook"):
    src = coeffs(json.loads((TG/case/"truth.json").read_text()))
    pivot = centroid(src)
    for n in range(1, 6):
        folder = RUN/"frames"/case/str(n)
        q = json.loads((folder/"qualification.json").read_text())
        truth = coeffs(json.loads((folder/"truth.json").read_text()))
        expected = rigid(src, pivot, ANGLES[n])
        worst = max(worst, max(q["refinement_relative"]))
        say(f"{case} frame {n} ({ANGLES[n]}°): passed {q['passed']}, N1024/N2048 max {max(q['refinement_relative']):.3g}, "
            f"truth = sealed turned {ANGLES[n]}° about the centroid: max coefficient difference {np.abs(truth-expected).max():.2e}; "
            f"area error of turned truth vs frame truth {area_error(expected, truth):.2e}; driver {q['driver_sha256'][:8]}")
say(f"worst N1024/N2048 over the ten frames: {worst:.3g}")

# ---------------------------------------------------------------- Part A
say("\n== Part A, every moved start")
partA = {}
for scene in SCENES:
    truth = coeffs(json.loads((TG/scene/"truth.json").read_text()))
    pivot = centroid(truth)
    for kind, n in MOVES:
        rec = json.loads((RUN/"moves"/scene/f"{kind}-{n}"/"record.json").read_text())
        start = coeffs(rec["start"]["curve"])
        expected = rigid(truth, pivot, degrees=-n if kind == "turn" else 0, shift_mm=n if kind == "shift" else 0)
        s_err = area_error(start, truth)
        end = None if not rec["usable"] else area_error(coeffs(rec["final_curve"]), truth)
        mine = reading(s_err, end)
        partA[(scene, kind, n)] = dict(start=s_err, end=end, reading=mine, outcome=rec["outcome"], rec=rec)
        say(f"{scene:10s} {kind}-{n}: start {100*s_err:8.3f}% (recorded {100*rec['start_area_error']:8.3f}%, move exact: "
            f"{np.abs(start-expected).max() < 1e-12}) -> end " + ("unusable" if end is None else f"{100*end:7.3f}% (recorded {100*rec['area_error']:7.3f}%)")
            + f" | {mine} (recorded {rec['reading']}) | {rec['outcome']} {rec['seconds']:.1f} s | entry diffs "
            f"{rec['entry_check']['configuration_difference']}, {rec['entry_check']['accepted_state_0_difference']}")
say("\n== Part A counts by step")
for kind, n in MOVES:
    rows = [partA[(s, kind, n)] for s in SCENES]
    c = {r: sum(x["reading"] == r for x in rows) for r in ("corrected", "held", "miss", "no usable state")}
    say(f"{kind}-{n}: corrected {c['corrected']}, held {c['held']}, missed {c['miss']}, unusable {c['no usable state']}")
total = {r: sum(x["reading"] == r for x in partA.values()) for r in ("corrected", "held", "miss", "no usable state")}
say(f"total: {total}; readings agree with the records in {sum(x['reading'] == x['rec']['reading'] for x in partA.values())} of 63")
outcomes = {}
for x in partA.values():
    outcomes[x["outcome"]] = outcomes.get(x["outcome"], 0)+1
say(f"outcomes: {outcomes}; wall stops: " + ", ".join(f"{s} {k}-{n} ({x['reading']})" for (s, k, n), x in partA.items() if x["outcome"] == "TRIAL_WALL_LIMIT"))
say("\n== Part A corrected-only ranges (largest corrected before the first miss or gap, holds skipped)")
saved = json.loads((RUN/"corrected_ranges.json").read_text())
for scene in SCENES:
    out = {}
    for kind in ("shift", "turn"):
        largest = gap = None
        for k, n in MOVES:
            if k != kind:
                continue
            r = partA[(scene, k, n)]["reading"]
            if r == "corrected":
                largest = n
            elif r != "held":
                gap = n
                break
        out[kind] = (largest, gap)
    say(f"{scene:10s} shift: largest {out['shift'][0]}, first miss {out['shift'][1]} | turn: largest {out['turn'][0]}, first miss {out['turn'][1]} | "
        f"saved: {saved.get(scene, saved) if isinstance(saved, dict) and scene in saved else '(see file)'}")
say("\n== Part A zero-move anchors")
for scene in SCENES:
    hits = sorted(glob.glob(str(ROOT/f"results/bem/truth_band_starts/2026-12-19/**/{scene}*/**/record.json"), recursive=True)) + \
        sorted(glob.glob(str(ROOT/f"results/bem/truth_band_starts/2026-12-19/**/{scene}*.json"), recursive=True))
    say(f"{scene}: {len(hits)} anchor files found, e.g. {Path(hits[0]).relative_to(ROOT) if hits else '-'}")

# ---------------------------------------------------------------- Part B
say("\n== Part B, every frame")
for case in ("asymmetric", "hook"):
    src = coeffs(json.loads((TG/case/"truth.json").read_text()))
    pivot = centroid(src)
    for arm in ("previous", "known_turn", "cold"):
        line, prev = [], None
        for n in range(6):
            rec = json.loads((RUN/"sequence"/case/str(n)/arm/"record.json").read_text())
            truth = src if n == 0 else coeffs(json.loads((RUN/"frames"/case/str(n)/"truth.json").read_text()))
            if n == 0 and arm != "cold":
                line.append(f"f0 given ({rec['reading']}, end {100*rec['area_error']:.3f}%)")
                prev = rec
                continue
            end = area_error(coeffs(rec["final_curve"]), truth) if rec.get("usable") else None
            if n == 0:
                line.append(f"f0 archive {100*rec['start_area_error']:.3f}->{100*end:.3f}% {rec['reading']} ({rec['outcome']})")
                prev = rec
                continue
            start = coeffs(rec["start"]["curve"])
            s_err = area_error(start, truth)
            check = ""
            if arm != "cold":
                built = coeffs(prev["final_curve"])
                if arm == "known_turn":
                    built = rigid(built, pivot, ANGLES[n]-ANGLES[n-1])
                if len(built) < len(start):
                    built = pad(built, len(start)//2)
                check = f" start=pred {np.abs(start-built).max() < 1e-10}, contrast carried {abs(rec['start']['contrast']-prev['contrast']) < 1e-12}"
            line.append(f"f{n} {100*s_err:.3f}->" + ("gap" if end is None else f"{100*end:.3f}%") + f" {reading(s_err, end)} "
                        f"(rec {rec['reading']}; {rec['outcome']}; usable {rec['usable']}){check}")
            prev = rec
        say(f"{case} {arm}:\n  " + "\n  ".join(line))
say("\n== asymmetric frame 5, previous answer: what the record holds")
r5 = json.loads((RUN/"sequence/asymmetric/5/previous/record.json").read_text())
r4 = json.loads((RUN/"sequence/asymmetric/4/previous/record.json").read_text())
say(f"predecessor (frame 4): end {100*r4['area_error']:.4f}% contrast {r4['contrast']:.6f}, final band {len(r4['final_curve']['real'])//2}")
say(f"frame 5: usable {r5['usable']}, outcome {r5['outcome']}, seconds {r5['seconds']:.1f}, contrast {r5['contrast']:.4f}, final_curve kept: "
    f"{r5['final_curve'] is not None}, entry diffs {r5['entry_check']['configuration_difference']}, {r5['entry_check']['accepted_state_0_difference']}")
say("frame 5 stages (accepted steps, area error): " + ", ".join(f"{s['stage']} {s['accepted_steps']} {100*s['area_error']:.2f}%" for s in r5["stages"]))
kept = sorted(p.name for p in (RUN/"sequence/asymmetric/5/previous").rglob("*") if p.is_file())
say(f"files kept for this fit: {kept}; pruned: {sorted(r5['pruned_bytes'])}")
a45 = partA[("asymmetric", "turn", 45)]["rec"]
say(f"Part A asymmetric turn-45: start {100*a45['start_area_error']:.5f}%, outcome {a45['outcome']}, seconds {a45['seconds']:.1f}, "
    f"stage at stop {a45['stages'][-1]['stage']}, end {100*a45['area_error']:.4f}%; Part B frame 5 start {100*r5['start_area_error']:.5f}%")

# ---------------------------------------------------------------- attempts
say("\n== Attempts")
tickets = [json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(RUN/"attempts/*.json")))]
kinds = {}
for t in tickets:
    key = t["slot"].split("/")[0]
    kinds[key] = kinds.get(key, 0)+1
say(f"{len(tickets)} tickets: {kinds}; slots repeated: {len(tickets)-len({t['slot'] for t in tickets})}; "
    f"driver hashes {sorted({t['driver_sha256'][:8] for t in tickets})}")
