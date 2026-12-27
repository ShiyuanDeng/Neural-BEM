"""Finish the frozen local profile schedule with read-through task receipts."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
from hashlib import sha256
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Event, Lock
from time import gmtime, strftime

from experiments.profile_area_and_permittivity import run as original
from experiments.profile_area_and_permittivity import worker

HISTORY = original.RESULTS
RESULTS = Path('results/shape_uncertainty/2026-12-27_finish_the_local_profiles')
HISTORICAL_ATTEMPTS, NEW_LIMIT = 156, 132
MANIFEST_HASH = 'f9916df613d2f2bf7c92ba818b4d4fca10edd5570d7ccfff0883af06d88619e5'
HISTORY_HASH = '2037c66e34052ffced14ad2a8e01d49e3aeffba214e819afdb8c42e6948a0bdc'
GROUPS = (('few124', 'A'), ('middle163', 'A'), ('middle163', 'D'))
ENV = dict(original.ENV, BLIS_NUM_THREADS='1')
ATTEMPT = 'attempt-1'
INTERRUPTED = 'interrupted without retry'


def require_cpu():
    if any(os.environ.get(key) != value for key, value in ENV.items()) or os.getpriority(os.PRIO_PROCESS, 0) != 10:
        raise RuntimeError('Use the CPU environment and nice 10 command in plan.md.')


def schedule():
    """All possible names, including bisections that may never be requested."""
    names = set()
    for (case, family), resolution in itertools.product(GROUPS, original.RESOLUTIONS):
        prefix = f'{case}-{family}-{resolution}-'
        names.add(prefix + 'centre')
        if case == 'few124':
            names.add(prefix + 'edge')
        for quantity in original.QUANTITIES:
            series = f'{prefix}{quantity}-'
            if family == 'A':
                names.add(series + 'rival')
            for side in ('down', 'up'):
                if case == 'few124':
                    names.add(series + f'edge-{side}')
                for kind, limit in (('grid', len(original.P.OFFSETS)), ('bisect', original.P.BISECTIONS)):
                    names.update(f'{series}{side}-{kind}{number}' for number in range(1, limit + 1))
    return names


def attempts(root, allowed):
    directories = {}
    for folder in root.iterdir():
        if folder.name not in allowed or folder.is_symlink() or not folder.is_dir():
            raise ValueError(f'Unexpected task slot {folder}.')
        at = folder / ATTEMPT
        if any(entry != at for entry in folder.iterdir()) or at.is_symlink() or (at.exists() and not at.is_dir()):
            raise ValueError(f'Expected at most one attempt in {folder}.')
        directories[folder.name] = at
    return directories


def checked_history(allowed):
    path = HISTORY / 'manifest.json'
    if sha256(path.read_bytes()).hexdigest() != MANIFEST_HASH:
        raise ValueError('The historical manifest changed.')
    if original.read(path) != json.loads(json.dumps(original.manifest())):
        raise ValueError('The frozen activity 04 code, data or environment changed.')

    root = HISTORY / 'tasks'
    recorded = attempts(root, allowed)
    if len(recorded) != HISTORICAL_ATTEMPTS:
        raise ValueError(f'Expected {HISTORICAL_ATTEMPTS} historical attempts.')
    digest = sha256()
    fields = {'spec.json', 'receipt.json', 'work.bin', 'outcome.json', 'problems.jsonl', 'worker.log'}
    for folder in sorted(recorded.values()):
        files = sorted(folder.iterdir())
        if {path.name for path in files} != fields or any(path.is_symlink() or not path.is_file() for path in files):
            raise ValueError(f'Unexpected historical attempt contents in {folder}.')
        for file in files:
            checksum = sha256(file.read_bytes()).hexdigest()
            digest.update(f'{file.relative_to(root)}\0{checksum}\n'.encode())
    if digest.hexdigest() != HISTORY_HASH:
        raise ValueError('The saved activity 04 attempt bytes changed.')
    return recorded


class TaskStore:
    """Reuse exact specs and reserve new slots before allowing a subprocess."""

    def __init__(self, root, historical, allowed, limit, start):
        self.historical = historical
        self.root, self.allowed, self.limit, self.start = root, allowed, limit, start
        self.new = attempts(root, allowed)
        if self.new.keys() & historical.keys() or len(self.new) > limit:
            raise ValueError('Duplicate or over-budget continuation slots.')
        self.lock = Lock()
        self.active = set()
        self.visited = set()

    def task(self, name, spec, launch_fd, stop):
        try:
            result = self.get(name, spec, launch_fd, stop)
        except Exception:
            stop.set()
            raise
        return dict(result, task=name)

    def get(self, name, spec, launch_fd, stop):
        with self.lock:
            if stop.is_set():
                raise InterruptedError('Dispatch stopped.')
            if name not in self.allowed or name in self.active:
                raise ValueError(f'Unexpected or active task {name}.')
            if name in self.historical:
                folder = self.historical[name]
                if original.read(folder / 'spec.json') != spec:
                    raise ValueError(f'Historical input mismatch for {name}.')
                self.visited.add(name)
                return original.read(folder / 'receipt.json')
            if name in self.new:
                folder = self.new[name]
                folder.mkdir(exist_ok=True)
                spec_path = folder / 'spec.json'
                if not spec_path.exists():
                    worker.atomic_json(spec_path, spec)
                if original.read(spec_path) != spec:
                    raise ValueError(f'Continuation input mismatch for {name}.')
                return original.finish_attempt(folder, spec['case'], INTERRUPTED)
            if len(self.new) >= self.limit:
                raise ValueError(f'New attempt limit of {self.limit} reached.')
            directory = self.root / name
            directory.mkdir()
            folder = directory / ATTEMPT
            self.new[name] = folder
            folder.mkdir()
            worker.atomic_json(folder / 'spec.json', spec)
            self.active.add(name)
        try:
            fallback = self.start(folder, launch_fd)
            return original.finish_attempt(folder, spec['case'], fallback)
        finally:
            with self.lock:
                self.active.remove(name)


def start_worker(folder, launch_fd):
    print(f'New task {folder.parent.name}', flush=True)
    with (folder / 'worker.log').open('xb') as log:
        try:
            child = subprocess.run(
                [sys.executable, '-B', '-m', 'experiments.finish_the_local_profiles.run',
                 '--attempt', str(folder), '--lock-fd', str(launch_fd)],
                stdout=log, stderr=subprocess.STDOUT, timeout=worker.HARD_SECONDS, pass_fds=(launch_fd,), check=False)
        except subprocess.TimeoutExpired:
            return 'hard timeout'
        except OSError as error:
            return f'worker launch failed: {error}'
    return f'worker exited {child.returncode} without result'


def isolated_attempt(folder, lock_fd):
    require_cpu()
    folder = folder.resolve()
    root = RESULTS.resolve()
    if (folder.name != ATTEMPT or folder.parent.parent != root / 'tasks'
            or folder.parent.name not in schedule() or not (root / 'manifest.json').is_file()):
        raise ValueError('Expected a reserved activity 06 task.')
    lock_stat, fd_stat = (root / 'launch.lock').stat(), os.fstat(lock_fd)
    if (lock_stat.st_dev, lock_stat.st_ino) != (fd_stat.st_dev, fd_stat.st_ino):
        raise ValueError('Missing inherited launch lock.')
    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    spec = original.read(folder / 'spec.json')
    if [spec['case'], spec['family'], spec['resolution']] != folder.parent.name.split('-')[:3]:
        raise ValueError('Task name and spec disagree.')
    if (folder / 'receipt.json').exists() or (folder / 'outcome.json').exists():
        raise ValueError('Attempt already has a result.')
    (folder / 'started').touch(exist_ok=False)
    worker.run_attempt(folder)


def work_summary(folders):
    work, statuses = defaultdict(Counter), Counter()
    for name, folder in folders.items():
        path = folder / 'receipt.json'
        if path.is_file():
            receipt = original.read(path)
            work[name.split('-')[2]].update(receipt['work'])
            statuses[receipt['status']] += 1
    return dict(slots=len(folders), receipts=sum(statuses.values()),
                by_resolution=dict(work), statuses=dict(statuses))


def write_summary(store, reports, failures, started):
    all_slots = {**store.historical, **store.new}
    for name, folder in store.new.items():
        if not (folder / 'receipt.json').exists():
            folder.mkdir(exist_ok=True)
            original.finish_attempt(folder, name.split('-')[0], INTERRUPTED)
    worker.atomic_json(RESULTS / 'summary.json', dict(
        started=started, finished=strftime('%FT%TZ', gmtime()),
        profiles=sorted(reports, key=lambda report: (report['case'], report['family'])),
        failures=failures, historical_reused=len(store.visited),
        historical=work_summary(store.historical), new=work_summary(store.new), combined=work_summary(all_slots)))


def launch(workers):
    if workers not in (1, 2):
        raise ValueError('Use one or two workers.')
    require_cpu()
    started = strftime('%FT%TZ', gmtime())
    allowed = schedule()
    if len(allowed) != HISTORICAL_ATTEMPTS + NEW_LIMIT:
        raise ValueError('The frozen schedule and approved ceiling disagree.')
    with (HISTORY / 'launch.lock').open('rb') as history_lock:
        fcntl.flock(history_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        historical = checked_history(allowed)
        inputs = original.saved_inputs()
        if tuple(group[:2] for group in inputs) != GROUPS:
            raise ValueError('The frozen case or family list changed.')
        if RESULTS.absolute() != RESULTS.resolve():
            raise ValueError('The continuation path resolves through a symlink.')
        RESULTS.mkdir(exist_ok=True)
        with (RESULTS / 'launch.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            manifest = dict(source=str(HISTORY), original_manifest_sha256=MANIFEST_HASH, historical_tasks_sha256=HISTORY_HASH,
                            historical_attempts=HISTORICAL_ATTEMPTS, new_limit=NEW_LIMIT,
                            total_limit=HISTORICAL_ATTEMPTS + NEW_LIMIT, environment=ENV, nice=10, workers=workers,
                            wrapper_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
            path = RESULTS / 'manifest.json'
            if path.exists() and original.read(path) != manifest:
                raise ValueError('The continuation manifest changed.')
            if not path.exists():
                worker.atomic_json(path, manifest)
            tasks = RESULTS / 'tasks'
            if tasks.is_symlink():
                raise ValueError('Expected a local continuation task directory.')
            tasks.mkdir(exist_ok=True)
            store = TaskStore(tasks, historical, allowed, NEW_LIMIT, start_worker)
            stop, reports, failures = Event(), [], {}
            saved_task = original.task
            original.task = store.task
            try:
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    futures = {pool.submit(original.run_family, *group, lock.fileno(), stop): group[:2] for group in inputs}
                    try:
                        for future in as_completed(futures):
                            try:
                                reports.append(future.result())
                            except Exception as error:
                                stop.set()
                                failures[' '.join(futures[future])] = repr(error)
                    except KeyboardInterrupt:
                        stop.set()
                        failures['launcher'] = 'interrupted'
                        raise
            finally:
                original.task = saved_task
                if not failures and len(store.visited) != HISTORICAL_ATTEMPTS:
                    failures['history'] = 'The schedule did not visit every original receipt.'
                write_summary(store, reports, failures, started)
            if failures:
                raise SystemExit('Continuation incomplete. See the activity 06 summary.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--launch', action='store_true')
    mode.add_argument('--attempt', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--workers', type=int, choices=(1, 2), default=2)
    parser.add_argument('--lock-fd', type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.launch:
        launch(args.workers)
    elif args.lock_fd is None:
        parser.error('An isolated attempt needs the inherited launch lock.')
    else:
        isolated_attempt(args.attempt, args.lock_fd)


if __name__ == '__main__':
    main()
