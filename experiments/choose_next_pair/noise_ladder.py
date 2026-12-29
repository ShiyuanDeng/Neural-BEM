"""Activity 18. Two independent five-stage paths on the frozen paired histories."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import digest, read, write
from experiments.benchmark import campaign as B

from . import fitter as X, ladder_a as L, replay_wider_a as W, scene as S, table as T
from .replay_fits import readings, utc

REFERENCE = Path('results/active_sensing/2026-12-29_add_frequencies_from_a_circle')
ARMS = ('from_saved', 'from_circle')
REVIEWED = {(s, d, n) for s in W.SHAPES for d, n in ((2, 6), (3, 3))} | {('star', 3, 6), ('star', 2, 4)}
NOISE_STOP = 'misfit at most 1.21 per value'


def cohort(key):
    return 'reviewed' if key in REVIEWED else L.cohort(key)


def stage(q, pairs, data, circle_only=False):
    """Use 17's private continuation. Wrap only its step, leaving the frozen ring code intact."""
    model = L.stage_model(len(data))
    original, evaluate = model.step, model.evaluate
    limit = X.LINES['discrepancy'](2*data.size) if len(data) < 5 else None
    stopped = checking = False
    singular = dict(trials=0, checks=0)
    failed_fields = []
    trial = False

    def measured(*args, fine=False):
        nonlocal checking
        checking = fine  # the fine evaluation precedes both end checks, including at the step cap
        try:
            return evaluate(*args, fine=fine)
        except (FloatingPointError, torch.linalg.LinAlgError, np.linalg.LinAlgError) as error:
            if not trial or fine:
                raise
            # The loop only compares the cost of a proposed trial. An infinite
            # cost rejects this move and raises damping without changing q.
            failed_fields.append(dict(error=str(error), q=args[0].tolist()))
            return np.inf, np.inf, None, None

    def propose(x, values, damping):
        nonlocal stopped, trial
        trial = bool(damping)
        # The first undamped call at or below the line ends the loop. Subsequent
        # calls compute the actual two end checks, even after a noise stop.
        if not checking and not damping and limit is not None and values[0] <= limit and not stopped:
            stopped = True
            return None, 0.
        if circle_only:
            # Same conditioning as the probe. Hold all other coefficients exactly.
            misfit, cost, gradient, matrix = values
            g, h = gradient.copy(), matrix.copy()
            g[3:-1] = h[3:-1, :] = h[:, 3:-1] = 0.
            np.fill_diagonal(h[3:-1, 3:-1], 1.e40)
            values = misfit, cost, g, h
        try:
            move, drop = original(x, values, damping)
        except np.linalg.LinAlgError:
            singular['trials' if damping else 'checks'] += 1
            return None, np.inf  # a failed trial raises damping, a failed drop check is unknown
        if circle_only and move is not None:
            move[3:-1] = 0.
        return move, drop

    model.step, model.evaluate = propose, measured
    try:
        fit = L.continue_from(q, pairs, data)
    finally:
        model.step, model.evaluate = original, evaluate
    if failed_fields:
        fit["failed_field_trials"] = failed_fields
    if stopped:
        fit['stop'] = NOISE_STOP
    fit.update(noise_limit=limit, free=4 if circle_only else 28, singular=singular)
    return fit


def search(out, meta, key, site, arm):
    shape, draw, n = key
    row = W.saved(meta, *key)
    base = row['fit']
    pairs, data = S.AnglePairs(row['pairs']), readings(row)
    name = f'{shape}_{draw}_{n}_A.json'
    path = out/arm/'fits'/name
    tic = perf_counter()
    model = L.stage_model(5)
    q = model.extend(base['q']) if arm == 'from_saved' else L.circle(base['q'])
    record = dict(case=key, arm=arm, start=q, stages=[])
    for count in range(1, 6):
        fit = stage(q, pairs, data[:count], arm == 'from_circle' and count == 1)
        record['stages'].append(fit)
        write(path, record)
        q = np.asarray(fit['q'])
    decisions = W.select(base, fit)
    record['choices'] = {k: 'ladder' if decisions[k] == 'wider' else 'saved' for k in ('cost', 'settled')}
    record['seconds'] = perf_counter()-tic
    write(path, record)
    if n < 6:
        pending = S.AnglePairs([site])
        predictions = {k: model.fields(np.asarray(f['q']), pending, fine=True)[0][:, 0]
                       for k, f in [('saved', base), ('ladder', fit)]}
        after = W.saved(meta, shape, draw, n+1)
        if site != after['pairs'][-1]:
            raise ValueError('Wrong forecast site.')
        write(out/arm/'forecasts'/name, W.compare_next(row, after, predictions))
    return record['seconds']


def diagnose(out, meta, key, site, arm):
    """Reuse the diagnostic from 17 only after both arms have finished all searches."""
    tic = perf_counter()
    shape, draw, n = key
    name = f'{shape}_{draw}_{n}_A.json'
    record = read(out/arm/'fits'/name)
    final = record['stages'][-1]
    row = W.saved(meta, *key)
    pairs = S.AnglePairs(row['pairs'])
    model = L.stage_model(5)
    earlier = read(B.ROOT/REFERENCE/'scores'/name)
    ref_path = B.ROOT/REFERENCE/'diagnostic'/name
    ref = read(ref_path)
    scores = W.measure(model, meta, key, row, dict(saved=row['fit'], ladder=final))
    if scores['cross_sha256'] != earlier['cross_sha256']:
        raise ValueError('Unused data changed.')
    np.testing.assert_allclose(scores['right_q'], earlier['right_q'], rtol=0., atol=1.e-12)
    for k in ('M', 'M_fine', 'area', 'cross_mse'):
        np.testing.assert_allclose(scores['saved'][k], earlier['saved'][k], rtol=1.e-8, atol=1.e-8)
    scores.update(saved=earlier['saved'], previous=earlier['previous'], diagnostic=earlier['diagnostic'],
                  original_ladder=earlier['ladder'], diagnostic_sha256=digest(ref_path))
    x = scores['ladder']
    if n == 6:
        links, _ = W.unused(row, B.ROOT/scores['cross_source'])
        x.update(L.noise_line(model, np.array(final['q']), pairs, links))
        x['adjusted_pass'] = x['cross_mse'] <= x['adjusted_line']
    else:
        forecast = read(out/arm/'forecasts'/name)['squared']
        np.testing.assert_allclose(forecast['saved'], scores['saved']['next_mse'], atol=1.e-9)
        x['next_mse'] = forecast['ladder']
    scores.update(L.reference_gap(model, pairs, np.array(final['q']), np.array(ref['q']),
                                  x, scores['diagnostic']))
    scores.update(case=key, cohort=cohort(key), choices=record['choices'], arm=arm, seconds=record['seconds'])
    write(out/arm/'scores'/name, scores)
    return perf_counter()-tic


def run(out, workers, resume=False):
    tic = perf_counter()
    out.mkdir(parents=True, exist_ok=resume)
    info = dict(started=utc(), status='running', workers=workers, threads_per_worker=1, arms=ARMS,
                frequencies=S.FREQUENCIES_HZ, nodes=[48, 96], noise=T.ETA, extra=W.EXTRA,
                reviewed=sorted(REVIEWED), earlier_probes=sorted(L.PROBED), reference=REFERENCE,
                tolerance=L.COST_TOLERANCE, early_stop=NOISE_STOP, search=[], diagnose=[], failures=[])
    if resume:
        failed = read(out/'failed_search.json')
        if (failed['phase'] != 'search' or failed['status'] != 'failed' or failed['diagnose']
                or failed != read(out/'state.json')):
            raise ValueError('Expected the original interrupted search before scoring.')
        info.update(search=failed['search'], resumed_from='failed_search.json')
    try:
        meta = W.verify_source()
        angles = Path(meta['reference'])/'rescore_nearby.json'
        sites = W.next_sites(B.ROOT/angles)
        files = [Path(m).relative_to(B.ROOT) for m in (__file__, W.__file__, L.__file__)]
        files += [angles, W.SOURCE, REFERENCE/'state.json', REFERENCE/'measurements.csv']
        info['sha256'] = {str(p): digest(B.ROOT/p) for p in files}
        cases = [(s, r, n) for s in W.SHAPES for r in W.DRAWS for n in W.COUNTS]
        if resume:
            for name, previous in failed['sha256'].items():
                if name != str(files[0]) and info['sha256'][name] != previous:
                    raise ValueError(f'Changed input {name}')
            for item in failed['failures']:
                name = '_'.join(map(str, item['case']))+'_A.json'
                if (out/item['arm']/'fits'/name).exists():
                    raise ValueError('Refusing to repeat a saved stage.')
        with ProcessPoolExecutor(max_workers=workers, initializer=W.one_thread) as pool:
            for phase in (search, diagnose):
                label = phase.__name__
                info['phase'] = label
                write(out/'state.json', info)
                done = {(tuple(item['case']), item['arm']) for item in info[label]}
                tasks = {pool.submit(phase, out, meta, k, sites.get(k), a): (k, a)
                         for k in cases for a in ARMS if (k, a) not in done}
                for future in as_completed(tasks):
                    key, arm = tasks[future]
                    try:
                        seconds = future.result()
                    except Exception:
                        info['failures'].append(dict(phase=label, case=key, arm=arm, error=traceback.format_exc()))
                    else:
                        info[label].append(dict(case=key, arm=arm, seconds=seconds))
                    write(out/'state.json', info)
                print(label, len(info[label]), 'finished after', perf_counter()-tic, 'seconds', flush=True)
                if info['failures']:
                    raise RuntimeError(f'{label} failed. See state.json.')
        for arm in ARMS:
            rows = [read(p) for p in sorted((out/arm/'scores').glob('*_A.json'))]
            write(out/arm/'summary.json', L.summarise(rows))
            with (out/arm/'measurements.csv').open('x', newline='') as handle:
                table = list(L.measurements(rows))
                writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator='\n')
                writer.writeheader()
                writer.writerows(table)
        info.update(status='complete', phase=None)
    except Exception:
        info.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        write(out/'state.json', dict(info, ended=utc(), seconds=perf_counter()-tic))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, choices=range(1, 9), default=1)
    parser.add_argument("--resume", action="store_true", help="Finish an interrupted search from failed_search.json")
    args = parser.parse_args()
    run(args.out, args.workers, args.resume)
