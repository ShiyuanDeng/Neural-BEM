"""Activity 16. Simulate, freeze searches and local checks, then score the kite."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from multiprocessing import get_context
import os
from pathlib import Path
import subprocess
from time import perf_counter, process_time
import traceback

import numpy as np
import shapely
import torch

from bem_inverse.io import curve_from, portable, read
from experiments.benchmark import campaign as benchmark
from experiments.choose_next_pair import continuous_data as D, scene as S, table as T
from experiments.choose_next_pair.cross_pair import fit_once
from experiments.expand_the_passing_range import run as expansion
from experiments.profile_the_outline import run as initial
from experiments.profile_the_outline.score import samples, xy
from .bands import FIXED_WIDTH_MM, constant_band, containment, match_width, required_half_width, standins
from .report import COUNT, summary, write_table

PAIRS = [[a, a] for a in (0, 120, 240)]
TRUTH = benchmark.INPUTS / 'inputs/kite/truth.json'
CONTRAST = 4.
SEED = [20261229, 16]


def save(path, value):
    initial.atomic_json(path, portable(value))


def single_thread():
    initial.require_cpu()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)


def simulate(out, draws):
    ring = D.Ring(curve_from(read(TRUTH)), CONTRAST)
    clean = ring.signal(S.AnglePairs(PAIRS))
    save(out/'signal.json', dict(real=clean.real, imag=clean.imag, sigma=T.ETA))
    for i in draws:
        folder = out/str(i)
        folder.mkdir()
        rng = np.random.default_rng([*SEED, i, 0])
        real, imag = rng.standard_normal((3, 2, len(S.FREQUENCIES_HZ))).transpose(1, 2, 0)
        data = clean + T.ETA * (real + 1j * imag)
        save(folder/'readings.json', dict(pairs=PAIRS, real=data.real, imag=data.imag))


def region(folder):
    outer, inner, fit = expansion.region('expanded', old_root=folder/'profiles', out=folder)
    return outer.difference(inner), fit


def search(folder, i, row):
    """The worker gets only measured readings. The draw number keys independent diagnostics."""
    start, cpu = perf_counter(), process_time()
    result = dict(draw=i, stable=None, width_mm=None, plain_width_mm=None,
                  fixed_width_mm=None, forecast=None, fit_pass=None, stationary=None)
    fit, band = None, None
    stage = 'fit'
    try:
        rd = initial.Readings(row)
        record = fit_once(curve_from(read(benchmark.start_path())), rd.pairs, rd.data)
        save(folder/'fit.json', record)
        fit = record['fit']
        result.update(fit_pass=fit['passes'], stationary=fit['stationary'])
        if not fit['valid']:
            result['status'] = 'invalid fit'
        elif not fit['stationary']:
            result['status'] = 'unsettled fit'
        elif not fit['passes']:
            result['status'] = 'rejected fit'
        else:
            stage = 'profiles'
            old = folder/'profiles'
            old.mkdir()
            initial.profiles(old, 'expanded', (row, fit, None))
            result['profiles'] = initial.classify(old/'expanded')
            stage = 'expansion'
            stats = expansion.profile('expanded', row, old_root=old, out=folder)
            stage = 'bands'
            expanded, fitted = region(folder)
            width = stats['rounds'][-1]['width_mm']
            np.testing.assert_allclose(expanded.area / fitted.length, width, atol=1.e-6, rtol=0)
            radius, plain_width = match_width(fitted, width)
            result.update(status='returned', stable=stats['stable'], width_mm=width,
                          plain_width_mm=plain_width, radius_mm=radius)
            band = expanded
    except Exception:
        result.update(status=stage + ' failed', error=traceback.format_exc())

    result['search_s'] = perf_counter() - start
    if band is None:
        result['forecast'] = 0.
    if fit is None or not fit['valid']:
        result['standins'] = dict(unavailable=result['status'])
    else:
        try:
            radius, width = match_width(expansion.polygon(fit['q']), FIXED_WIDTH_MM)
            result.update(fixed_width_mm=width, fixed_radius_mm=radius)
        except Exception:
            result['fixed_error'] = traceback.format_exc()
        try:
            rng = np.random.default_rng([*SEED, i, 1])
            checks = standins(initial.Readings(row), fit, rng, band, result['width_mm'])
            save(folder/'standins.json', checks)
            result['standins'] = {k: {a: b for a, b in checks[k].items() if a != 'shapes'}
                                  for k in ('scatter', 'edge')}
            scatter = checks['scatter']
            if band is not None and scatter['passing']:
                result['forecast'] = scatter['held'] / scatter['passing']
        except Exception:
            result['diagnostic_error'] = traceback.format_exc()
    result.update(cpu_s=process_time()-cpu, wall_s=perf_counter()-start)
    save(folder/'classification.json', result)
    return result


def score(folder, frozen):
    start, cpu = perf_counter(), process_time()
    result = dict(frozen, truth_pass=None, required_half_mm=None,
                  fixed=dict(hit=False, width_mm=frozen['fixed_width_mm']),
                  expanded=dict(hit=False, width_mm=frozen['width_mm']),
                  plain=dict(hit=False, width_mm=frozen['plain_width_mm']))
    try:
        rd = initial.Readings(read(folder/'readings.json'))
        c = curve_from(read(TRUTH)).coefficients * S.LENGTH
        q = S.numbers(S.State(c, CONTRAST * S.BACKGROUND_PERMITTIVITY))
        misfits = [rd.point(q, False, fine=fine).S for fine in (False, True)]
        signal = read(folder.parent/'signal.json')
        noise = S.rows(rd.data - (np.array(signal['real']) + 1j*np.array(signal['imag']))) / T.ETA
        result.update(truth_pass=max(misfits) <= rd.line, truth_misfits=misfits,
                      limit=rd.line, noise_sum_squares=float(noise @ noise))
        points = shapely.points(xy(samples(1000*c, 4096)))
        if frozen['status'] == 'returned':
            band, fit = region(folder)
            plain = constant_band(fit, frozen['radius_mm'])
            for name, geometry in [('expanded', band), ('plain', plain)]:
                np.testing.assert_allclose(geometry.area / fit.length, result[name]['width_mm'],
                                           atol=1.e-6, rtol=0)
                result[name].update(containment(geometry, points))
        if (folder/'fit.json').exists():
            record = read(folder/'fit.json')['fit']
            if record['valid']:
                fit = expansion.polygon(record['q'])
                result['required_half_mm'] = required_half_width(fit, points)
                if frozen['fixed_width_mm'] is not None:
                    fixed = constant_band(fit, frozen['fixed_radius_mm'])
                    result['fixed'].update(containment(fixed, points))
    except Exception:
        result['score_error'] = traceback.format_exc()
    result.update(score_cpu_s=process_time()-cpu, score_wall_s=perf_counter()-start)
    save(folder/'score.json', result)
    return result


def main(mode, out):
    single_thread()
    start = perf_counter()
    draws = [0] if mode == 'timing' else list(range(1, COUNT + 1))
    workers = min(12, len(draws))
    out.mkdir(parents=True)
    meta = dict(mode=mode, draws=draws, workers=workers, seed=SEED, pid=os.getpid(),
                started=datetime.now(timezone.utc).isoformat(),
                revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())

    def state(status, **values):
        save(out/'state.json', dict(meta, status=status, elapsed_s=perf_counter()-start, **values))

    try:
        state('simulation')
        simulate(out, draws)
        state('search')
        with ProcessPoolExecutor(workers, mp_context=get_context('spawn'), initializer=single_thread) as pool:
            jobs = [pool.submit(search, out/str(i), i, read(out/str(i)/'readings.json')) for i in draws]
            frozen = [job.result() for job in jobs]
            save(out/'classification.json', frozen)
            state('scoring')
            jobs = [pool.submit(score, out/str(r['draw']), r) for r in frozen]
            rows = [job.result() for job in jobs]
        save(out/'scores.json', rows)
        if mode == 'coverage':
            save(out/'summary.json', summary(rows))
            write_table(out/'draws.csv', rows)
        state('complete', worker_cpu_s=sum(r['cpu_s'] + r['score_cpu_s'] for r in rows))
    except BaseException:
        state('failed', error=traceback.format_exc())
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('timing', 'coverage'))
    parser.add_argument('out', type=Path)
    main(**vars(parser.parse_args()))
