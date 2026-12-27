"""CPU-only launch. Resume missing draws from a matching manifest, never retry an outcome."""
import argparse
import fcntl
import gzip
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import subprocess
import time
import traceback

from experiments.fit_space_time_shapes.parallel import one_thread, run_tasks

one_thread()
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import scipy
import shapely

from . import design as D, fit


def plain(obj):
    """JSON with unavailable floating observations represented by null."""
    if isinstance(obj, dict):
        return {k: plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [plain(v) for v in obj]
    if isinstance(obj, np.generic):
        obj = obj.item()
    if isinstance(obj, float) and not np.isfinite(obj):
        return None
    return obj


def write(path, record):
    temp = path.with_suffix(".part")
    temp.write_text(json.dumps(plain(record), allow_nan=False, indent=1)+"\n")
    os.replace(temp, path)


def source_hash():
    names = [Path(__file__).parent/n for n in ("__init__.py", "design.py", "fit.py", "run.py")]
    names += [D.DOC/"plan.md", Path("experiments/fit_space_time_shapes/parallel.py")]
    for root in ("solvers/bem_inverse", "experiments/quantify_shape_uncertainty",
                 "experiments/tell_missed_from_ambiguous"):
        names.extend(Path(root).rglob("*.py"))
    digest = hashlib.sha256()
    for path in sorted(p.resolve().relative_to(Path.cwd()) for p in names):
        digest.update(str(path).encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def setup():
    manifest = D.OUT/"run.json"
    signature = dict(source_hash=source_hash(), definition=D.definition(), python=platform.python_version(),
                     numpy=np.__version__, scipy=scipy.__version__, shapely=shapely.__version__)
    if manifest.exists():
        if json.loads(manifest.read_text())["signature"] != plain(signature):
            raise ValueError("Changed code or design. Refusing to mix runs.")
    else:
        if (D.OUT/"records").exists():
            raise ValueError("Existing records with no manifest")
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        write(manifest, dict(commit=commit, signature=signature, start_utc=time.strftime("%FT%TZ", time.gmtime())))
    cells = {}
    for i, layout, model in itertools.product(range(len(D.OBJECTS)), D.LAYOUTS, D.MODELS):
        name = D.name(i, layout, model)
        path = D.OUT/(name+".json")
        if not path.exists():
            cpu = time.process_time()
            cell = D.prepare(i, layout, model)
            write(path, dict(cell, cpu=time.process_time()-cpu))
        cell = cells[name] = json.loads(path.read_text())
        if not all(v is not None and 0 <= v <= .01 for v in cell["mismatch"].values()):
            raise ValueError(f"{name} failed the forward agreement check")
    return cells


def rows(root):
    for path in sorted((root/"records").glob("*.jsonl.gz")):
        with gzip.open(path, "rt") as stream:
            for line in stream:
                row = json.loads(line)
                if path.name != f"{row['cell']}_{row['arm']}.jsonl.gz":
                    raise ValueError(f"Misplaced row {path}")
                yield row


def jobs(cells):
    for draw in range(D.DRAWS):
        for name, cell in cells.items():
            case = D.noisy_case(cell, draw)
            for arm in D.ARMS:
                q = np.array(cell["start"]) if arm == "local" else None
                yield (name, arm, draw), (name, arm, case, q)


def launch(workers):
    cells = setup()
    (D.OUT/"records").mkdir(exist_ok=True)
    tasks = dict(jobs(cells))
    n = len(tasks)
    for row in rows(D.OUT):
        del tasks[row["cell"], row["arm"], row["draw"]]
    count = n-len(tasks)
    started = time.monotonic()
    print(f"{count}/{n} saved, {workers} workers", flush=True)

    def save(key, row):
        nonlocal count
        if (row["cell"], row["arm"], row["draw"]) != key:
            raise ValueError(key)
        path = D.OUT/"records"/f"{key[0]}_{key[1]}.jsonl.gz"
        data = (json.dumps(plain(row), allow_nan=False, separators=(",", ":"))+"\n").encode()
        with path.open("ab") as target:
            target.write(gzip.compress(data, compresslevel=5, mtime=0))
        count += 1
        if count % 36 == 0 or count <= 2:
            print(f"{count}/{n} saved in {time.monotonic()-started:.1f}s", flush=True)
        # run_tasks retains completed return values. The complete record is now on disk.
        row.clear()

    run_tasks(fit.attempt, tasks, workers, on_done=save, log=print)
    if count != n:
        raise RuntimeError(f"{count}/{n} records")
    write(D.OUT/"finished.json", dict(records=count, workers=workers,
                                      end_utc=time.strftime("%FT%TZ", time.gmtime())))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", required=True, type=int, choices=range(1, 13))
    args = parser.parse_args()
    D.OUT.mkdir(exist_ok=True, parents=True)
    with (D.OUT/"launch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            launch(args.workers)
        except BaseException:
            (D.OUT/f"failure_{time.time_ns()}.txt").write_text(traceback.format_exc())
            raise


if __name__ == "__main__":
    main()
