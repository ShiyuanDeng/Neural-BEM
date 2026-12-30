"""Activity 41. Isolate the measured rod replay from the frozen activity 38 code."""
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


if __name__ == '__main__':
    torch.set_num_threads(1)
    if sys.argv[1] == 'diagnose':
        diagnose()
    elif sys.argv[1] == 'check':
        check(Path(sys.argv[2]) if len(sys.argv) > 2 else OUT/'fits/shared_3.json')
    else:
        raise ValueError(sys.argv[1])
