"""Activity 27. One continuing TG-002 fit to saved observations, no simulation or search."""
import argparse
from pathlib import Path
import signal
from time import process_time
import traceback

import numpy as np
import shapely

from bem_inverse import FourierCurve
from bem_inverse.io import digest, read, write
from experiments.benchmark import campaign as B
from . import adaptive_pairs as A, continuous_data as D, mixed_circle as M, modal_fit as MF
from . import scene as S, table as T
from .replay_fits import readings, utc

SOURCE = Path('results/active_sensing/2026-12-30_choose_pairs_during_each_fit')
BUDGET = 600


def replay(fit, pairs, data, previous):
    """Recover each start, slider move and cost independently of the stage loop."""
    model = M.L.stage_model(5)
    if previous is None:
        np.testing.assert_array_equal(fit['start'], M.circle())
        q = np.array(fit['warmup']['q'])
        np.testing.assert_array_equal(q[3:-1], 0.)
        counts = range(1, 6)
    else:
        assert 'warmup' not in fit
        q = np.array(previous['stages'][-1]['q'])
        np.testing.assert_array_equal(fit['start'], q)
        counts = (5,)
    assert len(fit['stages']) == len(counts)
    checks = []
    for j, end in zip(counts, fit['stages']):
        free = M.BANDS[j-1]
        held = M.held_indices(free)
        assert end['held'] == held.tolist() and end['free'] == free
        assert end['N'] == 2*data[:j].size and end['valid']
        assert end['steps'] == len(end['accepted']) <= 120 and end['trials'] <= 300
        assert end['slider']['trial_constructions'] == end['trials']-end['local_failures']
        start = q
        update = MF.slider.SliderUpdate(S.LENGTH, device='cpu')
        cost = end['start_M']+np.sum((q[9:-1]/model.SCALES)**2)
        for accepted in end['accepted']:
            space, _ = MF.prepare(q, held, update)
            trial, _ = MF.trial(q, np.array(accepted['move']), held, space, update)
            q = np.array(accepted['q'])
            np.testing.assert_array_equal(trial, q)
            np.testing.assert_array_equal(q[held], start[held])
            assert model.problem(q) is None and accepted['cost'] < cost
            cost = accepted['cost']
        np.testing.assert_array_equal(q, end['q'])
        assert model.problem(q) is None
        state = model.state(q)
        points = state.points(16384)
        assert np.isfinite(points).all() and shapely.Polygon(np.c_[points.real, points.imag]).is_valid
        # A separate field call, state conversion and complex residual calculation.
        def misfit(x, cutoff):
            s = model.state(x)
            y = D.fields(FourierCurve(s.coefficients/S.LENGTH), s.permittivity/S.BACKGROUND_PERMITTIVITY,
                         pairs, D.context(cutoff))
            return np.sum(np.abs(y[:j]-data[:j])**2)/T.ETA**2

        start_m = misfit(start, 24)
        m, fine = (misfit(q, k) for k in (24, 48))
        penalty = np.sum((q[9:-1]/model.SCALES)**2)
        values = [start_m, m, fine, penalty, m+penalty, cost]
        expected = [end[k] for k in ('start_M', 'M', 'M_fine', 'penalty', 'objective', 'objective')]
        assert np.isfinite(values).all()
        np.testing.assert_allclose(values, expected, rtol=1.e-6, atol=1.e-12)
        limit = A.X.fitter.LINES['p95'](end['N'])
        assert (max(m, fine) <= limit) == end['passes']
        assert (end['stop'] == M.N.NOISE_STOP) == (j < 5 and m <= 1.21*end['N'])
        checks.append(dict(frequencies=j, free=free, steps=end['steps'], start_M=start_m, M=m, M_fine=fine,
                           penalty=penalty, cost=m+penalty, cost_relative_error=abs(m+penalty-cost)/cost,
                           contrast=state.permittivity/S.BACKGROUND_PERMITTIVITY, limit=limit,
                           passes=end['passes'], simple_16384=True, exact_holds_and_moves=True))
    return checks


def run(out):
    M.W.one_thread()
    out.mkdir(parents=True, exist_ok=False)
    manifest = read(SOURCE/'state.json')
    assert manifest['status'] == 'complete' and manifest['noise'] == T.ETA
    np.testing.assert_array_equal(manifest['frequencies'], S.FREQUENCIES_HZ)
    paths = [Path(__file__), *M.fit_sources(), B.start_path(), B.ROOT/SOURCE/'state.json',
             *(Path(module.__file__) for module in (M, A, A.C, A.X, A.R, A.F))]
    info = dict(status='running', started=utc(), budget_cpu_seconds=BUDGET, threads=1, device='cpu',
                source=SOURCE, frequencies=S.FREQUENCIES_HZ, noise=T.ETA, bands=M.BANDS, **MF.METHOD,
                sha256={str(p.relative_to(B.ROOT)): digest(p) for p in paths}, checks=[], failures=[])
    write(out/'state.json', info)
    previous = None

    def timeout(*_):
        raise TimeoutError('Ten CPU minutes elapsed.')

    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, BUDGET)
    started = process_time()
    try:
        for n in (3, 4):
            case = ['c_shape', 2, n, 'C']
            name = M.filename(case)
            source = SOURCE/'observations'/name
            assert digest(source) == manifest['sha256'][str(source)]
            info['sha256'][str(source)] = digest(source)
            row = read(source)
            assert row['case'] == case
            np.testing.assert_array_equal(row['stations'][:3], A.C.INITIAL)
            design = A.layout(row['stations'], 'C')
            np.testing.assert_array_equal(design.slots, row['slots'])
            pairs = S.AnglePairs(design.links, repeated=True)
            np.testing.assert_array_equal(pairs.degrees, row['pairs'])
            if previous:
                assert design.stations[:-1] == past.stations and design.slots[:9] == past.slots
                pair = design.stations[-1]
                gain = A.Gain(past, 'C', previous['stages'][-1])
                np.testing.assert_array_equal(gain.additions(pair), design.links[9:])
                value, direct = gain([pair])[0], gain.direct(pair)
                info['candidate'] = dict(pair=pair, gain=value, direct=direct, states=gain.states,
                                         halved=gain.halved, problems=gain.end_problems,
                                         links_added=gain.additions(pair))
                assert np.isfinite(value) and value > 0
                np.testing.assert_allclose(value, direct, rtol=1.e-8, atol=1.e-7)
                np.testing.assert_array_equal(readings(row)[:, :9], data)
            data = readings(row)
            assert data.shape == (5, n*n)
            record = dict(case=case, observations_sha256=digest(source))
            path = out/'fits'/name
            try:
                A.continue_fit(pairs, data, previous, record)
            finally:
                write(path, record)
                info['sha256'][str(path)] = digest(path)
            saved = read(path)
            checks = replay(saved, pairs, data, previous)
            assert any(move['maximum_normal_m'] > 0 for end in saved['stages'] for move in end['accepted'])
            info['checks'].append(dict(pairs=n, links=n*n, stages=checks))
            write(out/'state.json', info)
            print(name, checks[-1], flush=True)
            previous, past = saved, design
        assert all(digest(p) == h for p, h in info['sha256'].items())
        info.update(status='complete')
    except Exception:
        info.update(status='failed')
        info['failures'].append(traceback.format_exc())
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        write(out/'state.json', dict(info, ended=utc(), cpu_seconds=process_time()-started))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    run(parser.parse_args().out)
