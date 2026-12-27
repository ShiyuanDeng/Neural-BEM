"""Frozen CPU launch with a durable slot per phase. No automatic refits."""
import argparse
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import time
import traceback

from experiments.fit_space_time_shapes.parallel import THREAD_VARIABLES, one_thread, run_tasks

one_thread()
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import scipy
import shapely

from experiments.check_local_coverage import run as prior_run
from . import design as D, fit

PRIOR_LIST = "ef81d2de9aec19a283fbb98966323ea4a7786b664f5b4935a16e3c483888c09c"


def utc():
    return time.strftime("%FT%TZ", time.gmtime())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_prior():
    source = D.prior.OUT
    listing = source/"sha256.txt"
    if digest(listing) != PRIOR_LIST:
        raise ValueError("Different activity 03 hashes")
    hashes = {row.split()[1]: row.split()[0] for row in listing.read_text().splitlines()}
    for name in ["run.json"]+[s for cell in D.REUSED for s in
                              (cell+".json", f"records/{cell}_local.jsonl.gz")]:
        if digest(source/name) != hashes[name]:
            raise ValueError(f"Changed input {name}")
    if prior_run.source_hash() != json.loads((source/"run.json").read_text())["signature"]["source_hash"]:
        raise ValueError("Activity 03 code or settings changed")


def signature():
    paths = [D.DOC/"plan.md"]+[Path(__file__).parent/name for name in
                               ("__init__.py", "design.py", "run.py", "fit.py")]
    return dict(pinned={p.name: digest(p) for p in paths}, prior=PRIOR_LIST,
                prior_code=prior_run.source_hash(), seed=list(D.SEED), cpu_limit=D.CPU_LIMIT,
                draws=D.DRAWS, python=platform.python_version(), numpy=np.__version__,
                scipy=scipy.__version__, shapely=shapely.__version__)


def cells():
    data = {key: json.loads((D.prior.OUT/(key+".json")).read_text()) for key in D.REUSED}
    for key in D.FRESH:
        path = D.OUT/(key+".json")
        if not path.exists():
            marker = path.with_suffix(".started")
            marker.touch(exist_ok=False)
            start = time.process_time()
            cell = D.generate(key)
            prior_run.write(path, dict(cell, cpu=time.process_time()-start))
        data[key] = json.loads(path.read_text())
    for name, cell in data.items():
        if (not 0 <= cell["nodal_difference"] <= 1e-8 or not cell["eta"] > 0
                or not all(v is not None and 0 <= v <= .01 for v in cell["mismatch"].values())):
            raise ValueError(f"Reference check failed for {name}")
    return data


def check_continuation(key, old):
    """Permit just the recorded launcher correction. Recheck every earlier local fit."""
    index = D.OUT/"at_interruption.sha256"
    if digest(index) != "6f8fa9932442ba91de90377019a5e65b16a3f6927813c169f07d4f4bb1152fb3":
        raise ValueError("Unexpected interruption record")
    for line in index.read_text().splitlines():
        checksum, name = line.split()
        if digest(D.OUT/name) != checksum:
            raise ValueError(f"Changed pre-interruption evidence {name}")
    if read_record(("plus2", "search", 0))["records"]["default"]["status"] != "interrupted":
        raise ValueError("First search must remain interrupted")
    expected = dict(key, pinned=dict(key["pinned"], **{"run.py": old["pinned"]["run.py"]}))
    if old != expected:
        raise ValueError("Only the launcher correction was allowed")
    path = D.OUT/"continuation.json"
    if path.exists():
        if json.loads(path.read_text())["signature"] != key:
            raise ValueError("Changed launcher during continuation")
    else:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        prior_run.write(path, dict(commit=head, signature=key, started=utc(), prior_hash=digest(index)))


def setup():
    check_prior()
    path = D.OUT/"manifest.json"
    key = signature()
    if path.exists():
        old = json.loads(path.read_text())["signature"]
        if old != key:
            check_continuation(key, old)
    else:
        if (D.OUT/"records").exists():
            raise ValueError("Existing records without manifest")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        prior_run.write(path, dict(commit=head, signature=key, started=utc()))
    data = cells()
    hashes = {name: digest(D.OUT/(name+".json")) for name in D.FRESH}
    inputs = D.OUT/"inputs.json"
    if inputs.exists() and json.loads(inputs.read_text()) != hashes:
        raise ValueError("Changed fresh input")
    if not inputs.exists():
        prior_run.write(inputs, hashes)
    return data


def result_path(key):
    name, arm, draw = key
    return D.OUT/"records"/f"{name}_{arm}"/f"{draw:03d}.json.gz"


def store(path, data):
    encoded = json.dumps(prior_run.plain(data), allow_nan=False, separators=(",", ":")).encode()
    temp = path.with_suffix(".tmp")
    temp.write_bytes(gzip.compress(encoded, compresslevel=4, mtime=0))
    os.replace(temp, path)


def read_record(key):
    with gzip.open(result_path(key), "rt") as f:
        row = json.load(f)
    phases = D.phases(*key[:2])
    if tuple(row["key"]) != key or tuple(row["records"]) != phases[:len(row["records"])]:
        raise ValueError(f"Wrong slot or phase ordering at {key}")
    return row


def attempt(task):
    key, case, start = task
    path = result_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    row = read_record(key) if path.exists() else dict(key=key, records={})
    records = row["records"]
    for name in D.phases(*key[:2]):
        if name in records:
            continue
        common = records.get("default")
        records[name] = dict(fit.empty("interrupted"), work_complete=False)
        store(path, row)
        records[name] = fit.phase(name, case, start, common)
        store(path, row)
    return {k: v["status"] for k, v in records.items()}


def jobs(data):
    for key in D.settings():
        name, arm, draw = key
        if result_path(key).exists() and len(read_record(key)["records"]) == len(D.phases(name, arm)):
            continue
        case = D.observations(name, data[name], draw)
        start = data[name]["start"] if arm == "local" else None
        yield key, (key, case, start)


def launch(workers):
    data = setup()
    roster = list(D.settings())
    if len(set(roster)) != 800 or sum(len(D.phases(*k[:2])) for k in roster) != 1300:
        raise RuntimeError("Expected 1200 refit slots plus 100 common search slots")
    tasks = dict(jobs(data))
    count = len(roster)-len(tasks)
    print(f"{utc()} {count}/800 saved, {workers} workers", flush=True)

    def completed(key, result):
        nonlocal count
        count += 1
        if count <= 2 or count % 20 == 0:
            print(f"{utc()} {count}/800 {key} {result}", flush=True)

    run_tasks(attempt, tasks, workers, on_done=completed, log=print)
    if count != len(roster):
        raise RuntimeError("Missing completed jobs")
    prior_run.write(D.OUT/"finished.json", dict(finished=utc(), workers=workers, jobs=count))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", required=True, type=int, choices=range(1, 13))
    options = parser.parse_args()
    if any(os.environ.get(k) != "1" for k in THREAD_VARIABLES):
        raise RuntimeError("Single-thread CPU only")
    D.OUT.mkdir(exist_ok=True, parents=True)
    with (D.OUT/"launch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            launch(options.workers)
        except BaseException:
            (D.OUT/f"failure-{time.time_ns()}.txt").write_text(traceback.format_exc())
            raise


if __name__ == "__main__":
    main()
