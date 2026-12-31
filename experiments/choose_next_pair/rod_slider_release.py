"""Activity 45. Matched nodal slider continuations on the 2001 measured rod.

Run 'freeze' first. Only 'score' opens withheld responses or uses reference
geometry. The online path runs before loading the recorded additions.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from time import perf_counter
import traceback

import numpy as np
from scipy.optimize import minimize

from bem_inverse.io import digest, read, write
from . import crossed_release as R, recover_fresnel_rod as W
from .replay_link_timing import schedule, CELLS

F = W.original
P = R.N.private(R)  # Keep the 42 atlas and slider, bind the Fresnel objective here only.
OUT = Path('results/active_sensing/2026-12-31_test_slider_release_on_measured_rod')
PLAN = Path('docs/iterations/choose_measurements_actively/45_test_slider_release_on_measured_rod/plan.md')
PRIOR = W.OUT/'closed.json'
PRIOR_SHA = '469a302dc8b3c96bc6c3a9df3af7cfd7152e31a8a9b304a83892dafac1e4d5a8'
START = W.OUT/'observations/shared_3.json'
SHARED = W.OUT/'fits/shared_3.json'
DESIGNS = ('preset', 'active')
STALLED = F.fitter.STALLED


def weights():
    """41's regularisation in the stored units, including the prior about log material."""
    scales = F.L.stage_model(5).SCALES
    return np.r_[np.zeros(3), np.full(F.S.NUMBERS-4, 1/max(scales)), 1/scales, 1/F.rules.PRIOR[-1]]


def observe(q, keys, data, fine=False):
    pred, jac = F.fields(q, keys, len(data), fine=fine, derivative=True)
    assert pred.shape == data.shape == (len(data), len(keys))
    scale = F.working(data)
    residual = F.S.rows((pred-data)/scale[:, None])
    jac = jac/scale[:, None, None]
    rows = P.Rows(residual, np.concatenate((jac.real, jac.imag)).reshape(-1, len(q)),
                  weights()*(q-F.M.circle()))
    if not np.isfinite(rows.cost) or not np.isfinite(rows.jac).all():
        raise FloatingPointError('Bad field or derivative')
    return rows


def local(rows, mapping):
    """B8 including the penalty. The release signal still uses data rows alone."""
    jac = rows.jac@mapping
    slopes = weights()[:, None]*mapping
    return P.MF.Local(rows.misfit, rows.penalty@rows.penalty,
                      jac.T@rows.residual+slopes.T@rows.penalty, jac.T@jac+slopes.T@slopes)


P.local = local


def constrained(chords, q, rows, mapping, damping):
    """41's six-link fallback in the current normal space, with material separate."""
    model = local(rows, mapping)
    h, g = model.matrix, model.gradient
    scale = np.sqrt(h.diagonal()).clip(min=1.e-15)
    a = h/scale[:, None]/scale[None, :]+damping*np.eye(len(g))
    b, lift = g/scale, mapping/scale
    saved = [None, None]

    def constraint(x):
        if saved[0] is None or not np.array_equal(x, saved[0]):
            trial = q+lift@x
            v, j = chords.value_jac(trial)
            # Radius is a linear inequality in slider coordinates, not a box bound.
            gaps = np.r_[v/q[2]**2-1.e-8, trial[2]/q[2]]
            jac = np.vstack((j@lift/q[2]**2, lift[2]/q[2]))
            saved[:] = [x.copy(), (gaps, jac)]
        return saved[1]

    bounds = [(None, None)]*len(g)
    bounds[-1] = ((F.fitter.LOW+F.fitter.INSIDE-q[-1])*scale[-1], None)
    x = np.zeros_like(g)
    active = np.array([constraint(x)[0].argmin()])
    for _ in range(12):
        result = minimize(lambda u: (.5*u@a@u+b@u, a@u+b), x, method='SLSQP',
                          jac=True, bounds=bounds, options=dict(ftol=1.e-10, maxiter=60),
                          constraints=dict(type='ineq', fun=lambda u: constraint(u)[0][active],
                                           jac=lambda u: constraint(u)[1][active]))
        x = result.x
        gaps = constraint(x)[0]
        if np.isfinite(x).all() and gaps.min() >= -1.e-9:
            return x/scale, result.message
        if not np.isfinite(gaps).all() or gaps.argmin() in active:
            return None, result.message
        active = np.union1d(active, np.argsort(gaps)[:min(4, (gaps < 0).sum())])
    return None, 'constraint pass limit'


def problem(q, count):
    why = F.L.stage_model(count).problem(q)
    if why:
        return why
    if not W.clearance(q) > 0:
        return 'positive chord bound not established'
    if not F.polygon(F.outline(q, 16384)).is_valid:
        return 'crosses at 16384 points'
    if not all(W.grids(q)):
        return 'failed shifted grids'


def attempt(q, rows, keys, data, update, info, trial):
    """Actual slider trial including held entries. Keep a refusal on the old state."""
    free, modes, space, move = info
    trial.update(free=free, update_modes=modes, move=move)
    if move is None:
        trial['reason'] = 'local solve failed'
        return None
    held = P.M.held_indices(free)
    try:
        x, _ = P.MF.trial(q, move, held, space, update)
    except P.UpdateRefused as exc:
        trial['reason'] = f'slider refused: {exc}'
        return None
    np.testing.assert_array_equal(x[held], q[held])
    why = problem(x, len(data))
    if why:
        trial['reason'] = why
        return None
    try:
        candidate = observe(x, keys, data)
    except (RuntimeError, FloatingPointError, np.linalg.LinAlgError) as exc:
        trial.update(reason='failed trial field', detail=str(exc))
        return None
    trial.update(cost=candidate.cost, misfit=candidate.misfit)
    if candidate.cost >= rows.cost:
        trial['reason'] = 'no decrease'
        return None
    trial['reason'] = 'accepted'
    return x, candidate


def geometry(q, keys, data):
    count = len(data)
    fields = [F.fields(q, keys, count, fine=fine)[0] for fine in (False, True)]
    gap = np.linalg.norm(fields[0]-fields[1])/np.linalg.norm(fields[1])
    radius = np.sqrt(F.L.stage_model(count).state(q).area/np.pi)*F.SCALE*1000
    collapse = radius < 26/4 and F.eps(q) > 8
    grids = W.grids(q)
    bound = W.clearance(q)
    simple = F.polygon(F.outline(q, 16384)).is_valid
    valid = (not F.L.stage_model(count).problem(q) and all(grids) and bound > 0 and simple
             and gap < .01 and not collapse)
    return dict(valid=bool(valid), chord_bound=bound, grids_65536=grids, simple_16384=bool(simple),
                radius_mm=radius, permittivity=F.eps(q), collapse=bool(collapse), resolution_gap=gap,
                relative_errors=[np.sqrt(np.mean(F.relative(v, data)**2)) for v in fields])


def fit(end, q, keys, data, free, modes, measured, deadline):
    """42's C12 loop with the 41 scale exit, guard and six-link continuation."""
    tic = perf_counter()
    j, n = len(data), 2*data.size
    update = P.MF.slider.SliderUpdate(P.S.LENGTH, device='cpu')
    if problem(q, j):
        raise ValueError('Invalid entry geometry')
    rows = observe(q, keys, data)
    trials, accepted, decisions = [], [], []
    end.update(start=q, start_cost=rows.cost, start_misfit=rows.misfit, initial_free=free,
               initial_modes=modes, measured=measured, keys=keys, frequencies_ghz=F.GHZ[:j],
               scale=F.working(data), trials=trials, accepted=accepted, decisions=decisions)
    damping = F.fitter.FIRST_DAMPING
    check, released, chords = measured, False, None
    while len(accepted) < 120 and len(trials) < 300:
        P.remaining(deadline)
        if rows.misfit <= n:
            stop = 'working scale met'
            break
        chosen = None
        if check and P.options(free, modes, j):
            start = perf_counter()
            chosen, report = P.atlas(q, rows, j, free, modes, update, damping)
            report.update(trials_before=len(trials), seconds=perf_counter()-start)
            for candidate in report['candidates']:
                if candidate['reason'] == 'below one noise unit':
                    candidate['reason'] = 'below one working-scale unit'
            decisions.append(report)
        check = False
        trial = dict(damping=damping, release=chosen is not None)
        if chosen is None:
            space, mapping = P.prepare(q, free, modes, update)
            drop = P.proposal(q, rows, mapping, 0.)[1] if chords is None else np.inf
            if drop <= F.fitter.STOP_DROP or damping >= F.fitter.MOST_DAMPING:
                if released and P.options(free, modes, j):
                    check, released, damping = True, False, F.fitter.FIRST_DAMPING
                    continue
                stop = F.fitter.CONVERGED if drop <= F.fitter.STOP_DROP else STALLED
                if stop == STALLED and len(keys) == 6 and chords is None:
                    end['before_constrained'] = dict(q=q, stop=stop, steps=len(accepted),
                        trials=len(trials), cost=rows.cost, misfit=rows.misfit, seconds=perf_counter()-tic)
                    chords = W.Chords()
                    damping = F.fitter.FIRST_DAMPING
                    continue
                break
            if chords is None:
                move, _ = P.proposal(q, rows, mapping, damping)
            else:
                move, trial['constrained'] = constrained(chords, q, rows, mapping, damping)
            info = (free, modes, space, move)
        else:
            info = chosen
        trials.append(trial)
        result = attempt(q, rows, keys, data, update, info, trial)
        trial['elapsed_seconds'] = perf_counter()-tic
        if chosen is not None:
            report.update(trial=len(trials), outcome=trial['reason'])
            released = result is not None
        if result is None:
            if chosen is None:
                damping *= 10.
            continue
        q, rows = result
        free, modes = info[:2]
        accepted.append(dict(q=q, trial=len(trials), cost=rows.cost, misfit=rows.misfit,
                             chord_bound=W.clearance(q), free=free, update_modes=modes,
                             elapsed_seconds=perf_counter()-tic))
        damping = max(F.fitter.LEAST_DAMPING, .3*damping)
    else:
        stop = 'accepted step limit' if len(accepted) == 120 else 'trial limit'
    fine = observe(q, keys, data, fine=True)
    _, mapping = P.prepare(q, free, modes, update)
    drops = [P.proposal(q, r, mapping, 0.)[1] for r in (rows, fine)]
    end.update(q=q, free=free, update_modes=modes, seconds=perf_counter()-tic, steps=len(accepted),
               stop=stop, cost=rows.cost, misfit=rows.misfit, fine_misfit=fine.misfit,
               predicted_drops=drops, settled=bool(max(drops) <= F.fitter.MINIMUM_DROP))
    end.update(geometry(q, keys, data))
    end['checked_seconds'] = perf_counter()-tic


def prior_read(path):
    assert digest(path) == read(PRIOR)['sha256'][str(path.relative_to(W.OUT))]
    return read(path)


def inputs():
    assert digest(PRIOR) == PRIOR_SHA
    old = read(PRIOR)['source_sha256']
    files = W.sources(F)
    # 41 added its scoring command after the freeze. Fit and selector are unchanged.
    assert all(files[k] == h for k, h in old.items() if k != str(W.SOURCE))
    for path in (PLAN, PRIOR, SHARED, START, Path(__file__), Path(__file__).with_name('test_rod_slider_release.py'),
                 Path(R.__file__), Path(P.MF.__file__), Path(P.MF.slider.__file__),
                 Path(__file__).with_name('replay_link_timing.py')):
        files[str(path.resolve().relative_to(Path.cwd()))] = digest(path)
    return files


def start_state(table):
    obs, saved = prior_read(START), prior_read(SHARED)
    assert saved['valid'] and saved['observations_sha256'] == digest(START)
    assert tuple(map(tuple, obs['keys'])) == F.START
    calibration = prior_read(W.OUT/'calibration.json')
    assert calibration['raw_sha256'] == table.sha
    np.testing.assert_array_equal(table.factors, F.unpack(calibration['factors']))
    np.testing.assert_array_equal(calibration['withheld'], F.HELD)
    warm, transfer = saved['stages'][:2]
    np.testing.assert_allclose(W.circle(warm['frames'][0]), F.M.circle(), rtol=0, atol=1e-12)
    np.testing.assert_allclose(W.circle(warm['frames'][-1]), warm['q'], rtol=0, atol=1e-12)
    assert warm['steps'] == 3 and transfer['steps'] == 0 and warm['q'] == transfer['q']
    assert warm['valid'] and transfer['valid'] and transfer['free'] == 6
    q = np.asarray(transfer['q'])
    check = geometry(q, F.START, F.unpack(obs['values'][:1]))
    assert check['valid'] and check['relative_errors'][0] <= F.WORKING_SCALE
    np.testing.assert_allclose(check['relative_errors'][0]**2, transfer['loss'])
    return dict(source=SHARED, warmup_steps=warm['steps'], warmup_seconds=warm['seconds'],
                warmup_stop=warm['stop'], q=q, transfer_seconds=transfer['seconds'],
                stop=transfer['stop'], free=6, update_modes=2, **check)


def online(folder, table, q, previous, obs_path, keys, data):
    """Only current observations reach the private selector. Persist its grid first."""
    assert data.shape == (5, len(keys)) and previous['valid']
    f = W.replay()
    W.guarded(f, continuous=True, points=96)
    tic = perf_counter()
    pick = f.choose(q, keys, data)
    pick['including_verification_seconds'] = perf_counter()-tic
    pick['neighbour_bounds_96'] = [W.clearance(x, 96) for x in pick['states'][1:]]
    assert min(pick['neighbour_bounds_96']) > 0
    candidates = set(F.POOL)-set(keys)
    grid = pick['grid_gains']
    assert set(map(tuple, np.argwhere(np.isfinite(grid))+1)) == candidates
    winner, = pick['reveal']
    assert winner in candidates and pick['gain'] == np.nanmax(grid)
    assert pick['candidate_count'] == len(candidates)
    np.testing.assert_array_equal(pick['states'][0], q)
    pick.update(chosen=F.utc(), previous_fit=previous['sha256'], previous_observations=digest(obs_path),
                keys=keys, calibration_sha256=digest(W.OUT/'calibration.json'))
    path = folder/f'choice_{len(keys)+1}.json'
    write(path, pick)
    added = table.reveal(path)
    receipt = table.parsed[-1]
    assert receipt['authorization'] == digest(path) and receipt['at'] > pick['chosen']
    target = folder/f'observations_{len(keys)+1}.json'
    write(target, dict(keys=keys+(winner,), values=F.pack(np.column_stack((data, added))),
                       pick_sha256=digest(path), reveal=receipt, frequencies_ghz=F.GHZ))
    return target, pick['seconds']


def verify_stage(end, keys, data):
    """Replay the actual slider moves and check the original Fresnel loss independently."""
    q = np.array(end['start'])
    np.testing.assert_array_equal(keys, end['keys'])
    current = W.material(q, keys, data)
    np.testing.assert_allclose(current[:2], [end['start_misfit'], end['start_cost']])
    update = P.MF.slider.SliderUpdate(P.S.LENGTH, device='cpu')
    cost = end['start_cost']
    assert len(end['accepted']) == end['steps'] <= 120 and len(end['trials']) <= 300
    for accepted in end['accepted']:
        trial = end['trials'][accepted['trial']-1]
        free, modes = accepted['free'], accepted['update_modes']
        held = P.M.held_indices(free)
        space, _ = P.prepare(q, free, modes, update)
        x, _ = P.MF.trial(q, np.array(trial['move']), held, space, update)
        np.testing.assert_array_equal(x[held], q[held])
        np.testing.assert_array_equal(x, accepted['q'])
        assert trial['reason'] == 'accepted' and trial['cost'] == accepted['cost'] < cost
        assert accepted['chord_bound'] > 0 and W.clearance(x) > 0 and all(W.grids(x))
        q, cost = x, accepted['cost']
    np.testing.assert_array_equal(q, end['q'])
    coarse = W.material(q, keys, data)
    fine = W.material(q, keys, data, fine=True)
    np.testing.assert_allclose([coarse[0], fine[0], coarse[1], cost],
                               [end['misfit'], end['fine_misfit'], end['cost'], end['cost']],
                               rtol=1.e-8, atol=1.e-10)
    np.testing.assert_allclose(end['relative_errors'],
                               F.WORKING_SCALE*np.sqrt(np.array([coarse[0], fine[0]])/(2*data.size)))


def same_scheduled(end, keys, data):
    """An accepted first release to both ceilings can match the scheduled fit."""
    j = len(data)
    ceiling = P.BANDS[j-1], P.MODES[j-1]
    trials = end['trials']
    if not trials or not trials[0]['release'] or trials[0]['reason'] != 'accepted':
        return False
    if any((t['free'], t['update_modes']) != ceiling for t in trials):
        return False
    q = np.array(end['start'])
    rows = observe(q, keys, data)
    update = P.MF.slider.SliderUpdate(P.S.LENGTH, device='cpu')
    _, mapping = P.prepare(q, *ceiling, update)
    move, _ = P.proposal(q, rows, mapping, F.fitter.FIRST_DAMPING)
    return (P.proposal(q, rows, mapping, 0.)[1] > F.fitter.STOP_DROP and
            np.array_equal(move, trials[0]['move']) and len(end['decisions']) == 1)


def stage(cache, path, q, keys, data, free, modes, measured, deadline):
    """Reuse identical fits, including online prefixes once their keys are known."""
    j = len(data)
    base = keys, data.tobytes(), q.tobytes(), j
    key = base, free, modes, measured and bool(P.options(free, modes, j))
    if key in cache:
        saved = cache[key]
        if not saved.exists():
            raise ValueError(f'Shared fit already failed at {saved}')
        return saved, True
    cache[key] = path
    end = {}
    try:
        fit(end, q, keys, data, free, modes, measured, deadline)
        tic = perf_counter()
        verify_stage(end, keys, data)
        end['verification_seconds'] = perf_counter()-tic
        if measured and same_scheduled(end, keys, data):
            end['matches_scheduled'] = True
            cache[base, P.BANDS[j-1], P.MODES[j-1], False] = path
    except Exception:
        write(path.with_suffix('.partial.json'), dict(end, error=traceback.format_exc()))
        raise
    write(path, end)
    return path, False


def run_path(folder, record, start, table, cache):
    tic = perf_counter()
    design, cell = record['design'], record['cell']
    early, measured = cell.startswith('early'), cell.endswith('measured')
    shared = start['warmup_seconds']+start['transfer_seconds']
    deadline = tic+R.WALL-shared
    q, keys, obs_path = np.array(start['q']), F.START, START
    obs = prior_read(START)
    free, modes = 6, 2
    stages = [dict(path=SHARED, sha256=digest(SHARED), observations=START,
                   count=1, links=3, stop=start['stop'], steps=0, valid=True,
                   seconds=start['transfer_seconds'], reused=True, free=6, update_modes=2)]
    record.update(stages=stages, iterations=start['warmup_steps'], trials=0, choice_seconds=0.,
                  fit_seconds=shared, reused_seconds=shared, keys=keys)
    for i, (j, n) in enumerate(schedule(early)[1:], 2):
        R.remaining(deadline)
        if n > len(keys):
            assert n == len(keys)+1
            if design == 'online':
                assert not early and not measured and j == 5
                obs_path, seconds = online(folder, table, q, stages[-1], obs_path, keys, F.unpack(obs['values']))
                record['choice_seconds'] += seconds
                incoming = read(obs_path)
            else:
                obs_path = W.OUT/f'observations/{design}_{n}.json'
                incoming = prior_read(obs_path)
            received = tuple(map(tuple, incoming['keys']))
            assert len(set(received)) == len(received) == n and set(received) <= set(F.POOL)
            assert received[:-1] == keys and tuple(incoming['frequencies_ghz']) == F.GHZ
            np.testing.assert_array_equal(np.array(incoming['values'])[:, :-1], obs['values'])
            keys, obs = received, incoming
            record['keys'] = keys
        data = F.unpack(obs['values'][:j])
        assert data.shape == (j, n) and np.isfinite(data).all()
        if early and i == 2:
            stages.append(dict(count=j, links=n, observations=obs_path, stop='imposed arrival',
                               steps=0, seconds=0., free=free, update_modes=modes))
            continue
        if not measured:
            free, modes = P.BANDS[j-1], P.MODES[j-1]
        path, reused = stage(cache, folder/f'stage_{i}.json', q, keys, data, free, modes, measured, deadline)
        end = read(path)
        if reused:
            charge = end['checked_seconds']+end['verification_seconds']
            record['reused_seconds'] += charge
            deadline -= charge
        np.testing.assert_array_equal(end['start'], q)
        np.testing.assert_array_equal(end['keys'], keys)
        if not measured:
            assert (end['free'], end['update_modes']) == (free, modes)
        q, free, modes = np.array(end['q']), end['free'], end['update_modes']
        record['fit_seconds'] += end['seconds']
        record['iterations'] += end['steps']
        record['trials'] += len(end['trials'])
        stages.append(dict(path=path, sha256=digest(path), observations=obs_path, reused=reused,
                           observations_sha256=digest(obs_path), count=j, links=n,
                           trials=len(end['trials']), **{k: end[k] for k in (
                               'steps', 'stop', 'seconds', 'free', 'update_modes', 'valid', 'settled',
                               'permittivity', 'radius_mm', 'relative_errors', 'resolution_gap', 'chord_bound')}))
        write(folder/'return.json', record)
        if not end['valid']:
            raise ValueError(f'Invalid endpoint {path}')
    assert len(stages) == 8 and len(keys) == 6 and j == 5
    record.update(complete=True, q=q, free=free, update_modes=modes, full=(free, modes) == (28, 13),
                  stop=end['stop'], settled=end['settled'], predicted_drops=end['predicted_drops'],
                  total_seconds=record['fit_seconds']+record['choice_seconds'])
    R.remaining(deadline)


def freeze():
    state = dict(started=F.utc(), inputs=inputs(), threads=1, paths={}, failures={},
                 commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())
    OUT.mkdir(parents=True, exist_ok=False)
    table = F.Table()
    start = start_state(table)
    write(OUT/'start.json', start)
    write(OUT/'settings.json', dict(inputs=state['inputs'], before_choices=F.utc(), start=F.START,
          held=F.HELD, calibration=W.OUT/'calibration.json', raw_sha256=table.sha,
          bands=P.BANDS, normal=P.MODES, working_scale=F.WORKING_SCALE, wall_limit=R.WALL,
          frequencies=F.GHZ, nodes=[48, 96], weight_diagonal=weights(), svd_cut=P.SVD_CUT))
    cache = {}
    jobs = [('online', 'late_scheduled')]+[(d, c) for d in DESIGNS for c in CELLS]
    for design, cell in jobs:
        key = f'{design}/{cell}'
        folder = OUT/key
        rec = dict(design=design, cell=cell, started=F.utc(), complete=False)
        tic = perf_counter()
        try:
            run_path(folder, rec, start, table, cache)
        except Exception:
            rec.update(complete=False, error=traceback.format_exc())
            state['failures'][key] = rec['error']
            print(rec['error'], flush=True)
        rec.update(ended=F.utc(), elapsed_seconds=perf_counter()-tic)
        write(folder/'return.json', rec)
        state['paths'][key] = {k: v for k, v in rec.items() if k not in ('stages', 'q')}
        write(OUT/'reveals.json', table.parsed)
        write(OUT/'state.json', state)
        print(key, rec['complete'], rec.get('iterations'), rec.get('stop'), flush=True)
    state.update(returns=F.utc(), unique_fits=len(set(cache.values())))
    assert state['unique_fits'] <= 47 and len(table.parsed) <= 3
    assert all(set(row['keys']) <= set(F.POOL) for row in table.parsed)
    forecasts = {}
    for key, row in state['paths'].items():
        if not row['complete']:
            continue
        tic = perf_counter()
        try:
            rec = read(OUT/key/'return.json')
            q = np.array(rec['q'])
            if q.tobytes() not in forecasts:
                forecasts[q.tobytes()] = dict(keys=F.HELD, predicted=F.pack(F.fields(q, F.HELD, fine=True)[0]),
                                               coarse=F.pack(F.fields(q, F.HELD)[0]))
            write(OUT/key/'predictions.json', forecasts[q.tobytes()])
            row['charged_seconds'] = row['reused_seconds']+row['elapsed_seconds']+perf_counter()-tic
            if row['charged_seconds'] >= R.WALL:
                raise TimeoutError('Wall limit including checks and predictions')
        except Exception:
            row.update(complete=False, error=traceback.format_exc())
            state['failures'][key] = row['error']
    for design in DESIGNS:
        keys = [item['keys'] for item in state['paths'].values() if item['design'] == design and item['complete']]
        assert all(k == keys[0] for k in keys)
    assert state['inputs'] == inputs()
    state.update(status='frozen', frozen=F.utc())
    write(OUT/'state.json', state)
    files = {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*.json'))}
    write(OUT/'closed.json', dict(closed=F.utc(), sha256=files, inputs=state['inputs']))
    print('Frozen', state['unique_fits'], 'distinct stages, failures', list(state['failures']), flush=True)


def score():
    """One post-freeze read of the measured holdout. Only saved predictions are scored."""
    freeze_file = OUT/'closed.json'
    frozen = read(freeze_file)
    assert inputs() == frozen['inputs'] and not (OUT/'scoring.json').exists()
    assert all(digest(OUT/name) == h for name, h in frozen['sha256'].items())
    state = read(OUT/'state.json')
    assert state['status'] == 'frozen'
    table = F.Table()
    hidden = table.holdout(freeze_file)
    assert len(table.parsed) == 1 and table.parsed[0]['at'] > frozen['closed']
    write(OUT/'scoring.json', dict(read=table.parsed, freeze_sha256=digest(freeze_file),
                                   measured=F.pack(hidden), keys=F.HELD))
    old = read(W.OUT/'heldout.json')
    np.testing.assert_array_equal(F.unpack(old['values']), hidden)
    reference = F.polygon(.030j+.015*np.exp(2j*np.pi*np.arange(16384)/16384))
    scores = {}
    for key, row in state['paths'].items():
        if not row['complete']:
            continue
        rec = read(OUT/key/'return.json')
        saved = read(OUT/key/'predictions.json')
        assert tuple(map(tuple, saved['keys'])) == F.HELD
        prediction, coarse = F.unpack(saved['predicted']), F.unpack(saved['coarse'])
        by_f = F.relative(prediction, hidden)
        q = np.array(rec['q'])
        shape = F.polygon(F.outline(q, 16384))
        assert shape.is_valid
        end = read(rec['stages'][-1]['path'])
        status = Counter(t['reason'] for t in end['trials'])
        constrained_status = Counter(t['constrained'] for t in end['trials'] if 'constrained' in t)
        result = dict(heldout_relative_error=np.sqrt(np.mean(by_f**2)), heldout_by_frequency=by_f,
                      heldout_coarse=np.sqrt(np.mean(F.relative(coarse, hidden)**2)),
                      prediction_gap=np.linalg.norm(prediction-coarse)/np.linalg.norm(prediction),
                      area_error=shape.symmetric_difference(reference).area/reference.area,
                      radius_mm=np.sqrt(shape.area/np.pi), centroid_mm=list(shape.centroid.coords[0]),
                      permittivity=F.eps(q), trial_reasons=status, constrained_status=constrained_status,
                      before_constrained=end.get('before_constrained'), stage_steps=end['steps'],
                      stage_trials=len(end['trials']), **{k: end[k] for k in (
                          'valid', 'relative_errors', 'chord_bound', 'resolution_gap', 'grids_65536')})
        result.update({k: rec[k] for k in ('fit_seconds', 'choice_seconds', 'total_seconds', 'iterations',
                      'trials', 'keys', 'free', 'update_modes', 'full', 'settled', 'predicted_drops', 'stop')})
        scores[key] = result
        write(OUT/key/'score.json', result)
        print(key, result['heldout_relative_error'], result['area_error'], result['settled'])
    effects = {}
    for design in DESIGNS:
        keys = [f'{design}/{cell}' for cell in CELLS]
        if not all(k in scores for k in keys):
            continue
        effects[design] = {}
        for metric in ('heldout_relative_error', 'area_error', 'fit_seconds'):
            em, es, lm, ls = [scores[k][metric] for k in keys]
            effects[design][metric] = dict(late_minus_early_measured=lm-em, late_minus_early_scheduled=ls-es,
                scheduled_minus_measured_early=es-em, scheduled_minus_measured_late=ls-lm,
                interaction=(ls-es)-(lm-em))
    files = [OUT/'scoring.json', *sorted(OUT.glob('*/*/score.json'))]
    write(OUT/'results.json', dict(ended=F.utc(), scores=scores, effects=effects, failures=state['failures'],
          nominal=dict(centre_mm=[0, 30], radius_mm=15, permittivity=3),
          sha256={str(p.relative_to(OUT)): digest(p) for p in files}))


if __name__ == '__main__':
    F.L.W.one_thread()
    {'freeze': freeze, 'score': score}[sys.argv[1]]()
