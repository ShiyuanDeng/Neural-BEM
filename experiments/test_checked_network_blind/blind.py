"""Activity 32: a blind test of the checked network: the released network proposes a hole, the measured row verifies it.

Custodian side (reads truth): `build` draws every remaining qualifying zero from index 609, makes each filled copy and
the stored 5% noise, and writes the anonymous inputs; `freeze` lists every blind output; `score` runs only after that
list is pushed, and stops if any frozen hash has changed.
Blind side (never opens the archive or the sealed file): `lock`, `fit-original`, `network`, `endpoints`, `call`.
The pair is frozen exactly as run in activity 31. Rules:
docs/iterations/recover_multiple_interfaces/32_test_the_checked_network_blind/plan.md. Nothing under solvers/ is changed.
"""
import argparse
import csv
import json
import os
import secrets
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from math import comb
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

from experiments.validate_ring_schedule import blind_batch as B  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-01_test_the_checked_network_blind"
BASELINES = RESULTS/"2026-12-01_single_view_development_baselines"
START, SCENES, FIRST_ID = 609, 38, 3201
REHEARSAL = os.environ.get("CAVITY_BLIND_REHEARSAL") == "1"          # the whole pipeline on two open activity 19 scenes; never evidence
if REHEARSAL:
    RUN, START, SCENES, FIRST_ID = RUN.with_name(RUN.name+"_rehearsal"), 158, 2, 9801
B.RUN, B.SCHEDULES = RUN, ("original",)
OPENED = 608                                     # every index up to here has been drawn or passed over
RING_MARGIN = 4                                  # rings the checked network may lose, net, in each condition
ARMS = dict(checked_held_out="held_out", checked_replay="replay")
SIZE = dict(primary="ring_sized", strict="any")  # what counts as a hole in a copy; both at the truth's wall level
CODE = B.CODE+tuple("experiments/"+p for p in (
    "validate_ring_schedule/validation.py", "test_seeded_hole/seeded_hole.py", "verify_learned_holes/verify.py",
    "compare_cavity_methods/pixel_methods.py", "compare_cavity_methods/compare.py", "test_checked_network_blind/blind.py",
    "single_view_development_baselines/october.py", "single_view_development_baselines/classical_geometry.py",
    "reconstruct_single_view/neutral_inputs.py", "reconstruct_single_view/run.py", "reconstruct_a_released_ring/released_ring.py",
    "diagnose_ring_recovery/ring_diagnostic.py", "replicate_ring_recovery/replication.py", "score_topology_cases/topology.py"))
PINNED = (BASELINES/"october/retrieval.json",)
VERDICT = ("Per scene, the score is the number of its two filled-copy rows (clean and noisy) in which the network alone shows a ring-sized hole, "
           "minus the number in which the checked network, held-out arm, has one. Holes are read at the truth's wall level. A row with a missing "
           "output in either arm counts against the checked network. Rows tried in order: (1) the scores sum to zero or less: no reduction; "
           "(2) the exact two-sided sign-flip test on the scores is above 0.05: an observed reduction, without exact evidence; "
           "(3) that test is at or below 0.05 but the checked network finds more than 4 fewer rings than the network alone, net, in the clean "
           "or in the noisy rows: fewer false holes at the cost of rings; (4) that test is at or below 0.05 and the ring limit holds in both "
           "conditions: the check reduces false holes without losing rings beyond the limit. The scenes are every remaining qualifying zero, "
           "not a random draw.")


def configure():
    """Point the activity 26, 28 and 31 code at this run folder."""
    from experiments.compare_cavity_methods import compare as C
    from experiments.test_seeded_hole import seeded_hole as S
    from experiments.verify_learned_holes import verify as H
    S.SOURCE = C.SOURCE = C.RUN = RUN
    H.RUN, H.COHORTS = RUN/"verifier", dict(fresh=dict(source=RUN, maps=RUN/"maps/learned"))
    return S, C, H


def files():
    return B.release()["files"]


def digest(path):
    return B.sha(path) if Path(path).is_file() else None


def lock():
    """Freeze the methods before any input exists."""
    _, _, H = configure()
    record = dict(schema="checked-network-blind-method-lock/1", written_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  methods=dict(network="October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe, all 32 measured receivers",
                               checked_held_out="activity 31, held-out arm: the network is given the 24 fit receivers and 8 interpolated values; the hole "
                                                "check uses the 8 measured receivers it never saw",
                               checked_replay="activity 31, replay arm: network and check both use all 32 receivers; an ablation, not held-out",
                               two_fit="activity 19 original: free nested fit and the pinned cavity rule; our physics-only reference"),
                  pair=dict(proposal="enclosed holes of the network's map at half its own peak contrast", fill_ring_pixels=H.RING,
                            absolute_gain=H.ABSOLUTE, relative_gain=H.RELATIVE, interpolation_band=H.BAND, held_back_receivers=H.HELD.tolist()),
                  readings=dict(level="the truth's wall level", copy_hole=SIZE, two_fit="any enclosed hole, as locked for our curve fits"),
                  ring_margin=RING_MARGIN, settings_sha256=dict(original=dict(B.SETTINGS["original"])), cavity_rule=B.RULE, verdict_rule=VERDICT,
                  failure_policy="A fit whose settings hash differs, or that failed, is unusable; a failed nested fit gives NO with the outer map; a failed "
                                 "outer fit gives a failed selection. Only the map named by a signed call is scored, and its hash must match. A row with "
                                 "a missing output in either arm of the primary pair counts against the checked network. No retry for a scientific failure.",
                  code_sha256={path: B.sha(ROOT/path) for path in CODE}, pinned_sha256={str(p.relative_to(ROOT)): B.sha(p) for p in PINNED})
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"method_lock.json").write_text(json.dumps(record, indent=1)+"\n")
    print("method lock sha256", B.sha(RUN/"method_lock.json"))


def locked():
    record = json.loads((RUN/"method_lock.json").read_text())
    changed = [p for p, v in record["code_sha256"].items() if B.sha(ROOT/p) != v]+[p for p, v in record["pinned_sha256"].items() if B.sha(ROOT/p) != v]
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


def network(workers):
    """The network on the measured inputs, the held-out inputs, and the network on those. No held-back receiver is compared with anything."""
    locked()
    _, C, H = configure()
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(C.launch, [("learned", "learned", case, []) for case in files()]))
    (RUN/"maps/launch.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"network, measured inputs: {len(records)} runs, {sum(r['returncode'] == 0 for r in records)} returned 0")
    H.held_out_inputs()
    H.held_out_maps(workers)


def network_outputs():
    """Hashes of both sets of network maps and of the held-out inputs (None if missing)."""
    out = {}
    for case in files():
        out[case] = dict(measured_inputs=digest(RUN/"maps/learned"/f"{case}.npz"), held_out_input=digest(RUN/"verifier/held_out_inputs/fresh"/f"{case}.npz"),
                         held_out_inputs_map=digest(RUN/"verifier/maps_held_out/fresh"/f"{case}.npz"))
    return out


def endpoints():
    """Hashes of every fit and every network map, to be pushed before the check or any held-back replay."""
    locked()
    B.endpoints()
    record = json.loads((RUN/"endpoint_freeze.json").read_text())
    record["network"] = network_outputs()
    (RUN/"endpoint_freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    missing = sum(v is None for entry in record["network"].values() for v in entry.values())
    print(f"network outputs: {3*len(record['network'])} entries, {missing} missing\nsha256 {B.sha(RUN/'endpoint_freeze.json')}")


def verifier_outputs():
    out = dict(calls=digest(RUN/"verifier/calls.json"))
    for arm in ARMS.values():
        for case in files():
            out[f"{arm}/{case}"] = digest(RUN/"verifier/selected"/arm/"fresh"/f"{case}.npz")
    return out


def call():
    """The two-fit calls and the hole check of both arms, only after the endpoint freeze is on origin. No truth is read."""
    locked()
    _, _, H = configure()
    commit = None if REHEARSAL else pushed("endpoint_freeze.json")
    if json.loads((RUN/"endpoint_freeze.json").read_text())["network"] != network_outputs():
        raise SystemExit("A network map or a held-out input differs from the endpoint freeze.")
    B.call()                                                         # calls_original.json and method_receipts.json
    usable = [case for case, entry in network_outputs().items() if None not in entry.values()]
    if len(usable) != len(files()):                                  # a row with a missing map gets no check; the score counts it against the pair
        print("rows without all network outputs:", sorted(set(files())-set(usable)))
    H.cases = lambda cohort: usable
    H.check()
    (RUN/"verifier_receipts.json").write_text(json.dumps(dict(schema="checked-network-receipts/1", endpoint_freeze_commit=commit,
                                                              endpoint_freeze_sha256=B.sha(RUN/"endpoint_freeze.json"), rows_checked=len(usable),
                                                              outputs=verifier_outputs()), indent=1)+"\n")
    print("verifier receipts sha256", B.sha(RUN/"verifier_receipts.json"))


def custodian():
    from experiments.validate_ring_schedule import validation as V
    V.RUN, V.SCHEDULES, V.START, V.SCENES, V.FIRST_ID = RUN, ("original",), START, SCENES, FIRST_ID
    V.PROVENANCE = ("activity 32 blind cohort on the native SingleTX-EISP MNIST acquisition: a released scene or a manufactured "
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
    if not REHEARSAL and (len(chosen) != SCENES or min(chosen) <= OPENED):
        raise SystemExit("The cohort is not the expected fresh scenes beyond every opened index. Nothing is released.")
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
    manifest.update(fresh=not REHEARSAL, every_index_opened_before=OPENED, first_index_scanned=START, method_lock_sha256=B.sha(RUN/"method_lock.json"),
                    noise_details="sealed: each input states its noise level only",
                    layout="cases/original/<ID>/<topology>/, maps/learned/<ID>.npz, verifier/maps_held_out/fresh/<ID>.npz, verifier/selected/<arm>/fresh/<ID>.npz")
    (RUN/"release_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    for case, entry in manifest["files"].items():
        with np.load(ROOT/entry["file"], allow_pickle=False) as z:
            if set(json.loads(z["noise"].item())) != {"kind", "level", "note"}:
                raise SystemExit(f"{case}: the noise field is not redacted.")
    print("fresh beyond every opened index: checked; noise fields redacted: checked\nmanifest sha256", B.sha(RUN/"release_manifest.json"))


def freeze():
    """List every blind output with its hash. No truth is read."""
    V = custodian()
    locked()
    V.freeze()
    record = json.loads((RUN/"freeze.json").read_text())
    record.update(network=network_outputs(), verifier=verifier_outputs(), verifier_receipts_sha256=digest(RUN/"verifier_receipts.json"))
    if record["network"] != json.loads((RUN/"endpoint_freeze.json").read_text())["network"]:
        record["problems"].append("a network map or held-out input differs from the endpoint freeze")
    receipts = json.loads((RUN/"verifier_receipts.json").read_text()) if record["verifier_receipts_sha256"] else None
    if receipts is None or receipts["outputs"] != record["verifier"]:
        record["problems"].append("the verifier outputs are missing or differ from their receipts")
    record["missing_outputs"] = sorted(k for k, v in record["verifier"].items() if v is None)+sorted(
        f"{case}/{k}" for case, entry in record["network"].items() for k, v in entry.items() if v is None)
    (RUN/"freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"{len(record['problems'])} problems; two-fit YES calls {record['yes_calls']}; missing outputs {len(record['missing_outputs'])}"
          f"\nfreeze sha256 {B.sha(RUN/'freeze.json')}")


def sign_test(gains, losses):
    """Two-sided exact sign test on discordant pairs."""
    n, k = gains+losses, min(gains, losses)
    return 1. if n == 0 else min(1., 2*sum(comb(n, i) for i in range(k+1))/2**n)


def sign_flip(scores):
    """Two-sided exact sign-flip test: the chance that random signs on the nonzero scores give a sum at least as far from zero."""
    sizes = [abs(int(s)) for s in scores if s]
    counts = {0: 1}
    for size in sizes:
        step = {}
        for total, ways in counts.items():
            for sign in (-size, size):
                step[total+sign] = step.get(total+sign, 0)+ways
        counts = step
    observed = abs(sum(int(s) for s in scores))
    return sum(ways for total, ways in counts.items() if abs(total) >= observed)/2**len(sizes)


def score(freeze_sha, sealed):
    import numpy as np
    V = custodian()
    S, C, H = configure()
    locked()
    if REHEARSAL:
        if B.sha(RUN/"freeze.json") != freeze_sha:
            raise SystemExit("freeze.json is not the expected file.")
    else:
        V.require_pushed(freeze_sha)
    record = json.loads((RUN/"freeze.json").read_text())
    release = json.loads((RUN/"release_manifest.json").read_text())
    if record["problems"]:
        raise SystemExit(f"The freeze lists problems; nothing is unsealed: {record['problems']}")
    if (V.frozen_files() != record["files"] or network_outputs() != record["network"] or verifier_outputs() != record["verifier"]
            or any(B.sha(ROOT/f["file"]) != f["sha256"] for f in release["files"].values())):
        raise SystemExit("A frozen file or a released input has changed since the freeze. Scoring stops.")
    target = RUN/"cohort_source.json"
    if not target.exists():
        shutil.copyfile(sealed, target)
    if B.sha(target) != record["cohort_source_sha256"]:
        raise ValueError("The cohort file is not the sealed one.")
    rows_in = S.observations()
    truths, grid_x, grid_y = S.truth_of(sorted({r["scene"] for r in rows_in.values()}))
    checks = json.loads((RUN/"verifier/calls.json").read_text())["calls"]
    signed = {c: v["primary"] for c, v in json.loads((RUN/"calls_original.json").read_text())["calls"].items()}
    table = []

    def image(path, key="relative_permittivity"):
        with np.load(path, allow_pickle=False) as z:
            return np.asarray(z[key], float)

    def shows(seen, is_ring, size):
        return seen["shows_hole"] if is_ring else (seen["holes"] if size == "any" else seen["ring_sized_holes"]) > 0

    for case, o in rows_in.items():
        is_ring, truth = o["object"] == "ring", truths[o["scene"]]
        base = dict(case=case, scene=o["scene"], object=o["object"], noise_level=o["noise_level"])
        path = RUN/"maps/learned"/f"{case}.npz"                       # the network alone, on the measured inputs
        seen = C.read_map(image(path), is_ring, truth, grid_x, grid_y)["truth_level"] if path.is_file() else None
        for reading, size in SIZE.items():
            says = seen is not None and shows(seen, is_ring, size)
            table.append(dict(**base, method="network", reading=reading, missing_output=seen is None, ring_found=bool(is_ring and says),
                              copy_hole=bool((not is_ring) and says)))
        for method, arm in ARMS.items():
            path, check = RUN/"verifier/selected"/arm/"fresh"/f"{case}.npz", checks.get(f"{arm}/fresh/{case}")
            seen = C.read_map(image(path), is_ring, truth, grid_x, grid_y)["truth_level"] if path.is_file() and check else None
            for reading, size in SIZE.items():
                row = dict(**base, method=method, reading=reading, missing_output=seen is None)
                if seen is None:
                    table.append(dict(row, ring_found=False, copy_hole=False))
                    continue
                says = shows(seen, is_ring, size)
                table.append(dict(row, call=check["cavity"], ring_found=bool(is_ring and check["cavity"] and says),
                                  copy_hole=bool((not is_ring) and (check["cavity"] or says)), proposed_holes=check["holes"],
                                  misfit_with_hole=check.get("misfit_with_hole"), misfit_filled=check.get("misfit_filled"), gain=check.get("gain"),
                                  margin_absolute_gain=(check.get("margins") or {}).get("absolute_gain"),
                                  margin_relative_gain=(check.get("margins") or {}).get("relative_gain"), reason=check["reason"]))
        call = signed[case]                                           # the free two-fit rule: the signed selection, any enclosed hole
        row = dict(**base, method="two_fit", call=bool(call["cavity"]), selection_status=call["selection_status"], reason=call["reason"],
                   **{f"margin_{k}": v for k, v in (call.get("margins") or {}).items()})
        if call["selection_status"] != "selected":
            table += [dict(row, reading=r, missing_output=False, failed_selection=True, ring_found=False, copy_hole=not is_ring) for r in SIZE]
        else:
            path = RUN/"cases/original"/case/call["selected_topology"]/"prediction.npz"
            if digest(path) != call["selected_map_sha256"]:
                raise SystemExit(f"two_fit {case}: the selected map is not the one the call signed. Scoring stops.")
            seen = C.read_map(image(path), is_ring, truth, grid_x, grid_y)["truth_level"]
            says = shows(seen, is_ring, "any")
            table += [dict(row, reading=r, missing_output=False, ring_found=bool(is_ring and call["cavity"] and says),
                           copy_hole=bool((not is_ring) and (call["cavity"] or says))) for r in SIZE]
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in table for k in r)))
        writer.writeheader()
        writer.writerows(table)

    def rows_of(method, reading):
        return {(r["scene"], r["object"], r["noise_level"] > 0): r for r in table if (r["method"], r["reading"]) == (method, reading)}

    def counted(method, reading):
        mine, out = rows_of(method, reading), {}
        for tag, noisy in (("clean", False), ("noisy", True)):
            rings = {s: r["ring_found"] for (s, kind, n), r in mine.items() if kind == "ring" and n == noisy}
            holes = {s: r["copy_hole"] for (s, kind, n), r in mine.items() if kind == "copy" and n == noisy}
            out[tag] = dict(rings_found=sum(rings.values()), copy_holes=sum(holes.values()), scenes_succeeding=sum(rings[s] and not holes[s] for s in rings),
                            success={s: bool(rings[s] and not holes[s]) for s in rings})
        out["missing_outputs"] = sum(r["missing_output"] for r in mine.values())
        out["failed_selections"] = sum(bool(r.get("failed_selection")) for r in mine.values())
        return out

    def verifier_test(pair, reading):
        """The scene scores, the exact test and the ring limit for one checked arm against the network alone."""
        alone, checked = rows_of("network", reading), rows_of(pair, reading)
        scores, rings, removed, added = {}, {}, [], []
        for key, a in alone.items():
            scene, kind, noisy = key
            c = checked[key]
            gone = a["missing_output"] or c["missing_output"]         # counts against the checked network
            if kind == "copy":
                before, after = (False, True) if gone else (a["copy_hole"], c["copy_hole"])
                scores[scene] = scores.get(scene, 0)+int(before)-int(after)
                (removed if before and not after else added if after and not before else []).append([scene, "noisy" if noisy else "clean"])
            else:
                before, after = (True, False) if gone else (a["ring_found"], c["ring_found"])
                tag = "noisy" if noisy else "clean"
                rings.setdefault(tag, dict(network=0, checked=0, lost=[], gained=[]))
                rings[tag]["network"] += int(before)
                rings[tag]["checked"] += int(after)
                if before != after:
                    rings[tag]["lost" if before else "gained"].append(scene)
        values = list(scores.values())
        p = sign_flip(values)
        within = {tag: r["network"]-r["checked"] <= RING_MARGIN for tag, r in rings.items()}
        row = 1 if sum(values) <= 0 else 2 if p > .05 else 3 if not all(within.values()) else 4
        text = {1: "no reduction of false holes", 2: "an observed reduction of false holes, without exact evidence",
                3: "fewer false holes, at the cost of rings beyond the limit", 4: "the check reduces false holes without losing rings beyond the limit"}[row]
        return dict(scene_scores={str(k): v for k, v in sorted(scores.items())}, score_counts={str(v): values.count(v) for v in sorted(set(values))},
                    sum_of_scores=sum(values), exact_two_sided_sign_flip_p=p, copy_holes_removed=sorted(removed), copy_holes_added=sorted(added),
                    rings=rings, ring_limit=RING_MARGIN, ring_limit_holds=within, verdict_row=row, verdict=text)

    def paired(first, second, reading):
        a, b, out = counted(first, reading), counted(second, reading), {}
        for tag in ("clean", "noisy"):
            gains = sorted(s for s, ok in a[tag]["success"].items() if ok and not b[tag]["success"][s])
            losses = sorted(s for s, ok in a[tag]["success"].items() if not ok and b[tag]["success"][s])
            out[tag] = dict(gains=len(gains), losses=len(losses), gain_scenes=gains, loss_scenes=losses, exact_two_sided_p=sign_test(len(gains), len(losses)))
        return out

    summary = dict(schema="checked-network-blind-score/1", scenes=SCENES,
                   freeze_commit=V.RR.git("log", "-1", "--format=%H", "--", str((RUN/"freeze.json").relative_to(ROOT))).stdout.strip(),
                   primary=verifier_test("checked_held_out", "primary"),
                   sensitivity=dict(strict_reading=verifier_test("checked_held_out", "strict"), replay_arm=verifier_test("checked_replay", "primary"),
                                    replay_arm_strict_reading=verifier_test("checked_replay", "strict")),
                   methods={}, scenes_succeeding_paired={}, verdict_rule=VERDICT)
    for method in ("network", *ARMS, "two_fit"):
        summary["methods"][method] = {reading: {k: ({a: b for a, b in v.items() if a != "success"} if isinstance(v, dict) else v)
                                                for k, v in counted(method, reading).items()} for reading in SIZE}
    for other in ("network", "two_fit"):
        summary["scenes_succeeding_paired"][f"checked_held_out_against_{other}"] = {r: paired("checked_held_out", other, r) for r in SIZE}
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    brief = dict(primary={k: v for k, v in summary["primary"].items() if k != "scene_scores"},
                 sensitivity={k: dict(sum_of_scores=v["sum_of_scores"], p=v["exact_two_sided_sign_flip_p"], row=v["verdict_row"]) for k, v in summary["sensitivity"].items()},
                 methods={m: {r: {t: e[r][t] for t in ("clean", "noisy")} for r in SIZE} for m, e in summary["methods"].items()})
    print(json.dumps(brief, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("lock", "fit-original", "endpoints", "call", "freeze"):
        commands.add_parser(name)
    commands.add_parser("network").add_argument("--workers", type=int, default=2)
    commands.add_parser("build").add_argument("--sealed", required=True, type=Path)
    last = commands.add_parser("score")
    last.add_argument("--freeze-sha256", required=True)
    last.add_argument("--sealed", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "fit-original":
        locked()
        B.fit("original")
    elif args.command == "network":
        network(args.workers)
    elif args.command == "build":
        build(args.sealed)
    elif args.command == "score":
        score(args.freeze_sha256, args.sealed)
    else:
        {"lock": lock, "endpoints": endpoints, "call": call, "freeze": freeze}[args.command]()
