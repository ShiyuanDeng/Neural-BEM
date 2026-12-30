"""Activity 41. Isolate the measured rod replay from the frozen activity 38 code."""
from dataclasses import replace
from time import perf_counter
from types import SimpleNamespace
from importlib.util import module_from_spec
from pathlib import Path
import sys
import traceback

import numpy as np
import torch

from bem_inverse.io import digest, read, write
from . import fresnel_pairs as original

OUT = Path('results/active_sensing/2026-12-30_recover_fresnel_rod')
PLAN = Path('docs/iterations/choose_measurements_actively/41_recover_fresnel_rod/plan.md')
OLD = original.OUT
SOURCE = Path(__file__).relative_to(Path.cwd())


def replay():
    """Load a private instance so the previous driver and its outputs remain untouched."""
    spec = original.__spec__
    f = module_from_spec(spec)
    spec.loader.exec_module(f)
    f.OUT = OUT
    return f


def circle(frame):
    c = original.unpack(frame['coefficients_m'])
    centre, radius = c[len(c)//2:len(c)//2+2]
    np.testing.assert_allclose(np.delete(c, [len(c)//2, len(c)//2+1]), 0, atol=1e-12)
    q = original.M.circle()
    q[:3] = np.array([centre.real, centre.imag, abs(radius)])/original.SCALE
    q[-1] = np.log(frame['permittivity']*original.BACKGROUND)
    return q


def check(path):
    warm = read(path)['stages'][0]
    q = circle(warm['frames'][-1])
    radius, contrast = q[2]*original.SCALE*1000, original.eps(q)
    print(f'Warm-up radius {radius:.5f} mm, permittivity {contrast:.5f}')
    if radius < 26/4 and contrast > 2*4:
        raise AssertionError('tiny dense warm-up')


def diagnose():
    f = replay()
    OUT.mkdir(exist_ok=False)
    baseline = OLD/'fits/shared_3.json'
    decision = OUT/'picks/shared_3.json'
    table = f.Table()
    old = read(OLD/'calibration.json')
    for key in ('raw_sha256', 'withheld', 'start', 'preset', 'measured', 'factors'):
        np.testing.assert_array_equal(table.calibration[key], old[key])
    write(OUT/'calibration.json', table.calibration)
    write(decision, dict(decision='shared crossed start', reveal=f.START, seconds=0.,
                         chosen=f.utc(), calibration_sha256=digest(OUT/'calibration.json')))
    data = table.reveal(decision)
    np.testing.assert_array_equal(data, f.unpack(read(OLD/'observations/shared_3.json')['values']))
    write(OUT/'observations/shared_3.json', dict(acquired=f.utc(), keys=f.START,
          links=list(map(f.link, f.START)), values=f.pack(data), frequencies_ghz=f.GHZ,
          pick_sha256=digest(decision), reveal=table.parsed[-1]))
    assert len(table.parsed) == 1
    warm = read(baseline)['stages'][0]
    np.testing.assert_allclose(circle(warm['frames'][0]), f.M.circle(), atol=1e-13)
    trace = []
    for row in warm['frames']:
        q = circle(row)
        y, jac = f.fields(q, f.START, derivative=True)
        loss = f.relative(y, data)**2
        np.testing.assert_allclose(row['loss'], loss[0], atol=1.e-8)
        # B8 in log radius / log contrast. Use the same normalization per frequency.
        j = jac[..., [2, -1]] * [q[2], 1.]/np.linalg.norm(data, axis=1)[:, None, None]
        correlations = []
        for n in (1, 2, 5):
            a = np.concatenate([j[:n].real, j[:n].imag]).reshape(-1, 2)
            correlations.append(a[:, 0]@a[:, 1]/np.prod(np.linalg.norm(a, axis=0)))
        phase = np.angle(data[0]/y[0])
        spread = np.std(np.angle(np.exp(1j*phase)/np.mean(np.exp(1j*phase))))
        trace.append(dict(iteration=row['iteration'], radius_mm=q[2]*400, centre_mm=q[:2]*400,
                          contrast=f.eps(q), loss_2=loss[0], loss_all=loss.mean(),
                          phase_residual_rad=phase, phase_spread=spread,
                          log_radius_material_cosines=correlations))
    assert not warm['steps'] < 1
    checks = dict(start=f.physical_check(), calibration=f.high_material_check(table))
    write(OUT/'diagnosis.json', dict(source_sha256=digest(SOURCE), plan_sha256=digest(PLAN),
          saved_trace_sha256=digest(baseline), checks=checks, trace=trace,
          column_order_ghz=['2', '2–3', '2–6'], phase='measured divided by predicted at 2 GHz'))
    print(checks)
    for row in trace[0:8]+trace[8::6]+trace[-1:]:
        print(row['iteration'], np.round([row[k] for k in ('radius_mm', 'contrast',
              'loss_2', 'loss_all', 'phase_spread')]+row['log_radius_material_cosines'], 5))



class EarlyWarmup(original.D._Warmup):
    """C12 stage exit, on the inherited 20% working scale. Do not assert a noise level."""

    def _config(self, problem, observations):
        config, weights, expected = super()._config(problem, observations)
        return replace(config, loss_tolerance=.5*original.WORKING_SCALE**2), weights, expected


def regularized(q, keys, data, fine=False):
    """Extend the same quadratic penalty through the previously free shape terms."""
    m, cost, g, h = original.evaluate(q, keys, data, fine)
    extra = np.zeros_like(q)
    extra[3:original.S.NUMBERS-1] = 1/max(original.L.stage_model(len(data)).SCALES)**2
    return m, cost+q@(extra*q), g+extra*q, h+np.diag(extra)


def material(q, keys, data, fine=False):
    """Use the existing log material width about the original start. No size prior."""
    m, cost, g, h = regularized(q, keys, data, fine)
    delta = q[-1]-original.M.circle()[-1]
    precision = original.rules.PRIOR[-1]**-2
    g[-1] += precision*delta
    h[-1, -1] += precision
    return m, cost+precision*delta**2, g, h


def transfer(f, q, data):
    """Check the exit at the first nodal stage. There is no second single-tone descent."""
    start = perf_counter()
    m, cost, _, _ = f.evaluate(q, f.START, data)
    loss = m*f.WORKING_SCALE**2/(2*data.size)
    assert loss <= f.WORKING_SCALE**2
    frame = dict(iteration=0, q=q, elapsed_seconds=perf_counter()-start, loss=loss,
                 objective=cost, permittivity=f.eps(q), xy_mm=f.xy(f.outline(q)), simple=True)
    fine = f.evaluate(q, f.START, data, fine=True)
    return dict(name='2 GHz', frequencies_ghz=[2], free=6, q=q, frames=[frame],
                seconds=perf_counter()-start, steps=0, trials=[], stop='working scale met on entry',
                valid=not f.L.stage_model(1).problem(q), loss=loss,
                fine_loss=fine[0]*f.WORKING_SCALE**2/(2*data.size), scale=f.working(data),
                predicted_drops=[None, None], settled=False)


def grids(q):
    """Sample both interleaved grids via one oversampled inverse Fourier transform."""
    c = original.L.stage_model(5).state(q).coefficients
    n = 65536
    modes = np.arange(len(c))-len(c)//2
    spectrum = np.zeros(2*n, complex)
    spectrum[modes] = c
    z = np.fft.ifft(spectrum, norm='forward')*original.SCALE
    return [bool(original.polygon(z[i::2]).is_valid) for i in (0, 1)]


def review(stage, keys):
    q = np.array(stage['q'])
    n = len(stage['frequencies_ghz'])
    coarse = original.fields(q, keys, n)[0]
    fine = original.fields(q, keys, n, fine=True)[0]
    gap = np.linalg.norm(fine-coarse)/np.linalg.norm(fine)
    state = original.L.stage_model(n).state(q)
    radius = np.sqrt(state.area/np.pi)*original.SCALE*1000
    valid = grids(q)
    collapsed = radius < 26/4 and original.eps(q) > 2*4
    ok = bool(stage['valid'] and all(valid) and gap < .01 and not collapsed)
    stage.update(guard_valid=stage['valid'], valid=ok, postcheck_valid=all(valid),
                 grids_65536=valid, resolution_gap=gap, radius_mm=radius, collapse=bool(collapsed))
    print(stage['name'], stage['steps'], stage['stop'], 'loss, radius, material, gap',
          np.round([stage['frames'][-1]['loss'], radius, original.eps(q), gap], 6), valid, flush=True)
    return ok


def prefix(variant):
    control = variant == 'prefix'
    f = replay()
    obs = OUT/'observations/shared_3.json'
    data = f.unpack(read(obs)['values'])
    target = OUT/{'prefix': 'control', 'regularize': 'failed_smoothing', 'material': '', 'correct': ''}[variant]
    path = target/'fits/shared_3.json'
    earlier = OUT/'control/fits/shared_3.json'
    if path.exists():
        raise FileExistsError(path)
    record = dict(started=f.utc(), observations_sha256=digest(obs), stages=[], valid=False,
                  plan_sha256=digest(PLAN), source_sha256=digest(SOURCE))
    stages = record['stages']
    if control:
        f.OUT = target
        f.D = SimpleNamespace(**vars(f.D))
        f.D._Warmup = EarlyWarmup
        q, warm = f.warm(data)
        stages.append(warm)
        write(path, record)
        check(path)
        old = read(OLD/'fits/shared_3.json')['stages'][0]['frames']
        first = next(i for i, r in enumerate(old) if r['loss'] <= f.WORKING_SCALE**2)
        assert first == warm['steps']
        for a, b in zip(warm['frames'], old[:first+1], strict=True):
            np.testing.assert_allclose(circle(a), circle(b), rtol=1e-10, atol=1e-12)
        stages.append(transfer(f, q, data[:1]))
        for stage in stages:
            assert review(stage, f.START)
    else:
        f.evaluate = regularized if variant == "regularize" else material
        stages.extend(read(earlier)['stages'][:2])
        # The added term is constant during the shared zero-move transfer.
        if variant == 'correct':
            guarded(f, continuous=True)
        if variant in ('material', 'correct'):
            frame = stages[1]['frames'][0]
            frame['objective'] += ((stages[1]['q'][-1]-f.M.circle()[-1])/f.rules.PRIOR[-1])**2
        record.update(reused_sha256=digest(earlier), shared_stages=2)
        assert len(stages) == 2 and all(s['valid'] for s in stages)
        q = np.array(stages[-1]['q'])
    write(path, record)
    for count in range(2, 6):
        stage = f.stage(q, f.START, data[:count])
        stages.append(stage)
        ok = review(stage, f.START)
        write(path, record)
        if not ok:
            record['failure'] = 'Shared stage failed review at '+stage['name']
            break
        q = stage['q']
    record.update(valid='failure' not in record, finished=f.utc())
    write(path, record)
    print('Valid shared path:', record['valid'])



def verify_frames(stages):
    """Check all saved outlines, including the shared stages made before the shifted guard."""
    report = {}
    for stage in stages:
        invalid = []
        for row in stage['frames']:
            q = circle(row) if stage['name'] == 'warm' else np.array(row['q'])
            if not all(grids(q)):
                invalid.append(row['iteration'])
        report[stage['name']] = dict(frames=len(stage['frames']), invalid=invalid)
    return report



def clearance(q, n=48):
    """Lower bound for the squared divided difference on the full two-angle torus.

    W(t,s) = (z(t)-z(s))/(exp(it)-exp(is)) is a trigonometric polynomial.
    A positive k contributes powers 0..k-1 in either argument, a negative k
    contributes -1..k. Bound each derivative by the sum of absolute terms.
    Tensor linear interpolation of |W|^2 then costs at most twice the 1D error.
    Use an explicit floating-point margin, without claiming interval arithmetic.
    """
    c = original.L.stage_model(5).state(q).coefficients
    k = np.arange(len(c))-len(c)//2
    z = np.exp(2j*np.pi*np.arange(n)/n)
    wave = z[:, None]**k
    x = wave@c
    off = ~np.eye(n, dtype=bool)
    w = np.empty((n, n), complex)
    w[off] = (x[:, None]-x[None, :])[off]/(z[:, None]-z[None, :])[off]
    np.fill_diagonal(w, (wave@(k*c))/z)
    m = abs(k)
    end = np.where(k > 0, m-1, m)
    b0 = abs(c)@m
    b1 = abs(c)@(end*(end+1)/2)
    b2 = abs(c)@(end*(end+1)*(2*end+1)/6)
    allowance = .5*(2*np.pi/n)**2*(b1*b1+b0*b2)
    return float(np.min(abs(w)**2)-allowance-1.e-12*b0**2)


def guard():
    from shapely import is_valid_reason
    failed = OUT/'failed_sampled'
    checks = {}
    for p in sorted((failed/'fits').glob('*.json')):
        q = np.array(read(p)['stages'][-1]['q'])
        z = original.outline(q, 262144)
        checks[p.stem] = dict(grids_65536=grids(q), bound=clearance(q),
                             shifted_131072=[is_valid_reason(original.polygon(z[j::2]))
                                             for j in range(2)],
                             at_262144=is_valid_reason(original.polygon(z)))
    test = checks['preset_4']
    assert all(test['grids_65536']) and test['bound'] < 0
    assert all('Self-intersection' in reason for reason in test['shifted_131072'])
    start = original.M.circle()
    np.testing.assert_allclose(clearance(start), start[2]**2, rtol=1e-10)
    write(OUT/'guard.json', dict(start=clearance(start), old_endpoints=checks,
                                  source_sha256=digest(SOURCE), plan_sha256=digest(PLAN)))
    print(test)


def corrected_stage(f, initial, keys, data):
    """Activity 38's descent with the scale exit and a continuous geometry guard."""
    tic = perf_counter()
    count = len(data)
    model = f.L.stage_model(count)
    free = f.M.BANDS[count-1]
    held = f.M.held_indices(free)
    q, damping = initial.copy(), f.fitter.FIRST_DAMPING
    trials, frames = [], []
    if model.problem(q):
        raise ValueError('Invalid incoming state')
    values = material(q, keys, data)

    def step(v, damping):
        m, cost, g, h = v
        g, h = g.copy(), h.copy()
        g[held] = h[held, :] = h[:, held] = 0.
        h[held, held] = 1.e40
        try:
            move, drop = model.step(q, (m, cost, g, h), damping)
        except np.linalg.LinAlgError:
            return None, np.inf
        if move is not None:
            move[held] = 0.
        return move, drop

    def record():
        frames.append(dict(iteration=len(frames), q=q.copy(), elapsed_seconds=perf_counter()-tic,
                           loss=values[0]*f.WORKING_SCALE**2/(2*data.size), objective=values[1],
                           permittivity=f.eps(q), chord_bound=clearance(q)))

    record()
    while len(frames)-1 < 120 and len(trials) < 300:
        if frames[-1]['loss'] <= f.WORKING_SCALE**2:
            stop = 'working scale met'
            break
        if step(values, 0.)[1] <= f.fitter.STOP_DROP:
            stop = f.fitter.CONVERGED
            break
        if damping >= f.fitter.MOST_DAMPING:
            stop = f.fitter.STALLED
            break
        move, _ = step(values, damping)
        trial = dict(damping=damping, move=move, elapsed_seconds=perf_counter()-tic)
        trials.append(trial)
        if move is None:
            trial['status'] = 'local solve failed'
        else:
            x = q+move
            x[-1] = max(x[-1], f.fitter.LOW+f.fitter.INSIDE)
            problem = model.problem(x)
            if not problem and not f.polygon(f.outline(x, 16384)).is_valid:
                problem = 'crosses at 16384 points'
            if problem:
                trial['status'] = problem
            else:
                try:
                    candidate = material(x, keys, data)
                except (RuntimeError, FloatingPointError, np.linalg.LinAlgError) as error:
                    trial['status'] = str(error)
                else:
                    trial['objective'] = candidate[1]
                    if candidate[1] < values[1]:
                        q, values = x, candidate
                        trial['status'] = 'accepted'
                        record()
                        damping = max(f.fitter.LEAST_DAMPING, .3*damping)
                        continue
                    trial['status'] = 'no decrease'
        damping *= 10.
    else:
        stop = 'accepted step limit' if len(frames)-1 == 120 else 'trial limit'
    fine = material(q, keys, data, fine=True)
    drops = [step(v, 0.)[1] for v in (values, fine)]
    seconds = perf_counter()-tic
    np.testing.assert_array_equal(q[held], initial[held])
    for frame in frames:
        frame['xy_mm'] = f.xy(f.outline(frame['q']))
        frame['simple'] = frame['chord_bound'] > 0
    assert all(row['simple'] for row in frames)
    return dict(name=f'2–{f.GHZ[count-1]} GHz', frequencies_ghz=f.GHZ[:count], free=free, q=q,
                frames=frames, seconds=seconds, steps=len(frames)-1, trials=trials, stop=stop,
                valid=True, loss=frames[-1]['loss'], fine_loss=fine[0]*f.WORKING_SCALE**2/(2*data.size),
                scale=f.working(data), predicted_drops=drops, settled=bool(max(drops) <= f.fitter.MINIMUM_DROP))


def guarded(f, continuous=False, points=48):
    """Apply two extra shifted checks inside the existing fit and decision clocks."""
    def checked_model(n):
        model = original.L.stage_model(n)

        def problem(q):
            why = model.problem(q)
            if why:
                return why
            if continuous and not clearance(q, points) > 0:
                return 'positive chord bound not established'
            if not all(grids(q)):
                return 'crosses at 65536 points on at least one grid'

        checked = SimpleNamespace(**vars(model))
        checked.problem = problem
        return checked

    f.L = SimpleNamespace(stage_model=checked_model)
    if continuous:
        f.stage = lambda initial, keys, data: corrected_stage(f, initial, keys, data)
    f.evaluate = material


def sources(f):
    modules = (original, f.M, f.A, f.L, f.S, f.fitter, f.L.W, f.L.W.checked_fit,
               f.L.W.checked_fit.M, f.D, f.rules, f.rod, f.measured)
    paths = [SOURCE, PLAN, *[Path(m.__file__).relative_to(Path.cwd()) for m in modules]]
    return {str(p): digest(p) for p in paths}


def compare():
    f = replay()
    state_file = OUT/'state.json'
    if state_file.exists() or (OUT/'closed.json').exists():
        raise FileExistsError('Comparison already started')
    table = f.Table()
    obs = read(OUT/'observations/shared_3.json')
    table.parsed.append(dict(obs['reveal'], keys=tuple(map(tuple, obs['reveal']['keys']))))
    assert tuple(map(tuple, obs['keys'])) == f.START
    assert read(OUT/'fits/shared_3.json')['valid']
    arms = dict(active=[3], preset=[3])
    failures, outlines = {}, {}
    state = dict(started=f.utc(), status='running', threads=torch.get_num_threads(),
                 source_sha256=sources(f), arms=arms, failures=failures,
                 numpy=np.__version__, torch=torch.__version__, checks={})
    write(state_file, state)
    continuous = (OUT/'guard.json').exists()
    guarded(f, continuous=continuous)
    choice_error = {}

    def timed_choice(*args):
        start = perf_counter()
        try:
            # Same scoring and winner check as 38, with the extra guards on both neighbours.
            if continuous:
                guarded(f, continuous=True, points=96)
            pick = choose(*args)
            if continuous:
                pick['neighbour_bounds_96'] = [clearance(x, 96) for x in pick['states'][1:]]
                assert min(pick['neighbour_bounds_96']) > 0
            return pick
        except Exception:
            choice_error['seconds'] = perf_counter()-start
            raise
        finally:
            guarded(f, continuous=continuous)

    choose = f.choose
    f.choose = timed_choice
    try:
        outlines['shared_3'] = verify_frames(read(OUT/'fits/shared_3.json')['stages'])
        assert all(not item['invalid'] for item in outlines['shared_3'].values())
        f.verify({'shared': [3]}, table)
        write(OUT/'before_choice.json', dict(frozen=f.utc(), sha256=f.hashes(),
              source_sha256=state['source_sha256'], shared_checks=outlines['shared_3'],
              method='Early exit at 2 GHz, smooth shape terms, log material prior',
              chord_and_scale_at_all_stages=continuous, order=['active', 'preset'], heldout=f.HELD))
        for arm in arms:
            for n in range(4, 7):
                choice_error.clear()
                try:
                    f.acquire(table, arm, n)
                    name = f.stem(arm, n)
                    path = f.path('fits', arm, n)
                    fit = read(path)
                    keys = tuple(map(tuple, read(f.path('observations', arm, n))['keys']))
                    stage, = fit['stages']
                    fit['valid'] = review(stage, keys)
                    write(path, fit)
                    outlines[name] = verify_frames([stage])
                    assert all(not item['invalid'] for item in outlines[name].values())
                    if arm == 'active':
                        pick = read(f.path('picks', arm, n))
                        assert all(all(grids(np.array(x))) for x in pick['states'])
                    arms[arm].append(n)
                    if not fit['valid']:
                        raise ValueError('Failed endpoint check')
                except Exception as error:
                    failures[arm] = dict(n=n, reason=str(error), error=traceback.format_exc(),
                                         **choice_error)
                    traceback.print_exc()
                    break
                finally:
                    write(OUT/'reveals.json', table.parsed)
                    write(state_file, state)
        state['checks']['records'] = f.verify(arms, table)
        write(OUT/'review.json', dict(grids=[65536, 65536], offsets=[0, .5], outlines=outlines,
                                      records=state['checks']['records']))
        # No held-out target is needed to make or freeze predictions.
        for arm, counts in arms.items():
            for n in counts:
                if arm == 'preset' and n == 3:
                    continue
                endpoint = read(f.path('fits', arm, n))['stages'][-1]
                q = np.array(endpoint['q'])
                write(f.path('predictions', arm, n), dict(
                    keys=f.HELD, predicted=f.pack(f.fields(q, f.HELD, fine=True)[0]),
                    coarse=f.pack(f.fields(q, f.HELD)[0])))
        write(OUT/'closed.json', dict(closed=f.utc(), arms=arms, failures=failures, sha256=f.hashes(),
                                      source_sha256=state['source_sha256']))
        state['status'] = 'frozen'
    except Exception:
        state.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        state.update(sha256=f.hashes(), finished=f.utc())
        write(state_file, state)


if __name__ == '__main__':
    torch.set_num_threads(1)
    if sys.argv[1] == 'diagnose':
        diagnose()
    elif sys.argv[1] in ('prefix', 'regularize', 'material', 'correct'):
        prefix(sys.argv[1])
    elif sys.argv[1] == 'guard':
        guard()
    elif sys.argv[1] == 'compare':
        compare()
    elif sys.argv[1] == 'check':
        check(Path(sys.argv[2]) if len(sys.argv) > 2 else OUT/'fits/shared_3.json')
    else:
        raise ValueError(sys.argv[1])
