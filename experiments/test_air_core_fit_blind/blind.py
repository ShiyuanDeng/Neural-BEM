"""Activity 29: the air-core fit against the comparators on fresh, sealed MNIST zeros.

Custodian side (reads truth): `build` draws the next twenty qualifying zeros from index 306, makes each filled copy and
the stored 5% noise, and writes eighty anonymous inputs; `freeze` lists every blind output without reading truth;
`score` runs only after that list is pushed, and stops if any frozen hash has changed.
Blind side (never opens the archive or the sealed file): `lock`, `fit-original`, `fit-air-core`, `comparators`,
`endpoints`, `call`.
Rules: docs/iterations/recover_multiple_interfaces/29_test_the_air_core_fit_blind/plan.md. Nothing under solvers/ is changed.
"""
import argparse
import csv
import json
import os
import secrets
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from math import comb
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

from experiments.validate_ring_schedule import blind_batch as B  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-01_test_the_air_core_fit_blind"
OPEN = RESULTS/"2026-12-01_compare_cavity_methods"          # where the BIM setting and the comparator readings were chosen, on open rows
AIR27 = RESULTS/"2026-12-01_test_the_air_core_fit"
BASELINES = RESULTS/"2026-12-01_single_view_development_baselines"
START, SCENES, FIRST_ID = 306, 20, 2901
REHEARSAL = os.environ.get("CAVITY_BLIND_REHEARSAL") == "1"          # the whole pipeline on two open activity 19 scenes; never evidence
if REHEARSAL:
    RUN, START, SCENES, FIRST_ID = RUN.with_name(RUN.name+"_rehearsal"), 158, 2, 9901
B.RUN, B.SCHEDULES = RUN, ("original",)                              # every command of this module works on this run folder
PRIOR = (3, 10, 13, 25, 28, 55, 69, 71, 101, 126, 136, 148, 157, 183, 188, 192, 194, 215, 246, 269, 271, 294, 296, 297, 305)
EXTERNAL = ("learned", "bim")                    # the comparators an outside advantage is judged against
COMPARATORS = (*EXTERNAL, "two_fit")             # the free two-fit rule is our own earlier version: the internal comparison
READINGS = ("truth_level/any", "truth_level/ring_sized", "own_half_peak/any", "own_half_peak/ring_sized")
CODE = B.CODE+tuple("experiments/"+p for p in (
    "validate_ring_schedule/validation.py", "test_seeded_hole/seeded_hole.py", "test_air_core_fit/air_core_fit.py",
    "compare_cavity_methods/pixel_methods.py", "compare_cavity_methods/compare.py", "test_air_core_fit_blind/blind.py",
    "single_view_development_baselines/october.py", "single_view_development_baselines/classical.py",
    "single_view_development_baselines/classical_geometry.py", "single_view_development_baselines/classical_io.py",
    "reconstruct_single_view/neutral_inputs.py", "reconstruct_single_view/run.py", "reconstruct_a_released_ring/released_ring.py",
    "diagnose_ring_recovery/ring_diagnostic.py", "replicate_ring_recovery/replication.py", "score_topology_cases/topology.py"))
PINNED = (BASELINES/"october/retrieval.json", BASELINES/"classical/settings.json", BASELINES/"classical/scene_free_geometry.npz",
          OPEN/"scores/summary.json")
VERDICT = ("A scene succeeds when its ring is found and its filled copy has no hole. The air-core fit is read at the truth's wall level. "
           "Each pixel comparator is read by the reading locked from activity 28; the other three readings are reported as sensitivity. "
           "A scene with a missing comparator output counts as a comparator success. Against each comparator, on the 20 clean scenes, "
           "gains are scenes where only the air-core fit succeeds and losses the reverse. Rows tried in order: (1) clean gains <= clean losses: "
           "no advantage; (2) noisy gains < noisy losses: mixed; (3) exact two-sided sign test on the clean gains and losses > 0.05: an observed "
           "advantage on these scenes; (4) that test <= 0.05: an advantage on these scenes with exact paired evidence. "
           "External verdict: the lower row of the learned model and BIM; BIM is weak evidence, since it found no ring on the open rows. "
           "Internal verdict: the row against the free two-fit rule. The lowest row of all three is reported beside them. "
           "Copy holes of the air-core fit are reported separately; zero false holes is claimed only if none is observed. "
           "The scenes are the next twenty qualifying zeros, not a random draw.")


def configure():
    """Point the activity 26 to 28 code at this run folder."""
    from experiments.compare_cavity_methods import compare as C
    from experiments.test_air_core_fit import air_core_fit as A
    from experiments.test_seeded_hole import seeded_hole as S
    S.SOURCE = A.SOURCE = C.SOURCE = C.RUN = RUN
    A.RUN = C.AIR_CORE = RUN/"air_core"
    return S, A, C


def files():
    return B.release()["files"]


def digest(path):
    return B.sha(path) if Path(path).is_file() else None


def outside():
    """The comparator sources kept outside this repository: the eispy2d modules activity 07 froze."""
    return list(json.loads((BASELINES/"classical/settings.json").read_text())["settings"]["external_source_sha256"])


def lock():
    """Freeze the methods before any input exists: code, settings, the BIM setting and the readings chosen on open rows, the verdict rule."""
    chosen = json.loads((OPEN/"scores/summary.json").read_text())
    best = chosen["best_bim"]                                                             # for example bim_u30_c0.1
    updates, cutoff = int(best.split("_")[1][1:]), float(best.split("_")[2][1:])
    readings = dict(bim=chosen["methods"][best]["most_favourable_reading"], learned=chosen["methods"]["learned"]["most_favourable_reading"])
    air = {json.loads(p.read_text())["settings_sha256"] for p in sorted((AIR27/"cases").glob("*/result.json"))}
    if len(air) != 1 or not set(readings.values()) <= set(READINGS):
        raise SystemExit("The activity 27 fits do not share one settings hash, or a locked reading is unknown.")
    record = dict(schema="air-core-blind-method-lock/2", written_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  methods=dict(air_core="activity 27: centred circles, core held at 1, host refitted alone between curve stages, the pinned call",
                               two_fit="activity 19 original: free nested fit and the pinned call",
                               bim=f"eispy2d Born iterative, {updates} updates, cutoff {cutoff:g}, contrast 0 to 1.5: its best showing in activity 28",
                               learned="October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe"),
                  settings_sha256=dict(original=dict(B.SETTINGS["original"]), air_core=air.pop()), bim=dict(updates=updates, cutoff=cutoff, label=best),
                  primary_reading=dict(air_core="truth_level/any", two_fit="truth_level/any", **readings),
                  cavity_rule=B.RULE+" For the air-core fit the core is 1 by construction, so the two core tests always pass. Both gain thresholds stay fixed.",
                  verdict_rule=VERDICT,
                  failure_policy="A fit whose settings hash differs, or that failed, is unusable. A failed nested or air-core fit gives NO with the outer map. "
                                 "A failed outer fit gives NO with a failed selection: the ring counts as missed and the copy as not kept solid. "
                                 "Only the map named by the signed call is scored, and its hash must match. A missing comparator output is counted "
                                 "separately, and its scene counts as a comparator success in the verdict. No retry for a scientific failure.",
                  code_sha256={path: B.sha(ROOT/path) for path in CODE},
                  pinned_sha256={str(path.relative_to(ROOT)): B.sha(path) for path in PINNED},
                  external_sha256={path: B.sha(path) for path in outside()})
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"method_lock.json").write_text(json.dumps(record, indent=1)+"\n")
    print("BIM setting", best, "readings", readings, "\nmethod lock sha256", B.sha(RUN/"method_lock.json"))


def locked():
    record = json.loads((RUN/"method_lock.json").read_text())
    changed = [p for p, v in record["code_sha256"].items() if B.sha(ROOT/p) != v]+[p for p, v in record["pinned_sha256"].items() if B.sha(ROOT/p) != v]
    changed += [p for p, v in record["external_sha256"].items() if B.sha(p) != v]
    if changed:
        raise SystemExit(f"These files differ from the method lock: {changed}")
    return record


def pushed(name):
    """The commit of a run file, required to be committed unchanged and on origin."""
    path = str((RUN/name).relative_to(ROOT))

    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if git("ls-files", "--error-unmatch", path).returncode or git("status", "--porcelain", "--", path).stdout.strip():
        raise PermissionError(f"{name} is not committed unchanged.")
    commit = git("log", "-1", "--format=%H", "--", path).stdout.strip()
    git("fetch", "--quiet", "origin", "organised")
    if git("merge-base", "--is-ancestor", commit, "origin/organised").returncode:
        raise PermissionError(f"The commit of {name} is not pushed.")
    return commit


def one(case):
    _, A, _ = configure()
    return A.one(case, RUN/"air_core/cases"/case)


def launch_air(case):
    output = RUN/"air_core/cases"/case
    if output.exists():
        return dict(case=case, returncode=None, note="exists; not rerun")
    output.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH="solvers:.", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", BLIS_NUM_THREADS="1")
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    done = subprocess.run([sys.executable, "-B", "-m", "experiments.test_air_core_fit_blind.blind", "one", "--case", case], cwd=ROOT, env=env,
                          capture_output=True, text=True)
    return dict(case=case, returncode=done.returncode, started_utc=started, finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                stderr=done.stderr[-1500:])


def fit_air_core(workers):
    locked()
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(launch_air, list(files())))
    (RUN/"air_core/launch.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"air-core: {len(records)} fits, {sum(r['returncode'] == 0 for r in records)} returned 0, "
          f"{sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def comparators(workers):
    record = locked()
    _, _, C = configure()
    setting = ["--updates", str(record["bim"]["updates"]), "--cutoff", str(record["bim"]["cutoff"])]
    jobs = [("bim", "bim", case, setting) for case in files()]+[("learned", "learned", case, []) for case in files()]
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(C.launch, jobs))
    (RUN/"maps/launch.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"comparators: {len(records)} runs, {sum(r['returncode'] == 0 for r in records)} returned 0, "
          f"{sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def other_outputs():
    """Hashes of the air-core fits and the comparator maps (None if missing)."""
    out = {}
    for case in files():
        folder = RUN/"air_core/cases"/case
        out[f"air_core/{case}"] = {k: digest(folder/k) for k in ("prediction.npz", "result.json")}
        for method in ("bim", "learned"):
            out[f"{method}/{case}"] = digest(RUN/"maps"/method/f"{case}.npz")
    return out


def endpoints():
    """Hashes of every fit and map, to be pushed before any held-back receiver is replayed."""
    locked()
    B.endpoints()
    record = json.loads((RUN/"endpoint_freeze.json").read_text())
    record["other_methods"] = other_outputs()
    (RUN/"endpoint_freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    missing = sum(v is None or (isinstance(v, dict) and v["prediction.npz"] is None) for v in record["other_methods"].values())
    print(f"air-core fits and comparator maps: {len(record['other_methods'])} entries, {missing} missing\nsha256 {B.sha(RUN/'endpoint_freeze.json')}")


def call():
    """The pinned rule for both of our methods, only after the endpoint freeze is on origin. No truth is read."""
    import numpy as np
    from experiments.reconstruct_single_view.run import read_observation
    from experiments.replicate_ring_recovery.cavity_call import make_call
    from experiments.revise_ring_schedule.evaluate import endpoint
    record = locked()
    S, _, _ = configure()
    commit = None if REHEARSAL else pushed("endpoint_freeze.json")
    frozen = json.loads((RUN/"endpoint_freeze.json").read_text())
    if frozen["other_methods"] != other_outputs():
        raise SystemExit("An air-core fit or a comparator map differs from the endpoint freeze.")
    B.call()                                                         # calls_original.json and method_receipts.json: the free two-fit rule
    calls = {}
    for case, entry in files().items():
        with np.load(ROOT/entry["file"], allow_pickle=False) as archive:
            _, native, _, _, _, _ = read_observation(archive)
        ends = {}
        for key, folder in (("outer_only", RUN/"cases/original"/case/"outer_only"), ("air_core", RUN/"air_core/cases"/case)):
            try:                                                     # one failed endpoint must not stop the others
                ends[key] = endpoint(folder, native, S.NODES)
            except Exception as error:
                ends[key] = dict(usable=False, reason=f"{type(error).__name__}: {error}")
        wanted = dict(outer_only=record["settings_sha256"]["original"]["outer_only"], air_core=record["settings_sha256"]["air_core"])
        for key, end in ends.items():
            if end.get("usable") and end.get("settings_sha256") != wanted[key]:
                end.update(usable=False, reason="settings hash differs from the method lock")
        calls[case] = dict(primary=B.plain(make_call(ends["outer_only"], ends["air_core"])), air_core=B.plain(ends["air_core"]))
    (RUN/"calls_air_core.json").write_text(json.dumps(dict(schema="air-core-blind-calls/2", rule=record["cavity_rule"], endpoint_freeze_commit=commit,
                                                           endpoint_freeze_sha256=B.sha(RUN/"endpoint_freeze.json"), calls=calls), indent=1)+"\n")
    print("air-core YES calls:", sum(c["primary"]["cavity"] for c in calls.values()), "of", len(calls), "\ncalls sha256", B.sha(RUN/"calls_air_core.json"))


def custodian():
    from experiments.validate_ring_schedule import validation as V
    V.RUN, V.SCHEDULES, V.START, V.SCENES, V.FIRST_ID = RUN, ("original",), START, SCENES, FIRST_ID
    V.PROVENANCE = ("activity 29 blind cohort on the native SingleTX-EISP MNIST acquisition: a released scene or a manufactured "
                    "filled copy; identity sealed")
    return V


def build(sealed):
    """Draw and seal the cohort. The noise seed and scale stay in the sealed file: an input says only its noise level."""
    import numpy as np
    V = custodian()
    locked()
    archive = V.RR.load_archive()
    chosen, _ = V.P.next_rings(archive["data"]["epsilon_gt"], np.asarray(archive["params"]["label"]), start=START, count=SCENES)
    del archive
    if not REHEARSAL and (len(chosen) != SCENES or min(chosen) <= max(PRIOR) or set(chosen) & set(PRIOR)):
        raise SystemExit("The cohort is not twenty fresh scenes disjoint from the earlier cohorts. Nothing is released.")
    draw, write, offset = V.N.noisy, np.savez, secrets.randbelow(2**31)

    def sealed_noise(block, index, level):                 # the seed is not derivable from the file name
        return draw(block, offset+int(index), level)

    def redacted(file, **fields):                          # the input keeps the level only; seed and scale would pair the files
        level = json.loads(fields["noise"])["level"]
        fields["noise"] = json.dumps(dict(kind="none" if level == 0 else "additive complex Gaussian", level=level,
                                          note="the seed and the scale are sealed with the cohort"))
        return write(file, **fields)
    V.N.noisy, np.savez = sealed_noise, redacted
    try:
        V.build(sealed)
    finally:
        V.N.noisy, np.savez = draw, write
    manifest = json.loads((RUN/"release_manifest.json").read_text())
    manifest.update(disjoint_from_prior_cohorts=not REHEARSAL, prior_cohort_indices_excluded=list(PRIOR), first_index_scanned=START,
                    method_lock_sha256=B.sha(RUN/"method_lock.json"), noise_details="sealed: each input states its noise level only",
                    layout="cases/original/<ID>/<topology>/, air_core/cases/<ID>/, maps/<bim|learned>/<ID>.npz")
    (RUN/"release_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    for case, entry in manifest["files"].items():          # no released file may carry a seed or a scale
        with np.load(ROOT/entry["file"], allow_pickle=False) as z:
            if set(json.loads(z["noise"].item())) != {"kind", "level", "note"}:
                raise SystemExit(f"{case}: the noise field is not redacted.")
    print("disjoint from the earlier cohorts: checked; noise fields redacted: checked\nmanifest sha256", B.sha(RUN/"release_manifest.json"))


def freeze():
    """List every blind output with its hash. No truth is read."""
    V = custodian()
    locked()
    V.freeze()
    record = json.loads((RUN/"freeze.json").read_text())
    record["other_methods"] = other_outputs()
    record["calls_air_core_sha256"] = digest(RUN/"calls_air_core.json")
    if record["other_methods"] != json.loads((RUN/"endpoint_freeze.json").read_text())["other_methods"]:
        record["problems"].append("an air-core fit or a comparator map differs from the endpoint freeze")
    if record["calls_air_core_sha256"] is None:
        record["problems"].append("calls_air_core.json is missing")
    calls = json.loads((RUN/"calls_air_core.json").read_text())["calls"] if record["calls_air_core_sha256"] else {}
    record["yes_calls"]["air_core"] = sum(c["primary"]["cavity"] for c in calls.values())
    record["missing_comparator_maps"] = sorted(k for k, v in record["other_methods"].items() if v is None)
    (RUN/"freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"{len(record['problems'])} problems; YES calls {record['yes_calls']}; missing comparator maps {len(record['missing_comparator_maps'])}"
          f"\nfreeze sha256 {B.sha(RUN/'freeze.json')}")


def sign_test(gains, losses):
    """Two-sided exact sign test on the discordant scenes."""
    n, k = gains+losses, min(gains, losses)
    return 1. if n == 0 else min(1., 2*sum(comb(n, i) for i in range(k+1))/2**n)


def verdict(clean, noisy):
    if clean["gains"] <= clean["losses"]:
        return 1, "no advantage"
    if noisy["gains"] < noisy["losses"]:
        return 2, "mixed: the noisy rows do not confirm it"
    if clean["exact_two_sided_p"] > .05:
        return 3, "an observed advantage on these scenes; not evidence of a wider one"
    return 4, "an advantage on these scenes, with exact paired evidence"


def compare_pair(ours, theirs):
    """Gains, losses, the exact test and the verdict row of the air-core fit against one reading of one comparator."""
    paired = {}
    for tag in ("clean", "noisy"):
        gains = sorted(s for s, ok in ours[tag].items() if ok and not theirs[tag][s])
        losses = sorted(s for s, ok in ours[tag].items() if not ok and theirs[tag][s])
        paired[tag] = dict(gains=len(gains), losses=len(losses), gain_scenes=gains, loss_scenes=losses, exact_two_sided_p=sign_test(len(gains), len(losses)))
    row, text = verdict(paired["clean"], paired["noisy"])
    return dict(paired=paired, verdict_row=row, verdict=text)


def score(freeze_sha, sealed):
    import numpy as np
    V = custodian()
    S, _, C = configure()
    lock_record = locked()
    if REHEARSAL:
        if B.sha(RUN/"freeze.json") != freeze_sha:
            raise SystemExit("freeze.json is not the expected file.")
    else:
        V.require_pushed(freeze_sha)
    record = json.loads((RUN/"freeze.json").read_text())
    release = json.loads((RUN/"release_manifest.json").read_text())
    if record["problems"]:
        raise SystemExit(f"The freeze lists problems; nothing is unsealed: {record['problems']}")
    if (V.frozen_files() != record["files"] or other_outputs() != record["other_methods"] or digest(RUN/"calls_air_core.json") != record["calls_air_core_sha256"]
            or any(B.sha(ROOT/f["file"]) != f["sha256"] for f in release["files"].values())):
        raise SystemExit("A frozen file or a released input has changed since the freeze. Scoring stops.")
    target = RUN/"cohort_source.json"
    if not target.exists():
        shutil.copyfile(sealed, target)
    if B.sha(target) != record["cohort_source_sha256"]:
        raise ValueError("The cohort file is not the sealed one.")
    rows_in = S.observations()
    truths, grid_x, grid_y = S.truth_of(sorted({r["scene"] for r in rows_in.values()}))
    signed = dict(two_fit={c: v["primary"] for c, v in json.loads((RUN/"calls_original.json").read_text())["calls"].items()},
                  air_core={c: v["primary"] for c, v in json.loads((RUN/"calls_air_core.json").read_text())["calls"].items()})
    nested = dict(two_fit=lambda c: RUN/"cases/original"/c/"outer_plus_nested", air_core=lambda c: RUN/"air_core/cases"/c)
    table = []

    def load(path):
        with np.load(path, allow_pickle=False) as z:
            return np.asarray(z["relative_permittivity"], float), json.loads(z["receipts_json"].item())

    def seconds(folder):
        path = folder/"result.json"
        return json.loads(path.read_text()).get("elapsed_seconds") if path.is_file() else None

    for case, o in rows_in.items():
        is_ring, truth = o["object"] == "ring", truths[o["scene"]]
        base = dict(case=case, scene=o["scene"], object=o["object"], noise_level=o["noise_level"])
        solid = RUN/"cases/original"/case/"outer_only"
        for method in ("two_fit", "air_core"):
            call = signed[method][case]
            margins = {f"margin_{k}": v for k, v in (call.get("margins") or {}).items()}
            cost = [seconds(solid), seconds(nested[method](case))]
            common = dict(**base, method=method, size="any", call=bool(call["cavity"]), reason=call["reason"], selection_status=call["selection_status"],
                          outer_held=call.get("outer_held"), nested_held=call.get("nested_held"), gain=call.get("gain"), host=call.get("host"),
                          inner_radius_m=call.get("inner_equal_area_radius_m"), seconds=None if None in cost else sum(cost), **margins)
            if call["selection_status"] != "selected":            # the signed call selected nothing: the ring is missed, the copy is not kept solid
                table += [dict(common, reading=r, ring_found=False, copy_hole=not is_ring, failed_selection=True) for r in C.READINGS]
                continue
            path = (nested[method](case) if call["selected_topology"] == "outer_plus_nested" else solid)/"prediction.npz"
            if digest(path) != call["selected_map_sha256"]:
                raise SystemExit(f"{method} {case}: the selected map is not the one the call signed. Scoring stops.")
            seen = C.read_map(load(path)[0], is_ring, truth, grid_x, grid_y)
            for r in C.READINGS:
                shows = seen[r]["shows_hole"] if is_ring else seen[r]["holes"] > 0
                table.append(dict(common, reading=r, ring_found=bool(is_ring and call["cavity"] and shows),
                                  copy_hole=bool((not is_ring) and (call["cavity"] or shows)), hole_iou=seen[r].get("hole_iou"),
                                  contrast_error=seen["contrast_error"]))
        for method in ("bim", "learned"):
            path = RUN/"maps"/method/f"{case}.npz"
            if not path.is_file():                                    # counted separately; never scored as a result
                table += [dict(**base, method=method, reading=r, size=s, ring_found=False, copy_hole=False, missing_output=True)
                          for r in C.READINGS for s in C.SIZES]
                continue
            image, receipt = load(path)
            seen = C.read_map(image, is_ring, truth, grid_x, grid_y)
            for r in C.READINGS:
                for s in C.SIZES:
                    hole = (seen[r]["holes"] if s == "any" else seen[r]["ring_sized_holes"]) > 0 if not is_ring else False
                    table.append(dict(**base, method=method, reading=r, size=s, ring_found=bool(is_ring and seen[r]["shows_hole"]),
                                      copy_hole=bool(hole), hole_iou=seen[r].get("hole_iou"), contrast_error=seen["contrast_error"],
                                      data_misfit=receipt.get("final_relative_row_residual"), seconds=receipt.get("wall_seconds"), missing_output=False))
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in table for k in r)))
        writer.writeheader()
        writer.writerows(table)

    def read(method, reading):
        """Per condition: scene successes, counts, and the scenes with a missing output (counted as successes of a comparator)."""
        level, size = reading.split("/")
        mine = [r for r in table if (r["method"], r["reading"], r["size"]) == (method, level, size)]
        out = dict(success={}, counted={})
        for tag, noisy in (("clean", False), ("noisy", True)):
            part = [r for r in mine if (r["noise_level"] > 0) == noisy]
            rings = {r["scene"]: r["ring_found"] for r in part if r["object"] == "ring"}
            holes = {r["scene"]: r["copy_hole"] for r in part if r["object"] == "copy"}
            gone = {s: any(r.get("missing_output") for r in part if r["scene"] == s) for s in rings}
            out["success"][tag] = {s: bool(gone[s] or (rings[s] and not holes[s])) for s in rings}
            out["counted"][tag] = dict(rings_found=sum(rings.values()), copy_holes=sum(holes.values()), scenes_succeeding=sum(out["success"][tag].values()),
                                       scenes_with_a_missing_output=sum(gone.values()))
        out["scenes_succeeding_of_40"] = sum(v["scenes_succeeding"] for v in out["counted"].values())
        return out

    def mean(method, key):
        values = [r[key] for r in table if r["method"] == method and r.get(key) is not None and r["reading"] == "truth_level" and r["size"] == "any"]
        return float(np.mean(values)) if values else None

    ours = read("air_core", "truth_level/any")
    holes = sum(v["copy_holes"] for v in ours["counted"].values())
    summary = dict(schema="air-core-blind-score/2", scenes=SCENES,
                   freeze_commit=V.RR.git("log", "-1", "--format=%H", "--", str((RUN/"freeze.json").relative_to(ROOT))).stdout.strip(),
                   air_core=dict(reading="truth_level/any", scenes_succeeding_of_40=ours["scenes_succeeding_of_40"], **ours["counted"],
                                 copy_holes_of_40=holes, zero_false_holes_observed=holes == 0,
                                 failed_selections=sum(bool(r.get("failed_selection")) for r in table if r["method"] == "air_core" and r["reading"] == "truth_level"),
                                 mean_contrast_error=mean("air_core", "contrast_error"), mean_seconds=mean("air_core", "seconds")),
                   comparators={}, verdict_rule=VERDICT)
    for method in COMPARATORS:
        primary = lock_record["primary_reading"][method]
        theirs = read(method, primary)
        entry = dict(primary_reading=primary, scenes_succeeding_of_40=theirs["scenes_succeeding_of_40"], **theirs["counted"],
                     **compare_pair(ours["success"], theirs["success"]), mean_contrast_error=mean(method, "contrast_error"), mean_seconds=mean(method, "seconds"))
        if method != "two_fit":                                       # the other readings: sensitivity only
            entry["sensitivity"] = {}
            for reading in READINGS:
                other = read(method, reading)
                entry["sensitivity"][reading] = dict(scenes_succeeding_of_40=other["scenes_succeeding_of_40"], **other["counted"],
                                                     **compare_pair(ours["success"], other["success"]))
            entry["verdict_holds_under_every_reading"] = min(v["verdict_row"] for v in entry["sensitivity"].values()) >= entry["verdict_row"]
            entry["missing_outputs"] = sum(bool(r.get("missing_output")) for r in table if r["method"] == method and r["reading"] == "truth_level" and r["size"] == "any")
        summary["comparators"][method] = entry
    rows = {m: summary["comparators"][m]["verdict_row"] for m in COMPARATORS}

    def words(row):
        return {4: "an advantage on these scenes, with exact paired evidence", 3: "an observed advantage on these scenes, without exact paired evidence",
                2: "mixed", 1: "no advantage"}[row]
    summary["verdicts"] = dict(external=dict(against=list(EXTERNAL), row=min(rows[m] for m in EXTERNAL), text=words(min(rows[m] for m in EXTERNAL)),
                                             note="BIM is weak evidence: it found no ring on the open rows"),
                               internal=dict(against="two_fit", row=rows["two_fit"], text=words(rows["two_fit"])),
                               all_three=dict(row=min(rows.values()), text=words(min(rows.values()))),
                               false_holes=f"the air-core fit drew a hole in {holes} of 40 copy rows"
                                           + ("; zero false holes observed" if holes == 0 else "; zero false holes is NOT claimed"))
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    brief = dict(air_core=summary["air_core"], verdicts=summary["verdicts"],
                 comparators={m: {k: v for k, v in e.items() if k not in ("sensitivity",)} for m, e in summary["comparators"].items()})
    print(json.dumps(brief, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("lock", "fit-original", "endpoints", "call", "freeze"):
        commands.add_parser(name)
    for name in ("fit-air-core", "comparators"):
        commands.add_parser(name).add_argument("--workers", type=int, default=4)
    commands.add_parser("one").add_argument("--case", required=True)
    commands.add_parser("build").add_argument("--sealed", required=True, type=Path)
    last = commands.add_parser("score")
    last.add_argument("--freeze-sha256", required=True)
    last.add_argument("--sealed", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "one":
        raise SystemExit(int(one(args.case)["status"] == "failed"))
    if args.command == "fit-original":
        locked()
        B.fit("original")
    elif args.command == "build":
        build(args.sealed)
    elif args.command == "score":
        score(args.freeze_sha256, args.sealed)
    elif args.command in ("fit-air-core", "comparators"):
        {"fit-air-core": fit_air_core, "comparators": comparators}[args.command](args.workers)
    else:
        {"lock": lock, "endpoints": endpoints, "call": call, "freeze": freeze}[args.command]()
