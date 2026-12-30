"""Activity 42. Equal-budget crossed starts with measured or scheduled band release.

Only the acquisition service and the post-run check read truth. Nodal rows are
Cartesian. Each slider map translates independently chosen normal coordinates
into the currently mutable Cartesian entries and the separate material entry.
"""
from dataclasses import dataclass
from pathlib import Path
import subprocess
from time import perf_counter
import traceback

import numpy as np
from scipy.linalg import eigh
import shapely
import torch

from bem_inverse.errors import UpdateRefused
from bem_inverse.io import curve_from, digest, read, write
from . import compare_nodal_reception as N, compare_reception as C, modal_fit as MF
from . import continuous_data as D, fitter, ladder_a as L, scene as S, table as T
from .frozen_placement import adaptive_pairs as A, mixed_circle as M
from .replay_fits import readings, utc

OUT = Path('results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs')
PLAN = Path('docs/iterations/choose_measurements_actively/42_test_band_release_on_crossed_pairs/plan.md')
ARMS = ('existing', 'scheduled_fixed', 'scheduled_chosen', 'measured_fixed', 'combined')
DRAW = 40
BANDS = M.BANDS
MODES = (2, 5, 7, 10, 13)
FIXED = [(a, a) for a in (60., 180., 300.)]
WALL = 300.
SVD_CUT = 1.e-10
NUMERIC = (FloatingPointError, np.linalg.LinAlgError, torch.linalg.LinAlgError)


class PrefixGain(A.Gain):
    """Activity 26 X on visible frequencies and the proposed stored mask."""

    def __init__(self, current, arm, end):
        j = end['count']
        model = L.stage_model(j)
        self.model, self.current, self.arm = model.model(28), current, arm
        self.keep = np.delete(np.arange(28), M.held_indices(end['design_free']))
        self.prior = model.prior(28)[self.keep]
        q = np.asarray(end['q'])
        if not end['valid'] or end['N'] != 2*j*len(current.links) or model.problem(q):
            raise ValueError('Invalid state for prefix placement')
        first = self.rows(q, current.links).reshape(-1, len(self.keep))
        prior = np.diag(1/self.prior**2)
        metric = A.map_change(model, q)[np.ix_(self.keep, self.keep)]
        axis = eigh(metric, first.T@first+prior)[1][:, -1]
        reach = np.sqrt(max(fitter.LINES['p95'](end['N'])-end['M'], 1.))
        for self.halved in range(13):
            ends = np.tile(q, (2, 1))
            ends[:, self.keep] += np.array([[-reach], [reach]])*axis
            self.end_problems = [S.state_problem(model.state(x)) if x[2] > 0 else 'invalid radius'
                                 for x in ends]
            if not any(self.end_problems):
                break
            reach *= .5
        else:
            raise ValueError(f'Invalid neighbours after 12 halvings: {self.end_problems}')
        self.states = np.vstack((q, ends))
        other = self.rows(ends, current.links).reshape(2, -1, len(self.keep))
        self.past = np.stack([first, *other])
        self.before = self.past.transpose(0, 2, 1)@self.past + prior
        self.base = A.X.log_volume(self.before)

    def rows(self, q, links):
        return A.C.jacobian_rows(self.model, q, links, T.ETA)[..., self.keep]

    def __call__(self, candidates):
        links, index = np.unique(S.canonical_degrees(candidates), axis=0, return_inverse=True)
        jac = self.rows(self.states, links)
        new = jac.swapaxes(-2, -1)@jac
        return (A.X.log_volume(self.before[:, None]+new[:, index.ravel()])-self.base[:, None]).mean(0)

    def direct(self, pair):
        rows = self.rows(self.states, [pair])
        return np.mean([A.R.information(a, b, prior=self.prior)[0] for a, b in zip(self.past, rows)])


# Keep the old scorer, grid, refinements, tie breaks and independent gain check.
PICKER = N.private(A)
PICKER.Gain = PrefixGain


def choose(links, end, arm):
    j = end['count']
    idx = BANDS.index(end['free'])
    design_free = BANDS[min(idx+1, j-1)]
    if arm.endswith('_fixed'):
        return dict(pair=FIXED[len(links)-3], rule='fixed', count=j, seconds=0.)
    driver = A if arm == 'existing' else PICKER
    pick = driver.choose(A.layout(list(links), 'A'), 'A', dict(end, design_free=design_free))
    if any(pick['end_problems']):
        raise ValueError('Invalid design neighbour')
    return dict(pick, rule='information', count=j, design_free=design_free)


@dataclass
class Rows:
    residual: np.ndarray
    jac: np.ndarray
    penalty: np.ndarray

    @property
    def misfit(self):
        return float(self.residual@self.residual)

    @property
    def cost(self):
        return self.misfit + float(self.penalty@self.penalty)


def observe(q, pairs, data, fine=False):
    """A1–A4 and B5/B7. The input is the released prefix only."""
    model = L.stage_model(len(data))
    value, jac = model.fields(q, pairs, fine=fine, jacobian=True)
    if value.shape != data.shape or not np.isfinite(data).all():
        raise ValueError('Invalid measured prefix')
    J = np.concatenate((jac.real, jac.imag), axis=0).reshape(-1, 28)/T.ETA
    rows = Rows(S.rows(value-data)/T.ETA, J, q[9:-1]/model.SCALES)
    if not np.isfinite(rows.cost) or not np.isfinite(J).all():
        raise FloatingPointError('Nodal residual or derivative failed')
    return rows


def prepare(q, free, modes, update):
    """B6. Return a rectangular map if the update lags the mask."""
    held = M.held_indices(free)
    if modes not in MODES or modes > MODES[BANDS.index(free)]:
        raise ValueError('Incompatible normal and Cartesian bands')
    base = MF.curve(q)
    basis = MF.basis()
    active = np.delete(basis, held, axis=1)
    mask = np.vstack((active.real, active.imag)).any(axis=1)
    space = update.prepare(base, modes, base.band, active_components=mask)
    mapping = np.zeros((28, 2*modes+2))
    mapping[:-1, :-1] = (basis.conj().T@space.derivatives).real*S.LENGTH
    mapping[-1, -1] = 1.
    assert not mapping[held].any()
    return space, mapping


def local(rows, mapping):
    """B8. Penalty terms enter the fit but stay outside the signal test."""
    J = rows.jac@mapping
    slopes = mapping[9:-1]/L.stage_model(5).SCALES[:, None]
    return MF.Local(rows.misfit, rows.penalty@rows.penalty,
                    J.T@rows.residual + slopes.T@rows.penalty, J.T@J + slopes.T@slopes)


def proposal(q, rows, mapping, damping):
    try:
        return MF.step(q, local(rows, mapping), mapping, damping)
    except np.linalg.LinAlgError:
        return None, np.inf


def span(jac):
    norms = np.linalg.norm(jac, axis=0)
    columns = jac[:, norms > 0]/norms[norms > 0]
    u, s, _ = np.linalg.svd(columns, full_matrices=False)
    return u[:, s > SVD_CUT*s.max(initial=0.)], s


def options(free, modes, count):
    i, k = BANDS.index(free), MODES.index(modes)
    return [(BANDS[a], MODES[b]) for a, b in ((i, k+1), (i+1, k), (i+1, k+1))
            if b <= a < count]


def atlas(q, rows, count, free, modes, update, damping):
    """One local comparison without any trial fits. Save enough to replay the decision."""
    _, current = prepare(q, free, modes, update)
    hold, before = proposal(q, rows, current, damping)
    u, s = span(rows.jac@current)
    report = dict(q=q, count=count, free=free, update_modes=modes, misfit=rows.misfit,
                  residual=rows.residual, jac=rows.jac, damping=damping, singular_values=s,
                  rank=u.shape[1], hold_move=hold, hold_drop=before, candidates=[], selected=None)
    selected = None
    for new, m in options(free, modes, count):
        row = dict(free=new, update_modes=m, spare=len(rows.residual)-new)
        report['candidates'].append(row)
        if row['spare'] < 2:
            row['reason'] = 'too few rows'
            continue
        space, mapping = prepare(q, new, m, update)
        move, drop = proposal(q, rows, mapping, damping)
        if move is None or hold is None:
            row['reason'] = 'local solve failed'
            continue
        change = rows.jac@mapping@move
        signal = np.linalg.norm(change-u@(u.T@change))
        row.update(move=move, predicted_drop=drop, signal=signal)
        if not np.isfinite([signal, drop, before]).all():
            raise FloatingPointError('Non-finite decision')
        if signal < 1.:
            row['reason'] = 'below one noise unit'
        elif drop <= before:
            row['reason'] = 'no extra drop'
        else:
            row['reason'] = 'eligible'
            if selected is None:
                report['selected'] = (new, m)
                selected = (new, m, space, move)
    return selected, report


def simple(q):
    z = MF.state(q).points(16384)
    return bool(shapely.is_valid(shapely.Polygon(np.column_stack((z.real, z.imag)))))


def remaining(deadline):
    if perf_counter() >= deadline:
        raise TimeoutError('Wall limit')


def attempt(q, rows, pairs, data, update, proposal_info, log):
    """Geometry update and C11. A rejected trial never changes the accepted state."""
    free, modes, space, move = proposal_info
    log.update(free=free, update_modes=modes, move=move)
    if move is None:
        log['reason'] = 'local solve failed'
        return None
    try:
        x, _ = MF.trial(q, move, M.held_indices(free), space, update)
    except UpdateRefused as exc:
        log['reason'] = f'slider refused: {exc}'
        return None
    problem = L.stage_model(len(data)).problem(x)
    if problem:
        log['reason'] = problem
        return None
    try:
        candidate = observe(x, pairs, data)
    except NUMERIC as exc:
        log.update(reason='failed trial field', error=str(exc), q=x)
        return None
    log.update(cost=candidate.cost, M=candidate.misfit)
    if candidate.cost >= rows.cost:
        log['reason'] = 'no decrease'
    elif not simple(x):
        log.update(reason='fine crossing', q=x)
    else:
        log['reason'] = 'accepted'
        return x, candidate
    return None


def slider_stage(q, pairs, data, free, modes, measured, allow_early, deadline, history):
    """One stage. Trials for a release and ordinary fitting share the same limits."""
    tic = perf_counter()
    j, n = len(data), 2*data.size
    update = MF.slider.SliderUpdate(S.LENGTH, device='cpu')
    model = L.stage_model(j)
    if model.problem(q) or not simple(q):
        raise ValueError('Invalid starting curve')
    rows = observe(q, pairs, data)
    target = fitter.LINES['discrepancy'](n)
    trials, accepted, decisions = [], [], []
    history.update(start=q, start_M=rows.misfit, start_cost=rows.cost,
                   initial_free=free, initial_modes=modes, trial_log=trials, accepted=accepted,
                   decisions=decisions, N=n, noise_limit=target if j < 5 else None)
    damping = fitter.FIRST_DAMPING
    check = measured and j > 1
    released = False
    decision_time = 0.
    stop = fitter.LONG
    while len(accepted) < D.FIT.most_steps and len(trials) < D.FIT.most_trials:
        remaining(deadline)
        if j < 5 and rows.misfit <= target:
            stop = M.N.NOISE_STOP
            break
        if check and rows.misfit > target and options(free, modes, j):
            start = perf_counter()
            chosen, report = atlas(q, rows, j, free, modes, update, damping)
            report.update(trials_before=len(trials), seconds=perf_counter()-start)
            decision_time += report['seconds']
            decisions.append(report)
            if chosen is None and allow_early and j < 5:
                stop = 'request fourth link'
                break
        else:
            chosen = None
        check = False
        if chosen is None:
            space, mapping = prepare(q, free, modes, update)
            _, drop = proposal(q, rows, mapping, 0.)
            if drop <= fitter.STOP_DROP or damping >= fitter.MOST_DAMPING:
                if released and rows.misfit > target and options(free, modes, j):
                    # A fresh comparison uses the same starting damping for all proposals.
                    check, released, damping = True, False, fitter.FIRST_DAMPING
                    continue
                stop = fitter.CONVERGED if drop <= fitter.STOP_DROP else fitter.STALLED
                break
            move, _ = proposal(q, rows, mapping, damping)
            info = (free, modes, space, move)
        else:
            info = chosen
        trial = dict(damping=damping, release=chosen is not None)
        trials.append(trial)
        result = attempt(q, rows, pairs, data, update, info, trial)
        trial['seconds_from_entry'] = perf_counter()-tic
        if chosen is not None:
            report.update(trial=len(trials), outcome=trial['reason'])
            released = result is not None
        if result is None:
            if chosen is None:
                damping *= 10.
            continue
        q, rows = result
        free, modes = info[:2]
        accepted.append(dict(q=q, cost=rows.cost, M=rows.misfit, trial=len(trials),
                             free=free, update_modes=modes, elapsed_seconds=perf_counter()-tic))
        damping = max(fitter.LEAST_DAMPING, .3*damping)
    fine = observe(q, pairs, data, True)
    _, mapping = prepare(q, free, modes, update)
    drops = [proposal(q, r, mapping, 0.)[1] for r in (rows, fine)]
    history.update(q=q, free=free, update_modes=modes, held=M.held_indices(free),
                   M=rows.misfit, M_fine=fine.misfit, penalty=rows.cost-rows.misfit,
                   objective=rows.cost, steps=len(accepted), trials=len(trials), valid=True,
                   passes=bool(max(rows.misfit, fine.misfit) <= fitter.LINES['p95'](n)),
                   predicted_drop=drops[0], predicted_drop_fine=drops[1], stop=stop,
                   atlas_seconds=decision_time, seconds=perf_counter()-tic)
    history['stationary'] = M.W.settled(history)


def simulator(shape):
    """Only this closure can see the truth during acquisition."""
    ring = D.Ring(curve_from(read(C.target(shape))), 4.)
    draw = A.X.noise(M.W.SHAPES.index(shape), DRAW)

    def acquire(stations, previous):
        # Fill the cache in the original column order before appending a link.
        # A larger first solve can otherwise round the old readings differently.
        if previous is not None and not ring.clean:
            ring.signal(S.AnglePairs(previous['pairs'], repeated=True))
        obs = C.measure(stations, 'X', ring, draw, previous)
        obs['acquired'] = utc()
        return obs
    return acquire


def warmup(shape, root):
    tic = perf_counter()
    obs = simulator(shape)(list(A.C.INITIAL), None)
    write(root/'start.json', obs)
    started = perf_counter()
    warm = M.warmup(M.initial(), S.AnglePairs(obs['pairs'], repeated=True), readings(obs)[:1])
    warm.update(seconds=perf_counter()-started, shared_wall=perf_counter()-tic,
                initial=M.circle(), observations_sha256=digest(root/'start.json'))
    write(root/'warmup.json', warm)


def path(folder, arm, acquire, record):
    """Never pass the acquisition service, hidden rows or a truth score to a decision."""
    start = perf_counter()
    root = folder.parent
    obs, warm = read(root/'start.json'), read(root/'warmup.json')
    assert digest(root/'start.json') == warm['observations_sha256']
    deadline = start+WALL-warm['shared_wall']
    measured = arm in ('measured_fixed', 'combined')
    sites = list(A.C.INITIAL)
    q = np.asarray(warm['q'])
    steps, fit_seconds = warm['iterations'], warm['seconds']
    free, modes, j = 6, 2, 1
    obs_path = root/'start.json'
    record.update(warmup_sha256=digest(root/'warmup.json'), fit_seconds=fit_seconds,
                  iterations=steps, choice_seconds=0., stages=[], atlas_seconds=0., choices=[])
    while True:
        remaining(deadline)
        n = len(sites)
        assert len(record['stages']) < 8
        pairs, data = S.AnglePairs(obs['pairs'], repeated=True), readings(obs)[:j]
        end = dict(count=j, links=n, start=q, observations_sha256=digest(obs_path))
        record['stages'].append(end)
        if arm == 'existing':
            end.update(N.stage(M, q, pairs, data))
            end.update(update_modes=None, atlas_seconds=0.)
        else:
            if not measured:
                free, modes = BANDS[j-1], MODES[j-1]
            slider_stage(q, pairs, data, free, modes, measured, n == 3, deadline, end)
        steps += end['steps']
        fit_seconds += end['seconds']
        record.update(iterations=steps, fit_seconds=fit_seconds,
                      atlas_seconds=record['atlas_seconds']+end['atlas_seconds'])
        q = np.asarray(end['q'])
        free, modes = end['free'], end['update_modes']
        stage_path = folder/f"stage_{len(record['stages'])}.json"
        write(stage_path, end)
        remaining(deadline)
        if j < 5 and end['stop'] != 'request fourth link':
            j += 1
            continue
        if n == 6:
            break
        links = C.physical(sites, 'X')[2]
        pick = choose(links, end, arm)
        pick.update(incoming=n+1, chosen=utc(), stage_sha256=digest(stage_path),
                    observations_sha256=digest(obs_path), links=links)
        pick_path = folder/f'choice_{n+1}.json'
        write(pick_path, pick)
        record['choice_seconds'] += pick['seconds']
        record['choices'].append(dict(pair=pick['pair'], count=j, free=free, update_modes=modes,
                                      gain=pick.get('gain'), seconds=pick['seconds']))
        remaining(deadline)
        sites.append(pick['pair'])
        obs = acquire(sites, obs)
        obs.update(decision_sha256=digest(pick_path))
        obs_path = folder/f'readings_{n+1}.json'
        write(obs_path, obs)
    assert n == 6 and j == 5 and len(record['stages']) == 8
    record.update(status='returned', total_seconds=fit_seconds+record['choice_seconds'],
                  wall_seconds=perf_counter()-start+warm['shared_wall'])


def check(folder, arm, shape, record):
    """Replay saved records after every path has returned. No further fits or choices."""
    root = folder.parent
    warm = read(root/'warmup.json')
    np.testing.assert_array_equal(warm['initial'], M.circle())
    q = np.array(warm['q'])
    truth_curve = curve_from(read(C.target(shape)))
    truth = S.State(truth_curve.coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)
    noise = A.X.noise(M.W.SHAPES.index(shape), DRAW)
    last, j, crossing, replay = None, 0, None, []
    max_error = 0.
    gains, warnings = [], []
    for number in range(1, 9):
        stage_path = folder/f'stage_{number}.json'
        end = read(stage_path)
        n = end['links']
        file = root/'start.json' if n == 3 else folder/f'readings_{n}.json'
        obs = read(file)
        pairs = S.AnglePairs(obs['pairs'], repeated=True)
        assert digest(file) == end['observations_sha256']
        assert [tuple(s) for s in obs['slots'][:3]] == C.CROSSED
        if last is None or n > len(last['pairs']):
            if last is not None:
                assert n == len(last['pairs'])+1 and j == end['count']
                np.testing.assert_array_equal(readings(last), readings(obs)[:, :-1])
                np.testing.assert_array_equal(last['pairs'], obs['pairs'][:-1])
                pick_file = folder/f'choice_{n}.json'
                pick = read(pick_file)
                assert pick['stage_sha256'] == digest(folder/f'stage_{number-1}.json')
                assert obs['decision_sha256'] == digest(pick_file)
                assert pick['observations_sha256'] == previous['observations_sha256']
                assert pick['pair'] == obs['stations'][-1]
                if pick['rule'] == 'information':
                    np.testing.assert_array_equal(pick['states'][0], q)
                    assert pick['values'] == 2*j*(n-1)
                    assert pick['gain'] >= np.max(pick['grid_gains'])-1.e-9
                    assert all(r['gain'] <= pick['gain']+1.e-9 for r in pick['refinements'])
                    gains.append(abs(pick['gain']-pick['direct_gain']))
                    warnings.extend(r['status'] for r in pick['refinements'] if r['status'])
                else:
                    assert pick['pair'] == list(FIXED[n-4])
            else:
                assert n == 3 and end['count'] == 1
            expected = D.fields(truth_curve, 4., pairs, D.context(D.TRACE))
            expected += np.column_stack([noise[tuple(slot)] for slot in obs['noise_slots']])
            max_error = max(max_error, np.max(abs(expected-readings(obs))))
            assert max_error <= 1.e-12
        else:
            assert end['count'] == j+1
        j = end['count']
        data = readings(obs)[:j]
        np.testing.assert_array_equal(q, end['start'])
        assert len(end['accepted']) == end['steps'] <= 120
        assert len(end['trial_log']) == end['trials'] <= 300
        model = L.stage_model(j)
        misfit, cost = model.evaluate(q, pairs, data, T.ETA)[:2]
        np.testing.assert_allclose(misfit, end['start_M'], rtol=1.e-7, atol=1.e-9)
        for move in end['accepted']:
            x = np.array(move['q'])
            if arm != 'existing':
                held = M.held_indices(move['free'])
                trial = end['trial_log'][move['trial']-1]
                update = MF.slider.SliderUpdate(S.LENGTH, device='cpu')
                space, _ = prepare(q, move['free'], move['update_modes'], update)
                actual, _ = MF.trial(q, np.array(trial['move']), held, space, update)
                np.testing.assert_array_equal(actual, x)
            else:
                held = M.held_indices(end['free'])
                actual = q + np.array(end['trial_log'][move['trial']-1]['move'])
                actual[-1] = max(actual[-1], fitter.LOW+fitter.INSIDE)
                np.testing.assert_array_equal(actual, x)
            np.testing.assert_array_equal(x[held], q[held])
            assert move['cost'] < cost
            if not simple(x) and crossing is None:
                crossing = dict(stage=number, trial=move['trial'])
            cost, q = move['cost'], x
        np.testing.assert_array_equal(q, end['q'])
        coarse, objective = model.evaluate(q, pairs, data, T.ETA)[:2]
        fine = model.evaluate(q, pairs, data, T.ETA, fine=True)[0]
        np.testing.assert_allclose([coarse, fine, objective, cost],
                                   [end['M'], end['M_fine'], end['objective'], end['objective']],
                                   rtol=1.e-7, atol=1.e-9)
        assert end['passes'] == (max(coarse, fine) <= fitter.LINES['p95'](2*data.size))
        replay.append(dict(count=j, links=n, M=coarse, M_fine=fine, passed=end['passes']))
        last, previous = obs, end
    final = A.outline(L.stage_model(5), q, truth)
    valid = all(v['simple'] for v in final['outline_checks'].values()) and model.problem(q) is None
    full = end['free'] == 28 and (arm == 'existing' or end['update_modes'] == 13)
    settled = M.W.settled(end)
    success = valid and full and end['passes'] and settled is True
    score = dict(**final, area_pct=100*final['errors']['area_error'], valid=valid,
                 full=full, settled=settled, passed=end['passes'], success=success,
                 first_crossing=crossing, misfit=coarse, fine_misfit=fine, replay=replay,
                 limit=fitter.LINES['p95'](end['N']), max_reading_error=max_error,
                 max_gain_error=max(gains, default=None), warnings=warnings)
    write(folder/'score.json', score)
    return {k: v for k, v in score.items() if k not in ('errors', 'outline_checks', 'replay')}


def sources():
    files = [Path(__file__), PLAN, Path(__file__).with_name('test_crossed_release.py'),
             M.B.start_path(), *(C.target(s) for s in A.SHAPES)]
    files.extend(Path(module.__file__) for module in (
        A, M, N, C, MF, MF.slider, D, L, S, T, fitter, A.C, A.X, A.R, M.W, M.N,
        M.W.checked_fit, A.F, A.score, D.modal_muller))
    files.extend(Path(__file__).with_name(name) for name in ('model.py', 'replay_fits.py'))
    return {str(p.resolve().relative_to(N.B.ROOT)): digest(p) for p in files}


def run():
    M.W.one_thread()
    state = dict(started=utc(), status='running', commit=subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], text=True).strip(), inputs=sources(), draw=DRAW,
        shapes=A.SHAPES, arms=ARMS, frequencies=S.FREQUENCIES_HZ, bands=BANDS,
        update_modes=MODES, fixed=FIXED, noise=T.ETA, contrast=4., slots=C.CROSSED,
        nodes=[48, 96], svd_cut=SVD_CUT, wall_limit=WALL, threads=1,
        paths={}, failures=[])
    OUT.mkdir(parents=True, exist_ok=False)
    manifest = OUT/'state.json'
    write(manifest, state)
    for shape in A.SHAPES:
        root = OUT/shape
        try:
            warmup(shape, root)
        except Exception:
            state['failures'].append(shape)
            write(root/'warmup_failure.json', dict(error=traceback.format_exc()))
            write(manifest, state)
            continue
        for arm in ARMS:
            key = f'{shape}/{arm}'
            folder = OUT/key
            result = dict(arm=arm, shape=shape, started=utc(), status='running')
            state['paths'][key] = result
            write(manifest, state)
            tic = perf_counter()
            try:
                path(folder, arm, simulator(shape), result)
            except Exception:
                result.update(status='failed', error=traceback.format_exc())
                state['failures'].append(key)
                write(folder/'failure.json', result)
                print(result['error'], flush=True)
            stages = result.pop('stages', [])
            result.update(stage_count=len(stages), ended=utc(), exclusive_wall=perf_counter()-tic)
            write(folder/'return.json', result)
            write(manifest, state)
            print(key, result['status'], result.get('iterations'), result.get('total_seconds'), flush=True)
    state.update(status='checking', returns=utc())
    write(manifest, state)
    for key, record in state['paths'].items():
        if record['status'] != 'returned':
            continue
        started = perf_counter()
        try:
            record.update(check(OUT/key, record['arm'], record['shape'], record))
            record['status'] = 'checked'
        except Exception:
            record.update(status='check failed', error=traceback.format_exc())
            state['failures'].append(key)
            write(OUT/key/'check_failure.json', record)
            print(record['error'], flush=True)
        record['check_seconds'] = perf_counter()-started
        print(key, record.get('area_pct'), record.get('success'), flush=True)
        write(manifest, state)
    assert state['inputs'] == sources()
    state.update(sha256={str(p): digest(p) for p in sorted(OUT.rglob('*.json')) if p != manifest},
                 ended=utc(), status='failed' if state['failures'] else 'complete')
    write(manifest, state)
    if state['failures']:
        raise RuntimeError(state['failures'])


if __name__ == '__main__':
    run()
