"""Replay the frozen activity 15 paired histories. --timing-only runs one continuation."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from functools import partial
from importlib.util import module_from_spec
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch
from scipy.optimize import nnls
from scipy.spatial import cKDTree

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from experiments.quantify_shape_uncertainty import family as F

from . import checked_fit
from . import continuous as C
from . import fitter
from . import scene as S
from . import score
from . import table as T
from .replay_fits import readings, utc

SOURCE = Path('results/active_sensing/2026-12-29_ordered_readings/state.json')
SHAPES = ('circle', 'kite', 'peanut', 'star', 'asymmetric', 'c_shape')
DRAWS = (2, 3)
COUNTS = (3, 4, 5, 6)
TIMING_CASE = ('peanut', 2, 3)  # first failed prefix in the saved order
METHODS = ('saved', 'wider', 'cost', 'settled')
EXTRA = (-7, -6, -5, -4, -3, 3, 4, 5, 6)


def wider_model():
    """07 binds its orders, penalty and model cache at module scope. Give 16 a private instance.

    The shared checked_fit module and its file (hashed by older replays) stay unchanged.
    DetailedModel pads order +7 with zero to store the asymmetric band.
    """
    spec = checked_fit.__spec__
    wider = module_from_spec(spec)
    spec.loader.exec_module(wider)
    wider.EXTRA = EXTRA
    wider.SCALES = np.repeat(.005*(3/np.asarray(EXTRA))**2, 2)
    wider.step = partial(step, wider)
    return wider


def verify_source():
    meta = read(B.ROOT/SOURCE)
    if (meta['status'] != 'complete' or meta['identical_a'] != 48 or meta['noise'] != T.ETA
            or meta['frequencies'] != list(S.FREQUENCIES_HZ) or meta['contrast'] != 4.
            or meta['initial'] != np.asarray(C.INITIAL).tolist()
            or tuple(meta['shapes']) != SHAPES or tuple(meta['draws']) != DRAWS):
        raise ValueError('Expected the complete activity 15 paired comparison.')
    for name in ('checked_fit', 'fitter', 'model', 'scene', 'score', 'table'):
        path = Path(__file__).with_name(name+'.py').relative_to(B.ROOT)
        if digest(B.ROOT/path) != meta['sha256'][str(path)]:
            raise ValueError(f'Changed ring code: {path}')
    return meta


def next_sites(path):
    """Use only the original angles from 14's rescore, which contains no observations."""
    return {(x['shape'], x['draw'], x['pair_number']-1): x['pair']
            for x in read(path)['records'] if x['start'] == 0}


def saved(meta, shape, draw, n):
    path = Path(meta['reference'])/'fits'/f'{shape}_{draw}_{n}_A.json'
    if digest(B.ROOT/path) != meta['sha256'][str(path)]:
        raise ValueError(f'Changed saved A record: {path}')
    row = read(B.ROOT/path)
    fit = row['fit']
    if (row['pairs'][:3] != meta['initial'] or len(row['pairs']) != n
            or readings(row).shape != (5, n) or not fit['valid'] or fit['N'] != 10*n
            or len(fit['q']) != S.NUMBERS or fit['passes'] != (shape in SHAPES[:2])):
        raise ValueError(f'Unexpected saved A record: {path}')
    return row


def least_distance(matrix, linear, changes, room):
    """Lawson–Hanson transformation from review_plan_check_rule.py, including damping."""
    L = np.linalg.cholesky(matrix)
    shift = np.linalg.solve(L, linear)
    G = np.linalg.solve(L, changes.T).T
    E = np.vstack((G.T, G@shift-room))
    target = np.r_[np.zeros(len(linear)), 1.]
    try:
        u, _ = nnls(E, target, maxiter=20000)
    except RuntimeError:
        return None
    residual = E@u-target
    if abs(residual[-1]) < 1.e-14:
        return None
    x = np.linalg.solve(L.T, -residual[:-1]/residual[-1]-shift)
    if not np.isfinite(x).all() or np.min(changes@x+room) < -1.e-7:
        return None
    return x


def step(model, q, values, damping):
    """Keep 07's local bounds, damping and nonlinear speed corrections. Replace SLSQP."""
    _, _, g, H = values
    scale = np.sqrt(np.diag(H)).clip(min=1.e-15)
    eye = np.eye(len(q))
    matrix = H/scale[:, None]/scale[None, :] + max(damping, fitter.CUT)*eye
    linear = g/scale
    slack, derivative = model.speed_limits(q)
    changes = np.vstack((derivative, eye[-1], eye[2]))/scale
    norm = np.linalg.norm(changes, axis=1)
    changes = changes/norm[:, None]
    room = np.r_[slack, q[-1]-fitter.LOW-fitter.INSIDE, q[2]].clip(min=0)
    free = np.linalg.solve(matrix, -linear)
    for attempt in range(4):
        b = room/norm
        x = free if (changes@free+b >= 0).all() else least_distance(matrix, linear, changes, b)
        if x is None:
            return None, np.inf  # continue_fit raises damping. End checks convert infinity to unknown.
        move = x/scale
        if not damping or attempt == 3:
            break
        actual = model.speed_limits(q+move)[0]
        if actual.min() > 0:
            break
        room[:len(slack)] -= np.maximum(1.e-12-actual, 0.)
    return move, max(0., -move@(2*g+H@move))


def settled(fit):
    drops = (fit['predicted_drop'], fit['predicted_drop_fine'])
    if any(d is None or not np.isfinite(d) for d in drops):
        return None
    return bool(max(drops) <= fitter.MINIMUM_DROP)


def select(base, wide):
    """Use only the current prefix's fit records. Neither rule can replace a passing fit."""
    eligible = not base['passes'] and wide['valid']
    cost = eligible and all(wide[k]+wide['penalty'] < base[k] for k in ('M', 'M_fine'))
    old = eligible and wide['stationary'] is True and all(wide[k] < base[k] for k in ('M', 'M_fine'))
    return dict(saved='saved', wider='wider', cost='wider' if cost else 'saved',
                settled='wider' if old else 'saved')


def compare_next(row, after, predictions):
    if row['pairs'] != after['pairs'][:-1] or not np.array_equal(readings(row), readings(after)[:, :-1]):
        raise ValueError('Saved paired history changed.')
    actual = readings(after)[:, -1]
    errors = {k: float(np.mean((S.rows(y-actual)/T.ETA)**2)) for k, y in predictions.items()}
    if not np.isfinite(list(errors.values())).all():
        raise ArithmeticError('Nonfinite forecast.')
    return dict(pair=after['pairs'][-1], predictions=predictions, observed=actual, squared=errors)


def nearest(truth):
    """Drawing reference from review_plan_check.py, with the runner's signed order layout."""
    c = truth.coefficients
    orders = np.arange(len(c))-len(c)//2
    own = np.arange(-7, 7)
    waves = np.exp(2j*np.pi*np.outer(np.arange(F.NODES)/F.NODES, orders))
    points = waves@c
    weights = np.sqrt(np.abs(waves@(1j*orders*c)))
    table = np.exp(2j*np.pi*np.outer(np.arange(F.FINE_NODES)/F.FINE_NODES, own))
    initial = dict(zip(orders, c))
    a = np.array([initial.get(k, 0j) for k in own])
    for _ in range(40):
        z = table@a
        at = cKDTree(np.c_[z.real, z.imag]).query(np.c_[points.real, points.imag])[1]
        a = np.linalg.lstsq(weights[:, None]*table[at], weights*points, rcond=None)[0]
    by_order = dict(zip(own, a*np.exp(-1j*own*np.angle(a[8]))))
    q = [by_order[0].real, by_order[0].imag, abs(by_order[1])]
    for k in S.FAMILY[2:]+EXTRA:
        q.extend((by_order[k].real, by_order[k].imag))
    return np.array(q+[np.log(truth.permittivity)])


def fixed_numbers(jac, scales):
    """Effective degrees of freedom. Project onto augmented data and penalty columns.

    The SVD also handles the exact circle's redundant tangential directions.
    """
    p = jac.shape[-1]
    A = np.vstack((jac.real, jac.imag)).reshape(-1, p)/T.ETA
    penalty = np.zeros(p)
    if p > S.NUMBERS:
        penalty[S.NUMBERS-1:-1] = 1/scales
    augmented = np.vstack((A, np.diag(penalty)))*np.r_[np.full(p-1, .001), .01]
    u, values, _ = np.linalg.svd(augmented, full_matrices=False)
    keep = values > values[0]*max(augmented.shape)*np.finfo(float).eps
    return float(np.sum(u[:len(A), keep]**2))


def unused(row, path):
    """Verify B contains exactly the paired readings on its diagonal before excluding them."""
    cross = read(path)
    n = len(row['pairs'])
    slots = list(map(tuple, cross['slots']))
    diagonal = [slots.index((i, i)) for i in range(n)]
    values = readings(cross)
    if (cross['stations'] != row['pairs'] or len(slots) != n*n or len(set(slots)) != n*n
            or not np.array_equal(values[:, diagonal], readings(row))):
        raise ValueError('Cross history does not match saved paired sites and readings.')
    other = [j for j, (tx, rx) in enumerate(slots) if tx != rx]
    return S.AnglePairs(np.asarray(cross['pairs'])[other], repeated=True), values[:, other]


def metrics(model, q, truth, row, cross):
    pairs, data = S.AnglePairs(row['pairs']), readings(row)
    value, jac = model.fields(q, pairs, jacobian=True)
    fine = model.fields(q, pairs, fine=True)[0]
    errors = score.errors(model.state(q), truth)
    charges = {}
    if len(q) > S.NUMBERS:
        amounts = ((q[S.NUMBERS-1:-1]/model.SCALES)**2).reshape(-1, 2).sum(1)
        charges = dict(zip(EXTRA, amounts))
    penalty = float(sum(charges.values()))
    misfit, misfit_fine = [float(np.sum(np.abs((y-data)/T.ETA)**2)) for y in (value, fine)]
    links, seen = cross
    prediction = model.fields(q, links, fine=True)[0]
    cross_error = float(np.mean((S.rows(prediction-seen)/T.ETA)**2))
    count, cross_count = 2*data.size, 2*seen.size
    pace = np.abs(model.model(len(q)).check_speeds.numpy()@q[:-1])
    line = fitter.LINES['p95'](count)
    cross_line = fitter.LINES['p95'](cross_count)/cross_count if len(row['pairs']) == 6 else None
    return dict(area=min(2., errors['area_error']), errors=errors, slowest=pace.min()/pace.mean(),
                N=count, fixed=fixed_numbers(jac, model.SCALES), M=misfit, M_fine=misfit_fine,
                limit=line, passes=max(misfit, misfit_fine) <= line, penalty=penalty, by_order=charges,
                cost=misfit+penalty, cost_fine=misfit_fine+penalty, cross_N=cross_count,
                cross_mse=cross_error, cross_line=cross_line,
                cross_pass=None if cross_line is None else cross_error <= cross_line)


def measure(model, meta, key, row, fits):
    """Truth and off-diagonal observations first enter here, after both decisions."""
    shape, draw, n = key
    path = B.INPUTS/'inputs'/shape/'truth.json'
    if digest(path) != meta['sha256'][str(path.relative_to(B.ROOT))]:
        raise ValueError('TG-002 truth changed.')
    truth = S.State(curve_from(read(path)).coefficients*S.LENGTH, meta['contrast']*S.BACKGROUND_PERMITTIVITY)
    right = nearest(truth)
    if model.problem(right):
        raise ValueError('Drawing reference outside fit limits.')
    source = SOURCE.parent/'fits'/f'{shape}_{draw}_{n}_B.json'
    cross = unused(row, B.ROOT/source)
    ref = metrics(model, right, truth, row, cross)
    stats = dict(right=ref, right_q=right, cross_source=source, cross_sha256=digest(B.ROOT/source))
    for method, fit in fits.items():
        x = metrics(model, np.asarray(fit['q']), truth, row, cross)
        np.testing.assert_allclose([x['M'], x['M_fine'], x['penalty']],
                                   [fit['M'], fit['M_fine'], fit.get('penalty', 0.)], rtol=1.e-8, atol=1.e-7)
        if x['passes'] != fit['passes']:
            raise ValueError('Disagreement on the data check.')
        x.update(stationary=fit['stationary'], drop=fit['predicted_drop'], drop_fine=fit['predicted_drop_fine'],
                 above_right=x['cost'] > ref['cost'], above_right_fine=x['cost_fine'] > ref['cost_fine'])
        stats[method] = x
    if not np.isclose(stats['saved']['area'], row['capped_area'], atol=1.e-10, rtol=0.):
        raise ValueError('Saved A area error differs.')
    return stats


def replay(out, meta, key, site):
    shape, draw, n = key
    name = f'{shape}_{draw}_{n}_A.json'
    model = wider_model()
    row = saved(meta, *key)
    base = row['fit']
    started = perf_counter()
    wide = model.continue_fit(base, S.AnglePairs(row['pairs']), readings(row), T.ETA, detail=True)
    elapsed = perf_counter()-started
    wide['stationary'] = settled(wide)
    choices = select(base, wide)
    write(out/'fits'/name, dict(case=key, seconds=elapsed, fit=wide, choices=choices))
    fits = dict(saved=base, wider=wide)
    errors = {}
    if n < 6:
        pair = S.AnglePairs([site])
        predictions = {m: model.fields(np.asarray(f['q']), pair, fine=True)[0][:, 0] for m, f in fits.items()}
        after = saved(meta, shape, draw, n+1)
        if site != after['pairs'][-1]:
            raise ValueError('Wrong forecast site.')
        forecast = compare_next(row, after, predictions)
        write(out/'forecasts'/name, dict(forecast, choices=choices))
        errors = forecast['squared']
    scores = measure(model, meta, key, row, fits)
    for m in fits:
        scores[m]['next_mse'] = errors.get(m)
    scores.update(case=key, choices=choices, seconds=elapsed)
    write(out/'scores'/name, scores)
    return scores


def table_rows(rows):
    for key in sorted(rows):
        row = rows[key]
        shape, draw, n = key
        for method in ('saved', 'wider', 'right'):
            x = row[method]
            item = dict(shape=shape, draw=draw, pairs=n, method=method, start_settled=row['saved']['stationary'],
                        cost_rule=row['choices']['cost'], old_rule=row['choices']['settled'],
                        area_pct=100*x['area'], halved=x['area'] <= row['saved']['area']/2,
                        seconds=row['seconds'] if method == 'wider' else None)
            for field in ('N', 'fixed', 'M', 'M_fine', 'limit', 'passes', 'stationary', 'drop', 'drop_fine',
                          'penalty', 'cost', 'cost_fine', 'above_right', 'above_right_fine', 'slowest',
                          'cross_N', 'cross_mse', 'cross_line', 'cross_pass', 'next_mse'):
                item[field] = x.get(field)
            for order in EXTRA:
                item[f'penalty_{order:+d}'] = x['by_order'].get(order, 0.)
            yield item


def summary(rows):
    if len(rows) != 48 or sum(not x['saved']['stationary'] for x in rows.values() if not x['saved']['passes']) != 7:
        raise ValueError('Unexpected replay coverage or saved starts.')
    report = {}
    for shape in SHAPES:
        report[shape] = {}
        for n in COUNTS:
            group = [rows[shape, r, n] for r in DRAWS]
            block = {}
            for method in METHODS:
                answers = [x[x['choices'][method]] for x in group]
                area = np.mean([x['area'] for x in answers])
                improved = area <= np.mean([x['saved']['area'] for x in group])/2
                block[method] = dict(area=area, improved=improved,
                    recovered=improved and all(x['cross_pass'] for x in answers) if n == 6 else None,
                    wider_used=sum(x['choices'][method] == 'wider' for x in group),
                    settled_pass=sum(x['passes'] and x['stationary'] is True for x in answers),
                    unsettled_pass=sum(x['passes'] and x['stationary'] is False for x in answers),
                    untested_pass=sum(x['passes'] and x['stationary'] is None for x in answers),
                    failed=sum(not x['passes'] for x in answers),
                    cross_mse=np.mean([x['cross_mse'] for x in answers]),
                    cross_passes=sum(x['cross_pass'] for x in answers) if n == 6 else None,
                    next_mse=np.mean([x['next_mse'] for x in answers]) if n < 6 else None)
            report[shape][n] = block
    return report


def one_thread():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)


def run(out, workers=1, timing_only=False):
    start = perf_counter()
    out.mkdir(parents=True, exist_ok=False)
    files = (SOURCE, Path(__file__).relative_to(B.ROOT), Path(__file__).with_name('replay_fits.py').relative_to(B.ROOT))
    info = dict(status='running', started=utc(), timing_only=timing_only, workers=workers, threads_per_worker=1,
                source=SOURCE, sha256={str(p): digest(B.ROOT/p) for p in files}, extra=EXTRA,
                scales_m=wider_model().SCALES, nodes=[48, 96], noise=T.ETA,
                completed=[], failures=[], forecasts=0, fit_seconds=0.)
    rows = {}
    try:
        meta = verify_source()
        path = Path(meta['reference'])/'rescore_nearby.json'
        info['sha256'][str(path)] = digest(B.ROOT/path)
        sites = next_sites(B.ROOT/path)
        cases = [TIMING_CASE] if timing_only else [(s, r, n) for s in SHAPES for r in DRAWS for n in COUNTS]
        write(out/'state.json', info)
        with ProcessPoolExecutor(max_workers=workers, initializer=one_thread) as pool:
            pending = {pool.submit(replay, out, meta, k, sites.get(k)): k for k in cases}
            for future in as_completed(pending):
                key = pending[future]
                try:
                    rows[key] = future.result()
                except Exception:
                    info['failures'].append(dict(case=key, error=traceback.format_exc()))
                else:
                    info['completed'].append(key)
                    info['fit_seconds'] += rows[key]['seconds']
                    info['forecasts'] += int(key[-1] < 6)
                write(out/'state.json', info)
        if info['failures']:
            raise RuntimeError('See state.json for row failures.')
        table = list(table_rows(rows))
        with (out/'measurements.csv').open('x', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
        if not timing_only:
            write(out/'summary.json', summary(rows))
        info.update(status='complete')
    except Exception:
        info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        info.update(ended=utc(), seconds=perf_counter()-start)
        write(out/'state.json', info)
    print(len(rows), 'continuations,', info['forecasts'], 'forecasts in', info['seconds'], 'seconds')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, choices=range(1, 9), default=1)
    parser.add_argument('--timing-only', action='store_true', help='Only peanut, draw 2, three pairs.')
    args = parser.parse_args()
    run(args.out, args.workers, args.timing_only)
