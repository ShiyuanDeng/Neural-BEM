"""Activity 17. One circle and five nested frequency sets per frozen A prefix."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from functools import lru_cache
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from bem_inverse.io import digest, read, write
from experiments.benchmark import campaign as B

from . import replay_wider_a as W
from . import scene as S
from . import table as T
from .replay_fits import readings, utc

PREVIOUS = Path('results/active_sensing/2026-12-29_replay_wider_a')
PROBED = {('star', 2, 6), ('asymmetric', 3, 4)}
COST_TOLERANCE = 1.
NAMES = ('saved', 'previous', 'ladder', 'diagnostic')


def cohort(key):
    if key[0] in ('circle', 'kite'):
        return 'control'
    return 'probed' if key in PROBED else 'new'


def circle(q):
    start = np.zeros(28)
    start[:3], start[-1] = q[:3], q[-1]
    return start


@lru_cache(None)
def stage_model(count):
    """Use the unchanged 28-number fit on a prefix of the frequency table."""
    model = W.wider_model()
    if count < len(S.FREQUENCIES_HZ):
        @lru_cache(None)
        def prefix(size, fine=False):
            if size != 28:
                raise ValueError('The ladder needs a wider state.')
            return model.DetailedModel(96 if fine else 48, frequencies=range(count))
        model.model = prefix
    return model


def continue_from(q, pairs, data):
    model = stage_model(len(data))
    initial = model.evaluate(q, pairs, data, T.ETA)[0]
    fit = model.continue_fit(dict(q=q, valid=True, M=initial, stationary=False), pairs, data, T.ETA)
    fit['stationary'] = W.settled(fit)
    return fit


def ladder(base, pairs, data, path):
    """One trajectory only. Never reset between frequencies, even after a stalled stage."""
    q = circle(base['q'])
    record = dict(start=q, stages=[])
    for count in range(1, 6):
        fit = continue_from(q, pairs, data[:count])
        q = np.asarray(fit['q'])
        record['stages'].append(fit)
        write(path, record)
    return fit


def weighted_line(weights):
    """95% point of a weighted sum of independent squared standard normals.

    Invert the characteristic function. At least 240 weights are one at six
    pairs, making the omitted tail beyond t=1 negligible.
    """
    weights = np.asarray(weights, float)
    if len(weights) != 300 or np.min(weights) < 1.:
        raise ValueError('Expected 300 unused components plus propagated uncertainty.')

    def difference(x):
        def integrand(t):
            z = 2*t*weights
            phase = .5*np.arctan(z).sum()-t*x
            return np.exp(-.25*np.log1p(z*z).sum())*np.sin(phase)/t
        integral, err = quad(integrand, 0., 1., epsabs=2.e-9, limit=400)
        if err > 1.e-6:
            raise ArithmeticError('Unresolved unused-reading percentile.')
        return .5-integral/np.pi-.95

    return brentq(difference, 0., weights.sum()+8*np.sqrt(2*weights@weights))/len(weights)


def noise_line(model, q, pairs, links):
    """Linearised prediction error from the fit and a new independent measurement."""
    def design(sites):
        _, jac = model.fields(q, sites, jacobian=True)
        return np.vstack((jac.real, jac.imag)).reshape(-1, len(q))/T.ETA

    a, b = design(pairs), design(links)
    regularizer = np.zeros(len(q))
    if len(q) == 28:
        regularizer[9:-1] = 1/model.SCALES
    # Solve once for the response to every unit of paired data noise.
    scale = np.r_[np.full(len(q)-1, .001), .01]
    augmented = np.vstack((a, np.diag(regularizer)))*scale
    sensitivity = np.linalg.lstsq(augmented, np.eye(len(augmented), len(a)), rcond=None)[0]
    singular = np.linalg.svd((b*scale)@sensitivity, compute_uv=False)
    # The unused covariance is identity plus a low-rank positive term.
    weights = np.ones(len(b))
    weights[:len(singular)] += singular**2
    return dict(expected=weights.mean(), adjusted_line=weighted_line(weights))


def reference_gap(model, pairs, ladder_q, diagnostic_q, trial, ref):
    differences = [trial[k]-ref[k] for k in ('cost', 'cost_fine')]
    if max(map(abs, differences)) <= COST_TOLERANCE:
        label = 'matched'
    elif max(differences) > COST_TOLERANCE:
        label = 'higher'
    else:
        label = 'lower'
    y, z = [model.fields(q, pairs, fine=True)[0] for q in (ladder_q, diagnostic_q)]
    return dict(cost_gap=differences[0], fine_gap=differences[1], comparison=label,
                paired_distance=float(np.sum(np.abs((y-z)/T.ETA)**2)),
                outline_distance=W.score.errors(model.state(ladder_q), model.state(diagnostic_q))['area_error'])


def search(out, meta, key, site):
    """Freeze the paired search and forecast. The diagnostic runs in a separate phase."""
    shape, draw, n = key
    name = f'{shape}_{draw}_{n}_A.json'
    row = W.saved(meta, *key)
    base = row['fit']
    path = out/'fits'/name
    tic = perf_counter()
    final = ladder(base, S.AnglePairs(row['pairs']), readings(row), path)
    choices = W.select(base, final)
    decisions = {m: ('ladder' if v == 'wider' else 'saved') for m, v in choices.items() if m in ('cost', 'settled')}
    record = read(path)
    record.update(case=key, choices=decisions, seconds=perf_counter()-tic)
    write(path, record)
    if n < 6:
        model = stage_model(5)
        pending = S.AnglePairs([site])
        predictions = {m: model.fields(np.asarray(f['q']), pending, fine=True)[0][:, 0]
                       for m, f in (('saved', base), ('ladder', final))}
        after = W.saved(meta, shape, draw, n+1)
        if site != after['pairs'][-1]:
            raise ValueError('Wrong forecast site.')
        write(out/'forecasts'/name, W.compare_next(row, after, predictions))
    return record['seconds']


def diagnose(out, meta, key, site):
    """No return path into search. The right-outline continuation cannot supply an answer."""
    shape, draw, n = key
    name = f'{shape}_{draw}_{n}_A.json'
    record = read(out/'fits'/name)
    final = record['stages'][-1]
    row = W.saved(meta, *key)
    pairs = S.AnglePairs(row['pairs'])
    model = stage_model(5)
    prev = read(B.ROOT/PREVIOUS/'scores'/name)
    earlier = read(B.ROOT/PREVIOUS/'fits'/name)['fit']
    ref = continue_from(np.array(prev['right_q']), pairs, readings(row))
    write(out/'diagnostic'/name, ref)
    fits = dict(saved=row['fit'], previous=earlier, ladder=final, diagnostic=ref)
    scores = W.measure(model, meta, key, row, fits)
    if scores['cross_sha256'] != prev['cross_sha256']:
        raise ValueError('Unused input differs from activity 16.')
    np.testing.assert_allclose(scores['right_q'], prev['right_q'], rtol=0, atol=1.e-12)
    for method, old in (('saved', 'saved'), ('previous', 'wider')):
        for field in ('M', 'M_fine', 'cost', 'area', 'cross_mse'):
            np.testing.assert_allclose(scores[method][field], prev[old][field], atol=1.e-8, rtol=1.e-8)
        scores[method]['next_mse'] = prev[old]['next_mse']
    if n == 6:
        links, _ = W.unused(row, B.ROOT/scores['cross_source'])
        for m, f in fits.items():
            x = scores[m]
            x.update(noise_line(model, np.array(f['q']), pairs, links))
            x['adjusted_pass'] = x['cross_mse'] <= x['adjusted_line']
    else:
        forecast = read(out/'forecasts'/name)['squared']
        np.testing.assert_allclose(forecast['saved'], scores['saved']['next_mse'], atol=1.e-9)
        scores['ladder']['next_mse'] = forecast['ladder']
    scores.update(reference_gap(model, pairs, np.array(final['q']), np.array(ref['q']),
                                scores['ladder'], scores['diagnostic']))
    scores.update(case=key, cohort=cohort(key), choices=record['choices'],
                  seconds=record['seconds'], diagnostic_seconds=ref['seconds'])
    write(out/'scores'/name, scores)
    return ref['seconds']


def measurements(rows):
    for row in rows:
        s, r, n = row['case']
        for m in NAMES:
            x = row[m]
            item = dict(shape=s, draw=r, pairs=n, cohort=row['cohort'], method=m,
                        start_settled=row['saved']['stationary'], cost_rule=row['choices']['cost'],
                        old_rule=row['choices']['settled'], area_pct=100*x['area'],
                        halved=x['area'] <= row['saved']['area']/2, right_cost=row['right']['cost'],
                        right_cost_fine=row['right']['cost_fine'])
            for field in ('N', 'fixed', 'M', 'M_fine', 'limit', 'passes', 'stationary', 'drop', 'drop_fine',
                          'penalty', 'cost', 'cost_fine', 'slowest', 'cross_N', 'cross_mse', 'cross_line',
                          'cross_pass', 'expected', 'adjusted_line', 'adjusted_pass', 'next_mse'):
                item[field] = x.get(field)
            for field in ('cost_gap', 'fine_gap', 'comparison', 'paired_distance', 'outline_distance', 'seconds'):
                item[field] = row[field] if m == 'ladder' else None
            for order in W.EXTRA:
                item[f'penalty_{order:+d}'] = x['by_order'].get(str(order), 0.)
            yield item


def summarise(rows):
    result = {}
    for s in W.SHAPES:
        result[s] = counts = {}
        for n in W.COUNTS:
            g = [x for x in rows if x['case'][0] == s and x['case'][2] == n]
            assert sorted(x['case'][1] for x in g) == list(W.DRAWS)
            counts[n] = dict(probed=sum(x['cohort'] == 'probed' for x in g))
            for method in (*NAMES, 'cost', 'settled'):
                answers = [x[x['choices'].get(method, method)] for x in g]
                area = np.mean([x['area'] for x in answers])
                improved = area <= np.mean([x['saved']['area'] for x in g])/2
                counts[n][method] = dict(area=area, improved=improved,
                    passes=sum(x['passes'] for x in answers),
                    settled_pass=sum(x['passes'] and x['stationary'] is True for x in answers),
                    untested=sum(x['stationary'] is None for x in answers),
                    cross_mse=np.mean([x['cross_mse'] for x in answers]),
                    next_mse=np.mean([x['next_mse'] for x in answers]) if n < 6 and method != 'diagnostic' else None,
                    recovered=improved and all(x['adjusted_pass'] for x in answers) if n == 6 else None,
                    recovered_plain=improved and all(x['cross_pass'] for x in answers) if n == 6 else None)
    return result


def run(out, workers):
    start = perf_counter()
    out.mkdir(parents=True, exist_ok=False)
    files = [Path(__file__).relative_to(B.ROOT), Path(W.__file__).relative_to(B.ROOT), W.SOURCE,
             PREVIOUS/'state.json', PREVIOUS/'measurements.csv']
    info = dict(started=utc(), status='running', workers=workers, threads_per_worker=1, noise=T.ETA,
                frequencies=S.FREQUENCIES_HZ, probed=sorted(PROBED), nodes=[48, 96], extra=W.EXTRA,
                tolerance=COST_TOLERANCE, previous=PREVIOUS, failures=[], search=[], diagnose=[])
    try:
        meta = W.verify_source()
        angle_path = Path(meta['reference'])/'rescore_nearby.json'
        sites = W.next_sites(B.ROOT/angle_path)
        info['sha256'] = {str(p): digest(B.ROOT/p) for p in files+[angle_path]}
        cases = [(s, r, n) for s in W.SHAPES for r in W.DRAWS for n in W.COUNTS]
        with ProcessPoolExecutor(max_workers=workers, initializer=W.one_thread) as pool:
            for phase in (search, diagnose):
                label = phase.__name__
                info['phase'] = label
                write(out/'state.json', info)
                tasks = {pool.submit(phase, out, meta, k, sites.get(k)): k for k in cases}
                for future in as_completed(tasks):
                    key = tasks[future]
                    try:
                        elapsed = future.result()
                    except Exception:
                        info['failures'].append(dict(phase=label, case=key, error=traceback.format_exc()))
                    else:
                        info[label].append(dict(case=key, seconds=elapsed))
                    write(out/'state.json', info)
                print(label, len(info[label]), 'finished after', perf_counter()-start, 'seconds', flush=True)
                if info['failures']:
                    raise RuntimeError(f'{label} failed. See state.json.')
        rows = [read(p) for p in sorted((out/'scores').glob('*_A.json'))]
        write(out/'summary.json', summarise(rows))
        with (out/'measurements.csv').open('x', newline='') as handle:
            table = list(measurements(rows))
            writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
        info.update(status='complete', phase=None)
    except Exception:
        info.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        write(out/'state.json', dict(info, ended=utc(), seconds=perf_counter()-start))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, choices=range(1, 7), default=1)
    args = parser.parse_args()
    run(args.out, args.workers)
