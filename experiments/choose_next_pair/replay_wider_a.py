"""Replay the frozen activity 15 paired histories. --timing-only runs one continuation."""
import argparse
from importlib.util import module_from_spec
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B

from . import checked_fit
from . import continuous as C
from . import fitter
from . import scene as S
from . import score
from . import table as T
from .replay_fits import readings, utc

SOURCE = Path('results/active_sensing/2026-12-29_ordered_readings/state.json')
SHAPES = ('circle', 'kite', 'peanut', 'star', 'asymmetric', 'c_shape')
DRAWS = (2, 3)
COUNTS = (3, 4, 5, 6)
TIMING_CASE = ('peanut', 2, 3)  # first failed prefix in the saved order
SECONDS = 600
EXTRA = (-7, -6, -5, -4, -3, 3, 4, 5, 6)


def wider_model():
    """07 binds its orders, penalty and model cache at module scope. Give 16 a private instance.

    The shared checked_fit module and its file (hashed by older replays) stay unchanged.
    DetailedModel pads order +7 with zero to store the asymmetric band.
    """
    spec = checked_fit.__spec__
    wider = module_from_spec(spec)
    spec.loader.exec_module(wider)
    wider.EXTRA = EXTRA
    wider.SCALES = np.repeat(.005*(3/np.asarray(EXTRA))**2, 2)
    return wider


def verify_source():
    meta = read(B.ROOT/SOURCE)
    if (meta['status'] != 'complete' or meta['identical_a'] != 48 or meta['noise'] != T.ETA
            or meta['frequencies'] != list(S.FREQUENCIES_HZ) or meta['contrast'] != 4.
            or meta['initial'] != np.asarray(C.INITIAL).tolist()
            or tuple(meta['shapes']) != SHAPES or tuple(meta['draws']) != DRAWS):
        raise ValueError('Expected the complete activity 15 paired comparison.')
    for name in ('checked_fit', 'fitter', 'model', 'scene', 'score', 'table'):
        path = Path(__file__).with_name(name+'.py').relative_to(B.ROOT)
        if digest(B.ROOT/path) != meta['sha256'][str(path)]:
            raise ValueError(f'Changed ring code: {path}')
    return meta


def next_sites(path):
    """Use only the original angles from 14's rescore, which contains no observations."""
    return {(x['shape'], x['draw'], x['pair_number']-1): x['pair']
            for x in read(path)['records'] if x['start'] == 0}


def saved(meta, shape, draw, n):
    path = Path(meta['reference'])/'fits'/f'{shape}_{draw}_{n}_A.json'
    if digest(B.ROOT/path) != meta['sha256'][str(path)]:
        raise ValueError(f'Changed saved A record: {path}')
    row = read(B.ROOT/path)
    fit = row['fit']
    if (row['pairs'][:3] != meta['initial'] or len(row['pairs']) != n
            or readings(row).shape != (5, n) or not fit['valid'] or fit['N'] != 10*n
            or len(fit['q']) != S.NUMBERS or fit['passes'] != (shape in SHAPES[:2])):
        raise ValueError(f'Unexpected saved A record: {path}')
    return row


def continue_failed(model, base, pairs, data):
    """No pending reading, shape identity or truth enters this decision."""
    if base['passes']:
        return None, base
    wide = model.continue_fit(base, S.AnglePairs(pairs), data, T.ETA, detail=True)
    line = fitter.LINES['p95'](2*data.size)
    if wide['valid'] and wide['passes'] != (max(wide['M'], wide['M_fine']) <= line):
        raise ValueError('Wrong data check for the wider fit.')
    if (wide['valid'] and wide['stationary'] and wide['M'] < base['M']
            and wide['M_fine'] < base['M_fine']):
        return wide, wide
    return wide, base


def predict(model, fit, pair):
    return model.fields(np.asarray(fit['q']), S.AnglePairs([pair]), fine=True)[0][:, 0]


def forecast(model, base, chosen, pair):
    # Positions are frozen. Predict at the next site from prefix states alone.
    reference = predict(model, base, pair)
    return dict(saved=reference, chosen=reference if chosen is base else predict(model, chosen, pair))


def compare_next(row, after, predictions):
    if row['pairs'] != after['pairs'][:-1] or not np.array_equal(readings(row), readings(after)[:, :-1]):
        raise ValueError('Saved paired history changed.')
    actual = readings(after)[:, -1]
    errors = {k: float(np.mean((S.rows(y-actual)/T.ETA)**2)) for k, y in predictions.items()}
    if not np.isfinite(list(errors.values())).all():
        raise ArithmeticError('Nonfinite forecast.')
    return dict(pair=after['pairs'][-1], predictions=predictions, observed=actual, squared=errors)


def measure(model, meta, shape, row, wide, chosen):
    path = B.INPUTS/'inputs'/shape/'truth.json'
    if digest(path) != meta['sha256'][str(path.relative_to(B.ROOT))]:
        raise ValueError('TG-002 truth changed.')
    truth = S.State(curve_from(read(path)).coefficients*S.LENGTH, meta['contrast']*S.BACKGROUND_PERMITTIVITY)

    def metrics(fit):
        errors = score.errors(model.state(fit['q']), truth) if fit['valid'] else None
        return dict(area=min(2., errors['area_error']) if errors else 2., errors=errors,
                    stationary=fit['stationary'], passes=fit['passes'], M=fit['M'], M_fine=fit['M_fine'])

    base = metrics(row['fit'])
    if not np.isclose(base['area'], row['capped_area'], atol=1.e-10, rtol=0.):
        raise ValueError('Saved A area error differs.')
    trial = metrics(wide) if wide else None
    return dict(saved=base, wider=trial, chosen=trial if chosen is wide else base, adopted=chosen is wide)


def summary(rows, predictions):
    if (len(rows), len(predictions), sum(x['wider'] is not None for x in rows.values())) != (48, 36, 32):
        raise ValueError('Incomplete A replay.')
    result = {}
    for shape in SHAPES:
        stats = {}
        for method in ('saved', 'chosen'):
            counts = {}
            for n in COUNTS:
                group = [rows[shape, r, n][method] for r in DRAWS]
                counts[n] = dict(area=np.mean([x['area'] for x in group]),
                                 passes=sum(x['passes'] for x in group),
                                 settled_passes=sum(x['passes'] and x['stationary'] for x in group))
                if n < 6:
                    counts[n]['next_mse'] = np.mean([predictions[shape, r, n]['squared'][method] for r in DRAWS])
            stats[method] = dict(counts=counts, next_mse=np.mean([counts[n]['next_mse'] for n in COUNTS[:-1]]))
        saved_six, chosen_six = [stats[m]['counts'][6] for m in ('saved', 'chosen')]
        if shape in SHAPES[2:]:
            stats['meets_plan'] = (chosen_six['settled_passes'] == 2
                                   and chosen_six['area'] < saved_six['area']
                                   and stats['chosen']['next_mse'] < stats['saved']['next_mse'])
        result[shape] = stats
    return dict(unchanged={s: result[s] for s in SHAPES[:2]}, continued={s: result[s] for s in SHAPES[2:]},
                meets_plan=all(result[s]['meets_plan'] for s in SHAPES[2:]),
                adopted=sum(row['adopted'] for row in rows.values()))


def run(out, timing_only=False):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    start = perf_counter()
    model = wider_model()
    out.mkdir(parents=True, exist_ok=False)
    info = dict(status='running', started=utc(), timing_only=timing_only, threads=1, source=SOURCE,
                sha256={str(p): digest(B.ROOT/p) for p in (SOURCE, Path(__file__).relative_to(B.ROOT),
                                                         Path(__file__).with_name('replay_fits.py').relative_to(B.ROOT))},
                extra=EXTRA, scales_m=model.SCALES, nodes=[48, 96], noise=T.ETA, time_limit_s=SECONDS,
                continuations=0, rows=0, forecasts=0, fit_seconds=0.)
    rows, predictions = {}, {}
    try:
        meta = verify_source()
        if not timing_only:
            path = Path(meta['reference'])/'rescore_nearby.json'
            info['sha256'][str(path)] = digest(B.ROOT/path)
            sites = next_sites(B.ROOT/path)
        cases = [TIMING_CASE] if timing_only else [(s, r, n) for s in SHAPES for r in DRAWS for n in COUNTS]
        for key in cases:
            shape, draw, n = key
            info.update(current=key)
            write(out/'state.json', info)
            if perf_counter()-start >= SECONDS:
                raise TimeoutError('Reached the A replay limit.')
            row = saved(meta, *key)
            base = row['fit']
            name = f'{shape}_{draw}_{n}_A.json'
            before = perf_counter()
            wide, chosen = continue_failed(model, base, row['pairs'], readings(row))
            elapsed = perf_counter()-before
            if wide:
                info['continuations'] += 1
                info['fit_seconds'] += elapsed
                write(out/'fits'/name, dict(case=key, seconds=elapsed, fit=wide, adopted=chosen is wide))
            if not timing_only and n < 6:
                # Only the angles are supplied to the predictor. Score after both predictions.
                values = forecast(model, base, chosen, sites[key])
                after = saved(meta, shape, draw, n+1)
                if sites[key] != after['pairs'][-1]:
                    raise ValueError('Wrong forecast site.')
                predictions[key] = compare_next(row, after, values)
                write(out/'forecasts'/name, predictions[key])
            rows[key] = measure(model, meta, shape, row, wide, chosen)
            write(out/'scores'/name, rows[key])
            info.update(rows=len(rows), forecasts=len(predictions))
        if not timing_only:
            write(out/'summary.json', summary(rows, predictions))
        info.update(status='complete', current=None)
    except Exception:
        info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        info.update(ended=utc(), seconds=perf_counter()-start)
        write(out/'state.json', info)
    print(info['continuations'], 'continuations in', info['fit_seconds'], 'seconds')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--timing-only', action='store_true', help='Only peanut, draw 2, three pairs. No batch.')
    args = parser.parse_args()
    run(args.out, args.timing_only)
