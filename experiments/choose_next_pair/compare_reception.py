"""Activity 29. One modal trajectory per shape and arm, including the six-at-once control."""
import argparse
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np

from bem_inverse import FourierCurve
from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from . import adaptive_pairs as A, continuous_data as D, mixed_circle as M, modal_fit as MF
from . import scene as S, table as T
from .replay_fits import readings, utc

CROSSED = [(0, 1), (1, 2), (2, 0)]
FIXED = [(t, t) for t in range(0, 360, 60)]
ORDER = (0, 3, 1, 4, 2, 5)


def target(shape):
    return B.INPUTS/'inputs'/shape/'truth.json'


def physical(stations, arm):
    n = len(stations)
    if arm == 'F':
        assert stations == FIXED
        slots = [(i, i) for i in range(6)]
        noise = [(i, i) for i in ORDER]
    else:
        assert arm in ('X', 'R') and stations[:3] == list(A.C.INITIAL)
        slots = CROSSED+[(i, i) for i in range(3, n)]
        noise = slots
    links = [(stations[t][0], stations[r][1]) for t, r in slots]
    return slots, noise, links


def measure(stations, arm, ring, draw, previous):
    slots, noise_slots, links = physical(stations, arm)
    pairs = S.AnglePairs(links, repeated=True)
    data = ring.signal(pairs)+np.column_stack([draw[k] for k in noise_slots])
    if previous:
        np.testing.assert_array_equal(pairs.degrees[:-1], previous['pairs'])
        np.testing.assert_array_equal(data[:, :-1], readings(previous))
    return dict(stations=stations, slots=slots, noise_slots=noise_slots, pairs=pairs.degrees,
                real=data.real, imag=data.imag)


def validate(out, key, curve, prior):
    """Rebuild every reading and slider update. Record fine crossings independently of fitting."""
    shape, draw, n, arm = key
    name = M.filename(key)
    obs = read(out/'observations'/name)
    record = read(out/'fits'/name)
    assert obs['case'] == record['case'] == list(key)
    assert record['observations_sha256'] == digest(out/'observations'/name)
    assert record['complete'] == (n == 6)
    slots = [tuple(s) for s in obs['slots']]
    if arm == 'F':
        assert slots == [(j, j) for j in range(6)]
        np.testing.assert_array_equal(obs['stations'], FIXED)
    else:
        assert slots == CROSSED+[(i, i) for i in range(3, n)]
        np.testing.assert_array_equal(obs['stations'][:3], A.C.INITIAL)
    sites = obs['stations']
    pairs = S.AnglePairs([(sites[t][0], sites[r][1]) for t, r in slots], repeated=True)
    np.testing.assert_array_equal(pairs.degrees, obs['pairs'])
    data = readings(obs)
    assert data.shape == (5, n)
    noise = A.X.noise(M.W.SHAPES.index(shape), draw)
    slots_used = [(i, i) for i in ORDER] if arm == 'F' else slots
    np.testing.assert_array_equal(slots_used, obs['noise_slots'])
    check = D.fields(curve, 4., pairs, D.context(D.TRACE))+np.column_stack([noise[i] for i in slots_used])
    np.testing.assert_allclose(data, check, atol=1.e-12, rtol=0.)
    truth = S.State(curve.coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)
    model = M.L.stage_model(5)
    q = np.asarray(record['start'])
    states = dict(start=A.outline(model, q, truth))
    if prior:
        old = read(out/'observations'/prior)
        pick = read(out/'picks'/name)
        assert sites[:-1] == old['stations'] and sites[-1] == pick['pair']
        assert pick['previous_fit'] == digest(out/'fits'/prior)
        assert pick['previous_observations'] == digest(out/'observations'/prior)
        np.testing.assert_array_equal(data[:, :-1], readings(old))
        np.testing.assert_array_equal(q, read(out/'fits'/prior)['stages'][-1]['q'])
        assert 'warmup' not in record
        counts = (5,)
    else:
        np.testing.assert_array_equal(q, M.circle())
        q = np.asarray(record['warmup']['q'])
        assert not q[3:-1].any()
        states['warmup'] = A.outline(model, q, truth)
        counts = range(1, 6)
        if arm == 'R':
            other = M.filename((shape, draw, 3, 'X'))
            np.testing.assert_array_equal(data, readings(read(out/'observations'/other)))
            first = read(out/'fits'/other)
            np.testing.assert_array_equal(q, first['warmup']['q'])
            np.testing.assert_array_equal([s['q'] for s in record['stages']], [s['q'] for s in first['stages']])

    def misfit(x, count, cutoff):
        state = model.state(x)
        pred = D.fields(FourierCurve(state.coefficients/S.LENGTH), state.permittivity/S.BACKGROUND_PERMITTIVITY,
                        pairs, D.context(cutoff))
        return np.sum(abs((pred[:count]-data[:count])/T.ETA)**2)

    checks = []
    for j, end in zip(counts, record['stages'], strict=True):
        held = M.held_indices(M.BANDS[j-1])
        assert end['free'] == M.BANDS[j-1] and end['held'] == held.tolist()
        assert end['N'] == 2*n*j and end['valid']
        assert end['steps'] == len(end['accepted']) <= 120 and end['trials'] <= 300
        before = q
        update = MF.slider.SliderUpdate(S.LENGTH, device='cpu')
        previous_cost = end['start_M']+np.sum((q[9:-1]/model.SCALES)**2)
        for move in end['accepted']:
            space, _ = MF.prepare(q, held, update)
            q, _ = MF.trial(q, np.array(move['move']), held, space, update)
            np.testing.assert_array_equal(q, move['q'])
            np.testing.assert_array_equal(q[held], before[held])
            assert model.problem(q) is None and move['cost'] < previous_cost
            previous_cost = move['cost']
        np.testing.assert_array_equal(q, end['q'])
        start_m = misfit(before, j, 24)
        m, fine = [misfit(q, j, k) for k in MF.CUTOFFS]
        cost = m+np.sum((q[9:-1]/model.SCALES)**2)
        np.testing.assert_allclose([start_m, m, fine, cost, previous_cost],
                                   [end[k] for k in ('start_M', 'M', 'M_fine', 'objective', 'objective')],
                                   rtol=1.e-6, atol=1.e-12)
        limit = A.X.fitter.LINES['p95'](end['N'])
        assert (max(m, fine) <= limit) == end['passes']
        states[f'stage_{j}'] = A.outline(model, q, truth)
        checks.append(dict(count=j, start_M=start_m, M=m, M_fine=fine, cost=cost, limit=limit,
                           relative_cost_error=abs(cost-end['objective'])/cost, moves=end['steps']))
    final = states['stage_5']
    write(out/'scores'/name, dict(case=key, area_pct=100*min(2., final['errors']['area_error']),
          **final, states=states, replay=checks, passed=end['passes'], valid=end['valid'], limit=limit,
          values=end['N'], misfit=end['M'], fine_misfit=end['M_fine'], settled=end['stationary'],
          iterations=record['iterations'], seconds=record['seconds'], complete=n == 6,
          max_reading_error=np.max(abs(data-check))))


def path(out, shape, arm, progress, rival):
    curve = curve_from(read(target(shape)))
    ring = D.Ring(curve, 4.)
    draw = A.X.noise(M.W.SHAPES.index(shape), A.DRAW)
    stations = list(FIXED if arm == 'F' else A.C.INITIAL)
    past = previous = prior = None
    for n in range(len(stations), 7):
        key = shape, A.DRAW, n, arm
        name = M.filename(key)
        if previous:
            progress.update(incoming=n, phase='choice')
            links = physical(stations, arm)[2]
            if arm == 'X':
                pick = A.choose(A.layout(links, 'A'), 'A', previous['stages'][-1])
                pick.update(decision='information', rule='information@valley')
            else:
                pick = rival(out, key, links, previous, past)
            pick.update(case=key, stations=stations, slots=past['slots'], chosen=utc(),
                        previous_fit=digest(out/'fits'/prior), previous_observations=digest(out/'observations'/prior))
            write(out/'picks'/name, pick)
            if pick['decision'] == 'stop':
                progress.update(status='stopped', reason=pick['reason'])
                return
            stations = stations+[pick['pair']]
        progress.update(incoming=n, phase='measurement')
        past = measure(stations, arm, ring, draw, past)
        past.update(case=key, acquired=utc())
        write(out/'observations'/name, past)
        progress.update(phase='fit')
        record = dict(case=key, observations_sha256=digest(out/'observations'/name))
        try:
            A.continue_fit(S.AnglePairs(past['pairs'], repeated=True), readings(past), previous, record)
        finally:
            write(out/'fits'/name, record)
        progress.update(phase='checks')
        validate(out, key, curve, prior)
        progress.update(last=n)
        previous, prior = record, name
        print(name, stations[-1], record['stages'][-1]['passes'], flush=True)
    progress.update(status='complete', phase='done')


def run(out, arms, rival=None, sources=()):
    M.W.one_thread()
    out = out.resolve()
    extending = arms == ['R']
    out.mkdir(parents=True, exist_ok=extending)
    modules = [M, A, A.C, A.X, A.R, A.F, A.score]
    inputs = [Path(__file__), *M.fit_sources(), B.start_path(), *(target(s) for s in A.SHAPES),
              *(Path(m.__file__) for m in modules), *sources]
    state = out/'state.json'
    if extending:
        assert rival is not None
        meta = read(state)
        assert meta['arms'] == ['X', 'F']
        assert all(digest(p) == value for p, value in meta['sha256'].items())
        meta['arms'].append('R')
    else:
        assert arms == ['X', 'F']
        meta = dict(started=utc(), shapes=A.SHAPES, draw=A.DRAW, arms=arms, failures=[], paths={},
                    initial=A.C.INITIAL, crossed=CROSSED, fixed=FIXED, circle=M.circle(), contrast=4.,
                    frequencies=S.FREQUENCIES_HZ, bands=M.BANDS, noise=T.ETA, device='cpu', threads=1,
                    sha256={}, **MF.METHOD)
    meta['sha256'].update({str(p.relative_to(B.ROOT)): digest(p) for p in inputs})
    meta.update(status='running')
    write(state, meta)
    for arm in arms:
        for shape in A.SHAPES:
            progress = dict(started=utc(), status='running', last=None, incoming=None, phase='initial')
            meta['paths'][f'{shape}_{arm}'] = progress
            write(state, meta)
            tic = perf_counter()
            try:
                path(out, shape, arm, progress, rival)
            except Exception as exc:
                progress.update(status='failed', reason=str(exc))
                failure = out/'failures'/f'{shape}_2_{arm}.json'
                write(failure, dict(shape=shape, arm=arm, **progress, traceback=traceback.format_exc()))
                meta['failures'].append(str(failure.relative_to(B.ROOT)))
                print(shape, arm, traceback.format_exc(), flush=True)
            progress.update(ended=utc(), seconds=perf_counter()-tic)
            write(state, meta)
    assert all(digest(p) == value for p, value in meta['sha256'].items())
    meta['sha256'].update({str(p.relative_to(B.ROOT)): digest(p) for p in sorted(out.rglob('*'))
                            if p.is_file() and p != state})
    write(state, dict(meta, status='failed' if meta['failures'] else 'complete', ended=utc()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--arms', nargs='+', choices=('X', 'F'), required=True)
    args = parser.parse_args()
    run(args.out, args.arms)
