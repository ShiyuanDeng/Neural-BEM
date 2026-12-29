"""Activities 12 and 14. Listen across ring pairs, keeping Tx and Rx roles during placement."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
from scipy.optimize import minimize
import torch

from bem_inverse.io import curve_from, digest, portable, read, write
from experiments.benchmark import campaign as benchmark
from . import checked_fit as K
from . import checked_rule
from . import compare_checked as previous
from . import compare_continuous as original
from . import continuous as C
from . import continuous_data as D
from . import rules as R
from . import scene as S
from . import score as E
from . import table as T

BASE = Path('results/active_sensing/2026-12-29_ring_pairs_no_material_limit')
SITE_TOL = .001  # degrees, for identifying duplicate links only
GRID = np.array([(t, r) for t in C.SITES for r in C.SITES])
LEGACY_LIMIT, LIMIT = 84, 132


def arrivals(n):
    """Indices of the links opened by adding pair n, diagonal first."""
    k = n-1
    return [(k, k)] + [(j, k) for j in range(k)] + [(k, j) for j in range(k)]


@dataclass
class Layout:
    stations: list  # ordered Tx, Rx, unlike the reciprocal field rows
    slots: list  # first Tx and Rx indices for each distinct reading
    links: list  # actual angles for those indices
    exact: int  # distinct without merging numerical near-coincidence


def layout(stations, tolerance=SITE_TOL):
    stations = (np.asarray(stations, float) % 360.).tolist()
    sites, indices = [], []
    for pair in stations:
        ids = []
        for angle in pair:
            for j, other in enumerate(sites):
                if C.gap((angle, other)) <= tolerance:
                    break
            else:
                j = len(sites)
                sites.append(angle)
            ids.append(j)
        indices.append(ids)
    seen, exact, slots, links = set(), set(), [], []
    for n in range(1, len(stations)+1):
        for t, r in arrivals(n):
            link = (stations[t][0], stations[r][1])
            exact.add(tuple(sorted(link)))
            key = tuple(sorted((indices[t][0], indices[r][1])))
            if key not in seen:
                slots.append((t, r))
                links.append(link)
                seen.add(key)
    return Layout(stations, slots, links, len(exact))


def noise(number, repeat):
    """One draw per ordered slot, with the first six draws reserved for A's pairs."""
    slots = [(i, i) for i in range(6)] + [(i, j) for i in range(6) for j in range(6) if i != j]
    return dict(zip(slots, D.noise(number, repeat, len(slots)).T))


def precision(rows):
    return rows.T @ rows + np.diag(1/R.PRIOR**2)


def log_volume(matrix):
    """Negative log uncertainty volume, up to a common additive constant."""
    return np.log(np.diagonal(np.linalg.cholesky(matrix), axis1=-2, axis2=-1)).sum(-1)


def information_at_a(q, own, mixed, joint):
    """Compare three designs at one frozen fit, and a matched count of repeat exposures."""
    def rows(links):
        return C.jacobian_rows(K.model(S.NUMBERS), q, links, T.ETA).reshape(-1, S.NUMBERS)

    a = rows(own)
    base = log_volume(precision(a))
    repeats = a * np.sqrt(len(mixed)/len(own))
    return dict(count=log_volume(precision(repeats))-base,
                B=log_volume(precision(rows(mixed)))-base,
                C=log_volume(precision(rows(joint)))-base)


class JointGain:
    """Only past observations enter the fitted states. Score all fresh links as one block."""

    def __init__(self, current, fit):
        self.current = current
        self.gain = C.Gain(K.model(S.NUMBERS), current.links, fit['q'], fit['M'], T.ETA)
        self.before = np.stack([precision(a) for a in self.gain.past])
        self.base = log_volume(self.before)
        self.evaluations = 0

    def __call__(self, candidates):
        self.evaluations += len(candidates)
        groups = [layout(self.current.stations+[pair]).links[len(self.current.links):]
                  for pair in candidates]
        # Evaluate each common field row once, including when group sizes differ.
        flat = [link for group in groups for link in group]
        if not flat:
            return np.zeros(len(groups))
        links, inverse = np.unique(S.canonical_degrees(flat), axis=0, return_inverse=True)
        jac = C.jacobian_rows(self.gain.model, self.gain.states, links, T.ETA)
        blocks = jac.swapaxes(-2, -1) @ jac
        result = np.broadcast_to(self.before[:, None], (len(jac), len(groups), S.NUMBERS, S.NUMBERS)).copy()
        counts = [len(g) for g in groups]
        # Add one information matrix per retained reading, including repeated indices across candidates.
        np.add.at(result.swapaxes(0, 1), np.repeat(np.arange(len(groups)), counts),
                  blocks[:, inverse.ravel()].swapaxes(0, 1))
        return (log_volume(result)-self.base[:, None]).mean(0)


def choose(current, fit):
    """Both directions on the grid. Refine in ordered, periodic Tx and Rx coordinates."""
    start = perf_counter()
    if not fit['valid']:
        pair = checked_rule.fixed_pair(current.stations)
        return dict(pair=pair, gap_deg=C.gap(pair), reason='fallback', seconds=perf_counter()-start)
    score = JointGain(current, fit)
    values = score(GRID)
    gaps = np.array([C.gap(pair) for pair in GRID])
    if not np.isfinite(values).all():
        raise ArithmeticError('Nonfinite grid score')
    seeds = {}
    for name, mask in [('grid', gaps >= 0), ('close', gaps == 10), ('same', gaps == 0)]:
        index = int(np.argmax(np.where(mask, values, -np.inf)))
        seeds.setdefault(index, name)
    best = int(values.argmax())
    pair, value = GRID[best], values[best]
    refinements = []
    step = 1.e-5*np.eye(2)

    def objective(x):
        centre, *sides = score(np.rad2deg(np.vstack((x, x+step, x-step))) % 360.)
        high, low = np.split(np.array(sides), 2)
        return -centre, (low-high)/(2*step[0, 0])

    for index, name in seeds.items():
        opt = minimize(objective, np.deg2rad(GRID[index]), jac=True, method='BFGS',
                       options=dict(gtol=1.e-6, maxiter=20))
        end = np.rad2deg(opt.x) % 360.
        refinements.append(dict(seed=name, start=GRID[index], start_gain=values[index],
                                end=end, gain=-opt.fun, status=opt.status, steps=opt.nit))
        if -opt.fun > value:
            pair, value = end, -opt.fun
    if not np.isfinite(value) or value <= 0:
        raise ArithmeticError('No positive joint gain')
    return dict(pair=pair.tolist(), gain=value, gap_deg=C.gap(pair), reason='joint',
                refinements=refinements, evaluations=score.evaluations, halved=score.gain.halved,
                end_problems=score.gain.end_problems, seconds=perf_counter()-start)


def baseline():
    meta = read(BASE/'run.json')
    assert meta['status'] == 'complete' and meta['noise'] == T.ETA
    assert meta['initial'] == np.asarray(C.INITIAL_10).tolist()
    assert meta['frequencies_hz'] == list(S.FREQUENCIES_HZ) and meta['contrast'] == original.CONTRAST
    for path, expected in meta['sha256'].items():
        # Activity 14 changed the start and fallback prefix in these four files.
        # Still require the same inputs, measurement model, score and fit.
        if Path(path).stem in ('continuous', 'checked_rule', 'compare_checked', 'compare_continuous'):
            continue
        if digest(path) != expected:
            raise ValueError(f'Activity 11 source or input changed: {path}')
    with (BASE/'steps.jsonl').open() as stream:
        rows = {(r['shape'], r['repeat'], r['n']): r for r in map(json.loads, stream)
                if r['policy'] in ('shared', 'old_free')}
    assert len(rows) == 48 and all(r['valid'] for r in rows.values())
    return rows


def fit_once(initial, pairs, data):
    """Same fit and conditional continuation as compare_checked.histories."""
    row = original.fit_row(initial, pairs, data)
    first = row['fit']
    if row['valid'] and not first['stationary']:
        row['before_continuation'] = first
        row['fit'] = K.continue_fit(first, pairs, data, T.ETA)
        row['seconds'] += row['fit']['seconds']
    if not row['valid']:
        row['fit'] = dict(first, valid=False, passes=False, stationary=False)
    return row


def readings(row):
    return np.asarray(row['real']) + 1j*np.asarray(row['imag'])


def measure(ring, current, draw, past, paired=None):
    links = S.AnglePairs(current.links)
    data = ring.signal(links) + np.column_stack([draw[slot] for slot in current.slots])
    if paired is not None:
        own = [current.slots.index((i, i)) for i in range(len(current.stations))]
        # Batch sizes may change the last bit of the modal prediction.
        np.testing.assert_allclose(data[:, own], readings(paired), rtol=0., atol=1.e-12)
        data[:, own] = readings(paired)
    if past:
        n = len(past['pairs'])
        np.testing.assert_array_equal(links.degrees[:n], past['pairs'])
        np.testing.assert_allclose(data[:, :n], readings(past), atol=1.e-12, rtol=0.)
        data[:, :n] = readings(past)
    return links, data


def check_start(fit, links):
    """Check the first fitted states, their neighbours, and all ten local derivative columns."""
    assert fit['valid'] and fit['N'] == 10*len(links)
    q = np.asarray(fit['q'])
    model = K.model(S.NUMBERS)
    gain = C.Gain(model, links, q, fit['M'], T.ETA)
    assert not any(gain.end_problems)
    assert all(np.linalg.norm(end-q) > 1.e-10 for end in gain.states[1:])
    trial = [(55.,55.), (55.,71.)]
    scores = gain(trial) if len(links) == 3 else JointGain(layout(C.INITIAL), fit)(trial)
    assert np.all(np.isfinite(scores)) and np.all(scores > 0)
    pairs = S.AnglePairs(links)
    _, jac = K.fields(q, pairs, jacobian=True)
    errors = []
    for i,h in enumerate(np.r_[np.full(9, 1.e-7), 1.e-6]):
        step = h*np.eye(S.NUMBERS)[i]
        fd = (K.fields(q+step, pairs)[0]-K.fields(q-step, pairs)[0])/(2*h)
        errors.append(np.linalg.norm(fd-jac[...,i])/np.linalg.norm(fd))
    if not np.all(np.array(errors)<.001):
        raise ArithmeticError(f'Derivative check failed: {errors}')
    return dict(states=gain.states, scores=scores, relative_errors=errors, largest_relative_error=max(errors))


def paired_design(old):
    if old is None:
        stations, pick = list(C.INITIAL), None
    else:
        pick = previous.select('old_free', old)
        stations = old['pairs']+[pick['pair']]
    return Layout(stations, [(i,i) for i in range(len(stations))], stations, len(stations)), pick


def run(out, resume_from=None, legacy_start=False):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    legacy_start = legacy_start or resume_from is not None
    saved = baseline() if legacy_start else {}
    limit = LEGACY_LIMIT if legacy_start else LIMIT
    inputs = list(read(BASE/'run.json')['sha256']) + [BASE/'steps.jsonl', BASE/'run.json', Path('experiments/choose_next_pair/cross_pair.py')]
    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    info = dict(started=original.utc(), status='running', fits=0, baseline=BASE if legacy_start else None,
                initial=C.INITIAL_10 if legacy_start else C.INITIAL,
                sha256={str(p): digest(p) for p in inputs},
                shapes=previous.SHAPES, draws=previous.REPEATS, site_tolerance_deg=SITE_TOL,
                noise=T.ETA, threads=1, frequencies=S.FREQUENCIES_HZ, contrast=original.CONTRAST)

    recovered = {}
    if resume_from:
        failed = read(resume_from/'state.json')
        assert failed['fits'] == 2 and failed['current'] == ['circle', 2, 4, 'C']
        assert failed['status'] == 'failed'
        first = read(resume_from/'steps.jsonl')
        assert (first['shape'], first['repeat'], first['n']) == ('circle', 2, 3)
        recovered['circle', 2, 3, 'B'] = first['B']
        recovered['circle', 2, 4, 'B'] = None
        info.update(resumed_from=resume_from, fits=failed['fits'], missing=['circle', 2, 4, 'B'])

    def save_state():
        write(out/'state.json', dict(info, seconds=perf_counter()-start))

    save_state()
    try:
        initial = curve_from(read(benchmark.start_path()))
        checks = {}
        with (out/'steps.jsonl').open('x') as stream:
            for number, shape in enumerate(previous.SHAPES):
                curve = curve_from(read(benchmark.INPUTS/'inputs'/shape/'truth.json'))
                ring = D.Ring(curve, original.CONTRAST)
                truth = S.State(curve.coefficients*S.LENGTH, original.CONTRAST*S.BACKGROUND_PERMITTIVITY)
                for repeat in previous.REPEATS:
                    draw = noise(number, repeat)
                    past = {}
                    for n in range(3, 7):
                        now = {}
                        if legacy_start:
                            now['A'] = saved[shape, repeat, n]
                        for arm in ('ABC' if n > 3 else 'AB'):
                            if arm in now:
                                continue
                            info.update(current=[shape, repeat, n, arm])
                            save_state()
                            if info['fits'] >= limit or perf_counter()-start > original.SECONDS:
                                raise TimeoutError('Cross-pair budget')
                            pick = None
                            if arm == 'A':
                                current, pick = paired_design(past.get('A'))
                            elif arm == 'B':
                                current = mixed = layout(now['A']['pairs'])
                            else:
                                old = past['C']
                                pick = choose(layout(old['stations']), old['fit'])
                                current = layout(old['stations']+[pick['pair']])
                            links, data = measure(ring, current, draw, past.get(arm), now.get('A') if arm == 'B' else None)
                            key = shape, repeat, n, arm
                            if key in recovered:
                                now[arm] = recovered[key]
                                if now[arm]:
                                    np.testing.assert_array_equal(readings(now[arm]), data)
                                continue
                            info['fits'] += 1
                            save_state()
                            row = fit_once(initial, links, data)
                            errors = E.errors(S.state(row['fit']['q']), truth) if row['valid'] else None
                            now[arm] = dict(row, stations=current.stations, slots=current.slots,
                                            exact=current.exact, pick=pick, errors=errors,
                                            capped_area=min(errors['area_error'], 2.) if errors else 2.)
                            write(out/'fits'/f'{shape}_{repeat}_{n}_{arm}.json', now[arm])
                            assert row['fit']['N'] == 2*data.size
                        if n == 3:
                            now['C'] = now['B']
                            if info['fits'] == 2 and not legacy_start:
                                tests = {arm: check_start(now[arm]['fit'], now[arm]['pairs']) for arm in 'AB'}
                                write(out/'start_checks.json', tests)
                        a = now['A']
                        gains = information_at_a(a['fit']['q'], a['pairs'], mixed.links, now['C']['pairs'])
                        record = dict(shape=shape, repeat=repeat, n=n, gains=gains,
                                      B=now['B'] is not None, C=n > 3)
                        stream.write(json.dumps(portable(record), allow_nan=False, separators=(',', ':'))+'\n')
                        stream.flush()
                        past.update({arm: row for arm, row in now.items() if row})
                        save_state()
                    print(shape, repeat, info['fits'], round(perf_counter()-start, 2), flush=True)
                checks[shape] = ring.check()
                write(out/'checks.json', checks)
                if not checks[shape]['passed']:
                    raise ArithmeticError(f'Scattered field check failed for {shape}')
        info.update(status='complete', current=None)
    except Exception:
        info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        info.update(ended=original.utc())
        save_state()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--resume-from', type=Path)
    parser.add_argument('--legacy-start', action='store_true', help='Reuse paired activity 11 with 10 degree starts.')
    args = parser.parse_args()
    run(args.out, args.resume_from, args.legacy_start)
