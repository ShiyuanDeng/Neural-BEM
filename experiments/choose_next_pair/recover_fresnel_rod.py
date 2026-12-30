"""Activity 41. Isolate the measured rod replay from the frozen activity 38 code."""
from dataclasses import replace
from time import perf_counter
from types import SimpleNamespace
from importlib.util import module_from_spec
from pathlib import Path
import sys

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
    target = OUT/{'prefix': 'control', 'regularize': 'failed_smoothing', 'material': ''}[variant]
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
        if variant == 'material':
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


if __name__ == '__main__':
    torch.set_num_threads(1)
    if sys.argv[1] == 'diagnose':
        diagnose()
    elif sys.argv[1] in ('prefix', 'regularize', 'material'):
        prefix(sys.argv[1])
    elif sys.argv[1] == 'check':
        check(Path(sys.argv[2]) if len(sys.argv) > 2 else OUT/'fits/shared_3.json')
    else:
        raise ValueError(sys.argv[1])
