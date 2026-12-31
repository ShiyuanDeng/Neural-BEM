"""Activity 44. Replay two acquisition times and two release rules on recorded links.

Only the old stage files, or the measured rows of the current prefix, enter
continuation. Original choices and truth are checked after all returns.
"""
from pathlib import Path
import subprocess
from time import perf_counter
import traceback

import numpy as np

from bem_inverse.io import curve_from, digest, read, write
from . import crossed_release as R

OUT = Path('results/active_sensing/2026-12-31_separate_link_timing_from_band_release')
PLAN = Path('docs/iterations/choose_measurements_actively/44_separate_link_timing_from_band_release/plan.md')
SOURCE = R.OUT/'state.json'
SOURCE_SHA256 = '1e19a61abffde678fdedf8b2680413734252aa8633fce99c88ff899ca548ec1f'
DESIGNS = ('combined', 'fixed')
CELLS = ('early_measured', 'early_scheduled', 'late_measured', 'late_scheduled')
SAVED = {('combined', 'early_measured'): 'combined',
         ('fixed', 'early_measured'): 'measured_fixed',
         ('fixed', 'late_scheduled'): 'scheduled_fixed'}


def schedule(early):
    """Pairs of (number of frequencies, number of acquired links)."""
    three = [(1, 3), (2, 3)] if early else [(j, 3) for j in range(1, 6)]
    four = [(j, 4) for j in range(2, 6)] if early else [(5, 4)]
    return three + four + [(5, 5), (5, 6)]


def observations(shape, arm, n):
    root = R.OUT/shape
    return root/'start.json' if n == 3 else root/arm/f'readings_{n}.json'


def prefix(obs, j):
    pairs = R.S.AnglePairs(obs['pairs'], repeated=True)
    data = np.array(obs['real'][:j])+1j*np.array(obs['imag'][:j])
    assert data.shape == (j, len(pairs.degrees)) and np.isfinite(data).all()
    return pairs, data


def same_first_release(end, pairs, data):
    """Prove the 0.6 GHz scheduled loop would enter the same ordinary fit.

    A first, accepted release to both ceilings leaves no further options.
    Check the scheduled pre-trial exits and the actual first proposal. After
    that trial both loops use exactly the same damping, bands, rows and caps.
    """
    ceiling = (R.BANDS[1], R.MODES[1])
    trials = end['trial_log']
    if not trials or trials[0]['reason'] != 'accepted' or not trials[0]['release']:
        return False
    if len(end['decisions']) != 1 or any(t['release'] for t in trials[1:]):
        return False
    if any((t['free'], t['update_modes']) != ceiling for t in trials):
        return False
    assert (end['count'], end['links']) == data.shape == (2, 4)
    q = np.array(end['start'])
    rows = R.observe(q, pairs, data)
    update = R.MF.slider.SliderUpdate(R.S.LENGTH, device='cpu')
    _, mapping = R.prepare(q, *ceiling, update)
    _, drop = R.proposal(q, rows, mapping, 0.)
    damping = R.fitter.FIRST_DAMPING
    move, _ = R.proposal(q, rows, mapping, damping)
    return (rows.misfit > R.fitter.LINES['discrepancy'](2*data.size)
            and drop > R.fitter.STOP_DROP and damping < R.fitter.MOST_DAMPING
            and trials[0]['damping'] == damping and np.array_equal(move, trials[0]['move']))


def saved_stage(shape, design, cell, number, pairs, data):
    """Return a reference only. Never edit or copy the old trajectory."""
    root = R.OUT/shape
    name = f'stage_{number}.json'
    arm = SAVED.get((design, cell))
    if arm:
        return root/arm/name, 'saved cell'
    if cell == 'late_scheduled' and number <= 5:
        return root/'scheduled_fixed'/name, 'scheduled three links'
    early_arm = SAVED[design, 'early_measured']
    if number == 1:
        return root/early_arm/name, 'shared start'
    if cell == 'early_scheduled':
        if number == 2:
            return root/early_arm/name, 'zero-step arrival only'
        if number == 3 and same_first_release(read(root/early_arm/name), pairs, data):
            return root/early_arm/name, 'identical scheduled moves'
    if cell == 'late_measured' and number <= 5 and design == 'fixed':
        return OUT/shape/'combined'/cell/name, 'shared measured three links'
    return None, 'new'


def replay(folder, record):
    shape, design, cell = record['shape'], record['design'], record['cell']
    early, measured = cell.startswith('early'), cell.endswith('measured')
    arm = SAVED.get((design, cell), SAVED[design, 'early_measured'])
    warm = read(R.OUT/shape/'warmup.json')
    assert warm['observations_sha256'] == digest(R.OUT/shape/'start.json')
    np.testing.assert_array_equal(warm['initial'], R.M.circle())
    q = np.asarray(warm['q'])
    free, modes = 6, 2
    record.update(warmup=R.OUT/shape/'warmup.json', iterations=warm['iterations'], trials=0,
                  fit_seconds=warm['seconds'], shared_wall=warm['shared_wall'], choice_seconds=0.,
                  saved_cell=SAVED.get((design, cell)), stages=[])
    deadline = perf_counter()+R.WALL-warm['shared_wall']
    for number, (j, n) in enumerate(schedule(early), 1):
        R.remaining(deadline)
        obs = observations(shape, arm, n)
        pairs, data = prefix(read(obs), j)
        path, reuse = saved_stage(shape, design, cell, number, pairs, data)
        if path:
            end = read(path)
            record['shared_wall'] += end['seconds']
            deadline -= end['seconds']
        else:
            path = folder/f'stage_{number}.json'
            if not measured:
                free, modes = R.BANDS[j-1], R.MODES[j-1]
            end = dict(count=j, links=n, start=q, observations_sha256=digest(obs))
            try:
                R.slider_stage(q, pairs, data, free, modes, measured, False, deadline, end)
            except Exception:
                write(folder/f'partial_{number}.json', end)
                raise
            write(path, end)
        assert end['observations_sha256'] == digest(obs)
        assert (end['count'], end['links'], end['N']) == (j, n, 2*j*n)
        np.testing.assert_array_equal(q, end['start'])
        if early and number == 2:
            assert end['steps'] == end['trials'] == 0 and end['stop'] == 'request fourth link'
        elif measured:
            assert (end['initial_free'], end['initial_modes']) == (free, modes)
            assert end['stop'] != 'request fourth link'
        else:
            assert (end['free'], end['update_modes']) == (R.BANDS[j-1], R.MODES[j-1])
        assert len(end['accepted']) == end['steps'] <= 120
        assert len(end['trial_log']) == end['trials'] <= 300
        q, free, modes = np.array(end['q']), end['free'], end['update_modes']
        record['iterations'] += end['steps']
        record['trials'] += end['trials']
        record['fit_seconds'] += end['seconds']
        record['stages'].append(dict(path=path, sha256=digest(path), reuse=reuse, observations=obs,
                                     count=j, links=n, seconds=end['seconds'], stop=end['stop']))
    assert len(record['stages']) == 8 and n == 6 and j == 5
    R.remaining(deadline)


def check_new(end, pairs, data):
    """As in 42, replay accepted slider moves, holds, cost and both endpoint losses."""
    q = np.array(end['start'])
    model = R.L.stage_model(len(data))
    misfit, cost = model.evaluate(q, pairs, data, R.T.ETA)[:2]
    np.testing.assert_allclose([misfit, cost], [end['start_M'], end['start_cost']], rtol=1e-7, atol=1e-9)
    update = R.MF.slider.SliderUpdate(R.S.LENGTH, device='cpu')
    for accepted in end['accepted']:
        trial = end['trial_log'][accepted['trial']-1]
        free, modes = accepted['free'], accepted['update_modes']
        held = R.M.held_indices(free)
        space, _ = R.prepare(q, free, modes, update)
        x, _ = R.MF.trial(q, np.array(trial['move']), held, space, update)
        np.testing.assert_array_equal(x, accepted['q'])
        np.testing.assert_array_equal(x[held], q[held])
        assert trial['reason'] == 'accepted' and trial['cost'] == accepted['cost'] < cost
        assert R.simple(x)
        q, cost = x, accepted['cost']
    np.testing.assert_array_equal(q, end['q'])
    coarse, objective = model.evaluate(q, pairs, data, R.T.ETA)[:2]
    fine = model.evaluate(q, pairs, data, R.T.ETA, fine=True)[0]
    np.testing.assert_allclose([coarse, fine, objective, cost],
                               [end['M'], end['M_fine'], end['objective'], end['objective']],
                               rtol=1e-7, atol=1e-9)
    assert end['passes'] == (max(coarse, fine) <= R.fitter.LINES['p95'](2*data.size))


def score(record, checked):
    """After all returns, match each stage to its design's ordered six-link record."""
    shape, design = record['shape'], record['design']
    arm = SAVED[design, 'early_measured']
    reference = observations(shape, arm, 6)
    all_obs = read(reference)
    slots, noise, links = R.C.physical(list(map(tuple, all_obs['stations'])), 'X')
    np.testing.assert_array_equal(slots, all_obs['slots'])
    np.testing.assert_array_equal(noise, all_obs['noise_slots'])
    np.testing.assert_array_equal(R.S.canonical_degrees(links), all_obs['pairs'])
    if design == 'fixed':
        assert links[3:] == R.FIXED
    else:
        for i, link in enumerate(links[3:], 4):
            np.testing.assert_array_equal(link, read(R.OUT/shape/arm/f'choice_{i}.json')['pair'])
    curve = curve_from(read(R.C.target(shape)))
    truth = R.S.State(curve.coefficients*R.S.LENGTH, 4*R.S.BACKGROUND_PERMITTIVITY)
    stages = []
    for source in record['stages']:
        path = Path(source['path'])
        assert digest(path) == source['sha256']
        end = read(path)
        obs = read(source['observations'])
        j, n = end['count'], end['links']
        for key in ('stations', 'slots', 'noise_slots', 'pairs'):
            assert obs[key] == all_obs[key][:n]
        np.testing.assert_array_equal(R.readings(obs), R.readings(all_obs)[:, :n])
        pairs, data = prefix(obs, j)
        if source['reuse'] == 'new':
            check_new(end, pairs, data)
            checked.add(path)
        else:
            assert path.is_relative_to(R.OUT) or path in checked
        q = np.array(end['q'])
        model = R.L.stage_model(j)
        errors = R.A.score.errors(model.state(q), truth)
        common = model.evaluate(q, R.S.AnglePairs(all_obs['pairs'][:3], repeated=True),
                                data[:, :3], R.T.ETA)[0]
        stages.append(dict(count=j, links=n, free=end['free'], update_modes=end['update_modes'],
                           misfit=end['M'], fine_misfit=end['M_fine'], common_three_misfit=common,
                           area_pct=100*errors['area_error'], steps=end['steps'], trials=end['trials'],
                           stop=end['stop'], passes=end['passes'], source=path))
    final = R.A.outline(model, q, truth)
    valid = all(v['simple'] for v in final['outline_checks'].values()) and model.problem(q) is None
    full = end['free'] == 28 and end['update_modes'] == 13
    settled = R.M.W.settled(end)
    assert end['stationary'] == settled
    result = dict(**final, stages=stages, area_pct=stages[-1]['area_pct'], valid=valid,
                  reference=reference, reference_sha256=digest(reference), ordered_links=links,
                  full=full, settled=settled, passed=end['passes'], misfit=end['M'],
                  fine_misfit=end['M_fine'], predicted_drop=end['predicted_drop'],
                  predicted_drop_fine=end['predicted_drop_fine'], limit=R.fitter.LINES['p95'](end['N']),
                  success=valid and full and end['passes'] and settled is True)
    if record['saved_cell']:
        old = R.OUT/shape/record['saved_cell']
        previous = read(old/'score.json')
        for k in ('valid', 'full', 'settled', 'passed', 'success', 'area_pct', 'contrast'):
            assert result[k] == previous[k]
        before = read(old/'return.json')
        assert record['fit_seconds'] == before['fit_seconds'] and record['iterations'] == before['iterations']
        result['original_choice_seconds'] = before['choice_seconds']
    return result


def effects(cells):
    """Simple effects and signed difference of differences, separately per design."""
    early, early_scheduled, late, late_scheduled = (cells[c] for c in CELLS)
    result = {}
    for k in ('area_pct', 'contrast', 'misfit', 'fine_misfit', 'fit_seconds', 'iterations', 'trials'):
        timing_m = late[k]-early[k]
        timing_s = late_scheduled[k]-early_scheduled[k]
        result[k] = dict(late_minus_early_measured=timing_m, late_minus_early_scheduled=timing_s,
                         scheduled_minus_measured_early=early_scheduled[k]-early[k],
                         scheduled_minus_measured_late=late_scheduled[k]-late[k],
                         interaction=timing_s-timing_m)
    return result


def inputs():
    assert digest(SOURCE) == SOURCE_SHA256
    old = read(SOURCE)
    assert old['status'] == 'complete' and old['draw'] == R.DRAW == 40
    assert old['inputs'] == R.sources() and all(digest(p) == h for p, h in old['sha256'].items())
    return {str(p.resolve().relative_to(R.N.B.ROOT)): digest(p) for p in
            (SOURCE, PLAN, Path(__file__), Path(__file__).with_name('test_replay_link_timing.py'))}


def run():
    R.M.W.one_thread()
    state = dict(started=R.utc(), status='running', inputs=inputs(), draw=R.DRAW, threads=1,
                 commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                 paths={}, failures=[], comparison={})
    OUT.mkdir(parents=True, exist_ok=False)
    manifest = OUT/'state.json'
    write(manifest, state)
    for shape in R.A.SHAPES:
        for design in DESIGNS:
            for cell in CELLS:
                key = f'{shape}/{design}/{cell}'
                folder = OUT/key
                rec = dict(shape=shape, design=design, cell=cell, started=R.utc())
                tic = perf_counter()
                try:
                    replay(folder, rec)
                    rec['status'] = 'returned'
                except Exception:
                    rec.update(status='failed', error=traceback.format_exc())
                    state['failures'].append(key)
                    print(rec['error'], flush=True)
                rec.update(ended=R.utc(), elapsed_seconds=perf_counter()-tic)
                write(folder/'return.json', rec)
                state['paths'][key] = {k: v for k, v in rec.items() if k != 'stages'}
                write(manifest, state)
                print(key, rec['status'], rec.get('iterations'), flush=True)
    state.update(status='checking', returns=R.utc())
    write(manifest, state)
    checked = set()
    for key, path in state['paths'].items():
        if path['status'] != 'returned':
            continue
        tic = perf_counter()
        try:
            result = score(read(OUT/key/'return.json'), checked)
            write(OUT/key/'score.json', result)
            path.update({k: v for k, v in result.items() if k not in
                         ('stages', 'outline_checks', 'errors', 'ordered_links', 'reference')})
            path['check_seconds'] = perf_counter()-tic
            path['charged_seconds'] = path['shared_wall']+path['elapsed_seconds']+path['check_seconds']
            if path['charged_seconds'] >= R.WALL:
                raise TimeoutError('Wall limit including checks')
            path['status'] = 'checked'
        except Exception:
            path.update(status='check failed', error=traceback.format_exc())
            state['failures'].append(key)
            write(OUT/key/'check_failure.json', path)
            print(path['error'], flush=True)
        print(key, path.get('area_pct'), path.get('success'), flush=True)
        write(manifest, state)
    for shape in R.A.SHAPES:
        for design in DESIGNS:
            key = f'{shape}/{design}'
            cells = {cell: state['paths'][f'{key}/{cell}'] for cell in CELLS}
            if all(p['status'] == 'checked' for p in cells.values()):
                assert len({p['reference_sha256'] for p in cells.values()}) == 1
                state['comparison'][key] = effects(cells)
    assert inputs() == state['inputs']
    state.update(status='failed' if state['failures'] else 'complete', ended=R.utc(),
                 new_stages_checked=len(checked),
                 sha256={str(p): digest(p) for p in sorted(OUT.rglob('*.json')) if p != manifest})
    write(manifest, state)
    if state['failures']:
        raise RuntimeError(state['failures'])


if __name__ == '__main__':
    run()
