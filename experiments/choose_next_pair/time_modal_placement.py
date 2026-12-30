"""Activity 28. Isolated timing of one saved three-to-four-pair continuation."""
import argparse
from collections import Counter
from contextlib import ExitStack, contextmanager
from pathlib import Path
import platform
import subprocess
import sys
from time import perf_counter
import traceback
from unittest.mock import patch

import numpy as np
import torch

from bem_inverse import Execution
from bem_inverse.forward_solvers import modal_muller as MM
from bem_inverse.geometry_update_methods import slider
from bem_inverse.io import read, write, digest
from experiments.benchmark import campaign as B
from . import adaptive_pairs as A, batch_modal_placement as batch, continuous_data as D
from . import mixed_circle as M, modal_fit as MF, scene as S, table as T
from .frozen_placement import adaptive_pairs as old, recorded_path
from .replay_fits import readings, utc
from . import profile_modal_placement as instrument

NODAL = Path('results/active_sensing/2026-12-30_choose_pairs_during_each_fit')
MODAL = Path('results/active_sensing/2026-12-30_modal_slider_placement')
METHODS = ('nodal', 'modal', 'cuda', 'batch', 'reuse')
GPU = ('cuda', 'batch')


def inputs():
    rows, refs = [], {}
    hashes = {}
    for directory in (NODAL, MODAL):
        path = directory/'state.json'
        saved = read(path)
        hashes[str(path)] = digest(path)
        assert saved['status'] == 'complete' and saved['noise'] == T.ETA
        np.testing.assert_array_equal(saved['frequencies'], S.FREQUENCIES_HZ)
        refs[directory] = []
        for n in (3, 4):
            name = f'c_shape_2_{n}_C.json'
            obs, fit = NODAL/'observations'/name, directory/'fits'/name
            for p in (obs, fit):
                assert digest(p) == saved['sha256'][str(p)]
                hashes[str(p)] = digest(p)
            record = read(fit)
            assert digest(obs) == record['observations_sha256']
            refs[directory].append(record)
            if directory == NODAL:
                row = read(obs)
                layout = A.layout(row['stations'], 'C')
                pairs, y = S.AnglePairs(layout.links, repeated=True), readings(row)
                np.testing.assert_array_equal(pairs.degrees, row['pairs'])
                np.testing.assert_array_equal(layout.slots, row['slots'])
                if n == 4:
                    assert rows[0][2].stations == layout.stations[:3]
                    np.testing.assert_array_equal(y[:, :9], rows[0][1])
                rows.append((pairs, y, layout))
        for p, h in saved['sha256'].items():
            if p.endswith('.py') or p.endswith('/start.json'):
                file = recorded_path(p) if directory == NODAL else Path(p)
                assert digest(file) == h, p
                hashes[str(file.resolve().relative_to(B.ROOT))] = h
    return rows, refs, hashes


@contextmanager
def backend(method):
    """Process-local substitutions only. Keep the actual stage and continuation loops."""
    with ExitStack() as stack:
        if method in GPU:
            stack.enter_context(patch.object(D, 'CPU', Execution(device='cuda', frequency_threads=1)))
            original = slider.SliderUpdate

            def gpu_slider(length, *, device=None, **kw):
                return original(length, device='cuda', **kw)

            stack.enter_context(patch.object(slider, 'SliderUpdate', gpu_slider))
        if method == 'batch':
            stack.enter_context(patch.object(MF, 'fields', batch.fields))
        if method == 'reuse':
            # Cache only repeated A3 work for the same state, acquisition and frequency.
            kernels = MM.point_kernels
            key, answer = None, None

            def reused(geometry, k, points, **options):
                nonlocal key, answer
                if key is None or key[0] is not geometry or key[1] != k or any(
                        a is not b for a, b in zip(points, key[2])) or options != key[3]:
                    key = geometry, k, points, options
                    answer = kernels(geometry, k, points, **options)
                return answer

            stack.enter_context(patch.object(MM, 'point_kernels', reused))
        yield


def synchronize(method):
    if method in GPU:
        torch.cuda.synchronize()


def probe(rows, refs, out):
    pairs = rows[0][0]
    q = np.array(refs[MODAL][0]['stages'][-1]['q'])
    records = []
    for fine in (False, True):
        for method in METHODS[1:]:
            print('linearisation', method, 'fine', fine, flush=True)
            with backend(method):
                def evaluate():
                    update = slider.SliderUpdate(S.LENGTH, device='cpu')
                    space, _ = MF.prepare(q, np.array([], int), update)
                    y, j = MF.fields(q, pairs, fine=fine, jacobian=True, space=space)
                    return y, j[..., :-1], j[..., -1]

                evaluate()
                synchronize(method)
                times = []
                for _ in range(3):
                    start = perf_counter()
                    values = evaluate()
                    synchronize(method)
                    times.append(perf_counter()-start)
                if method == 'modal':
                    reference = values
                errors = [np.linalg.norm(a-b)/np.linalg.norm(b) for a, b in zip(values, reference)]
                passed = bool(np.all(np.array(errors) < [1.e-8, 1.e-8, 1.e-6]))
                row = dict(method=method, cutoff=MF.CUTOFFS[fine], seconds=times,
                           relative_errors=errors, passed=passed)
                print(row, flush=True)
                records.append(row)
                write(out/'components.json', records)
    return records


def timed_fit(method, rows):
    driver = old if method == 'nodal' else A
    fits = []
    synchronize(method)
    start = perf_counter()
    for n, (pairs, data, _) in enumerate(rows, 3):
        record = dict(case=['c_shape', 2, n, 'C'])
        driver.continue_fit(pairs, data, fits[-1] if fits else None, record)
        fits.append(record)
    synchronize(method)
    elapsed = perf_counter()-start
    return fits, elapsed


def compare(fits, reference):
    """The data check is separate from the tolerance and decision comparisons."""
    stages = []
    decisions = ['free', 'N', 'valid', 'passes', 'stationary', 'stop', 'steps', 'trials',
                 'refused', 'local_failures', 'singular']
    for i, (fit, ref) in enumerate(zip(fits, reference, strict=True)):
        if i == 0:
            np.testing.assert_array_equal(fit['start'], M.circle())
            initial = fit['warmup']
            warm = {k: initial[k] == ref['warmup'][k] for k in ('stop', 'iterations', 'outcome')}
            q = np.asarray(initial['q'])
            warm['max_abs_q'] = np.max(abs(q-np.asarray(ref['warmup']['q'])))
            np.testing.assert_array_equal(q[3:-1], 0.)
        else:
            assert 'warmup' not in fit
            np.testing.assert_array_equal(fit['start'], q)
        for end, saved in zip(fit['stages'], ref['stages'], strict=True):
            held = M.held_indices(end['free'])
            np.testing.assert_array_equal(end['held'], held)
            after = np.asarray(end['q'])
            np.testing.assert_array_equal(q[held], after[held])
            assert M.L.stage_model(5).problem(after) is None
            for move in end.get('accepted', []):
                np.testing.assert_array_equal(q[held], np.asarray(move['q'])[held])
            q = after
            r = np.asarray(saved['q'])
            shifts = q-r
            diff = [k for k in decisions if end[k] != saved[k]]
            a, b = end.get('accepted', []), saved.get('accepted', [])
            if [x['trial'] for x in a] != [x['trial'] for x in b]:
                diff.append('accepted_indices')
            m, mr = ([e[k] for k in ('start_M', 'M', 'M_fine')] for e in (end, saved))
            costs, cr = ([e[k]+e['penalty'] for k in ('M', 'M_fine')] for e in (end, saved))
            record = dict(pairs=i+3, free=end['free'], steps=end['steps'], trials=end['trials'],
                          seconds=end['seconds'], q=q, stop=end['stop'], passes=end['passes'],
                          stationary=end['stationary'], M=m, penalty=end['penalty'], changes=diff,
                          max_abs_q=np.max(abs(shifts)), max_shape_m=np.max(abs(shifts[:-1])),
                          contrast=np.exp(q[-1])/S.BACKGROUND_PERMITTIVITY,
                          contrast_shift=(np.exp(q[-1])-np.exp(r[-1]))/S.BACKGROUND_PERMITTIVITY,
                          max_same_label_mm=1000*np.max(abs(MF.state(shifts).points(16384))),
                          max_relative_misfit=max(abs(np.array(m)-mr)/mr),
                          max_relative_cost=max(abs(np.array(costs)-cr)/cr),
                          misfits_ok=np.allclose(m, mr, rtol=1.e-8, atol=1.e-9),
                          costs_ok=np.allclose(costs, cr, rtol=1.e-6, atol=1.e-12))
            if a and len(a) == len(b):
                for k in ('q', 'move'):
                    delta = [np.max(abs(np.asarray(x[k])-y[k])) for x, y in zip(a, b)]
                    record['max_accepted_'+k+'_shift'] = max(delta)
            stages.append(record)
    return dict(warmup=warm, carry_and_holds=True, stages=stages,
                decisions_ok=all(warm[k] for k in ('stop', 'iterations', 'outcome')) and
                not any(s['changes'] for s in stages),
                misfits_ok=all(s['misfits_ok'] for s in stages), costs_ok=all(s['costs_ok'] for s in stages))


def gain_check(method, rows, fitted, hashes):
    if method == 'nodal':
        name = NODAL/'picks/c_shape_2_4_C.json'
        hashes[str(name)] = digest(name)
        assert hashes[str(name)] == read(NODAL/'state.json')['sha256'][str(name)]
        saved, driver = read(name), old
    else:
        saved, driver = read(MODAL/'state.json')['candidate'], A
    pair = rows[-1][2].stations[-1]
    np.testing.assert_array_equal(pair, saved['pair'])
    gain = driver.Gain(rows[0][2], 'C', fitted[0]['stages'][-1])
    score, direct = gain([pair])[0], gain.direct(pair)
    return dict(score=score, direct=direct, reference=saved['gain'], shift=score-saved['gain'],
                score_ok=np.allclose([score, direct], saved['gain'], rtol=1.e-8, atol=1.e-7),
                halves=gain.halved, neighbours_ok=gain.halved == saved['halved'] and
                gain.end_problems == saved.get('problems', saved.get('end_problems')),
                max_state_shift=np.max(abs(gain.states-saved['states'])),
                states_ok=np.allclose(gain.states, saved['states'], rtol=1.e-8, atol=1.e-12))


@contextmanager
def utilization(method, result):
    """Board-wide polling only in the profiling fits, outside the three timed repeats."""
    if method not in GPU:
        yield
        return
    command = ['nvidia-smi', '-i', '0', '-lms', '200', '--format=csv,noheader,nounits',
               '--query-gpu=utilization.gpu,utilization.memory,memory.used,power.draw']
    process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    try:
        yield
    finally:
        process.terminate()
        lines = process.communicate()[0].splitlines()
        result['board_poll_200ms'] = [[float(v) for v in line.split(',')] for line in lines if line.count(',') == 3]


def kernel_trace(method, rows, refs):
    """One warmed full-band component. Profiler durations are separate from fit wall times."""
    q = np.array(refs[MODAL][0]['stages'][-1]['q'])
    with backend(method):
        def component():
            space, mapping = MF.prepare(q, np.array([], int), slider.SliderUpdate(S.LENGTH, device='cpu'))
            MF.linearize(q, *rows[0][:2], space, mapping)
            torch.cuda.synchronize()

        component()
        with torch.profiler.profile(activities=[torch.profiler.ProfilerActivity.CPU,
                                                torch.profiler.ProfilerActivity.CUDA]) as profile:
            component()
        total, counts = Counter(), Counter()
        for event in profile.events():
            if event.device_type == torch.autograd.DeviceType.CUDA:
                name = event.name
                counts[name] += 1
                total[name] += event.time_range.elapsed_us()
        return dict(events=sum(counts.values()), device_event_us=sum(total.values()),
                    copies=sum(v for k, v in counts.items() if 'memcpy' in k.lower()),
                    top_by_device_us=[(name[:150], counts[name], us) for name, us in total.most_common(15)])


def run(rows, refs, hashes, out):
    if (out/'state.json').exists():
        raise FileExistsError('Keep prior timing runs. Use a new output folder.')
    assert all(item['passed'] for item in read(out/'components.json'))
    for p in (Path(__file__), Path(batch.__file__), Path(instrument.__file__), Path(batch.C.__file__),
              out/'components.json'):
        hashes[str(p.resolve().relative_to(B.ROOT))] = digest(p)
    cpu = next(line.split(':', 1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
               if line.startswith('model name'))
    state = dict(started=utc(), status='running', sha256=hashes, threads=torch.get_num_threads(),
                 cpu=cpu, python=platform.python_version(), numpy=np.__version__, torch=torch.__version__,
                 cuda=torch.version.cuda, gpu=torch.cuda.get_device_name(), methods=METHODS,
                 driver=subprocess.check_output(['nvidia-smi', '--query-gpu=driver_version',
                                                  '--format=csv,noheader'], text=True).strip(),
                 runs=[], failures=[], traces={})
    started = perf_counter()
    cpu_fits = {}
    def save():
        write(out/'state.json', dict(state, elapsed=perf_counter()-started))

    save()
    try:
        # Prime CUDA libraries, FFT plan sizes, and both profile resolutions before profiling.
        for method in METHODS:
            with backend(method):
                if method != 'nodal':
                    q = np.asarray(refs[MODAL][0]['stages'][-1]['q'])
                    space, mapping = MF.prepare(q, np.array([], int), slider.SliderUpdate(S.LENGTH, device='cpu'))
                    for fine in (False, True):
                        MF.linearize(q, *rows[0][:2], space, mapping, fine=fine)
                    synchronize(method)
        for repetition in range(4):
            order = METHODS[repetition:]+METHODS[:repetition]
            for method in order:
                driver = old if method == 'nodal' else A
                key = NODAL if method == 'nodal' else MODAL
                label = f'{repetition}_{method}'
                print(utc(), label, flush=True)
                state['current'] = label
                save()
                run_info = dict(method=method, repetition=repetition)
                with backend(method), ExitStack() as stack:
                    if not repetition:
                        profile = {}
                        stack.enter_context(utilization(method, profile))
                        stack.enter_context(instrument.profile(method, driver, profile))
                    fits, elapsed = timed_fit(method, rows)
                run_info.update(wall=elapsed, segments=[f['increment_seconds'] for f in fits],
                                warm_seconds=fits[0]['warmup']['seconds'],
                                checks=compare(fits, refs[key]))
                if not repetition:
                    profile['seconds']['warmup'] = run_info['warm_seconds']
                    profile['seconds']['other'] = elapsed-sum(profile['seconds'].values())
                    run_info['profile'] = profile
                    with backend(method):
                        run_info['gain'] = gain_check(method, rows, fits, hashes)
                    if method in ('nodal', 'modal'):
                        cpu_fits[key] = fits
                replay = compare(fits, cpu_fits[key])
                run_info['vs_fresh_cpu'] = {k: v for k, v in replay.items() if k != 'stages'}
                run_info['vs_fresh_cpu']['max_abs_q'] = max(s['max_abs_q'] for s in replay['stages'])
                state['runs'].append(run_info)
                print(label, round(elapsed, 4), run_info['checks']['decisions_ok'],
                      run_info['checks']['misfits_ok'], run_info['checks']['costs_ok'], flush=True)
                save()
        for method in GPU:
            try:
                state['traces'][method] = kernel_trace(method, rows, refs)
            except Exception:
                state['failures'].append(dict(trace=method, error=traceback.format_exc()))
            save()
        assert all(digest(p) == h for p, h in hashes.items())
        state.update(status='complete', current=None)
    except Exception:
        state.update(status='failed')
        state['failures'].append(dict(error=traceback.format_exc()))
        raise
    finally:
        state['ended'] = utc()
        save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--probe', action='store_true')
    args = parser.parse_args()
    M.W.one_thread()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    rows, refs, hashes = inputs()
    if args.probe:
        probe(rows, refs, out)
    else:
        run(rows, refs, hashes, out)


if __name__ == '__main__':
    main()
