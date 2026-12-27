"""Resume and report the released local profile tasks after launch approval."""

import argparse
import fcntl
import gzip
import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Event

import numpy as np

from experiments.quantify_shape_uncertainty import family as F

from . import profile as P
from .worker import CASES, E2, HARD_SECONDS, RESULTS, SOFT_SECONDS, atomic_json, count_work

SAVED = Path('results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread')
POOLS = SAVED / 'pools.json.gz'
FAMILIES = SAVED / 'families.json'
FEW_EDGE = SAVED / 'A/seed0124_few/start_0196.json'
MIDDLE_RIVAL = SAVED / 'A/seed0163_middle/start_0186.json'
RESOLUTIONS = ('fit', 'fine')
QUANTITIES = ('area', 'permittivity')
ENV = dict(CUDA_VISIBLE_DEVICES='', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
MAX_ATTEMPTS = 2
MAX_TASKS = 156


def saved_inputs():
    with gzip.open(POOLS, 'rt') as stream:
        pools = json.load(stream)['label']
    families = json.loads(FAMILIES.read_text())
    few_edge = json.loads(FEW_EDGE.read_text())
    middle_rival = json.loads(MIDDLE_RIVAL.read_text())

    def centre(seed, layout):
        return next(pool['reading']['groups'][0] for pool in pools
                    if pool['seed'] == seed and pool['layout'] == layout)

    few_a, middle_a = centre(124, 'few'), centre(163, 'middle')
    middle_d = families['D_groups']['163 middle'][0]
    edge = few_edge['ends']['nearest']
    for found, expected in ((few_a, 'start_0070'), (middle_a, 'start_0081'), (middle_d, 'start_0109')):
        if found['first'] != expected:
            raise ValueError(f'Unexpected saved centre for {expected}.')
    if edge['outcome'] != 'edge' or (few_edge['index'], middle_rival['index']) != (196, 186):
        raise ValueError('Unexpected saved rival or edge.')
    return (
        ('few124', 'A', few_a, few_edge, edge),
        ('middle163', 'A', middle_a, middle_rival, None),
        ('middle163', 'D', middle_d, None, None),
    )


def manifest():
    data = [E2 / f'cases/seed{seed:04d}_{layout}/case.json' for seed, layout in CASES.values()]
    saved = [POOLS, FAMILIES, FEW_EDGE, MIDDLE_RIVAL, *data]
    code_roots = ('solvers/bem_inverse', 'experiments/tell_missed_from_ambiguous',
                  'experiments/quantify_shape_uncertainty', 'experiments/profile_area_and_permittivity')
    code = [file for root in code_roots for file in Path(root).rglob('*.py')]
    return dict(
        schema=1,
        sha256={str(file): hashlib.sha256(file.read_bytes()).hexdigest() for file in sorted(saved + code)},
        python=sys.version,
        packages={name: importlib.metadata.version(name) for name in ('numpy', 'scipy', 'shapely', 'torch')},
        environment=ENV,
        offsets=P.OFFSETS, cutoff=P.CUTOFF, steps=P.MAX_STEPS, trials=P.MAX_TRIALS,
        bisections=P.BISECTIONS, soft_seconds=SOFT_SECONDS, hard_seconds=HARD_SECONDS,
        max_tasks=MAX_TASKS, max_attempts=MAX_ATTEMPTS,
    )


def read(path):
    return json.loads(path.read_text())


def finish_attempt(folder, case, fallback=None):
    """Count durable events once, including attempts that lost their result."""
    receipt = folder / 'receipt.json'
    if receipt.exists():
        return read(receipt)
    outcome = folder / 'outcome.json'
    result = read(outcome) if outcome.exists() else dict(status=fallback, S=None, q=None)
    traces = 2 if case == 'few124' else 4
    work = count_work(folder / 'work.bin', traces)
    result.update(work=work, attempt=folder.name,
                  work_incomplete=bool(work['unfinished_forward'] or work['unfinished_reciprocal']))
    atomic_json(receipt, result)
    return result


def task(task_id, spec, lock_fd, stop):
    if stop.is_set():
        raise InterruptedError('Profile run stopped.')
    directory = RESULTS / 'tasks' / task_id
    directory.mkdir(parents=True, exist_ok=True)
    existing = sorted(directory.glob('attempt-*'))
    for folder in existing:
        if not (folder / 'spec.json').exists():
            # The launcher stopped before the worker could start.
            atomic_json(folder / 'spec.json', spec)
        if read(folder / 'spec.json') != spec:
            raise ValueError(f'Attempt inputs changed for {task_id}.')
        result = finish_attempt(folder, spec['case'], 'interrupted before result')
        if result['status'] != 'interrupted before result':
            return dict(result, task=task_id)
    if len(existing) >= MAX_ATTEMPTS:
        return dict(result, task=task_id)

    folder = directory / f'attempt-{len(existing) + 1}'
    folder.mkdir()
    atomic_json(folder / 'spec.json', spec)
    fallback = 'worker exited without result'
    try:
        with (folder / 'worker.log').open('wb') as log:
            child = subprocess.run(
                [sys.executable, '-B', '-m', 'experiments.profile_area_and_permittivity.worker', str(folder)],
                stdout=log, stderr=subprocess.STDOUT, timeout=HARD_SECONDS, pass_fds=(lock_fd,), check=False)
        fallback = f'worker exited {child.returncode} without result'
    except subprocess.TimeoutExpired:
        fallback = 'hard timeout'
    return dict(finish_attempt(folder, spec['case'], fallback), task=task_id)


def saved_score(saved, resolution):
    return saved['S_fine' if resolution == 'fine' else 'S']


def profile_side(run_task, family, quantity, resolution, sign, centre, origin, sd, fine_sd):
    points = [dict(centre, offset=0., rise=0. if centre['S'] is not None else None)]
    refined = []
    start = origin

    def point(name, offset, q):
        target = P.log_value(origin, family, quantity) + offset
        record = run_task(name, resolution, 'target', q, quantity=quantity, target=target)
        rise = score_difference(record, centre)
        return dict(record, target=target, offset=offset, rise=rise, quadratic=(offset / fine_sd) ** 2)

    for index, multiple in enumerate(P.OFFSETS, 1):
        result = point(f'grid{index}', sign * multiple * sd, start)
        points.append(result)
        if result['status'] == 'converged':
            start = result['q']
    bracket = P.first_bracket(points)
    status = 'unbracketed'
    if bracket is None:
        status = 'gap before crossing' if any(p['status'] != 'converged' for p in points) else status
    else:
        status = 'bracketed'
        for index in range(1, P.BISECTIONS + 1):
            inner, outer = bracket
            midpoint = point(f'bisect{index}', (inner['offset'] + outer['offset']) / 2, inner['q'])
            if midpoint['status'] == 'converged' and P.possible_jump(midpoint['q'], outer['q'], family):
                midpoint['status'] = 'possible branch jump to outer endpoint'
            refined.append(midpoint)
            if midpoint['status'] != 'converged':
                status = 'gap during bisection'
                break
            bracket = [inner, midpoint] if midpoint['rise'] >= P.CUTOFF else [midpoint, outer]
    if any(p['rise'] is not None and p['rise'] < -1e-6 for p in points + refined):
        status = 'lower feasible score'
    return dict(status=status, grid=points[1:], refined=refined, bracket=bracket)


def score_difference(record, baseline):
    if record['S'] is None or baseline['S'] is None:
        return None
    return record['S'] - baseline['S']


def counted_pass(results):
    """Both checks of the same fixed state, as required by E2."""
    if any('passes_resolution' not in result for result in results):
        return None
    return all(result['passes_resolution'] for result in results)


def compact(record):
    fields = ('task', 'status', 'termination', 'target', 'offset', 'rise', 'quadratic', 'S', 'passes_resolution', 'area',
              'permittivity', 'steps', 'drop', 'weakest')
    return {key: record[key] for key in fields if key in record}


def run_family(case, family_name, saved, rival, edge, lock_fd, stop):
    family = F.FAMILIES[family_name]
    origin = saved['q']
    scales = {resolution: P.local_scales(np.array(origin), family,
                                        saved['H_fine' if resolution == 'fine' else 'H'])
              for resolution in RESOLUTIONS}

    def run_task(name, resolution, mode, q, **extra):
        task_id = f'{case}-{family_name}-{resolution}-{name}'
        return task(task_id, dict(case=case, family=family_name, resolution=resolution, mode=mode, q=q, **extra),
                    lock_fd, stop)

    centres = {res: run_task('centre', res, 'centre', origin, saved_S=saved_score(saved, res))
               for res in RESOLUTIONS}
    checked_edge = None
    if edge is not None:
        witness = {res: run_task('edge', res, 'witness', edge['q']) for res in RESOLUTIONS}
        checked_edge = dict(saved={k: edge[k] for k in ('S', 'S_fine', 'area', 'permittivity')},
                            checks={res: compact(record) for res, record in witness.items()},
                            passes_e2=counted_pass(witness.values()), probes={})
    profiles = {}
    for quantity in QUANTITIES:
        sd = scales['fit'][quantity]
        sides = {}
        extras = {}
        for res in RESOLUTIONS:
            centre = centres[res]
            def run_resolution(name, resolution, mode, q, **extra):
                return run_task(f'{quantity}-{name}', resolution, mode, q, **extra)

            sides[res] = {}
            for sign, direction in ((-1, 'down'), (1, 'up')):
                def run_side(name, resolution, mode, q, **extra):
                    return run_resolution(f'{direction}-{name}', resolution, mode, q, **extra)

                sides[res][direction] = profile_side(run_side, family, quantity, res, sign, centre, origin,
                                                    sd, scales[res][quantity])
            if rival is not None:
                target = float(np.log(rival[f'stored_{quantity}']))
                delta = target - P.log_value(origin, family, quantity)
                direction = 'down' if delta < 0 else 'up'
                good = [p for p in sides[res][direction]['grid'] if p['status'] == 'converged']
                # Use the closest completed point on the approach to the rival; avoid extrapolating back.
                q = next((p['q'] for p in reversed(good) if abs(p['offset']) < abs(delta)), origin)
                outcome = run_resolution('rival', res, 'target', q, quantity=quantity, target=target)
                extras[res] = compact(dict(outcome, target=target, offset=delta, rise=score_difference(outcome, centre),
                                           quadratic=(delta / scales[res][quantity]) ** 2))
            if edge is not None:
                base = P.log_value(edge['q'], family, quantity)
                for sign, direction in ((-1, 'down'), (1, 'up')):
                    offset = sign * 0.5 * sd
                    outcome = run_resolution(f'edge-{direction}', res, 'target', edge['q'],
                                             quantity=quantity, target=base + offset)
                    key = f'{res}-{quantity}-{direction}'
                    checked_edge['probes'][key] = compact(dict(outcome, target=base + offset, offset=offset,
                                                               rise=score_difference(outcome, witness[res])))
        widths = {}
        if all(side['status'] == 'bracketed' for by_direction in sides.values() for side in by_direction.values()):
            widths = {res: P.width_bounds(by_direction['down']['bracket'], by_direction['up']['bracket'])
                      for res, by_direction in sides.items()}
        for by_direction in sides.values():
            for side in by_direction.values():
                for field in ('grid', 'refined', 'bracket'):
                    if side[field] is not None:
                        side[field] = [compact(record) for record in side[field]]
        profiles[quantity] = dict(sides=sides, log_width_bounds=widths, saved_rival_targets=extras)
    return dict(case=case, family=family_name, centre=saved['first'], saved_flags=saved['distrust'],
                scales=scales, centres={res: compact(record) for res, record in centres.items()},
                centre_passes_e2=counted_pass(centres.values()), profiles=profiles, edge_witness=checked_edge)


def all_work():
    work = {}
    count = 0
    for path in sorted((RESULTS / 'tasks').glob('*/attempt-*/receipt.json')):
        result = read(path)
        resolution = 'fine' if '-fine-' in path.parent.parent.name else 'fit'
        totals = work.setdefault(resolution, {})
        for name, value in result['work'].items():
            totals[name] = totals.get(name, 0) + value
        count += 1
    return dict(by_resolution=work, attempts=count)


def launch(workers):
    if any(os.environ.get(key) != value for key, value in ENV.items()):
        raise SystemExit('Use the CPU and single-thread environment in plan.md.')
    RESULTS.mkdir(parents=True, exist_ok=True)
    with (RESULTS / 'launch.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('A launcher or isolated task already holds this run lock.')
        inputs = saved_inputs()
        current = json.loads(json.dumps(manifest()))
        path = RESULTS / 'manifest.json'
        if path.exists() and read(path) != current:
            raise SystemExit('The run manifest changed. Keep the saved attempts for review.')
        if not path.exists():
            atomic_json(path, current)
        stop = Event()
        reports, failures = [], {}
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(run_family, *group, lock.fileno(), stop): group[:2] for group in inputs}
            try:
                for future in as_completed(futures):
                    try:
                        reports.append(future.result())
                    except Exception as error:
                        failures[' '.join(futures[future])] = repr(error)
                    atomic_json(RESULTS / 'summary.json', dict(
                        profiles=sorted(reports, key=lambda result: (result['case'], result['family'])),
                        failures=failures, work=all_work()))
            except KeyboardInterrupt:
                stop.set()
                raise
        print(RESULTS / 'summary.json')
        if failures:
            raise SystemExit('One or more profile groups could not finish. See summary.json.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--launch', action='store_true', help='Start or resume only after explicit launch approval.')
    parser.add_argument('--workers', type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    if not args.launch:
        parser.error('This experiment requires the explicit --launch flag.')
    launch(args.workers)


if __name__ == '__main__':
    main()
