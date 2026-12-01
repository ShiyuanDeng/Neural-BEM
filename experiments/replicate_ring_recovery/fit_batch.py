"""Run the 40 prespecified blind fits once and freeze all available outputs before holdback."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

import numpy as np

from bem_inverse.io import digest, read, write
from experiments.reconstruct_single_view.run import RANGE_FIELD, read_observation


FAMILIES = ('outer_only', 'outer_plus_nested')
HOLDOUT = list(range(3, 32, 4))
SETTINGS = {
    'outer_only': '78c2d66e7f21a8a65e801ca783c2d71c18e0fd7eb8e16e47f2674c5bdf6843a9',
    'outer_plus_nested': 'fb1033aeca96dffb3f8989f017f5c31fbe11a372913414ecaa89b153a7b84e2e',
}
THREADS = dict(PYTHONPATH='solvers:.', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               MKL_NUM_THREADS='1', BLIS_NUM_THREADS='1')
CALLER = Path('experiments/diagnose_ring_recovery/fit_hypothesis.py')
CALLER_SHA = 'c6a32b70468ed2b6c0fde394127f471481d69904d1d7fef927d143c291fcf1c3'
PYTHON = '/home/drdeng/miniconda3/envs/EMNerf/bin/python'


def utc():
    return datetime.now(timezone.utc).isoformat()


def preflight(path, expected_sha):
    if digest(path) != expected_sha or digest(CALLER) != CALLER_SHA:
        raise ValueError('Release manifest or Activity 15 caller differs from its pin.')
    manifest = read(path)
    expected_ids = {f'q{n}' for n in range(1601, 1621)}
    if (set(manifest['files']) != expected_ids or tuple(manifest['topologies']) != FAMILIES
            or manifest['fit_receivers'] != [i for i in range(32) if i not in HOLDOUT]
            or manifest['held_back_receivers'] != HOLDOUT or manifest['native_relative_permittivity_range'] != [1., 2.5]
            or manifest['schema'] != 'singletx-observation/1'
            or Path(manifest['output_root']).resolve() != (path.parent/'cases').resolve()):
        raise ValueError('Released IDs, range, split, schema or output root differ from plan.')
    for case, source in manifest['files'].items():
        if digest(source['file']) != source['sha256'] or source['noise_level'] not in (0., 0.05):
            raise ValueError(f'Bad digest or noise level for {case}.')
        with np.load(source['file'], allow_pickle=False) as archive:
            case_id, obs, _, background, _, _ = read_observation(archive)
            if (case_id != case or background != 1. or obs.frequency_hz != 400e6
                    or not np.array_equal(archive[RANGE_FIELD], [1., 2.5])
                    or json.loads(str(archive['noise'].item()))['level'] != source['noise_level']):
                raise ValueError(f'Input metadata differs from the fixed protocol for {case}.')
    levels = [entry['noise_level'] for entry in manifest['files'].values()]
    if levels.count(0.) != 10 or levels.count(.05) != 10:
        raise ValueError('Expected ten observations at each public noise level.')
    for name in ('dispatch', 'cases', 'method_endpoint_freeze.json', 'method_receipts.json', 'cavity_calls.json'):
        if (path.parent/name).exists():
            raise FileExistsError(f'An attempt or a freeze already exists at {path.parent/name}.')
    return manifest


def run_one(root, case, family, source):
    directory = root/'cases'/case/family
    records = root/'dispatch'/case/family
    records.mkdir(parents=True, exist_ok=False)
    args = [PYTHON, '-B', '-m', 'experiments.diagnose_ring_recovery.fit_hypothesis',
            '--input', source['file'], '--input-sha256', source['sha256'], '--hypothesis',
            'nested' if family == 'outer_plus_nested' else 'outer_only', '--output', str(directory)]
    launch = dict(case=case, topology=family, attempt=1, start_utc=utc(), cwd=os.getcwd(), command=args,
                  environment=THREADS, caller_sha256=CALLER_SHA, pid=None)
    write(records/'launch.json', launch)
    started = monotonic()
    error, code = None, None
    with (records/'run.log').open('xb') as log:
        try:
            process = subprocess.Popen(args, env={**os.environ, **THREADS}, stdout=log, stderr=subprocess.STDOUT)
        except OSError as exc:
            error = str(exc)
        else:
            launch['pid'] = process.pid
            write(records/'launch.json', launch)
            code = process.wait()
    write(records/'exit.json', dict(case=case, topology=family, exit_code=code, launch_error=error,
                                    end_utc=utc(), wall_seconds=monotonic()-started))
    print(case, family, 'exit', code, flush=True)


def endpoint(root, case, family, source, worker_error):
    directory = root/'cases'/case/family
    result, prediction = directory/'result.json', directory/'prediction.npz'
    problems = [worker_error] if worker_error else []
    try:
        record = read(result) if result.is_file() else {}
        if not isinstance(record, dict):
            raise ValueError('expected a JSON object')
    except (ValueError, OSError) as exc:
        problems.append(f'unreadable fit receipt: {exc}')
        record = {}
    scene = record.get('scene')
    encoded = json.dumps(scene, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    entry = dict(case=case, topology=family, input_sha256=source['sha256'], settings_sha256=SETTINGS[family],
                 observed_settings_sha256=record.get('settings_sha256'), status=record.get('status', 'missing'),
                 stop_reason=record.get('stop_reason'), fit_work=record.get('fit_work'),
                 last_accepted_work=record.get('last_accepted_work'),
                 work_is_lower_bound=record.get('fit_work') is None and record.get('last_accepted_work') is not None,
                 result=str(result.relative_to(root)) if result.is_file() else None,
                 result_sha256=digest(result) if result.is_file() else None,
                 map=str(prediction.relative_to(root)) if prediction.is_file() else None,
                 map_sha256=digest(prediction) if prediction.is_file() else None,
                 scene_sha256=sha256(encoded).hexdigest() if scene is not None else None)
    status = record.get('status')
    if (status != 'completed' and not (status == 'budget_stopped' and record.get('endpoint_kind') == 'last_accepted'
                                       and record.get('accepted_moves', 0) > 0)):
        problems.append(f'ineligible endpoint: {status}')
    if not result.is_file() or not prediction.is_file() or scene is None:
        problems.append('missing result, map or scene')
    if record.get('settings_sha256') != SETTINGS[family]:
        problems.append('settings missing or different')
    if record.get('input_sha256') != source['sha256'] or record.get('case_id') != case:
        problems.append('input digest or case missing or different')
    if prediction.is_file() and entry['map_sha256'] != record.get('prediction_sha256'):
        problems.append('prediction digest differs from fit receipt')
    entry.update(problems=problems, usable=not problems, reason=', '.join(problems) if problems else 'usable')
    return entry


def main(path, expected_sha):
    manifest = preflight(path, expected_sha)
    root = path.parent
    (root/'dispatch').mkdir(exist_ok=False)
    tasks = [(case, family, source) for case, source in sorted(manifest['files'].items()) for family in FAMILIES]
    with ThreadPoolExecutor(max_workers=4) as workers:
        futures = [workers.submit(run_one, root, *task) for task in tasks]
        errors = {}
        for (case, family, _), future in zip(tasks, futures):
            try:
                future.result()
            except Exception as exc:
                errors[case, family] = f'worker failure: {type(exc).__name__}: {exc}'
    entries = []
    for case, family, source in tasks:
        try:
            entry = endpoint(root, case, family, source, errors.get((case, family)))
        except Exception as exc:
            reason = f'endpoint receipt failure: {type(exc).__name__}: {exc}'
            entry = dict(case=case, topology=family, input_sha256=source['sha256'], settings_sha256=SETTINGS[family],
                         usable=False, reason=reason, problems=[reason], map_sha256=None, result_sha256=None,
                         scene_sha256=None, status='unreadable', fit_work=None)
        entries.append(entry)
    write(root/'method_endpoint_freeze.json', dict(created_utc=utc(), release_sha256=expected_sha,
          caller_sha256=CALLER_SHA, caller_python=PYTHON, paths_relative_to=str(root),
          scene_digest_encoding='UTF-8 JSON of result.scene, sorted keys, compact separators', entries=entries))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', required=True, type=Path)
    parser.add_argument('--release-sha256', required=True)
    args = parser.parse_args()
    main(args.release, args.release_sha256)
