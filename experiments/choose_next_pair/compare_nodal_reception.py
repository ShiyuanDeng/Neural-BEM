"""Activity 35. Page 26's nodal method for both adaptive rules and the fixed controls."""
from importlib.util import module_from_spec
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from . import compare_reception as C, delay_shape_modes as H, sample_reception as R
from . import continuous_data as D, ladder_a as L, scene as S, table as T
from .frozen_placement import adaptive_pairs as A, mixed_circle as M, recorded_path
from .replay_fits import readings, utc

BASE = Path('results/active_sensing')
CROSSED = BASE/'2026-12-30_start_with_crossed_pairs'
OUT = BASE/'2026-12-30_compare_nodal_reception'
HOLD = H.SCHEDULES['hold']
METHOD = dict(solver='nodal', nodes=[48, 96], warmup_solver='modal_muller', warmup_update='slider')


def private(module):
    """Like replay_wider_a.wider_model, isolate the experiment's bindings from shared code."""
    copy = module_from_spec(module.__spec__)
    module.__spec__.loader.exec_module(copy)
    return copy


class Gap(R.Gap):
    """Activity 29's compensated gap with the nodal fields used by X. Solve each antenna once."""
    def __init__(self, q, other, old):
        self.q, self.other, self.old = q, other, old

    def rows(self, degrees):
        model = L.stage_model(5).model(28)
        angles, index = np.unique(S.canonical_degrees(degrees), return_inverse=True)
        tx, rx = index.reshape(-1, 2).T
        sites = S.RING_RADIUS*np.exp(1j*np.deg2rad(angles))
        first = model.solve(model.tensor(self.q), sites, derivative=True)
        second = model.solve(model.tensor(self.other), sites, derivative=False)
        value, jac = model.rows(first, tx, rx, jacobian=True)
        diff = model.rows(second, tx, rx)[0]-value
        return R.traces(jac[0].numpy()), R.traces(diff[0].numpy())


def sample_rule():
    """Keep sampling, tests, search and tie breaks intact. Use a private nodal backend."""
    rule = private(R)
    model = L.stage_model(5)

    class Nodal:
        state = staticmethod(model.state)
        fields = staticmethod(model.fields)

        @staticmethod
        def misfit(x, pairs, data, fine):
            value = model.fields(x, pairs, fine=fine)[0]
            m = np.sum(abs((value-data)/T.ETA)**2)
            checked.append(perf_counter()-started)
            return m

    def minimize(*args, **kwargs):
        times = []
        opt = R.minimize(*args, **kwargs, callback=lambda x: times.append(perf_counter()-started))
        refinements.append(times)
        return opt

    class TimedGap(Gap):
        def __call__(self, candidates):
            if not scores:
                times['before_grid'] = perf_counter()-started
            value = super().__call__(candidates)
            scores.append(perf_counter()-started)
            return value

    rule.MF, rule.Gap, rule.minimize = Nodal, TimedGap, minimize
    started = None
    checked, refinements, scores, times = [], [], [], {}

    def choose(links, end, data):
        nonlocal started
        checked.clear()
        refinements.clear()
        scores.clear()
        times.clear()
        started = perf_counter()
        pick = rule.choose(links, end, data)
        for trial, when in zip((t for p in pick['pool'] for t in p['attempts']), checked, strict=True):
            trial['checked_seconds'] = when
        for result, steps in zip(pick['refinements'], refinements, strict=True):
            result['iteration_seconds'] = steps
        for call, when in zip((t for r in pick['refinements'] for t in r['trace']), scores[1:], strict=True):
            call['elapsed_seconds'] = when
        if scores:
            pick.update(before_grid_seconds=times['before_grid'], grid_done_seconds=scores[0])
        return pick

    return choose


def stage(driver, q, pairs, data):
    """Observe the private nodal step and its strict cost test, including rejected trials."""
    model = L.stage_model(len(data))
    step, evaluate = model.step, model.evaluate
    trials, accepted = [], []
    current = None

    def propose(x, values, damping):
        nonlocal current
        move, drop = step(x, values, damping)
        if damping:
            current = values[1]
            trials.append(dict(damping=damping, proposed_seconds=perf_counter()-start,
                               move=move))
        return move, drop

    def observe(x, *args, fine=False):
        values = evaluate(x, *args, fine=fine)
        if current is not None and not fine:
            when = perf_counter()-start
            trials[-1].update(cost=values[1], evaluated_seconds=when)
            if values[1] < current:
                accepted.append(dict(q=x.copy(), trial=len(trials), cost=values[1], M=values[0],
                                     elapsed_seconds=when))
        return values

    model.step, model.evaluate = propose, observe
    try:
        start = perf_counter()
        end = driver.frequency_stage(q, pairs, data)
        elapsed = perf_counter()-start
    finally:
        model.step, model.evaluate = step, evaluate
    # The inner clock in checked_fit starts after the entry loss. Include it in the stage time.
    end.update(accepted=accepted, trial_log=trials, inner_seconds=end['seconds'], seconds=elapsed)
    return end


def source(path):
    return dict(source=path, source_sha256=digest(path))


def previous(name):
    return dict(previous_fit=digest(OUT/'fits'/name), previous_observations=digest(OUT/'observations'/name))


def copy_crossed(shape, arm):
    """Translate the saved one-link station convention to physical site slots. Keep actual clocks."""
    for n in range(3, 7 if arm == 'X' else 4):
        key = shape, A.DRAW, n, arm
        name, old = M.filename(key), M.filename((*key[:3], 'X'))
        path = CROSSED/'observations'/old
        obs = read(path)
        assert obs['stations'][:3] == read(CROSSED/'state.json')['initial']
        sites = list(A.C.INITIAL)+obs['stations'][3:]
        slots, noise, links = C.physical(sites, arm)
        np.testing.assert_array_equal(obs['stations'], links)
        if n > 3:
            pick_path = CROSSED/'picks'/old
            pick = read(pick_path)
            assert pick['previous_fit'] == digest(CROSSED/'fits'/before)
            assert pick['previous_observations'] == digest(CROSSED/'observations'/before)
            pick.update(stations=sites[:-1], slots=slots[:-1], decision='information',
                        rule='information@valley', **source(pick_path), **previous(before))
            write(OUT/'picks'/name, pick)
        else:
            prior = read(H.BASE/'observations'/name)
            np.testing.assert_array_equal(readings(obs), readings(prior))
        obs.update(case=key, stations=sites, slots=slots, noise_slots=noise, **source(path))
        write(OUT/'observations'/name, obs)
        fit_path = CROSSED/'fits'/old
        fit = read(fit_path)
        assert fit['observations_sha256'] == digest(path)
        fit.update(case=key, observations_sha256=digest(OUT/'observations'/name), **source(fit_path), **METHOD)
        write(OUT/'fits'/name, fit)
        before = name


def continue_r(shape, choose):
    copy_crossed(shape, 'R')
    curve = curve_from(read(C.target(shape)))
    ring = D.Ring(curve, 4.)
    draw = A.X.noise(M.W.SHAPES.index(shape), A.DRAW)
    before = M.filename((shape, A.DRAW, 3, 'R'))
    past = read(OUT/'observations'/before)
    # Recreate the simulator cache for the three starting links.
    ring.signal(S.AnglePairs(past['pairs'], repeated=True))
    for n in range(4, 7):
        key = shape, A.DRAW, n, 'R'
        name = M.filename(key)
        fit = read(OUT/'fits'/before)
        sites = list(map(tuple, past['stations']))
        links = C.physical(sites, 'R')[2]
        pick = choose(links, fit['stages'][-1], readings(past))
        pick.update(case=key, stations=sites, slots=past['slots'], chosen=utc(), **previous(before))
        write(OUT/'picks'/name, pick)
        if pick['decision'] == 'stop':
            write(OUT/'failures'/name, dict(case=key, reason=pick['reason'], incoming=n))
            return 'stopped'
        past = C.measure(sites+[pick['pair']], 'R', ring, draw, past)
        past.update(case=key, acquired=utc())
        write(OUT/'observations'/name, past)
        pairs, data = S.AnglePairs(past['pairs'], repeated=True), readings(past)
        tic = perf_counter()
        q = np.asarray(fit['stages'][-1]['q'])
        end = stage(M, q, pairs, data)
        elapsed = perf_counter()-tic
        write(OUT/'fits'/name, dict(case=key, start=q, stages=[end], increment_seconds=elapsed,
              seconds=fit['seconds']+elapsed, iterations=fit['iterations']+end['steps'], complete=n == 6,
              observations_sha256=digest(OUT/'observations'/name), **METHOD))
        before = name
    return 'complete'


def fixed(shape, hold):
    key = shape, A.DRAW, 6, 'F'
    name = M.filename(key)
    obs_path, original = OUT/'observations'/name, OUT/'fits'/name
    path = OUT/'later'/shape/'hold'/'fit.json' if hold else original
    driver = M
    if hold:
        driver = private(M)
        driver.BANDS = HOLD
        src = original
    else:
        write(obs_path, read(H.BASE/'observations'/name))
        src = H.BASE/'fits'/name
    old, obs = read(src), read(obs_path)
    assert digest(obs_path) == old['observations_sha256']
    np.testing.assert_array_equal(old['start'], M.circle())
    pairs, data = S.AnglePairs(obs['pairs'], repeated=True), readings(obs)
    warm = old['warmup']
    stages = old['stages'][:1] if hold else []
    record = dict(case=key, started=utc(), status='running', bands=driver.BANDS, observations=obs_path,
                  observations_sha256=digest(obs_path), start=old['start'], warmup=warm,
                  reused_stages=len(stages), stages=stages, **source(src), **METHOD)
    write(path, record)
    for j in range(len(stages)+1, 6):
        q = np.asarray((stages[-1] if stages else warm)['q'])
        stages.append(stage(driver, q, pairs, data[:j]))
        write(path, record)
    seconds = sum([warm['seconds'], *(s['seconds'] for s in stages)])
    record.update(iterations=warm['iterations']+sum(s['steps'] for s in stages), seconds=seconds,
                  increment_seconds=seconds, complete=True, status='complete', ended=utc())
    write(path, record)
    return 'complete'


def verify_choice(pick, obs, fit):
    """Recompute the maps and winning scores from the preceding fit, using a separate gap solve."""
    assert pick['stations'] == obs['stations'] and pick['slots'] == obs['slots']
    end = fit['stages'][-1]
    q = np.asarray(end['q'])
    links = [(obs['stations'][a][0], obs['stations'][b][1]) for a, b in obs['slots']]
    grid = np.asarray(pick['grid_gains']).ravel()
    i = grid.argmax()
    best = max([(grid[i], A.X.GRID[i].tolist())]+[(r['gain'], r['end']) for r in pick['refinements']],
               key=lambda row: row[0])
    assert best == (pick['gain'], pick['pair'])
    assert pick['seconds'] > 0.
    candidates = np.vstack([A.X.GRID, pick['pair']])
    if pick['decision'] == 'information':
        score = A.Gain(A.layout(links, 'A'), 'A', end)
        np.testing.assert_allclose(score.states, pick['states'], atol=1.e-12, rtol=1.e-8)
        values = score(candidates)
    else:
        assert pick['decision'] == 'rival' and pick['main_passed'] and end['passes']
        assert len(pick['pool']) == R.SETTINGS['samples'] == 24
        np.testing.assert_array_equal(q, pick['main_q'])
        model = L.stage_model(5)
        pairs, data = S.AnglePairs(links, repeated=True), readings(obs)
        base = R.energies(R.traces(model.fields(q, pairs)[0]-data))
        limit = A.X.fitter.LINES['p95'](end['N'])
        last = 0.
        for row in pick['pool']:
            x = np.asarray(row['q'])
            assert row['q'] == row['attempts'][-1]['q'] and model.problem(x) is None
            assert 1 <= len(row['attempts']) <= R.SETTINGS['max_attempts']
            for attempt in row['attempts']:
                assert last < attempt['checked_seconds'] < pick['before_grid_seconds']
                last = attempt['checked_seconds']
            residual = model.fields(x, pairs)[0]-data
            energies = np.sum(abs(residual/T.ETA)**2, axis=0)
            fine = np.sum(abs((model.fields(x, pairs, fine=True)[0]-data)/T.ETA)**2)
            gamma = max(energies-base)/base.mean()
            np.testing.assert_allclose([sum(energies), fine, gamma], [row['misfit'], row['fine_misfit'], row['gamma']])
            assert row['passed'] == (gamma <= 1 and not np.array_equal(q, x) and max(sum(energies), fine) <= limit)
        index = max((i for i, p in enumerate(pick['pool']) if p['passed'] and p['distinct']),
                    key=lambda i: pick['pool'][i]['distance'])
        assert index == pick['rival'] and pick['rival_q'] == pick['pool'][index]['q']
        assert last < pick['before_grid_seconds'] < pick['grid_done_seconds'] < pick['seconds']
        for r in pick['refinements']:
            assert len(r['iteration_seconds']) == r['steps']
            for entries in (r['iteration_seconds'], [t['elapsed_seconds'] for t in r['trace']]):
                times = [pick['grid_done_seconds'], *entries, pick['seconds']]
                assert min(np.diff(times)) > 0
        old = A.C.jacobian_rows(model.model(28), q, links, T.ETA).reshape(-1, 28)
        old = np.vstack((old, np.diag(1/model.prior(28))))
        new, diff = Gap(q, np.asarray(pick['rival_q']), old).rows(candidates)
        values = A.R.profiled(old, new, diff)
    errors = np.abs(values-np.r_[grid, pick['gain']])
    np.testing.assert_allclose(values, np.r_[grid, pick['gain']], atol=1.e-8, rtol=1.e-6)
    return max(errors)


def verify_stage(s, j, q, pairs, data, free):
    model = L.stage_model(j)
    held = M.held_indices(free)
    assert s['free'] == free and s['held'] == held.tolist() and s['N'] == 2*data.size
    assert s['valid'] and s['steps'] <= 120 and s['trials'] <= 300 and s['seconds'] > 0
    start, cost = model.evaluate(q, pairs, data, T.ETA)[:2]
    x = np.asarray(s['q'])
    np.testing.assert_array_equal(q[held], x[held])
    if 'accepted' in s:
        assert len(s['accepted']) == s['steps'] and len(s['trial_log']) == s['trials']
        last, when, prev = 0, 0., q
        for move in s['accepted']:
            trial = s['trial_log'][move['trial']-1]
            assert last < move['trial'] and when < move['elapsed_seconds'] < s['seconds']
            assert move['elapsed_seconds'] == trial['evaluated_seconds'] and cost > move['cost']
            after = prev+trial['move']
            after[-1] = max(after[-1], A.X.fitter.LOW+A.X.fitter.INSIDE)
            np.testing.assert_array_equal(after, move['q'])
            np.testing.assert_array_equal(after[held], q[held])
            last, when, prev, cost = move['trial'], move['elapsed_seconds'], after, move['cost']
        np.testing.assert_array_equal(prev, x)
        np.testing.assert_allclose(cost, s['objective'])
    m, objective = model.evaluate(x, pairs, data, T.ETA)[:2]
    fine = model.evaluate(x, pairs, data, T.ETA, fine=True)[0]
    np.testing.assert_allclose([start, m, fine, objective], [s['start_M'], s['M'], s['M_fine'], s['objective']],
                               rtol=1.e-8, atol=1.e-9)
    limit = A.X.fitter.LINES['p95'](s['N'])
    assert (max(m, fine) <= limit) == s['passes']
    return dict(count=j, start_M=start, M=m, M_fine=fine, cost=objective, limit=limit, moves=s['steps'])


def check_path(shape, arm):
    hold = arm == 'hold'
    fixed_side = arm in ('F', 'hold')
    curve = curve_from(read(C.target(shape)))
    truth = S.State(curve.coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)
    noise = A.X.noise(M.W.SHAPES.index(shape), A.DRAW)
    model, q = L.stage_model(5), M.circle()
    before = None
    elapsed = choosing = steps = 0
    errors = []
    for n in ([6] if fixed_side else range(3, 7)):
        name = M.filename((shape, A.DRAW, n, 'F' if hold else arm))
        folder = OUT/'later'/shape/'hold'
        path = folder/'fit.json' if hold else OUT/'fits'/name
        score_path = folder/'scores.json' if hold else OUT/'scores'/name
        fit, obs = read(path), read(OUT/'observations'/name)
        assert fit['observations_sha256'] == digest(OUT/'observations'/name)
        assert fit['case'] == obs['case'] and fit['complete'] == (n == 6)
        slots, draws, links = C.physical(list(map(tuple, obs['stations'])), fit['case'][-1])
        np.testing.assert_array_equal(slots, obs['slots'])
        np.testing.assert_array_equal(draws, obs['noise_slots'])
        pairs, data = S.AnglePairs(links, repeated=True), readings(obs)
        np.testing.assert_array_equal(pairs.degrees, obs['pairs'])
        expected = D.fields(curve, 4., pairs, D.context(D.TRACE))+np.column_stack([noise[s] for s in draws])
        np.testing.assert_allclose(expected, data, atol=1.e-12, rtol=0.)
        np.testing.assert_array_equal(fit['start'], q)
        states = dict(start=A.outline(model, q, truth))
        if before:
            pick = read(OUT/'picks'/name)
            assert all(pick[k] == v for k, v in previous(before).items())
            assert obs['stations'] == prior['stations']+[pick['pair']] and 'warmup' not in fit
            np.testing.assert_array_equal(data[:, :-1], readings(prior))
            errors.append(verify_choice(pick, prior, read(OUT/'fits'/before)))
            choosing += pick['seconds']
            counts = (5,)
        else:
            warm = fit['warmup']
            q = np.asarray(warm['q'])
            assert not q[3:-1].any()
            states['warmup'] = A.outline(model, q, truth)
            steps = warm['iterations']
            counts = range(1, 6)
        replay = []
        for j, s in zip(counts, fit['stages'], strict=True):
            free = (HOLD if hold else M.BANDS)[j-1]
            replay.append(verify_stage(s, j, q, pairs, data[:j], free))
            q = np.asarray(s['q'])
            steps += s['steps']
            states[f'stage_{j}'] = A.outline(model, q, truth)
        parts = [s['seconds'] for s in fit['stages']]
        if not before:
            parts.insert(0, warm['seconds'])
        assert 0 <= fit['increment_seconds']-sum(parts) < .02
        elapsed += fit['increment_seconds']
        assert steps == fit['iterations'] and abs(elapsed-fit['seconds']) < 1.e-9
        final = states['stage_5']
        score = dict(case=fit['case'], area_pct=100*min(2., final['errors']['area_error']),
                     **final, states=states, replay=replay, passed=s['passes'], valid=s['valid'],
                     limit=replay[-1]['limit'], values=s['N'], misfit=s['M'], fine_misfit=s['M_fine'],
                     settled=s['stationary'], iterations=steps, seconds=elapsed, complete=n == 6,
                     max_reading_error=np.max(abs(data-expected)), fit_sha256=digest(path))
        if fixed_side:
            simple = all(v['simple'] for v in final['outline_checks'].values())
            score.update(simple=simple, first_crossing=H.first_crossing(fit['stages']),
                         checked_misfits=[replay[-1][k] for k in ('M', 'M_fine')],
                         success=s['passes'] and simple and s['stationary'] is True)
            if hold:
                original = read(OUT/'fits'/name)
                assert fit['source_sha256'] == digest(OUT/'fits'/name)
                assert original['stages'][0] == fit['stages'][0] and original['warmup'] == warm
                score.update(stages=[states[f'stage_{j}'] for j in counts],
                             original_first_crossing=read(OUT/'scores'/name)['first_crossing'])
        write(score_path, score)
        prior, before = obs, name
    return dict(fit_seconds=elapsed, choice_seconds=choosing, total_seconds=elapsed+choosing, iterations=steps,
                passed=s['passes'], settled=s['stationary'], area_pct=score['area_pct'], contrast=score['contrast'],
                max_score_difference=max(errors, default=None))


def sources():
    paths = [Path(__file__), Path(R.__file__), Path(C.__file__), Path(H.__file__), Path(H.MF.__file__),
             Path(__file__).with_name('replay_fits.py'), Path(M.__file__).parent/'__init__.py']
    for root in (CROSSED, H.BASE):
        state = root/'state.json'
        paths.append(state)
        run = read(state)
        assert run['status'] == 'complete' and run['draw'] == A.DRAW and run['noise'] == T.ETA
        assert run['bands'] == list(M.BANDS) and run['frequencies'] == list(S.FREQUENCIES_HZ)
        np.testing.assert_array_equal(run['circle'], M.circle())
        if root == CROSSED:
            assert run['nodes'] == [48, 96] and run['arms'] == 'X'
        for name, expected in run['sha256'].items():
            path = recorded_path(name) if root == CROSSED else Path(name)
            assert digest(path) == expected, str(path)
            if root == CROSSED or name.endswith('.py') or ('/observations/' in name and '_2_3_' in name) or name.endswith('_6_F.json'):
                paths.append(path)
    return {str(p.resolve().relative_to(B.ROOT)): digest(p) for p in paths}


def run():
    M.W.one_thread()
    meta = dict(started=utc(), shapes=A.SHAPES, draw=A.DRAW, arms=['X', 'F', 'R'], later='hold',
                initial=A.C.INITIAL, crossed=C.CROSSED, fixed=C.FIXED, circle=M.circle(), contrast=4.,
                frequencies=S.FREQUENCIES_HZ, bands=M.BANDS, later_bands=HOLD, noise=T.ETA, device='cpu',
                threads=1, status='running', failures=[], paths={}, sha256=sources(), **METHOD)
    choose = sample_rule()
    OUT.mkdir(parents=True, exist_ok=False)
    state = OUT/'state.json'
    for arm in ('X', 'F', 'hold', 'R'):
        for shape in A.SHAPES:
            key = f'{shape}_{arm}'
            progress = dict(started=utc(), status='running')
            meta['paths'][key] = progress
            write(state, meta)
            tic = perf_counter()
            try:
                if arm == 'X':
                    copy_crossed(shape, arm)
                    progress.update(status='complete')
                elif arm == 'R':
                    progress.update(status=continue_r(shape, choose))
                else:
                    progress.update(status=fixed(shape, arm == 'hold'))
                if progress['status'] == 'complete':
                    progress.update(check_path(shape, arm))
                else:
                    meta['failures'].append(key)
            except Exception:
                progress.update(status='failed')
                meta['failures'].append(key)
                write(OUT/'failures'/f'{key}.json', dict(path=key, error=traceback.format_exc()))
                print(traceback.format_exc(), flush=True)
            progress.update(ended=utc(), wall_seconds=perf_counter()-tic)
            print(key, progress, flush=True)
            write(state, meta)
    assert all(digest(p) == h for p, h in meta['sha256'].items())
    meta['sha256'].update({str(p): digest(p) for p in sorted(OUT.rglob('*.json')) if p != state})
    meta.update(status='failed' if meta['failures'] else 'complete', ended=utc())
    write(state, meta)
    if meta['failures']:
        raise RuntimeError(meta['failures'])


if __name__ == '__main__':
    run()
