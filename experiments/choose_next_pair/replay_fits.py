"""Predict the next recorded reading before continuing to the next prefix of that path."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import curve_from, digest, portable, read, write
from experiments.benchmark import campaign as B

from . import checked_fit as K
from . import compare_continuous as original
from . import continuous as C
from . import scene as S
from . import score as E
from . import table as T

SOURCE = B.ROOT/'results/active_sensing/2026-12-28_free_ring_angles'
METHODS = ('saved', 'continued', 'detailed', 'conditional')
SECONDS = 1800


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def readings(row):
    return np.array(row['real'])+1j*np.array(row['imag'])


def forecasts(fits, pair):
    """No measured value of the target pair, scene identity or truth is given here."""
    position = S.AnglePairs([pair])
    predictions = {}
    for label, fit in fits.items():
        key = tuple(fit['q'])
        if key not in predictions:
            predictions[key] = K.fields(np.array(key), position, fine=True)[0][:, 0]
    return {label: predictions[tuple(fit['q'])] for label, fit in fits.items()}


def compare_next(before, after, fits):
    if after['pairs'][:-1] != before['pairs'] or not np.array_equal(readings(after)[:, :-1], readings(before)):
        raise ValueError('The saved history changed.')
    pair = after['pairs'][-1]
    values = forecasts(fits, pair)
    observed = readings(after)[:, -1]
    errors = {name: float(np.mean((S.rows(value-observed)/T.ETA)**2)) for name, value in values.items()}
    if not np.isfinite(list(errors.values())).all():
        raise ArithmeticError('Missing forecast.')
    return dict(shape=before['shape'], repeat=before['repeat'], arm=after['arm'], n=after['n'],
                pair=pair, predictions=values, measured=observed, squared=errors,
                stationary={k: f['stationary'] for k, f in fits.items()})


def stage(row):
    pairs, data = S.AnglePairs(row['pairs']), readings(row)
    saved = row['fit']
    base = K.continue_fit(saved, pairs, data, T.ETA)
    detail = K.continue_fit(base, pairs, data, T.ETA, detail=True)
    chosen = K.adopt(base, detail)
    return dict(saved=saved, continued=base, detailed=detail, conditional=chosen)


def score(row, fits, truth):
    areas = {name: E.errors(K.state(f['q']), truth)['area_error'] if f['valid'] else None
             for name, f in fits.items()}
    if not np.isclose(areas['saved'], row['errors']['area_error'], atol=1.e-10, rtol=0.):
        raise ValueError('The baseline area could not be reproduced.')
    return dict(shape=row['shape'], repeat=row['repeat'], arm=row['arm'], n=row['n'],
                continued=fits['continued'] if fits['continued'] is not fits['saved'] else None,
                detailed=fits['detailed'], use_detail=fits['conditional'] is fits['detailed'],
                area=areas, capped={k: min(2., v) if v is not None else 2. for k, v in areas.items()},
                passes={k: f['passes'] for k, f in fits.items()},
                stationary={k: f['stationary'] for k, f in fits.items()},
                misfit={k: f['M'] for k, f in fits.items()})


def keep(by_shape, name):
    for shape in original.SHAPES:
        base, other = [by_shape[shape][k] for k in ('continued', name)]
        if shape in ('peanut', 'star'):
            if not (other['forecast'] < base['forecast'] and other['at_six'] < base['at_six']):
                return False
        elif other['forecast'] > 1.1*base['forecast'] or other['at_six'] > base['at_six']+.005:
            return False
    return bool(np.mean([s[name]['area']-s['continued']['area'] for s in by_shape.values()]) < 0.)


def summary(rows, predictions):
    def group(block, next_rows, name):
        stable = [x for x in next_rows if x['stationary']['continued'] and x['stationary']['detailed']]
        return dict(forecast=np.mean([x['squared'][name] for x in next_rows]),
                    common_stationary_forecasts=len(stable),
                    forecast_on_common_stationary=np.mean([x['squared'][name] for x in stable]) if stable else None,
                    area=np.mean([x['capped'][name] for x in block if x['n'] >= 4]),
                    at_six=np.mean([x['capped'][name] for x in block if x['n'] == 6]),
                    misfit_passes=sum(x['passes'][name] for x in block),
                    stationary=sum(x['stationary'][name] for x in block),
                    healthy=sum(x['stationary'][name] and x['passes'][name] for x in block))

    def stats(block, next_rows):
        return {method: group(block, next_rows, method) for method in METHODS}

    expected = {(s, i, a, n) for s in original.SHAPES for i in range(original.REPEATS)
                for a in C.ARMS for n in original.COUNTS}
    initial = {(s, i, 'shared', 3) for s in original.SHAPES for i in range(original.REPEATS)}
    for items, wanted in ((rows, expected | initial), (predictions, expected)):
        if len(items) != len(wanted) or {(x['shape'], x['repeat'], x['arm'], x['n']) for x in items} != wanted:
            raise ValueError('Missing or duplicate replay step.')
    by_shape = {s: stats([x for x in rows if x['shape'] == s], [x for x in predictions if x['shape'] == s])
                for s in original.SHAPES}
    return dict(fits=len(rows), forecasts=len(predictions), methods=stats(rows, predictions), by_shape=by_shape,
                continued=sum(x['continued'] is not None for x in rows),
                extra_used=sum(x['use_detail'] for x in rows),
                continuation_seconds=sum(x['continued']['seconds'] for x in rows if x['continued']),
                detail_seconds=sum(x['detailed']['seconds'] for x in rows),
                keep_conditional=keep(by_shape, 'conditional'), always_detail_passes=keep(by_shape, 'detailed'))


def append(handle, data):
    handle.write(json.dumps(portable(data), allow_nan=False)+'\n')
    handle.flush()


def run(out):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    started = perf_counter()
    inputs = {s: B.INPUTS/'inputs'/s/'truth.json' for s in original.SHAPES}
    sources = ('replay_fits', 'checked_fit', 'model', 'fitter', 'score', 'scene', 'continuous', 'compare_continuous')
    files = [Path(__file__).with_name(s+'.py') for s in sources]+[SOURCE/'steps.jsonl', SOURCE/'run.json', *inputs.values()]
    hashes = {str(p.relative_to(B.ROOT)): digest(p) for p in files}
    out.mkdir(parents=True, exist_ok=False)
    info = dict(started=utc(), status='running', source=SOURCE.relative_to(B.ROOT), sha256=hashes,
                methods=METHODS, extra=K.EXTRA, scales_m=K.SCALES, noise=T.ETA, cpu_threads=1, workers=0,
                fit_nodes=K.SETTINGS.nodes, forecast_nodes=2*K.SETTINGS.nodes, time_limit_s=SECONDS)
    write(out/'run.json', info)
    rows, predictions = [], []
    try:
        previous = read(SOURCE/'run.json')
        if previous['status'] != 'complete' or previous['eta'] != T.ETA or any(
                previous['sha256'][str(p.relative_to(B.ROOT))] != digest(p) for p in inputs.values()):
            raise ValueError('Unexpected replay inputs.')
        saved = [json.loads(line) for line in (SOURCE/'steps.jsonl').read_text().splitlines()]
        index = {(x['shape'], x['repeat'], x['arm'], x['n']): x for x in saved}
        original.summary(saved)
        with (out/'fits.jsonl').open('x') as fitted, (out/'forecasts.jsonl').open('x') as predicted:
            for row in saved:
                if perf_counter() > started+SECONDS:
                    raise TimeoutError('Replay time limit reached.')
                fits = stage(row)
                shape, n = row['shape'], row['n']
                if n < 6:
                    for arm in C.ARMS if n == 3 else [row['arm']]:
                        after = index[shape, row['repeat'], arm, n+1]
                        predictions.append(compare_next(row, after, fits))
                        append(predicted, predictions[-1])
                curve = curve_from(read(inputs[shape]))
                truth = S.State(curve.coefficients*S.LENGTH, original.CONTRAST*S.BACKGROUND_PERMITTIVITY)
                rows.append(score(row, fits, truth))
                append(fitted, rows[-1])
                if len(rows) % 10 == 0:
                    print(f"{len(rows)} fits, {len(predictions)} forecasts in {perf_counter()-started:.1f}s", flush=True)
        report = summary(rows, predictions)
        write(out/'summary.json', report)
        print(json.dumps(portable(report['methods']), indent=2), 'keep conditional', report['keep_conditional'])
        info['status'] = 'complete'
    except Exception:
        info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        write(out/'run.json', dict(info, ended=utc(), seconds=perf_counter()-started))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    run(parser.parse_args().out)
