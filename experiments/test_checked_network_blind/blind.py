"""Activity 32: a blind test of the checked network: the released network proposes a hole, the measured row verifies it.

Two strata, never pooled, each with its own run folder, lock, release, freezes and score:
  zeros     every remaining qualifying zero from index 609: the primary test, with the free two-fit rule as reference;
  transfer  every six and nine with one enclosed hole: a transfer test, pixel arms only, no fit.
Custodian side (reads truth): `build`, `freeze`, `score`. Blind side (never opens the archive or the sealed file):
`lock`, `fit-original` (zeros only), `network`, `endpoints`, `call`.
The pair is frozen exactly as run in activity 31. Rules:
docs/iterations/recover_multiple_interfaces/32_test_the_checked_network_blind/plan.md. Nothing under solvers/ is changed.
"""
import argparse
import csv
import io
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
BASELINES = RESULTS/"2026-12-01_single_view_development_baselines"
STRATA = dict(zeros=dict(folder="2026-12-01_test_the_checked_network_blind", first_id=3201, two_fit=True,
                         selection="the next 38 zeros from index 609 that pass the activity 14 ring rule: every one that remains"),
              transfer=dict(folder="2026-12-01_test_the_checked_network_transfer", first_id=4001, two_fit=False,
                            selection="every six and every nine of the archive that passes the same one-hole rule: 10 sixes and 34 nines"))
EXPECTED = dict(zeros={0: 38}, transfer={6: 10, 9: 34})          # qualifying scenes per digit; the release refuses any other count
OPENED = 608                                     # every zero up to this index has been drawn or passed over; no six or nine has been used
REHEARSAL = os.environ.get("CAVITY_BLIND_REHEARSAL") == "1"          # either pipeline on two open activity 19 zeros; never evidence
INJECT = os.environ.get("CAVITY_INJECT_FAILURE") if REHEARSAL else None    # one check made to fail, to test that path
ARMS = dict(checked_held_out="held_out", checked_replay="replay")     # the replay arm is an ablation for the zeros only; see arms()
SIZE = dict(primary="ring_sized", strict="any")  # what counts as a hole in a copy; both at the truth's wall level
CODE = B.CODE+tuple("experiments/"+p for p in (
    "validate_ring_schedule/validation.py", "test_seeded_hole/seeded_hole.py", "verify_learned_holes/verify.py",
    "compare_cavity_methods/pixel_methods.py", "compare_cavity_methods/compare.py", "test_checked_network_blind/blind.py",
    "single_view_development_baselines/october.py", "single_view_development_baselines/classical_geometry.py",
    "reconstruct_single_view/neutral_inputs.py", "reconstruct_single_view/run.py", "reconstruct_a_released_ring/released_ring.py",
    "diagnose_ring_recovery/ring_diagnostic.py", "replicate_ring_recovery/replication.py", "score_topology_cases/topology.py"))+(
    "2D-MOM-ESI/src/mom_esi/solver.py",)         # the Green function of the pixel forward: it enters both predictions of the check
PINNED = (BASELINES/"october/retrieval.json",)
VERDICT = ("Per scene, the score is the number of its two filled-copy rows (clean and noisy) in which the network alone shows a ring-sized hole, "
           "minus the number in which the checked network, held-out arm, has one. Holes are read at the truth's wall level. A row with a missing "
           "or failed output in either arm counts against the checked network. Rows tried in order: (1) the scores sum to zero or less: no "
           "reduction; (2) the exact two-sided sign-flip test on the scores is above 0.05: an observed reduction, without exact evidence; "
           "(3) that test is at or below 0.05 but the checked network finds fewer rings than the network alone by more than the ring limit, net, "
           "in the clean or in the noisy rows: fewer false holes at the cost of rings; (4) that test is at or below 0.05 and the ring limit holds "
           "in both conditions: the check reduces false holes without losing rings beyond the limit. The ring limit is a tenth of the scenes, "
           "rounded. The test assumes the scenes are independent and that, with no effect, a score is as likely to be +s as -s. The ring limit is "
           "a tolerance on what is observed, not a claim of non-inferiority in a population. The strata are never pooled.")
STRATUM = RUN = FIRST_ID = TWO_FIT = None


def select(stratum):
    """Every command works on one stratum's run folder."""
    global STRATUM, RUN, FIRST_ID, TWO_FIT
    STRATUM, FIRST_ID, TWO_FIT = stratum, STRATA[stratum]["first_id"], STRATA[stratum]["two_fit"]
    RUN = RESULTS/STRATA[stratum]["folder"]
    if REHEARSAL:
        RUN, FIRST_ID = RUN.with_name(RUN.name+"_rehearsal"), FIRST_ID+6000
    B.RUN, B.SCHEDULES = RUN, ("original",)


def arms():
    """The checked arms of this stratum. The transfer stratum has the held-out arm only: no replay check is run, frozen or scored."""
    return ARMS if STRATUM == "zeros" else dict(checked_held_out="held_out")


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
    methods = dict(network="October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe, all 32 measured receivers",
                   network_interpolated="the same network given the 24 fit receivers and 8 interpolated values; the verifier-only baseline",
                   checked_held_out="activity 31, held-out arm: that interpolated-input map, with each proposed hole kept only if it lowers the "
                                    "misfit on the 8 measured receivers the network never saw")
    if "checked_replay" in arms():
        methods["checked_replay"] = "activity 31, replay arm: network and check both use all 32 receivers; an ablation, not held-out"
    if TWO_FIT:
        methods["two_fit"] = "activity 19 original: free nested fit and the pinned cavity rule; our physics-only reference"
    record = dict(schema="checked-network-blind-method-lock/2", written_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  stratum=STRATUM, selection=STRATA[STRATUM]["selection"], expected_scenes_per_digit=EXPECTED[STRATUM], methods=methods,
                  pair=dict(proposal="enclosed holes of the network's map at half its own peak contrast", fill_ring_pixels=H.RING,
                            absolute_gain=H.ABSOLUTE, relative_gain=H.RELATIVE, held_back_receivers=H.HELD.tolist(),
                            interpolation="the 8 held-back values are the only ones that leave the discrete angular orders 12 to 16 and -15 to -13 "
                                          "empty; orders -12 to 11 pass, as frozen in activity 31"),
                  readings=dict(level="the truth's wall level", copy_hole=SIZE, two_fit="any enclosed hole, as locked for our curve fits"),
                  ring_limit="a tenth of the scenes, rounded", settings_sha256=dict(original=dict(B.SETTINGS["original"])), cavity_rule=B.RULE,
                  verdict_rule=VERDICT,
                  failure_policy="A fit whose settings hash differs, or that failed, is unusable; a failed nested fit gives NO with the outer map; a failed "
                                 "outer fit gives a failed selection. Only the map named by a signed call is scored, and its hash must match. A check "
                                 "that raises an error is recorded for that row and arm and the others go on. A row with a missing or failed output "
                                 "in either arm of a verifier pair counts against the checked network. In the scene totals a missing output is never "
                                 "counted as an observed outcome. No retry for a scientific failure.",
                  code_sha256={path: B.sha(ROOT/path) for path in CODE}, pinned_sha256={str(p.relative_to(ROOT)): B.sha(p) for p in PINNED})
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"method_lock.json").write_text(json.dumps(record, indent=1)+"\n")
    print(STRATUM, "method lock sha256", B.sha(RUN/"method_lock.json"))


def locked():
    record = json.loads((RUN/"method_lock.json").read_text())
    changed = [p for p, v in record["code_sha256"].items() if B.sha(ROOT/p) != v]+[p for p, v in record["pinned_sha256"].items() if B.sha(ROOT/p) != v]
    if changed or record["stratum"] != STRATUM:
        raise SystemExit(f"The lock is for another stratum, or these files differ from it: {changed}")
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
    """The network on the measured inputs and on the held-out inputs. No held-back receiver is compared with anything here."""
    import numpy as np
    locked()
    _, C, H = configure()
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(C.launch, [("learned", "learned", case, []) for case in files()]))
    (RUN/"maps/launch.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"network, measured inputs: {len(records)} runs, {sum(r['returncode'] == 0 for r in records)} returned 0")
    folder = RUN/"verifier/held_out_inputs/fresh"
    folder.mkdir(parents=True, exist_ok=True)
    for case in files():                                             # the 24 fit samples as measured, the 8 others interpolated; nothing is compared
        fields, _ = H.read("fresh", case)
        fields["scattered"] = H.interpolate(fields["scattered"], fields["receivers_m"]).astype(fields["scattered"].dtype)
        np.savez(folder/f"{case}.npz", **fields)
    H.held_out_maps(workers)


def network_outputs():
    """Hashes of both sets of network maps and of the held-out inputs (None if missing)."""
    return {case: dict(measured_inputs=digest(RUN/"maps/learned"/f"{case}.npz"), held_out_input=digest(RUN/"verifier/held_out_inputs/fresh"/f"{case}.npz"),
                       held_out_inputs_map=digest(RUN/"verifier/maps_held_out/fresh"/f"{case}.npz")) for case in files()}


def core_files():
    """The frozen files outside the pair: for the zeros those of the two-fit pipeline, for the transfer stratum the release and the lock."""
    if TWO_FIT:
        return custodian().frozen_files()
    return {name: digest(RUN/name) for name in ("release_manifest.json", "method_lock.json", "endpoint_freeze.json")}


def endpoints():
    """Hashes of every fit and every network map, to be pushed before the check or any held-back comparison."""
    locked()
    if TWO_FIT:
        B.endpoints()
        record = json.loads((RUN/"endpoint_freeze.json").read_text())
    else:
        record = dict(schema="checked-network-endpoint-freeze/1", method_lock_sha256=B.sha(RUN/"method_lock.json"),
                      release_manifest_sha256=B.sha(RUN/"release_manifest.json"), held_back_compared=False)
    record["network"] = network_outputs()
    (RUN/"endpoint_freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    missing = sum(v is None for entry in record["network"].values() for v in entry.values())
    print(f"network outputs: {3*len(record['network'])} entries, {missing} missing\nsha256 {B.sha(RUN/'endpoint_freeze.json')}")


def check():
    """Both arms on every row. An error in one check is recorded for that row and arm, and the others go on. No truth is read."""
    import numpy as np
    _, _, H = configure()                                            # this also puts the pixel forward on the import path
    from classical_geometry import NativeOperator
    calls, errors = {}, {}
    for case in files():
        fields, _ = H.read("fresh", case)                            # a changed released input stops the run here
        measured, operator, unavailable = fields["scattered"].astype(complex), None, None
        try:                                                         # after the endpoint freeze: how far the 8 interpolated values are from the measured ones
            with np.load(io.BytesIO((RUN/"verifier/held_out_inputs/fresh"/f"{case}.npz").read_bytes()), allow_pickle=False) as z:
                given = z["scattered"].astype(complex)
            errors[case] = float(np.linalg.norm(given[H.HELD]-measured[H.HELD])/np.linalg.norm(measured[H.HELD]))
        except Exception as error:                                   # an absent or unreadable derived input: this row's held-out check fails, the rest goes on
            errors[case], unavailable = None, f"the held-out input is unavailable: {type(error).__name__}: {error}"
        candidates = dict(replay=(RUN/"maps/learned"/f"{case}.npz", np.arange(32)), held_out=(RUN/"verifier/maps_held_out/fresh"/f"{case}.npz", H.HELD))
        for arm in arms().values():
            (path, rows), key = candidates[arm], f"{arm}/fresh/{case}"
            try:
                if INJECT == key:
                    raise RuntimeError("injected failure, rehearsal only")
                if arm == "held_out" and unavailable:
                    raise RuntimeError(unavailable)
                operator = operator or NativeOperator(fields)
                with np.load(path, allow_pickle=False) as z:
                    image = np.asarray(z["relative_permittivity"], float)
                call, selected = H.decide(image, operator, measured, rows)
                folder = RUN/"verifier/selected"/arm/"fresh"
                folder.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(folder/f"{case}.npz", relative_permittivity=selected, network_map=image)
                calls[key] = call
            except Exception as error:
                calls[key] = dict(failed=True, error=f"{type(error).__name__}: {error}")
    (RUN/"verifier/calls.json").write_text(json.dumps(dict(schema="learned-hole-check/2", absolute=H.ABSOLUTE, relative=H.RELATIVE, ring_pixels=H.RING,
                                                           calls=calls), indent=1)+"\n")
    (RUN/"verifier/interpolation_error.json").write_text(json.dumps(dict(note="computed after the endpoint freeze was on origin", rows=errors), indent=1)+"\n")
    failed = sorted(k for k, v in calls.items() if v.get("failed"))
    for arm in arms().values():
        mine = [v for k, v in calls.items() if k.startswith(arm+"/") and not v.get("failed")]
        print(arm, "rows checked", len(mine), "with a proposed hole", sum(v["holes"] > 0 for v in mine), "called cavity", sum(v["cavity"] for v in mine))
    print("failed checks:", failed)
    return failed


def verifier_outputs():
    out = dict(calls=digest(RUN/"verifier/calls.json"), interpolation_error=digest(RUN/"verifier/interpolation_error.json"))
    for arm in arms().values():
        for case in files():
            out[f"{arm}/{case}"] = digest(RUN/"verifier/selected"/arm/"fresh"/f"{case}.npz")
    return out


def call():
    """The two-fit calls and the hole check of both arms, only after the endpoint freeze is on origin. No truth is read."""
    locked()
    commit = None if REHEARSAL else pushed("endpoint_freeze.json")
    if json.loads((RUN/"endpoint_freeze.json").read_text())["network"] != network_outputs():
        raise SystemExit("A network map or a held-out input differs from the endpoint freeze.")
    if TWO_FIT:
        B.call()                                                     # calls_original.json and method_receipts.json
    failed = check()
    (RUN/"verifier_receipts.json").write_text(json.dumps(dict(schema="checked-network-receipts/2", endpoint_freeze_commit=commit,
                                                              endpoint_freeze_sha256=B.sha(RUN/"endpoint_freeze.json"), failed_checks=failed,
                                                              outputs=verifier_outputs()), indent=1)+"\n")
    print("verifier receipts sha256", B.sha(RUN/"verifier_receipts.json"))


def custodian():
    from experiments.validate_ring_schedule import validation as V
    V.RUN, V.SCHEDULES, V.FIRST_ID = RUN, ("original",), FIRST_ID
    V.START = 158 if REHEARSAL else OPENED+1 if STRATUM == "zeros" else 0        # recorded in the sealed rule; the scenes come from cohort()
    V.PROVENANCE = (f"activity 32 blind cohort, {STRATUM} stratum, on the native SingleTX-EISP MNIST acquisition: a released scene or a "
                    "manufactured filled copy; identity sealed")
    return V


def cohort(V, archive):
    """The scenes of this stratum, by its fixed rule, and those of the same digits that do not pass."""
    import numpy as np
    truths, labels = archive["data"]["epsilon_gt"], np.asarray(archive["params"]["label"])
    if REHEARSAL:
        return V.P.next_rings(truths, labels, start=158, count=2)
    if STRATUM == "zeros":
        return V.P.next_rings(truths, labels, start=OPENED+1, count=EXPECTED["zeros"][0])
    chosen, passed = [], []
    for index in range(len(labels)):
        if int(labels[index]) in EXPECTED["transfer"]:
            (chosen if V.RR.ring(np.asarray(truths[index], float)) else passed).append(index)
    return chosen, passed


def build(sealed):
    """Draw and seal the cohort. The noise seed and scale stay in the sealed file: an input says only its noise level."""
    import numpy as np
    V = custodian()
    locked()
    archive = V.RR.load_archive()
    chosen, passed = cohort(V, archive)
    labels = np.asarray(archive["params"]["label"])
    counts = {digit: sum(int(labels[i]) == digit for i in chosen) for digit in EXPECTED[STRATUM]}
    del archive
    if not REHEARSAL and (counts != EXPECTED[STRATUM] or (STRATUM == "zeros" and min(chosen) <= OPENED)):
        raise SystemExit(f"The cohort is not the expected fresh scenes: {counts}. Nothing is released.")
    draw, write, pick, label, offset = V.N.noisy, np.savez, V.P.next_rings, V.RR.LABEL, secrets.randbelow(2**31)

    def sealed_noise(block, index, level):                 # the seed is not derivable from the file name
        return draw(block, offset+int(index), level)

    def redacted(file, **fields):                          # the input keeps the level only; seed and scale would pair the files
        level = json.loads(fields["noise"])["level"]
        fields["noise"] = json.dumps(dict(kind="none" if level == 0 else "additive complex Gaussian", level=level,
                                          note="the seed and the scale are sealed with the cohort"))
        return write(file, **fields)
    V.N.noisy, np.savez, V.P.next_rings, V.SCENES = sealed_noise, redacted, (lambda *a, **k: (chosen, passed)), len(chosen)
    V.RR.LABEL = label if STRATUM == "zeros" or REHEARSAL else "6 and 9"
    try:
        V.build(sealed)
    finally:
        V.N.noisy, np.savez, V.P.next_rings, V.RR.LABEL = draw, write, pick, label
    manifest = json.loads((RUN/"release_manifest.json").read_text())
    if not TWO_FIT:                                         # the transfer stratum has no fit: drop the inherited fit schedules and topologies
        manifest.pop("schedules", None), manifest.pop("topologies", None)
    manifest.update(stratum=STRATUM, selection=STRATA[STRATUM]["selection"], fresh=not REHEARSAL, method_lock_sha256=B.sha(RUN/"method_lock.json"),
                    noise_details="sealed: each input states its noise level only",
                    arms=["network", "network_interpolated", *arms(), *(["two_fit"] if TWO_FIT else [])],
                    layout="maps/learned/<ID>.npz, verifier/maps_held_out/fresh/<ID>.npz, verifier/selected/<arm>/fresh/<ID>.npz"
                           + (", cases/original/<ID>/<topology>/" if TWO_FIT else ""))
    (RUN/"release_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    for case, entry in manifest["files"].items():
        with np.load(ROOT/entry["file"], allow_pickle=False) as z:
            if set(json.loads(z["noise"].item())) != {"kind", "level", "note"}:
                raise SystemExit(f"{case}: the noise field is not redacted.")
    print(f"{len(chosen)} scenes by the stratum's rule: checked; noise fields redacted: checked\nmanifest sha256", B.sha(RUN/"release_manifest.json"))


def freeze():
    """List every blind output with its hash. No truth is read."""
    locked()
    if TWO_FIT:
        custodian().freeze()
        record = json.loads((RUN/"freeze.json").read_text())
    else:
        release = json.loads((RUN/"release_manifest.json").read_text())
        record = dict(schema="checked-network-freeze/1", cohort_source_sha256=release["cohort_source_sha256"], truth_read=False, files=core_files(),
                      problems=["a released input has changed"] if any(B.sha(ROOT/f["file"]) != f["sha256"] for f in release["files"].values()) else [])
    record.update(network=network_outputs(), verifier=verifier_outputs(), verifier_receipts_sha256=digest(RUN/"verifier_receipts.json"))
    if record["network"] != json.loads((RUN/"endpoint_freeze.json").read_text())["network"]:
        record["problems"].append("a network map or held-out input differs from the endpoint freeze")
    receipts = json.loads((RUN/"verifier_receipts.json").read_text()) if record["verifier_receipts_sha256"] else None
    if receipts is None or receipts["outputs"] != record["verifier"]:
        record["problems"].append("the verifier outputs are missing or differ from their receipts")
    record["failed_checks"] = receipts["failed_checks"] if receipts else None
    record["missing_outputs"] = sorted(k for k, v in record["verifier"].items() if v is None)+sorted(
        f"{case}/{k}" for case, entry in record["network"].items() for k, v in entry.items() if v is None)
    (RUN/"freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"{len(record['problems'])} problems; failed checks {len(record['failed_checks'] or [])}; missing outputs {len(record['missing_outputs'])}"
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
    if (core_files() != record["files"] or network_outputs() != record["network"] or verifier_outputs() != record["verifier"]
            or digest(RUN/"verifier_receipts.json") != record["verifier_receipts_sha256"]
            or any(B.sha(ROOT/f["file"]) != f["sha256"] for f in release["files"].values())):
        raise SystemExit("A frozen file or a released input has changed since the freeze. Scoring stops.")
    target = RUN/"cohort_source.json"
    if not target.exists():
        shutil.copyfile(sealed, target)
    if B.sha(target) != record["cohort_source_sha256"]:
        raise ValueError("The cohort file is not the sealed one.")
    rows_in = S.observations()
    scenes = sorted({r["scene"] for r in rows_in.values()})
    truths, grid_x, grid_y = S.truth_of(scenes)
    labels = np.asarray(V.RR.load_archive()["params"]["label"])
    digit = {s: int(labels[s]) for s in scenes}
    checks = json.loads((RUN/"verifier/calls.json").read_text())["calls"]
    signed = {c: v["primary"] for c, v in json.loads((RUN/"calls_original.json").read_text())["calls"].items()} if TWO_FIT else {}
    table = []

    def image(path):
        with np.load(path, allow_pickle=False) as z:
            return np.asarray(z["relative_permittivity"], float)

    def shows(seen, is_ring, size):
        return seen["shows_hole"] if is_ring else (seen["holes"] if size == "any" else seen["ring_sized_holes"]) > 0

    for case, o in rows_in.items():
        is_ring, truth = o["object"] == "ring", truths[o["scene"]]
        base = dict(case=case, scene=o["scene"], digit=digit[o["scene"]], object=o["object"], noise_level=o["noise_level"])
        for method, path in (("network", RUN/"maps/learned"/f"{case}.npz"), ("network_interpolated", RUN/"verifier/maps_held_out/fresh"/f"{case}.npz")):
            seen = C.read_map(image(path), is_ring, truth, grid_x, grid_y)["truth_level"] if path.is_file() else None
            for reading, size in SIZE.items():
                says = seen is not None and shows(seen, is_ring, size)
                table.append(dict(**base, method=method, reading=reading, missing_output=seen is None, ring_found=bool(is_ring and says),
                                  copy_hole=bool((not is_ring) and says)))
        for method, arm in arms().items():
            path, check_ = RUN/"verifier/selected"/arm/"fresh"/f"{case}.npz", checks.get(f"{arm}/fresh/{case}")
            usable = path.is_file() and check_ is not None and not check_.get("failed")
            seen = C.read_map(image(path), is_ring, truth, grid_x, grid_y)["truth_level"] if usable else None
            for reading, size in SIZE.items():
                row = dict(**base, method=method, reading=reading, missing_output=seen is None)
                if seen is None:
                    table.append(dict(row, ring_found=False, copy_hole=False, reason=(check_ or {}).get("error", "no output")))
                    continue
                says = shows(seen, is_ring, size)
                table.append(dict(row, call=check_["cavity"], ring_found=bool(is_ring and check_["cavity"] and says),
                                  copy_hole=bool((not is_ring) and (check_["cavity"] or says)), proposed_holes=check_["holes"],
                                  misfit_with_hole=check_.get("misfit_with_hole"), misfit_filled=check_.get("misfit_filled"), gain=check_.get("gain"),
                                  margin_absolute_gain=(check_.get("margins") or {}).get("absolute_gain"),
                                  margin_relative_gain=(check_.get("margins") or {}).get("relative_gain"), reason=check_["reason"]))
        if TWO_FIT:                                                   # the free two-fit rule: the signed selection, any enclosed hole
            call_ = signed[case]
            row = dict(**base, method="two_fit", call=bool(call_["cavity"]), selection_status=call_["selection_status"], reason=call_["reason"],
                       **{f"margin_{k}": v for k, v in (call_.get("margins") or {}).items()})
            if call_["selection_status"] != "selected":
                table += [dict(row, reading=r, missing_output=False, failed_selection=True, ring_found=False, copy_hole=False) for r in SIZE]
            else:
                path = RUN/"cases/original"/case/call_["selected_topology"]/"prediction.npz"
                if digest(path) != call_["selected_map_sha256"]:
                    raise SystemExit(f"two_fit {case}: the selected map is not the one the call signed. Scoring stops.")
                seen = C.read_map(image(path), is_ring, truth, grid_x, grid_y)["truth_level"]
                says = shows(seen, is_ring, "any")
                table += [dict(row, reading=r, missing_output=False, ring_found=bool(is_ring and call_["cavity"] and says),
                               copy_hole=bool((not is_ring) and (call_["cavity"] or says))) for r in SIZE]
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in table for k in r)))
        writer.writeheader()
        writer.writerows(table)

    def rows_of(method, reading, keep=None):
        return {(r["scene"], r["object"], r["noise_level"] > 0): r for r in table
                if (r["method"], r["reading"]) == (method, reading) and (keep is None or r["digit"] == keep)}

    def unusable(row):
        return bool(row["missing_output"] or row.get("failed_selection"))

    def counted(method, reading, keep=None):
        """Observed outcomes on the rows that have one; rows without an output are counted apart and are never an outcome."""
        mine, out = rows_of(method, reading, keep), {}
        for tag, noisy in (("clean", False), ("noisy", True)):
            rings = {s: r for (s, kind, n), r in mine.items() if kind == "ring" and n == noisy}
            copies = {s: r for (s, kind, n), r in mine.items() if kind == "copy" and n == noisy}
            whole = [s for s in rings if not unusable(rings[s]) and not unusable(copies[s])]
            out[tag] = dict(rings_evaluable=sum(not unusable(r) for r in rings.values()), rings_found=sum(r["ring_found"] for r in rings.values() if not unusable(r)),
                            copies_evaluable=sum(not unusable(r) for r in copies.values()), copy_holes=sum(r["copy_hole"] for r in copies.values() if not unusable(r)),
                            scenes_evaluable=len(whole), scenes_succeeding=sum(rings[s]["ring_found"] and not copies[s]["copy_hole"] for s in whole),
                            scenes_without_an_output=len(rings)-len(whole))
        return out

    def success(method, reading, favour):
        """Per condition and scene, for pairing: a scene without an output counts as a success for a comparator and a failure for the checked network."""
        mine, out = rows_of(method, reading), {}
        for tag, noisy in (("clean", False), ("noisy", True)):
            out[tag] = {}
            for (s, kind, n), ring in mine.items():
                if kind == "ring" and n == noisy:
                    copy = mine[(s, "copy", n)]
                    out[tag][s] = favour if unusable(ring) or unusable(copy) else bool(ring["ring_found"] and not copy["copy_hole"])
        return out

    def verifier_test(pair, reading, baseline="network", keep=None):
        """The scene scores, the exact test and the ring limit for one checked arm against one baseline."""
        alone, checked = rows_of(baseline, reading, keep), rows_of(pair, reading, keep)
        scores, rings, removed, added, gone_rows = {}, {}, [], [], 0
        for key, a in alone.items():
            scene, kind, noisy = key
            c, tag = checked[key], "noisy" if key[2] else "clean"
            gone = a["missing_output"] or c["missing_output"]         # counts against the checked network
            gone_rows += int(gone)
            if kind == "copy":
                before, after = (False, True) if gone else (a["copy_hole"], c["copy_hole"])
                scores[scene] = scores.get(scene, 0)+int(before)-int(after)
                (removed if before and not after else added if after and not before else []).append([scene, tag])
            else:
                before, after = (True, False) if gone else (a["ring_found"], c["ring_found"])
                rings.setdefault(tag, dict(baseline=0, checked=0, lost=[], gained=[]))
                rings[tag]["baseline"] += int(before)
                rings[tag]["checked"] += int(after)
                if before != after:
                    rings[tag]["lost" if before else "gained"].append(scene)
        values, limit = list(scores.values()), round(len(scores)/10)
        p = sign_flip(values)
        within = {tag: r["baseline"]-r["checked"] <= limit for tag, r in rings.items()}
        row = 1 if sum(values) <= 0 else 2 if p > .05 else 3 if not all(within.values()) else 4
        text = {1: "no reduction of false holes", 2: "an observed reduction of false holes, without exact evidence",
                3: "fewer false holes, at the cost of rings beyond the limit", 4: "the check reduces false holes without losing rings beyond the limit"}[row]
        return dict(baseline=baseline, scenes=len(scores), scene_scores={str(k): v for k, v in sorted(scores.items())},
                    score_counts={str(v): values.count(v) for v in sorted(set(values))}, sum_of_scores=sum(values), exact_two_sided_sign_flip_p=p,
                    copy_holes_removed=sorted(removed), copy_holes_added=sorted(added), rows_without_an_output_counted_against_the_check=gone_rows,
                    rings=rings, ring_limit=limit, ring_limit_holds=within, verdict_row=row, verdict=text)

    def paired(first, second, reading):
        a, b, out = success(first, reading, False), success(second, reading, True), {}
        for tag in ("clean", "noisy"):
            gains = sorted(s for s, ok in a[tag].items() if ok and not b[tag][s])
            losses = sorted(s for s, ok in a[tag].items() if not ok and b[tag][s])
            out[tag] = dict(gains=len(gains), losses=len(losses), gain_scenes=gains, loss_scenes=losses, exact_two_sided_p=sign_test(len(gains), len(losses)))
        return out

    methods = ("network", "network_interpolated", *arms(), *(("two_fit",) if TWO_FIT else ()))
    summary = dict(schema="checked-network-blind-score/2", stratum=STRATUM, scenes=len(scenes), scenes_per_digit={str(d): list(digit.values()).count(d) for d in sorted(set(digit.values()))},
                   freeze_commit=V.RR.git("log", "-1", "--format=%H", "--", str((RUN/"freeze.json").relative_to(ROOT))).stdout.strip(),
                   primary=verifier_test("checked_held_out", "primary"),
                   verifier_only=dict(note="the same interpolated-input network maps before and after the check: it isolates the check from the changed input",
                                      primary_reading=verifier_test("checked_held_out", "primary", baseline="network_interpolated"),
                                      strict_reading=verifier_test("checked_held_out", "strict", baseline="network_interpolated")),
                   sensitivity=dict(strict_reading=verifier_test("checked_held_out", "strict"),
                                    **(dict(replay_arm=verifier_test("checked_replay", "primary"), replay_arm_strict_reading=verifier_test("checked_replay", "strict"))
                                       if "checked_replay" in arms() else {})),
                   by_digit={str(d): dict(against_network=verifier_test("checked_held_out", "primary", keep=d),
                                          verifier_only=verifier_test("checked_held_out", "primary", baseline="network_interpolated", keep=d))
                             for d in sorted(set(digit.values()))} if len(set(digit.values())) > 1 else {},
                   methods={m: {reading: counted(m, reading) for reading in SIZE} for m in methods},
                   scenes_succeeding_paired={f"checked_held_out_against_{other}": {r: paired("checked_held_out", other, r) for r in SIZE}
                                             for other in methods if other not in arms()},
                   interpolation_error=json.loads((RUN/"verifier/interpolation_error.json").read_text())["rows"], verdict_rule=VERDICT)
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")

    def short(v):
        return dict(sum=v["sum_of_scores"], p=v["exact_two_sided_sign_flip_p"], counts=v["score_counts"], ring_limit_holds=v["ring_limit_holds"], row=v["verdict_row"])
    brief = dict(stratum=STRATUM, primary=short(summary["primary"]) | dict(verdict=summary["primary"]["verdict"]),
                 verifier_only=short(summary["verifier_only"]["primary_reading"]), sensitivity={k: short(v) for k, v in summary["sensitivity"].items()},
                 by_digit={d: {k: short(v) for k, v in e.items()} for d, e in summary["by_digit"].items()},
                 methods={m: {t: {k: e["primary"][t][k] for k in ("rings_found", "copy_holes", "scenes_succeeding", "scenes_without_an_output")}
                              for t in ("clean", "noisy")} for m, e in summary["methods"].items()})
    print(json.dumps(brief, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stratum", required=True, choices=STRATA)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("lock", "fit-original", "endpoints", "call", "freeze"):
        commands.add_parser(name)
    commands.add_parser("network").add_argument("--workers", type=int, default=2)
    commands.add_parser("build").add_argument("--sealed", required=True, type=Path)
    last = commands.add_parser("score")
    last.add_argument("--freeze-sha256", required=True)
    last.add_argument("--sealed", required=True, type=Path)
    args = parser.parse_args()
    select(args.stratum)
    if args.command == "fit-original":
        if not TWO_FIT:
            raise SystemExit("The transfer stratum has no fit.")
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
