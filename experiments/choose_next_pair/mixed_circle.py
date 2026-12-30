"""Modal slider continuation using activity 21’s schedule. Start at three pairs, widen with frequency and continue through pair six."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import partial
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from . import continuous_data as D, cross_pair as X, ladder_a as L, modal_fit as MF, noise_ladder as N
from . import replay_wider_a as W, scene as S, score, table as T
from .replay_fits import readings, utc

TIMING = ('peanut', 2, 'B')
BANDS = (6, 12, 16, 22, 28)
PRIOR = Path('results/active_sensing/2026-12-29_stop_at_the_noise_level/from_saved')
KEYS = [(s, d, n, a) for s in W.SHAPES for d in W.DRAWS for n in W.COUNTS
        for a in 'ABCR' if n > 3 or a != 'C']


def filename(key):
    return '_'.join(map(str, key))+'.json'


def source(meta, key):
    folder = Path(meta['reference']) if key[-1] == 'A' else W.SOURCE.parent
    return folder/'fits'/filename(key)


def observation(meta, key):
    row = read(source(meta, key))
    return S.AnglePairs(row['pairs'], repeated=True), readings(row)


def verify(meta):
    """Verify links, roles, prefixes and slot noise without using any saved fit."""
    hashes = {}
    past = {}
    for key in KEYS:
        s, d, n, a = key
        src = source(meta, key)
        hashes[str(src)] = digest(src)
        if a == 'A':
            assert hashes[str(src)] == meta['sha256'][str(src)]
        row = read(src)
        stations, y = row['stations'], readings(row)
        assert len(stations) == n and stations[:3] == meta['initial']
        if a == 'A':
            slots, links = [(j, j) for j in range(n)], stations
        else:
            layout = X.layout(stations, repeats=a == 'R')
            slots, links = layout.slots, layout.links
            paired = read(source(meta, (s, d, n, 'A')))
            if a != 'C':
                assert stations == paired['stations']
                diagonal = [slots.index((j, j)) for j in range(n)]
                np.testing.assert_allclose(y[:, diagonal], readings(paired), rtol=0., atol=1.e-12)
            if a == 'R':
                noise = X.noise(W.SHAPES.index(s), d)
                for j, slot in enumerate(slots):
                    i = slot[0]
                    np.testing.assert_allclose(y[:, j]-noise[slot], y[:, diagonal[i]]-noise[i,i],
                                               atol=1.e-12, rtol=0.)
        assert y.shape == (5, len(slots)) and np.isfinite(y).all()
        assert slots == list(map(tuple, row['slots']))
        np.testing.assert_array_equal(row['pairs'], S.canonical_degrees(links))
        if n > 3:
            before = past[s,d,n-1,'B' if a == 'C' and n == 4 else a]
            assert before['stations'] == stations[:-1]
            np.testing.assert_array_equal(y[:, :len(before['pairs'])], readings(before))
        past[s,d,n,a] = {k: row[k] for k in ('stations', 'real', 'imag', 'pairs')}
    return hashes


def initial():
    curve = curve_from(read(B.start_path()))
    np.testing.assert_allclose(curve.coefficients*S.LENGTH, [0., 0., .065], rtol=0., atol=1.e-15)
    return curve


def circle():
    return np.r_[0., 0., .065, np.zeros(24), np.log(2*S.BACKGROUND_PERMITTIVITY)]


def check(meta):
    model, q = MF, circle()
    checks = {}
    for arm in 'BCR':
        pairs, _ = observation(meta, (*TIMING[:2], 6, arm))
        prediction, jac = model.fields(q, pairs, jacobian=True)
        reference = D.fields(initial(), 2., pairs, D.context(D.REFINED))
        error = np.linalg.norm(prediction-reference)/np.linalg.norm(reference)
        columns = []
        for j, h in enumerate(np.r_[np.full(27, 1.e-7), 1.e-6]):
            step = h*np.eye(28)[j]
            delta = model.fields(q+step, pairs)[0]-model.fields(q-step, pairs)[0]
            columns.append(np.linalg.norm(delta/(2*h)-jac[..., j])/np.linalg.norm(jac[..., j]))
        checks[arm] = dict(prediction=error, derivatives=columns, maximum=max(columns),
                           passed=bool(np.all(np.asarray([error, *columns]) < .001)))
    return checks


def warmup(curve, pairs, data):
    """Run only the common band-1 warm-up of continuous_data.fit_measured."""
    f = S.FREQUENCIES_HZ[0]
    first = D.Observation(S.wavenumber(f)*S.LENGTH, D.acquisition(pairs), data[0], f, sigma_real_imag=T.ETA)
    physics = D.context(T.TRACE_CUTOFF)
    warm = D.fit(D.Problem(curve, (first,), None, 2., length_unit_m=S.LENGTH),
                 solver='modal_muller', execution=D.CPU, physics=physics,
                 forward_solve=partial(D.modal_muller.forward_solve, context=physics),
                 geometry_update='slider', material=D.MaterialUnknown(),
                 policy=D._Warmup(prefix_frequencies_hz=(), prefix_quotas=()))
    if warm['outcome'] not in ('COMPLETED_SCHEDULE', 'NOISE_DISCREPANCY_REACHED'):
        raise RuntimeError(f"Warm-up failed: {warm['outcome']} {warm['detail']}")
    shape = curve_from(warm['final_curve']).coefficients*S.LENGTH
    centre, radius = shape[len(shape)//2:len(shape)//2+2]
    q = circle()
    q[:3] = centre.real, centre.imag, abs(radius)
    q[-1] = max(np.log(S.BACKGROUND_PERMITTIVITY*warm['final_contrast']), X.fitter.LOW+X.fitter.INSIDE)
    stage = warm['stages'][0]
    return dict(q=q, iterations=stage['accepted_steps'], stop=stage['stop'],
                contrast=warm['final_contrast'], outcome=warm['outcome'])


def held_indices(free):
    orders = S.FAMILY[2:]+W.EXTRA
    active = sorted(orders, key=lambda k: (abs(k), k))[:(free-4)//2]
    held = [j for i, k in enumerate(orders) if k not in active for j in (3+2*i, 4+2*i)]
    assert len(held) == 28-free
    return np.asarray(held, dtype=int)


def frequency_stage(q, pairs, data):
    """Hold unreleased orders in the slider solve throughout the frequency prefix."""
    return MF.stage(q, pairs, data, held_indices(BANDS[len(data)-1]))


def fit_sources():
    return [Path(m.__file__) for m in (MF, MF.slider, MF.modal_muller, MF.modal_muller.b7_data_jacobian,
                                      D, S, T, L, W, N, X.fitter, W.checked_fit, W.checked_fit.M)]


def search(out, meta, case):
    shape, draw, arm = case
    if arm == 'C':
        prefix = read(out/'fits'/filename((shape, draw, 3, 'B')))
        q = np.asarray(prefix['stages'][-1]['q'])
        elapsed, iterations = prefix['seconds'], prefix['iterations']
    else:
        q, elapsed, iterations = circle(), 0., 0
    for n in range(4 if arm == 'C' else 3, 7):
        key = shape, draw, n, arm
        pairs, data = observation(meta, key)
        record = dict(case=key, start=q, stages=[], **MF.METHOD)
        tic = perf_counter()
        try:
            if n == 3:
                warm = warmup(initial(), pairs, data)
                warm['seconds'] = perf_counter()-tic
                record['warmup'] = warm
                q = warm['q']
                iterations += warm['iterations']
            for count in (range(1, 6) if n == 3 else (5,)):
                end = frequency_stage(q, pairs, data[:count])
                record['stages'].append(end)
                q = np.asarray(end['q'])
                iterations += end['steps']
            record['increment_seconds'] = perf_counter()-tic
            elapsed += record['increment_seconds']
            record.update(seconds=elapsed, iterations=iterations, complete=n == 6)
        except Exception:
            record.update(seconds=elapsed+perf_counter()-tic, error=traceback.format_exc())
            raise
        finally:
            write(out/'fits'/filename(key), record)
    return elapsed


def cost(fit):
    return dict(cost=fit['M']+fit['penalty'], cost_fine=fit['M_fine']+fit['penalty'])


def diagnose(out, meta, key):
    """Only this phase may read the truth and prior results. Never replace a fitted end."""
    tic = perf_counter()
    shape, draw, n, arm = key
    name = filename(key)
    record = read(out/'fits'/name)
    end = record['stages'][-1]
    truth_path = B.INPUTS/'inputs'/shape/'truth.json'
    assert digest(truth_path) == meta['sha256'][str(truth_path.relative_to(B.ROOT))]
    truth = S.State(curve_from(read(truth_path)).coefficients*S.LENGTH, 4.*S.BACKGROUND_PERMITTIVITY)
    pairs, data = observation(meta, key)
    model = MF
    q = np.array(end['q'])
    # Evaluate the existing drawing reference under the same modal physics.
    # Never start another fit from truth or compare a nodal cost to a modal one.
    folder = N.REFERENCE if arm == 'A' else Path('results/active_sensing/2026-12-30_continue_one_fit_to_six_pairs')
    path = folder/'diagnostic'/name
    old = read(path)
    ref_q = np.array(old['q'])
    assert old['N'] == data.size*2
    historical_m = L.stage_model(5).evaluate(ref_q, pairs, data, T.ETA)[0]
    np.testing.assert_allclose(historical_m, old['M'], rtol=1.e-8)
    m, fine = (MF.misfit(ref_q, pairs, data, fine=f) for f in (False, True))
    ref = dict(source=path, sha256=digest(path), q=ref_q, M=m, M_fine=fine, penalty=old['penalty'],
               passes=max(m, fine) <= X.fitter.LINES['p95'](old['N']))
    write(out/'diagnostic'/name, ref)
    result = L.reference_gap(model, pairs, q, ref_q, cost(end), cost(ref))
    saved = read(source(meta, key))
    err = score.errors(model.state(q), truth)
    area = min(2., err['area_error']) if end['valid'] else 2.
    prefix = read(out/'fits'/filename((shape, draw, 3, 'B' if arm == 'C' else arm)))
    result.update(case=key, errors=err, complete=n == 6, increment_seconds=record['increment_seconds'], area_pct=100*area, valid=end['valid'], passed=end['passes'],
                  settled=end['stationary'], iterations=record['iterations'], seconds=record['seconds'],
                  warmup_iterations=prefix['warmup']['iterations'], warmup_seconds=prefix['warmup']['seconds'],
                  values=end['N'], misfit=end['M'], fine_misfit=end['M_fine'], penalty=end['penalty'],
                  limit=X.fitter.LINES['p95'](end['N']), **cost(end), reference=cost(ref),
                  reference_area_pct=100*min(2., score.errors(model.state(ref_q), truth)['area_error']),
                  reference_passed=ref['passes'], reference_iterations=old['steps'], reference_seconds=old['seconds'],
                  ten_area_pct=100*saved['capped_area'], ten_passed=saved['fit']['passes'])
    if arm == 'A':
        old = read(PRIOR/'scores'/name)
        result.update(previous_area_pct=100*old['ladder']['area'], previous_passed=old['ladder']['passes'],
                      previous_comparison=old['comparison'])
    write(out/'scores'/name, result)
    return perf_counter()-tic


def run(out, timing):
    tic = perf_counter()
    meta = W.verify_source()
    hashes = verify(meta)
    for p in [Path(__file__), *fit_sources(),
              B.start_path(), B.ROOT/W.SOURCE]:
        hashes[str(p.relative_to(B.ROOT))] = digest(p)
    assert len(KEYS) == len(set(KEYS)) == 180
    if timing:
        out.mkdir(parents=True, exist_ok=False)
    else:
        prior = read(out/'timing.json')
        assert prior['status'] == 'complete' and hashes == prior['sha256']
        assert set((out/'fits').glob('*.json')) == {
            out/'fits'/filename((*TIMING[:2], n, 'B')) for n in W.COUNTS}
        assert not (out/'state.json').exists()
    state = out/('timing.json' if timing else 'state.json')
    info = dict(started=utc(), status='running', workers=1 if timing else 8, threads=1, sha256=hashes,
                source=W.SOURCE, noise=T.ETA, frequencies=S.FREQUENCIES_HZ, contrast_start=2.,
                radius_m=.065, bands=BANDS, **MF.METHOD, orders=W.EXTRA, search=[] if timing else prior['search'],
                diagnose=[], failures=[])

    def save():
        write(state, dict(info, seconds=perf_counter()-tic))

    save()
    try:
        if timing:
            W.one_thread()
            checks = check(meta)
            write(out/'checks.json', checks)
            if not all(r['passed'] for r in checks.values()):
                raise ArithmeticError('Mixed or repeated field checks failed.')
            elapsed = search(out, meta, TIMING)
            info['search'].append(dict(case=TIMING, seconds=elapsed))
            print('Mixed fit including warm-up', elapsed, flush=True)
        else:
            with ProcessPoolExecutor(max_workers=8, initializer=W.one_thread) as pool:
                # C must wait until B has frozen the common three-pair state.
                first = [(s,d,a) for s in W.SHAPES for d in W.DRAWS for a in 'ABR' if (s,d,a) != TIMING]
                joint = [(s,d,'C') for s in W.SHAPES for d in W.DRAWS]
                for phase, keys in ((search, first), (search, joint), (diagnose, KEYS)):
                    label = phase.__name__
                    info['phase'] = label
                    save()
                    jobs = {pool.submit(phase, out, meta, k): k for k in keys}
                    for job in as_completed(jobs):
                        try:
                            info[label].append(dict(case=jobs[job], seconds=job.result()))
                        except Exception:
                            info['failures'].append(dict(case=jobs[job], phase=label, error=traceback.format_exc()))
                        save()
                    print(label, len(info[label]), 'elapsed', perf_counter()-tic, flush=True)
                    if info['failures']:
                        raise RuntimeError(f'{label} failed. See state.json.')
        info.update(status='complete', phase=None)
    except Exception:
        info.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        info.update(ended=utc())
        save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    phase = parser.add_mutually_exclusive_group(required=True)
    phase.add_argument('--check-and-time', action='store_true')
    phase.add_argument('--finish', action='store_true')
    args = parser.parse_args()
    run(args.out, args.check_and_time)
