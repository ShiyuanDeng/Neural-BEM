"""Run and resume the fixed set of subjects with one receipt per phase."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
import fcntl
from hashlib import sha256
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import platform
from tempfile import NamedTemporaryFile

import numpy as np
import scipy
import shapely

from . import arms, budget, cases

ROOT = Path(__file__).resolve().parents[2]
NAME = 'test_one_refit_after_a_failed_search'
OUTPUT = ROOT / 'results' / 'shape_uncertainty' / f'2026-12-27_{NAME}'
PLAN = ROOT / 'docs' / 'iterations' / 'quantify_shape_uncertainty' / f'05_{NAME}' / 'plan.md'


def strict(value):
    if isinstance(value, dict):
        return {key: strict(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [strict(item) for item in value]
    if isinstance(value, np.generic):
        return strict(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_record(path, value):
    with NamedTemporaryFile(mode='w', dir=path.parent, prefix=f'.{path.name}.', delete=False) as file:
        json.dump(strict(value), file, allow_nan=False, indent=2)
        file.write('\n')
        file.flush()
        os.fsync(file.fileno())
    os.replace(file.name, path)


def read_record(path):
    with path.open() as file:
        return json.load(file)


def environment():
    required = dict(CUDA_VISIBLE_DEVICES='', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
    for key, value in required.items():
        if os.environ.get(key) != value:
            raise SystemExit(f'Set {key}={value!r} before launching.')


def manifest():
    directories = [
        ROOT / 'experiments' / NAME,
        ROOT / 'experiments' / 'tell_missed_from_ambiguous',
        ROOT / 'experiments' / 'quantify_shape_uncertainty',
        ROOT / 'experiments' / 'refit_stuck_cases',
        ROOT / 'solvers' / 'bem_inverse',
    ]
    files = [PLAN, ROOT / 'experiments' / 'fit_space_time_shapes' / 'parallel.py']
    for directory in directories:
        files.extend(directory.rglob('*.py'))
    return dict(
        source={str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in sorted(files)},
        python=platform.python_version(), machine=platform.machine(), numpy=np.__version__,
        scipy=scipy.__version__, shapely=shapely.__version__, cohorts=list(cases.COHORTS),
        subjects_per_cohort=cases.SUBJECTS, entropy=list(cases.ENTROPY), cpu_cap_seconds=arms.CAP,
    )


def check_manifest(folder, create=False):
    expected = folder / 'manifest.json'
    current = manifest()
    if expected.exists():
        if read_record(expected) != current:
            raise RuntimeError('Source, plan or runtime differs from this run manifest.')
    elif create and not (folder / 'subjects').exists():
        write_record(expected, current)
    else:
        raise RuntimeError('Run manifest is missing.')


@contextmanager
def exclusive(folder):
    if folder.resolve() != folder:
        raise RuntimeError('The output path resolves outside the fixed run directory.')
    with (folder / '.run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def slots():
    return [(cohort, ordinal) for cohort in cases.COHORTS for ordinal in range(cases.SUBJECTS)]


def subject_folder(folder, cohort, ordinal):
    return folder / 'subjects' / cohort / f'{ordinal:03d}'


def phase(folder, name, cap, operation):
    result = folder / f'{name}.json'
    journal = folder / f'{name}.work.jsonl'
    if result.exists():
        receipt = read_record(result)
        if receipt['status'] != 'interrupted':
            budget.compress_work_log(journal)
        return receipt
    marker = folder / f'{name}.started'
    try:
        with marker.open('x') as start:
            start.write(f'{cap:.12g}\n')
            start.flush()
            os.fsync(start.fileno())
    except FileExistsError:
        work, seconds = budget.work_summary(journal)
        receipt = dict(status='interrupted', value=None, error='Process ended before saving a receipt.',
                       work=work, cpu_seconds=seconds, cpu_is_lower_bound=True)
    else:
        receipt = budget.execute(journal, cap, operation)
    write_record(result, receipt)
    if receipt['status'] != 'interrupted':
        budget.compress_work_log(journal)
    return receipt


def subject(task):
    output, cohort, ordinal = task
    folder = subject_folder(output, cohort, ordinal)
    folder.mkdir(parents=True, exist_ok=True)
    generated = phase(folder, 'data', arms.CAP, lambda: cases.generate(
        cohort, ordinal, lambda truth: write_record(folder / 'truth.json', truth)))
    if generated['status'] != 'done':
        return cohort, ordinal
    case = cases.Observations.from_record(generated['value'])
    default = phase(folder, 'default', arms.CAP, lambda: arms.default_fit(case))
    if arms.rescue_allowed(default):
        phase(folder, 'rescue', arms.CAP - default['cpu_seconds'],
              lambda: arms.rescue_fit(case, default['value']['end']))
    phase(folder, 'cold', arms.CAP, lambda: arms.cold_fit(case))
    return cohort, ordinal


def launch(workers):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with exclusive(OUTPUT):
        check_manifest(OUTPUT, create=True)
        with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context('spawn')) as pool:
            jobs = [pool.submit(subject, (OUTPUT, cohort, ordinal)) for cohort, ordinal in slots()]
            for job in as_completed(jobs):
                cohort, ordinal = job.result()
                print(f'{cohort}/{ordinal:03d} saved', flush=True)
