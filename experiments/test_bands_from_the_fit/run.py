"""Activity 17. Freeze the two bands on all fits before measuring any truth."""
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

from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as benchmark
from experiments.choose_next_pair import continuous_data as D, scene as S, table as T
from experiments.choose_next_pair.cross_pair import fit_once
from experiments.expand_the_passing_range.run import polygon
from experiments.profile_the_outline.score import samples, xy
from experiments.quantify_shape_uncertainty import family as F
from experiments.test_kite_coverage.bands import (FIXED_WIDTH_MM, constant_band, containment,
                                                  match_width, required_half_width)
from experiments.test_kite_coverage.run import CONTRAST, PAIRS, save, single_thread
from .band import covariance_factor, local_band, residual_jacobian
from .report import COUNT, summarize, table

ENTROPY = 183424527503876574416317348062442536933
SHAPES = ('kite', 'circle')


def truth(shape):
    return curve_from(read(benchmark.INPUTS / 'inputs' / shape / 'truth.json'))


def simulate(roster):
    clean = {shape: D.Ring(truth(shape), CONTRAST).signal(S.AnglePairs(PAIRS))
             for shape in SHAPES if any(s == shape for s, _ in roster)}
    readings = []
    for shape, i in roster:
        rng = np.random.default_rng([ENTROPY, SHAPES.index(shape), i])
        real, imag = rng.standard_normal((3, 2, len(S.FREQUENCIES_HZ))).transpose(1, 2, 0)
        readings.append(clean[shape] + T.ETA * (real + 1j*imag))
    return clean, readings


def fit_bands(data):
    """Only measured data and common settings enter this worker."""
    cpu = process_time()
    pairs = S.AnglePairs(PAIRS)
    info = dict(errors={}, local=dict(width_mm=None), fixed=dict(width_mm=None))
    regions = {}
    try:
        record = fit_once(curve_from(read(benchmark.start_path())), pairs, data)
        fit = record['fit']
        info.update(record=record, fit_pass=fit['passes'], stationary=fit['stationary'])
        if not fit['valid']:
            raise ValueError('invalid fit')
        q = np.asarray(fit['q'])
        fitted = polygon(q)
        regions['fit'] = fitted
        speed = F.slowest(q, F.C)
        info.update(speed_ratio=speed, speed_floor=bool(speed <= .101))
        if not fit['stationary']:
            raise ValueError('nonstationary fit')
    except Exception:
        info['errors']['fit'] = traceback.format_exc()
    else:
        try:
            root = covariance_factor(residual_jacobian(q, pairs), info)
            info['root'] = root
            region = local_band(q, root, info)
            info['local']['width_mm'] = region.area / fitted.length
            regions['local'] = region
        except Exception:
            info['errors']['local'] = traceback.format_exc()
        try:
            radius, width = match_width(fitted, FIXED_WIDTH_MM)
            regions['fixed'] = constant_band(fitted, radius)
            info['fixed_radius_mm'] = radius
            info['fixed']['width_mm'] = width
        except Exception:
            info['errors']['fixed'] = traceback.format_exc()
    info['cpu_s'] = process_time()-cpu
    return info, regions


def score(frozen, regions, noise_ss):
    cpu = process_time()
    row = {k: v for k, v in frozen.items() if k not in ('record', 'root')}
    row.update(noise_ss=noise_ss, needed_half_mm=None)
    points = shapely.points(xy(samples(1000*S.LENGTH*truth(row['shape']).coefficients, 4096)))
    if 'fit' in regions:
        try:
            row['needed_half_mm'] = required_half_width(regions['fit'], points)
        except Exception:
            row['errors']['needed'] = traceback.format_exc()
    for key in ('local', 'fixed'):
        row[key]['hit'] = False
        if key in regions:
            try:
                row[key].update(containment(regions[key], points))
            except Exception:
                row['errors'][key+'_score'] = traceback.format_exc()
    row['score_cpu_s'] = process_time()-cpu
    return row


def main(mode, out):
    single_thread()
    start = perf_counter()
    roster = [('circle', 0)] if mode == 'check' else [
        (shape, i) for i in range(1, COUNT+1) for shape in SHAPES]
    workers = min(12, len(roster))
    out.mkdir(parents=True)
    meta = dict(mode=mode, pid=os.getpid(), workers=workers, entropy=str(ENTROPY), roster=roster,
                started=datetime.now(timezone.utc).isoformat(),
                revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())

    def state(status, **extra):
        save(out/'state.json', dict(meta, status=status, elapsed_s=perf_counter()-start, **extra))

    try:
        state('simulation')
        signals, readings = simulate(roster)
        save(out/'signals.json', dict(pairs=PAIRS, sigma=T.ETA, clean=signals, readings=readings))
        state('fits')
        with ProcessPoolExecutor(workers, mp_context=get_context('spawn'), initializer=single_thread) as pool:
            jobs = [pool.submit(fit_bands, data) for data in readings]
            frozen, geometries = [], []
            for (shape, i), job in zip(roster, jobs):
                info, regions = job.result()
                frozen.append(dict(shape=shape, draw=i, **info))
                geometries.append(regions)
            save(out/'classification.json', frozen)
            state('scoring')
            jobs = []
            for row, regions, data in zip(frozen, geometries, readings):
                noise = S.rows(data-signals[row['shape']])/T.ETA
                jobs.append(pool.submit(score, row, regions, float(noise @ noise)))
            rows = [job.result() for job in jobs]
        if mode == 'coverage':
            save(out/'summary.json', {s: summarize([r for r in rows if r['shape'] == s]) for s in SHAPES})
        save(out/'scores.json', rows)
        table(out/'draws.csv', rows)
        state('complete', worker_cpu_s=sum(r['cpu_s']+r['score_cpu_s'] for r in rows),
              errors=sum(bool(r['errors']) for r in rows))
    except BaseException:
        state('failed', error=traceback.format_exc())
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('check', 'coverage'))
    parser.add_argument('out', type=Path)
    main(**vars(parser.parse_args()))
