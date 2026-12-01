"""Run every fit of one arm on the open observations, four at a time, one thread each. One run per fit."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"results/multiple_interfaces/2026-12-01_revise_the_ring_schedule"
A15 = ROOT/"results/multiple_interfaces/2026-12-01_diagnose_ring_recovery"
A16 = ROOT/"results/multiple_interfaces/2026-12-01_replicate_ring_recovery"
HYPOTHESIS = dict(outer_only="outer_only", outer_plus_nested="nested")


def observations(noise_level=0.):
    """The open observations: name -> scene, object, input file, and the folder of its saved baseline fits."""
    found = {}
    if noise_level == 0.:
        for name, kind in (("r1401", "ring"), ("f1501", "copy")):
            found[name] = dict(scene=3, object=kind, noise_level=0., input=A15/"inputs"/f"{name}.npz", baseline=A15/"cases"/name)
    cohort = json.loads((A16/"cohort_source.json").read_text())
    for name, o in sorted(cohort["observations"].items()):
        if o["noise_level"] == noise_level:
            found[name] = dict(scene=o["scene"], object=o["object"], noise_level=noise_level, input=A16/"inputs"/f"{name}.npz",
                               baseline=A16/"cases"/name)
    return found


def topologies(arm):
    """The fits an arm needs. A change of the inner start alone leaves the outer-only fit as it was."""
    from experiments.revise_ring_schedule.schedule_fit import ORIGINAL, schedule
    changed = {k for k, v in schedule(arm).items() if v != ORIGINAL[k]}
    return ("outer_plus_nested",) if changed <= {"inner_fraction"} else ("outer_only", "outer_plus_nested")


def fit_folder(arm, name, topology, observation):
    """Where a fit of this arm lives; an unchanged fit is the saved baseline one."""
    if arm == "original" or topology not in topologies(arm):
        return observation["baseline"]/topology
    return RUN/"arms"/arm/name/topology


def launch(job):
    arm, name, topology, observation = job
    output = RUN/"arms"/arm/name/topology
    if output.exists():
        return dict(arm=arm, observation=name, topology=topology, returncode=None, note="exists; not rerun")
    output.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(observation["input"].read_bytes()).hexdigest()
    command = [sys.executable, "-B", "-m", "experiments.revise_ring_schedule.schedule_fit", "--schedule", arm, "--input", str(observation["input"]),
               "--input-sha256", digest, "--hypothesis", HYPOTHESIS[topology], "--output", str(output)]
    env = dict(os.environ, PYTHONPATH="solvers:.", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", BLIS_NUM_THREADS="1")
    done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    return dict(arm=arm, observation=name, topology=topology, returncode=done.returncode, stderr=done.stderr[-2000:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", required=True)
    parser.add_argument("--noise-level", type=float, default=0.)
    args = parser.parse_args()
    jobs = [(args.arm, name, topology, o) for name, o in observations(args.noise_level).items() for topology in topologies(args.arm)]
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with ThreadPoolExecutor(4) as pool:
        records = list(pool.map(launch, jobs))
    log = RUN/"arms"/args.arm/f"launch_noise{round(100*args.noise_level):02d}.json"
    log.write_text(json.dumps(dict(arm=args.arm, noise_level=args.noise_level, started_utc=started,
                                   finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), fits=records), indent=1)+"\n")
    print(f"{args.arm}: {len(records)} fits, {sum(r['returncode'] == 0 for r in records)} returned 0, "
          f"{sum(r['returncode'] not in (0, None) for r in records)} nonzero, {sum(r['returncode'] is None for r in records)} already present")
