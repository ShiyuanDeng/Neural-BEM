"""Activity 32: an independent recount by opus-diagnostic from each stratum's scores/per_observation.csv. No fit, no map.

For each stratum: per method and reading, rings found, copy holes and scenes succeeding, clean and noisy; the scene scores of
checked_held_out against network and against network_interpolated, their sum and an exact two-sided sign-flip test computed
here by polynomial counting; rings lost against the limit; for the transfer stratum the same by digit; the paired sign tests
on scenes succeeding. Every number is compared with that stratum's scores/summary.json. Writes scores/recount.json in each.
Rules: docs/iterations/recover_multiple_interfaces/32_test_the_checked_network_blind/plan.md.
"""
import csv
import json
from math import comb
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
STRATA = dict(zeros="2026-12-01_test_the_checked_network_blind", transfer="2026-12-01_test_the_checked_network_transfer")
CONDITIONS = (("clean", False), ("noisy", True))


def yes(value):
    return str(value) == "True"


def flip_p(scores):
    """Exact two-sided sign-flip test by polynomial counting: each nonzero score s contributes (x^-s + x^s)."""
    sizes = [abs(int(s)) for s in scores if int(s) != 0]
    if not sizes:
        return 1.
    span = sum(sizes)
    ways = np.zeros(2*span+1, dtype=object)
    ways[span] = 1
    for size in sizes:
        ways = np.roll(ways, size)+np.roll(ways, -size)          # no wrap-around: the array is wide enough for every reachable sum
    totals = np.arange(-span, span+1)
    observed = abs(sum(int(s) for s in scores))
    return float(sum(ways[np.abs(totals) >= observed])/2**len(sizes))


def sign_p(gains, losses):
    n, k = gains+losses, min(gains, losses)
    return 1. if n == 0 else min(1., 2*sum(comb(n, i) for i in range(k+1))/2**n)


def recount(stratum):
    run = RESULTS/STRATA[stratum]
    with (run/"scores/per_observation.csv").open() as handle:
        table = list(csv.DictReader(handle))
    by = {(r["method"], r["reading"], int(r["scene"]), r["object"], float(r["noise_level"]) > 0): r for r in table}
    methods = sorted({r["method"] for r in table})
    scenes = sorted({int(r["scene"]) for r in table})
    digit = {int(r["scene"]): r["digit"] for r in table}

    def unusable(r):
        return yes(r["missing_output"]) or yes(r.get("failed_selection"))

    counts = {}
    for method in methods:
        counts[method] = {}
        for reading in ("primary", "strict"):
            counts[method][reading] = {}
            for tag, noisy in CONDITIONS:
                rings = [by[method, reading, s, "ring", noisy] for s in scenes]
                copies = [by[method, reading, s, "copy", noisy] for s in scenes]
                ok = [s for s in scenes if not unusable(by[method, reading, s, "ring", noisy]) and not unusable(by[method, reading, s, "copy", noisy])]
                counts[method][reading][tag] = dict(
                    rings_evaluable=sum(not unusable(r) for r in rings), rings_found=sum(yes(r["ring_found"]) for r in rings if not unusable(r)),
                    copies_evaluable=sum(not unusable(r) for r in copies), copy_holes=sum(yes(r["copy_hole"]) for r in copies if not unusable(r)),
                    scenes_evaluable=len(ok), scenes_succeeding=sum(yes(by[method, reading, s, "ring", noisy]["ring_found"])
                                                                   and not yes(by[method, reading, s, "copy", noisy]["copy_hole"]) for s in ok),
                    scenes_without_an_output=len(scenes)-len(ok))

    def verifier(baseline, reading, keep=None):
        chosen = [s for s in scenes if keep is None or digit[s] == keep]
        scores, removed, added, against = {}, [], [], 0
        for s in chosen:
            total = 0
            for tag, noisy in CONDITIONS:
                a, c = by[baseline, reading, s, "copy", noisy], by["checked_held_out", reading, s, "copy", noisy]
                gone = unusable(a) or unusable(c)
                base_hole = (not unusable(a)) and yes(a["copy_hole"])
                checked_hole = True if gone else yes(c["copy_hole"])   # a missing output counts against the checked network
                against += gone
                total += int(base_hole)-int(checked_hole)
                if base_hole and not checked_hole:
                    removed.append([s, tag])
                if checked_hole and not base_hole:
                    added.append([s, tag])
            scores[str(s)] = total
        rings = {}
        for tag, noisy in CONDITIONS:
            base = {s: yes(by[baseline, reading, s, "ring", noisy]["ring_found"]) and not unusable(by[baseline, reading, s, "ring", noisy]) for s in chosen}
            mine = {s: yes(by["checked_held_out", reading, s, "ring", noisy]["ring_found"]) and not unusable(by["checked_held_out", reading, s, "ring", noisy])
                    for s in chosen}
            rings[tag] = dict(baseline=sum(base.values()), checked=sum(mine.values()), lost=[s for s in chosen if base[s] and not mine[s]],
                              gained=[s for s in chosen if mine[s] and not base[s]])
        values = list(scores.values())
        limit = round(len(chosen)/10)
        holds = {tag: r["baseline"]-r["checked"] <= limit for tag, r in rings.items()}
        p = flip_p(values)
        row = 1 if sum(values) <= 0 else 2 if p > .05 else 3 if not all(holds.values()) else 4
        counted = {}
        for v in values:
            counted[str(v)] = counted.get(str(v), 0)+1
        return dict(baseline=baseline, scenes=len(chosen), scene_scores=scores, score_counts=dict(sorted(counted.items(), key=lambda kv: int(kv[0]))),
                    sum_of_scores=sum(values), exact_two_sided_sign_flip_p=p, copy_holes_removed=removed, copy_holes_added=added,
                    rows_without_an_output_counted_against_the_check=against, rings=rings, ring_limit=limit, ring_limit_holds=holds, verdict_row=row)

    def paired(other, reading):
        out = {}
        for tag, noisy in CONDITIONS:
            def wins(method, favour):
                result = {}
                for s in scenes:
                    ring, copy = by[method, reading, s, "ring", noisy], by[method, reading, s, "copy", noisy]
                    result[s] = favour if unusable(ring) or unusable(copy) else yes(ring["ring_found"]) and not yes(copy["copy_hole"])
                return result
            mine, theirs = wins("checked_held_out", False), wins(other, True)
            gains = [s for s in scenes if mine[s] and not theirs[s]]
            losses = [s for s in scenes if theirs[s] and not mine[s]]
            out[tag] = dict(gains=len(gains), losses=len(losses), gain_scenes=gains, loss_scenes=losses, exact_two_sided_p=sign_p(len(gains), len(losses)))
        return out

    mine = dict(methods=counts, primary=verifier("network", "primary"),
                verifier_only=dict(primary_reading=verifier("network_interpolated", "primary"), strict_reading=verifier("network_interpolated", "strict")),
                sensitivity=dict(strict_reading=verifier("network", "strict")),
                scenes_succeeding_paired={f"checked_held_out_against_{o}": {r: paired(o, r) for r in ("primary", "strict")}
                                          for o in methods if o not in ("checked_held_out", "checked_replay")})
    if "checked_replay" in methods:                     # the replay arm, zeros only: the same scene score with the replay arm in place of the held-out one
        swapped = [dict(r, method={"checked_held_out": "_held", "checked_replay": "checked_held_out"}.get(r["method"], r["method"])) for r in table]
        by_saved = dict(by)
        by.clear()
        by.update({(r["method"], r["reading"], int(r["scene"]), r["object"], float(r["noise_level"]) > 0): r for r in swapped})
        mine["sensitivity"]["replay_arm"] = verifier("network", "primary")
        mine["sensitivity"]["replay_arm_strict_reading"] = verifier("network", "strict")
        by.clear()
        by.update(by_saved)
    if len(set(digit.values())) > 1:
        mine["by_digit"] = {d: dict(against_network=verifier("network", "primary", keep=d), verifier_only=verifier("network_interpolated", "primary", keep=d))
                            for d in sorted(set(digit.values()))}

    committed = json.loads((run/"scores/summary.json").read_text())
    differences = []

    def compare(path, a, b):
        if isinstance(a, dict) and isinstance(b, dict):
            for key in a:
                if key in b:
                    compare(f"{path}/{key}", a[key], b[key])
                elif key != "verdict_row":                  # the summary states a verdict row only where the plan attaches one
                    differences.append(dict(where=f"{path}/{key}", recount=a[key], committed="absent"))
        elif isinstance(a, float) and isinstance(b, (int, float)):
            if abs(a-b) > 1e-12:
                differences.append(dict(where=path, recount=a, committed=b))
        elif a != b:
            differences.append(dict(where=path, recount=a, committed=b))
    compare("methods", mine["methods"], committed["methods"])
    for name in ("primary", "verifier_only", "sensitivity", "scenes_succeeding_paired", "by_digit"):
        if name in mine:
            compare(name, mine[name], committed[name])
    compare("primary/verdict_row", mine["primary"]["verdict_row"], committed["primary"]["verdict_row"])
    record = dict(schema="checked-network-recount/1", by="opus-diagnostic", stratum=stratum,
                  source=f"results/multiple_interfaces/{STRATA[stratum]}/scores/per_observation.csv", compared_with="scores/summary.json",
                  sign_flip_method="exact, by polynomial counting over the nonzero scores; written here, not the scorer's",
                  recount=mine, differences=differences, agrees=not differences)
    (run/"scores/recount.json").write_text(json.dumps(record, indent=1)+"\n")
    p = mine["primary"]
    print(f"{stratum}: primary sum {p['sum_of_scores']} p {p['exact_two_sided_sign_flip_p']:.6f} row {p['verdict_row']} removed {len(p['copy_holes_removed'])} "
          f"added {len(p['copy_holes_added'])} rings {p['rings']} | differences {len(differences)}")
    for m in methods:
        c = counts[m]["primary"]
        print(f"   {m:22s} primary rings {c['clean']['rings_found']}/{c['noisy']['rings_found']} holes {c['clean']['copy_holes']}+{c['noisy']['copy_holes']} "
              f"scenes {c['clean']['scenes_succeeding']}+{c['noisy']['scenes_succeeding']} | strict holes {counts[m]['strict']['clean']['copy_holes']}+"
              f"{counts[m]['strict']['noisy']['copy_holes']} scenes {counts[m]['strict']['clean']['scenes_succeeding']}+{counts[m]['strict']['noisy']['scenes_succeeding']}")
    for d, e in mine.get("by_digit", {}).items():
        a = e["against_network"]
        print(f"   digit {d}: sum {a['sum_of_scores']} p {a['exact_two_sided_sign_flip_p']:.5f} removed {len(a['copy_holes_removed'])} added {len(a['copy_holes_added'])} "
              f"rings lost {[len(a['rings'][t]['lost']) for t in ('clean', 'noisy')]} limit {a['ring_limit']} row {a['verdict_row']}")
    for d in differences[:10]:
        print("   DIFF", d)


if __name__ == "__main__":
    for name in STRATA:
        recount(name)
