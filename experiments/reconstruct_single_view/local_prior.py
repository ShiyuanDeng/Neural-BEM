"""Run the frozen TX0 selector or one activity 10 correction suite on a neutral observation."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter
import traceback

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"
    solvers = str(Path(__file__).resolve().parents[2] / "solvers")
    sys.path.insert(0, solvers)
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, (solvers, os.environ.get("PYTHONPATH"))))

import numpy as np
from bem_inverse.io import write
from experiments.single_view_development_baselines import portable_april
from . import correct_prior as old
from . import prior_constituents as pc
from . import prior_correction as physics

ARMS = ("local_projected", "local_raw", "april_local", "april_gain_local")
REFERENCE = "319babd71d90cdcf218fec8d8a87ba9bfb8e110d"
PRIOR_ROOT = pc.ROOT / "results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits"
METHOD_SHA = "5cd5a4d4b6c233932d31e7da2b8a324c65bc69836cf37991ba5e946e7be13d77"
PORTABLE_SHA = "682cefe521fbc89035f542d39884e91f2952949513287dc4644b104bade0c88a"
FREEZES = {
    ("original16", "clean"): "11f4c2fc67a5b9916394df20432ca18a570193d652a536c84e396bd7cda51beb",
    ("original16", "noise05"): "ce6e70da94a4d6246800e9d5957f0dce5815e5a5e280a5c5740654b45d501043",
    ("fresh24", "clean"): "4e2ad8fb76666ef211625ce92389cbb0adf1a33365f71a184bd6db2c642533c9",
    ("fresh24", "noise05"): "cd21d595e6987fcbf1f4773840b21e773af4a6da7c78d33031ef4f75c82d6a45",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=pc.ROOT)


def needed(arm):
    if arm == "selector":
        return ("selector",)
    if arm in ("april_local", "april_gain_local"):
        return ("april_clipped",)
    return ("april_clipped", "bem", "scalar")


def settings_for_arm(arm, commit=None):
    if arm not in (*ARMS, "selector"):
        raise ValueError(f"Unknown arm {arm}")
    commit = commit or git("rev-parse", "HEAD").decode().strip()
    method = json.loads(pc.checked(PRIOR_ROOT / "method.json", METHOD_SHA))
    if method["method_reference_commit"] != REFERENCE or old.get_method(REFERENCE, physics) != method["settings"]:
        raise ValueError("Working activity 09 method differs from its pre-run settings.")
    pc.checked(portable_april.__file__, PORTABLE_SHA)
    paths = [Path(__file__), Path(portable_april.__file__)]
    settings = physics.SETTINGS
    if arm in ARMS:
        from . import local_correction
        if tuple(local_correction.ARMS) != ARMS:
            raise ValueError("Activity 10 numerical arms differ from the CLI.")
        paths.append(Path(local_correction.__file__))
        settings = local_correction.SETTINGS
    sources = {}
    for path in paths:
        rel = str(path.resolve().relative_to(pc.ROOT))
        sources[rel] = pc.digest(pc.checked(path, pc.digest(git("show", f"{commit}:{rel}"))))
    return dict(arm=arm, material_bounds=[1., 1.5], numerical_settings=settings, source_sha256=sources,
                prior_method_commit=REFERENCE, prior_method_manifest_sha256=METHOD_SHA,
                prior_settings_by_arm_sha256={a: method["settings_by_arm_sha256"][a] for a in needed(arm)},
                constituent_pins=method["settings"]["constituent_pins"], environment=method["settings"]["environment"])


def read_freeze(pin, case):
    path, expected = Path(pin[0]).resolve(), pin[1]
    key = (path.parent.parent.name, path.parent.name)
    if FREEZES.get(key) != expected or path != PRIOR_ROOT.joinpath(*key, "frozen.json"):
        raise ValueError("Expected the exact published activity 09 cohort freeze path and SHA-256.")
    manifest = json.loads(pc.checked(path, expected))
    if (manifest["schema"] != "singletx-prior-correction-freeze/1" or manifest["run_root"] != "."
            or (manifest["cohort"], manifest["condition"]) != key or case not in manifest["cases"]
            or manifest["method_reference_commit"] != REFERENCE or manifest["method_manifest_sha256"] != METHOD_SHA):
        raise ValueError("Activity 09 freeze disagrees with the cohort, case or reference method.")
    return manifest


def cached_prior(pin, manifest, case, arm, input_sha, settings_sha):
    rows = [r for r in manifest["endpoints"] if r["case_id"] == case and r["arm"] == arm]
    if len(rows) != 1:
        raise ValueError(f"Missing or ambiguous activity 09 endpoint {case}/{arm}.")
    row = rows[0]
    if (row["input_sha256"] != input_sha or row["settings_sha256"] != settings_sha
            or not row["prediction_available"] or row["status"] != "complete"):
        raise ValueError(f"Failed or mismatched activity 09 endpoint {case}/{arm}.")
    path = Path(pin[0]).resolve()
    prefix = f"{case}/{arm}/"
    result_file, prediction_file = (path.parent / prefix / name for name in ("result.json", "prediction.npz"))
    result_sha = row["files"][prefix + "result.json"]
    prediction_sha = row["files"][prefix + "prediction.npz"]
    rec = json.loads(pc.checked(result_file, result_sha))
    if (any(row[key] != rec[key] for key in ("case_id", "arm", "source_commit", "input_sha256", "settings_sha256", "status"))
            or rec["method"] != "prior_correction_" + arm or old.settings_digest(rec["settings"]) != settings_sha
            or rec["prediction_sha256"] != prediction_sha or rec["costs"]["total_seconds"] != rec["wall_seconds"]):
        raise ValueError(f"Activity 09 receipt disagrees with freeze for {arm}.")
    with np.load(BytesIO(pc.checked(prediction_file, prediction_sha)), allow_pickle=False) as z:
        labels = dict(schema="singletx-reconstruction/1", case_id=case, method=rec["method"],
                      method_commit=rec["source_commit"], wall_seconds=rec["wall_seconds"])
        image = z["relative_permittivity"]
        if (any(z[k].item() != v for k, v in labels.items())
                or json.loads(z["receipts_json"].item()) != rec["reconstruction_receipts"]
                or pc.digest(image.tobytes(order="C")) != rec["map_sha256"]):
            raise ValueError(f"Activity 09 image disagrees with its receipt for {arm}.")
    rec.update(origin="cache", freeze_file=str(path), freeze_sha256=pin[1],
               prediction_file=str(prediction_file), result_file=str(result_file), result_sha256=result_sha)
    return pc.Constituent(image, rec)


def direct_priors(names, path, input_sha, case, obs, root, release, commit, frozen_settings):
    """Generate each constituent once. Materialize independent base receipts for the charged costs."""
    components, priors, failures = {}, {}, {}
    for source in ("april", "bem"):
        if not any(source in old.required(a) for a in names):
            continue
        try:
            if source == "april":
                image, rec = portable_april.predict_observation(path, expected_input_sha256=input_sha, release_dir=release)
                pins = frozen_settings["constituent_pins"]["april"]
                if (rec["case_id"] != case or rec["input_sha256"] != input_sha or rec["portable_runner_sha256"] != PORTABLE_SHA
                        or rec["map_sha256"] != pc.digest(image.tobytes(order="C"))
                        or any(rec[k] != pins[k] for k in ("method_commit", "runner_sha256", "settings_sha256",
                                                            "checkpoint_sha256", "operator_asset_sha256"))):
                    raise ValueError("Direct April differs from its input, image or released asset pins.")
                components[source] = pc.Constituent(image, dict(rec, origin="direct"))
            else:
                components[source] = pc.get_bem(path, input_sha, case, root, None, obs)
        except Exception:
            failures[source + "_constituent"] = traceback.format_exc()
    for arm in names:
        deps = old.required(arm)
        errors = [failures[n + "_constituent"] for n in deps if n not in components]
        if errors:
            failures[arm] = "\n".join(errors)
            continue
        try:
            directory = root / "prior09" / arm
            directory.mkdir(parents=True)
            used = {n: components[n] for n in deps}
            a, b = used.get("april"), used.get("bem")
            image, correction = physics.correct_prior(obs, a.image if a else None, b.image if b else None, arm)
            if arm == "bem":
                image = b.image
            settings = dict(frozen_settings, arm=arm)
            rec = dict(origin="direct", case_id=case, arm=arm, method="prior_correction_" + arm, source_commit=commit,
                       input_sha256=input_sha, settings=settings, settings_sha256=old.settings_digest(settings),
                       constituents=old.portable_components(used, directory))
            old.save_prediction(directory, rec, image, correction, suite=False)
            result = directory / "result.json"
            rec.update(result_file=str(result), result_sha256=pc.digest(result.read_bytes()),
                       prediction_file=str(directory / "prediction.npz"))
            priors[arm] = pc.Constituent(image, rec)
        except Exception:
            failures[arm] = traceback.format_exc()
    return priors, failures


def save(directory, rec, image, correction, priors, suite):
    image = np.asarray(image)
    if image.shape != (64, 64) or image.dtype.kind != "f" or not np.all((1 <= image) & (image <= 1.5)):
        raise ValueError("Invalid native local permittivity image.")
    base = priors[rec["base_arm"]].receipt
    prior = base["costs"]
    selector = rec["arm"] == "selector"
    local_seconds = 0. if selector else correction["wall_seconds"]
    total = prior["total_seconds"] + local_seconds
    if not np.isfinite([prior["total_seconds"], local_seconds, total]).all() or min(prior["total_seconds"], local_seconds) < 0:
        raise ValueError("Invalid prior or local cost.")
    base_work = prior["work"]["correction"]
    local_work = {} if selector else correction["work"]
    combined = {k: base_work.get(k, 0) + local_work.get(k, 0) for k in base_work.keys() | local_work.keys()}
    work = dict(april=prior["work"]["april"], bem=prior["work"]["bem"], base_correction=base_work,
                local=local_work, correction=combined)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    costs = dict(april_seconds=prior["april_seconds"], bem_seconds=prior["bem_seconds"],
                 base_correction_seconds=prior["correction_seconds"], base_total_seconds=prior["total_seconds"],
                 local_seconds=local_seconds, correction_seconds=prior["correction_seconds"] + local_seconds,
                 total_seconds=total, work=work, process_peak_memory_gib=peak, cpu_threads=1, device="cpu", gpu=False,
                 peak_memory_gib=max(peak, prior["peak_memory_gib"]), memory_scope="suite" if suite else "single arm")
    embedded = dict(input_sha256=rec["input_sha256"], settings_sha256=rec["settings_sha256"], work=work,
                    peak_memory_gib=costs["peak_memory_gib"], cpu_threads=1, gpu=False, stop_reason=correction["stop_reason"])
    rec.update(status="complete", correction=correction, costs=costs, wall_seconds=total,
               map_sha256=pc.digest(image.tobytes(order="C")), reconstruction_receipts=embedded)
    temp = directory / "prediction.tmp.npz"
    np.savez_compressed(temp, schema="singletx-reconstruction/1", case_id=rec["case_id"], method=rec["method"],
                        method_commit=rec["source_commit"], relative_permittivity=image, wall_seconds=total,
                        receipts_json=json.dumps(embedded, sort_keys=True, allow_nan=False))
    rec["prediction_sha256"] = pc.digest(temp.read_bytes())
    write(directory / "result.json", rec)
    temp.replace(directory / "prediction.npz")


def run(input_path, output, arm="selector", *, input_sha256=None, release_dir=None, prior_freeze=None):
    if arm not in (*ARMS, "selector", "suite"):
        raise ValueError(f"Unknown arm {arm}")
    if release_dir is not None and prior_freeze is not None:
        raise ValueError("A release directory requires direct prediction of all constituents.")
    path, output = Path(input_path).resolve(), Path(output).resolve()
    suite = arm == "suite"
    arms = ARMS if suite else (arm,)
    start = perf_counter()
    output.mkdir(parents=True, exist_ok=False)
    dirs = {a: output / a if suite else output for a in arms}
    if suite:
        for d in dirs.values():
            d.mkdir()
    receipts = {a: dict(case_id=path.stem, input_sha256=input_sha256, arm=a, method="local_prior_" + a,
                        input_file=str(path), base_arm=needed(a)[-1], priors={},
                        release_directory_override=str(Path(release_dir).resolve()) if release_dir else None,
                        prior_freeze=str(Path(prior_freeze[0]).resolve()) if prior_freeze else None,
                        prior_freeze_sha256=prior_freeze[1] if prior_freeze else None) for a in arms}
    errors = {}
    try:
        commit = git("rev-parse", "HEAD").decode().strip()
        input_sha = input_sha256 if input_sha256 is not None else pc.digest(path.read_bytes())
        for rec in receipts.values():
            rec.update(source_commit=commit, input_sha256=input_sha)
        case, obs = old.read_input(path, input_sha)
        for a, rec in receipts.items():
            rec.update(case_id=case)
            settings = settings_for_arm(a, commit)
            rec.update(settings=settings, settings_sha256=old.settings_digest(settings))
        names = tuple(dict.fromkeys(n for a in arms for n in needed(a)))
        if prior_freeze:
            manifest = read_freeze(prior_freeze, case)
            priors, failures = {}, {}
            for name in names:
                try:
                    expected = next(r["settings"]["prior_settings_by_arm_sha256"][name] for r in receipts.values()
                                    if name in r["settings"]["prior_settings_by_arm_sha256"])
                    priors[name] = cached_prior(prior_freeze, manifest, case, name, input_sha, expected)
                except Exception:
                    failures[name] = traceback.format_exc()
        else:
            method = json.loads(pc.checked(PRIOR_ROOT / "method.json", METHOD_SHA))
            priors, failures = direct_priors(names, path, input_sha, case, obs, output / "_constituents",
                                             release_dir, commit, method["settings"])
        for a, rec in receipts.items():
            for n in needed(a):
                if n not in priors:
                    errors[a] = failures[n]
                    continue
                r = priors[n].receipt
                fields = ("origin", "method", "source_commit", "input_sha256", "settings_sha256", "map_sha256",
                          "result_file", "result_sha256", "prediction_file", "prediction_sha256", "freeze_file",
                          "freeze_sha256", "constituents", "costs")
                rec["priors"][n] = {k: r[k] for k in fields if k in r}
        if arm != "selector":
            from . import local_correction
        def local_args(a):
            return [priors[n].image if n in needed(a) else None for n in ("april_clipped", "bem", "scalar")]
        scalar = priors.get("scalar")
        inherited = scalar.receipt["correction"] if scalar else None
        shared = {}
        if suite and not errors:
            shared = local_correction.correct_local_suite(obs, *local_args("local_projected"), scalar_receipt=inherited)
            if set(shared) != set(arms):
                raise ValueError("Numerical suite returned a different set of arms.")
        for a, rec in receipts.items():
            if a in errors:
                continue
            try:
                if a == "selector":
                    prior = priors["selector"]
                    image, detail = prior.image, prior.receipt["correction"]
                elif a in shared:
                    image, detail = shared[a]
                else:
                    scalar_rec = inherited if "scalar" in needed(a) else None
                    image, detail = local_correction.correct_local(obs, *local_args(a), a, scalar_receipt=scalar_rec)
                save(dirs[a], rec, image, detail, priors, suite)
            except Exception:
                errors[a] = traceback.format_exc()
    except Exception:
        error = traceback.format_exc()
        errors.update({a: error for a in arms if not (dirs[a] / "prediction.npz").exists()})
    for a, error in errors.items():
        receipts[a].update(status="failed", error=error)
        write(dirs[a] / "result.json", receipts[a])
    if suite:
        write(output / "suite.json", dict(case_id=receipts[arms[0]]["case_id"], arms=list(arms), failed_arms=list(errors),
                                          elapsed_seconds=perf_counter() - start,
                                          process_peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20))
    if errors:
        raise RuntimeError(f"Failed arm(s) {', '.join(errors)}. See result.json.\n{next(iter(errors.values()))}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--input-sha256")
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--arm", choices=("selector", *ARMS, "suite"), default="selector")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--release-dir", type=Path)
    group.add_argument("--prior-freeze", type=Path)
    p.add_argument("--prior-freeze-sha256")
    args = p.parse_args()
    if (args.prior_freeze is None) != (args.prior_freeze_sha256 is None):
        p.error("Supply --prior-freeze and --prior-freeze-sha256 together.")
    pin = (args.prior_freeze, args.prior_freeze_sha256) if args.prior_freeze else None
    run(args.input, args.output, args.arm, input_sha256=args.input_sha256, release_dir=args.release_dir, prior_freeze=pin)


if __name__ == "__main__":
    main()
