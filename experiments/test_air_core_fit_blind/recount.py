"""Activity 29: an independent recount by opus-diagnostic from the committed score files. No fit, no map, no scoring code.

recount   per method at its locked reading, from scores/per_observation.csv and method_lock.json: rings found, copies evaluable,
          failed and with a hole, scenes succeeding, and against each comparator the gains, losses and exact two-sided sign test;
          then every number compared with scores/summary.json and scores/report_tables.json.
pooled    the free two-fit rule over every blind cohort (activities 16, 18, 19 and 29), from each cohort's committed per-row scores,
          with a check that the cohorts used the same fit settings and the same rule code.
Both write scores/recount.json. Rules: docs/iterations/recover_multiple_interfaces/29_test_the_air_core_fit_blind/plan.md.
"""
import csv
import glob
import hashlib
import json
import subprocess
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-01_test_the_air_core_fit_blind"
METHODS = ("air_core", "two_fit", "learned", "bim")
COMPARATORS = ("learned", "bim", "two_fit")


def truth(value):
    return str(value) == "True"


def sign_test(gains, losses):
    n, k = gains+losses, min(gains, losses)
    return 1. if n == 0 else min(1., 2*sum(comb(n, i) for i in range(k+1))/2**n)


def row_of(clean, noisy):
    if clean["gains"] <= clean["losses"]:
        return 1
    if noisy["gains"] < noisy["losses"]:
        return 2
    return 3 if clean["exact_two_sided_p"] > .05 else 4


def recount():
    lock = json.loads((RUN/"method_lock.json").read_text())
    with (RUN/"scores/per_observation.csv").open() as handle:
        table = list(csv.DictReader(handle))
    counts, success = {}, {}
    for method in METHODS:
        level, size = lock["primary_reading"][method].split("/")
        mine = [r for r in table if (r["method"], r["reading"], r["size"]) == (method, level, size)]
        counts[method], success[method] = dict(reading=f"{level}/{size}", rows=len(mine)), {}
        for tag, noisy in (("clean", False), ("noisy", True)):
            part = [r for r in mine if (float(r["noise_level"]) > 0) == noisy]
            failed = lambda r: truth(r.get("failed_selection")) or (method in ("air_core", "two_fit") and r["selection_status"] != "selected")
            missing = lambda r: truth(r.get("missing_output"))
            rings = [r for r in part if r["object"] == "ring"]
            copies = [r for r in part if r["object"] == "copy"]
            scenes = sorted({int(r["scene"]) for r in part})
            by = {(int(r["scene"]), r["object"]): r for r in part}
            won = {}
            for s in scenes:
                ring, copy = by[s, "ring"], by[s, "copy"]
                if missing(ring) or missing(copy):           # the plan: a missing comparator output counts as a comparator success
                    won[s] = True
                else:
                    won[s] = truth(ring["ring_found"]) and not failed(copy) and not truth(copy["copy_hole"])
            success[method][tag] = won
            counts[method][tag] = dict(
                ring_rows=len(rings), rings_found=sum(truth(r["ring_found"]) for r in rings), ring_failed=sum(failed(r) for r in rings),
                ring_missing=sum(missing(r) for r in rings), found_scenes=sorted(int(r["scene"]) for r in rings if truth(r["ring_found"])),
                missed_scenes=sorted(int(r["scene"]) for r in rings if not truth(r["ring_found"])),
                called_cavity=sum(truth(r["call"]) for r in rings) if method in ("air_core", "two_fit") else None,
                copy_rows=len(copies), copies_evaluable=sum(not failed(r) and not missing(r) for r in copies), copies_failed=sum(failed(r) for r in copies),
                copies_missing=sum(missing(r) for r in copies), copies_with_a_hole=sum(truth(r["copy_hole"]) for r in copies if not missing(r)),
                hole_scenes=sorted(int(r["scene"]) for r in copies if truth(r["copy_hole"]) and not missing(r)),
                scenes_succeeding=sum(won.values()), succeeding_scenes=sorted(s for s, v in won.items() if v),
                scenes_with_a_missing_output=sum(missing(by[s, "ring"]) or missing(by[s, "copy"]) for s in scenes))
        counts[method]["scenes_succeeding_of_40"] = counts[method]["clean"]["scenes_succeeding"]+counts[method]["noisy"]["scenes_succeeding"]
    paired = {}
    for method in COMPARATORS:
        paired[method] = {}
        for tag in ("clean", "noisy"):
            ours, theirs = success["air_core"][tag], success[method][tag]
            gains = sorted(s for s in ours if ours[s] and not theirs[s])
            losses = sorted(s for s in ours if theirs[s] and not ours[s])
            paired[method][tag] = dict(gains=len(gains), losses=len(losses), gain_scenes=gains, loss_scenes=losses,
                                       exact_two_sided_p=sign_test(len(gains), len(losses)))
        paired[method]["verdict_row"] = row_of(paired[method]["clean"], paired[method]["noisy"])
    rows = {m: paired[m]["verdict_row"] for m in COMPARATORS}
    verdicts = dict(external=min(rows["learned"], rows["bim"]), internal=rows["two_fit"], all_three=min(rows.values()))

    differences = []                                         # every recounted number against the committed summary and tables
    summary = json.loads((RUN/"scores/summary.json").read_text())
    tables = json.loads((RUN/"scores/report_tables.json").read_text())

    def same(where, mine, theirs):
        if mine != theirs:
            differences.append(dict(where=where, recount=mine, committed=theirs))
    for method in METHODS:
        entry = summary["air_core"] if method == "air_core" else summary["comparators"][method]
        same(f"summary/{method}/scenes_succeeding_of_40", counts[method]["scenes_succeeding_of_40"], entry["scenes_succeeding_of_40"])
        for tag in ("clean", "noisy"):
            c = counts[method][tag]
            same(f"summary/{method}/{tag}/rings_found", c["rings_found"], entry[tag]["rings_found"])
            same(f"summary/{method}/{tag}/copy_holes", c["copies_with_a_hole"], entry[tag]["copy_holes"])
            same(f"summary/{method}/{tag}/scenes_succeeding", c["scenes_succeeding"], entry[tag]["scenes_succeeding"])
            same(f"summary/{method}/{tag}/scenes_with_a_missing_output", c["scenes_with_a_missing_output"], entry[tag]["scenes_with_a_missing_output"])
            t = tables["rings"][method][tag]
            same(f"tables/rings/{method}/{tag}", [c["ring_rows"], c["rings_found"], c["ring_failed"], c["ring_missing"], c["called_cavity"], c["missed_scenes"]],
                 [t["rows"], t["found"], t["failed_selection"], t["missing_output"], t["called_cavity"], t["missed_scenes"]])
            t = tables["copies"][method][tag]
            same(f"tables/copies/{method}/{tag}", [c["copy_rows"], c["copies_evaluable"], c["copies_failed"], c["copies_missing"], c["copies_with_a_hole"], c["hole_scenes"]],
                 [t["rows"], t["evaluable"], t["failed_selection"], t["missing_output"], t["holes_drawn"], t["hole_scenes"]])
        if method in COMPARATORS:
            for tag in ("clean", "noisy"):
                same(f"summary/{method}/paired/{tag}", paired[method][tag], entry["paired"][tag])
            same(f"summary/{method}/verdict_row", paired[method]["verdict_row"], entry["verdict_row"])
    for name in ("external", "internal", "all_three"):
        same(f"summary/verdicts/{name}", verdicts[name], summary["verdicts"][name]["row"])
    same("summary/air_core/copy_holes_of_40", sum(counts["air_core"][t]["copies_with_a_hole"] for t in ("clean", "noisy")), summary["air_core"]["copy_holes_of_40"])
    record = load()
    record["recount"] = dict(sources=["results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/per_observation.csv",
                                      "results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/method_lock.json"],
                             compared_with=["scores/summary.json", "scores/report_tables.json"], locked_readings=lock["primary_reading"],
                             per_method=counts, paired_against_air_core=paired, verdict_rows=verdicts, differences=differences, agrees=not differences)
    save(record)
    for method in METHODS:
        c = counts[method]
        print(f"{method:9s} {c['reading']:24s} rings {c['clean']['rings_found']}/{c['noisy']['rings_found']} copies evaluable "
              f"{c['clean']['copies_evaluable']}+{c['noisy']['copies_evaluable']} failed {c['clean']['copies_failed']+c['noisy']['copies_failed']} "
              f"holes {c['clean']['copies_with_a_hole']}+{c['noisy']['copies_with_a_hole']} scenes {c['clean']['scenes_succeeding']}+{c['noisy']['scenes_succeeding']}"
              f" = {c['scenes_succeeding_of_40']}")
    for method in COMPARATORS:
        p = paired[method]
        print(f"vs {method:8s} clean +{p['clean']['gain_scenes']} -{p['clean']['loss_scenes']} p {p['clean']['exact_two_sided_p']:.4f} | "
              f"noisy +{p['noisy']['gain_scenes']} -{p['noisy']['loss_scenes']} p {p['noisy']['exact_two_sided_p']:.4f} | row {p['verdict_row']}")
    print("verdict rows", verdicts, "| differences:", len(differences))
    for d in differences:
        print("  ", d)


def pooled():
    """The free two-fit rule over every blind cohort, from each cohort's committed per-row scores."""
    sources = dict(
        activity_16=dict(scores="2026-12-01_replicate_ring_recovery/scores/per_observation.csv", select=lambda r: True,
                         receipts="2026-12-01_replicate_ring_recovery/cases/*/*/result.json", calls="2026-12-01_replicate_ring_recovery/cavity_calls.json"),
        activity_18=dict(scores="2026-12-01_validate_the_revised_schedule/scores/per_observation.csv", select=lambda r: r["schedule"] == "original",
                         receipts="2026-12-01_validate_the_revised_schedule/cases/original/*/*/result.json",
                         calls="2026-12-01_validate_the_revised_schedule/calls_original.json", lock="2026-12-01_validate_the_revised_schedule/method_lock.json"),
        activity_19=dict(scores="2026-12-01_test_the_fine_mesh/scores/per_observation.csv", select=lambda r: r["arm"] == "original",
                         receipts="2026-12-01_test_the_fine_mesh/cases/original/*/*/result.json", calls="2026-12-01_test_the_fine_mesh/calls_original.json",
                         lock="2026-12-01_test_the_fine_mesh/method_lock.json"),
        activity_29=dict(scores="2026-12-01_test_the_air_core_fit_blind/scores/per_observation.csv",
                         select=lambda r: (r["method"], r["reading"], r["size"]) == ("two_fit", "truth_level", "any"),
                         receipts="2026-12-01_test_the_air_core_fit_blind/cases/original/*/*/result.json",
                         calls="2026-12-01_test_the_air_core_fit_blind/calls_original.json", lock="2026-12-01_test_the_air_core_fit_blind/method_lock.json"))
    rule_code = "experiments/replicate_ring_recovery/cavity_call.py"
    rule_sha = hashlib.sha256((ROOT/rule_code).read_bytes()).hexdigest()
    rule_commits = subprocess.run(["git", "log", "--format=%H", "--", rule_code], cwd=ROOT, capture_output=True, text=True).stdout.split()
    cohorts, pooled_counts = {}, {t: dict(ring_rows=0, rings_found=0, copy_rows=0, copies_kept_solid=0, scenes=0, scenes_succeeding=0) for t in ("clean", "noisy")}
    for name, src in sources.items():
        with (RESULTS/src["scores"]).open() as handle:
            rows = [r for r in csv.DictReader(handle) if src["select"](r)]
        entry = dict(source=f"results/multiple_interfaces/{src['scores']}")
        for tag, noisy in (("clean", False), ("noisy", True)):
            part = [r for r in rows if (float(r["noise_level"]) > 0) == noisy]
            if name == "activity_29":
                found = {int(r["scene"]): truth(r["ring_found"]) for r in part if r["object"] == "ring"}
                solid = {int(r["scene"]): not truth(r["copy_hole"]) and r["selection_status"] == "selected" for r in part if r["object"] == "copy"}
            else:
                found = {int(r["scene"]): r["outcome"] == "found" for r in part if r["object"] == "ring"}
                solid = {int(r["scene"]): r["outcome"] == "kept_solid" for r in part if r["object"] == "copy"}
            counted = dict(ring_rows=len(found), rings_found=sum(found.values()), copy_rows=len(solid), copies_kept_solid=sum(solid.values()),
                           scenes=len(found), scenes_succeeding=sum(found[s] and solid[s] for s in found))
            entry[tag] = dict(**counted, found_scenes=sorted(s for s, v in found.items() if v))
            for k, v in counted.items():
                pooled_counts[tag][k] += v
        hashes = {}
        for path in glob.glob(str(RESULTS/src["receipts"])):
            result = json.loads(Path(path).read_text())
            hashes.setdefault(result["hypothesis"], set()).add(result["settings_sha256"])
        calls = json.loads((RESULTS/src["calls"]).read_text())
        lock = json.loads((RESULTS/src["lock"]).read_text()) if "lock" in src else {}
        entry["same_rule"] = dict(fit_settings_sha256={k: sorted(v) for k, v in hashes.items()},
                                  rule_code_sha256_pinned=(lock.get("code_sha256") or {}).get(rule_code), rule_text=calls.get("rule"),
                                  calls_file=f"results/multiple_interfaces/{src['calls']}")
        cohorts[name] = entry
    settings = {k: {h for c in cohorts.values() for h in c["same_rule"]["fit_settings_sha256"].get(k, [])} for k in ("outer_only", "nested")}
    pinned = {c["same_rule"]["rule_code_sha256_pinned"] for c in cohorts.values() if c["same_rule"]["rule_code_sha256_pinned"]}
    texts = {c["same_rule"]["rule_text"] for c in cohorts.values() if c["same_rule"]["rule_text"]}
    check = dict(one_settings_hash_per_fit_kind=all(len(v) == 1 for v in settings.values()), settings_sha256={k: sorted(v) for k, v in settings.items()},
                 rule_code=rule_code, rule_code_sha256_now=rule_sha, rule_code_commits=rule_commits, every_pinned_rule_code_matches=pinned == {rule_sha},
                 one_rule_text=len(texts) == 1,
                 differences=["Activity 16: the fits and calls were run by W7 with its own batch and call scripts (fit_batch.py, freeze_calls.py), "
                              "which call the same caller and the same make_call; its calls file states no rule text and it has no method lock with "
                              "code hashes. cavity_call.py has one commit only, made before that run, so the rule code is the same.",
                              "Scorer: activities 16, 18 and 19 score with replication.outcome on the activity 19 scorer's truth-level reading; "
                              "activity 29 scores with compare.read_map, whose truth-level ring test and any-hole copy test use the same masks.",
                              "Cohort sizes and starts: 5 scenes from index 4, 5 from 70, 10 from 158 and 20 from 306; consecutive qualifying zeros, "
                              "not random draws. Each look was blind for its own run.",
                              "Noise: stored 5% noise in all four; in activity 29 the seed and scale are sealed and not in the input files."])
    pooled_counts = {t: dict(v, ring_found_rate=v["rings_found"]/v["ring_rows"], copy_kept_solid_rate=v["copies_kept_solid"]/v["copy_rows"])
                     for t, v in pooled_counts.items()}
    record = load()
    record["pooled_free_two_fit_rule"] = dict(cohorts=cohorts, pooled=pooled_counts, same_rule_check=check,
                                              note="A description pooled after the fact over four blind looks at consecutive zeros of one archive; "
                                                   "not a planned analysis and not a random sample.")
    save(record)
    for name, c in cohorts.items():
        print(name, {t: (c[t]["rings_found"], c[t]["ring_rows"], c[t]["copies_kept_solid"], c[t]["copy_rows"]) for t in ("clean", "noisy")})
    print("pooled", {t: (v["rings_found"], v["ring_rows"], v["copies_kept_solid"], v["copy_rows"]) for t, v in pooled_counts.items()})
    print({k: v for k, v in check.items() if k != "differences"})


def load():
    path = RUN/"scores/recount.json"
    return json.loads(path.read_text()) if path.exists() else dict(schema="air-core-blind-recount/1", by="opus-diagnostic")


def save(record):
    (RUN/"scores/recount.json").write_text(json.dumps(record, indent=1)+"\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("recount", "pooled"))
    {"recount": recount, "pooled": pooled}[parser.parse_args().part]()
