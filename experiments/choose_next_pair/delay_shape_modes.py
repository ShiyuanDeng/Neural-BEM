"""Activity 33. Change only the release of shape modes on saved fixed links."""
import argparse
from pathlib import Path
import traceback

import numpy as np
import shapely

from bem_inverse.io import curve_from, digest, read, write
from . import adaptive_pairs as A, compare_reception as C, mixed_circle as M
from . import modal_fit as MF, scene as S
from .replay_fits import readings, utc

BASE = Path('results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception')
OUT = Path('results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs')
SCHEDULES = dict(hold=(6, 6, 16, 22, 28), gradual=(6, 6, 10, 16, 28),
                 moderate=(6, 10, 14, 18, 28))


def first_crossing(stages):
    for j, stage in enumerate(stages, 1):
        for i, move in enumerate(stage['accepted'], 1):
            z = 1000 * MF.state(np.array(move['q'])).points(16384)
            poly = shapely.Polygon(np.column_stack((z.real, z.imag)))
            if not poly.is_valid:
                return dict(stage=j, step=i, trial=move['trial'], reason=shapely.is_valid_reason(poly))
    return None


def check_stage(start, stage, held):
    q = np.array(start)
    update = MF.slider.SliderUpdate(S.LENGTH, device='cpu')
    previous = stage['start_M'] + np.sum((q[9:-1] / M.L.stage_model(5).SCALES)**2)
    for move in stage['accepted']:
        space, _ = MF.prepare(q, held, update)
        q, _ = MF.trial(q, np.array(move['move']), held, space, update)
        np.testing.assert_array_equal(q, move['q'])
        np.testing.assert_array_equal(q[held], np.asarray(start)[held])
        assert move['cost'] < previous
        previous = move['cost']
    np.testing.assert_array_equal(q, stage['q'])
    np.testing.assert_allclose(previous, stage['objective'], rtol=1e-6)


def run(shape, schedule):
    bands = SCHEDULES[schedule]
    key = shape, 2, 6, 'F'
    name = M.filename(key)
    obs_file, fit_file = (BASE / part / name for part in ('observations', 'fits'))
    manifest = read(BASE / 'state.json')['sha256']
    for p in (obs_file, fit_file, *M.fit_sources(), Path(M.__file__)):
        assert digest(p) == manifest[str(p.resolve().relative_to(C.B.ROOT))]
    obs, original = read(obs_file), read(fit_file)
    assert original['observations_sha256'] == digest(obs_file)
    assert obs['case'] == original['case'] == list(key)
    np.testing.assert_array_equal(obs['stations'], C.FIXED)
    np.testing.assert_array_equal(obs['slots'], [(i, i) for i in range(6)])
    pairs, data = S.AnglePairs(obs['pairs'], repeated=True), readings(obs)
    np.testing.assert_array_equal(pairs.degrees, C.FIXED)
    np.testing.assert_array_equal(original['start'], M.circle())
    prefix = original['stages'][0]
    assert prefix['free'] == bands[0] and prefix['N'] == 12 and data.shape == (5, 6)
    assert [s['free'] for s in original['stages']] == list(M.BANDS)
    out = OUT / shape / schedule
    out.mkdir(parents=True, exist_ok=False)
    stages = [prefix]
    record = dict(case=key, started=utc(), bands=bands, source=fit_file, source_sha256=digest(fit_file),
                  observations=obs_file, observations_sha256=digest(obs_file), driver_sha256=digest(__file__),
                  start=original['start'], warmup=original['warmup'], reused_stages=1,
                  stages=stages, status='running', **MF.METHOD)
    path = out / 'fit.json'
    write(path, record)
    try:
        for count, free in enumerate(bands[1:], 2):
            q = np.array(stages[-1]['q'])
            held = M.held_indices(free)
            end = MF.stage(q, pairs, data[:count], held)
            stages.append(end)
            write(path, record)
            assert end['free'] == free and end['N'] == 12*count
            check_stage(q, end, held)
            print(count, free, end['M'], end['M_fine'], end['steps'], end['stop'], flush=True)

        # Independent endpoint check on the saved observations, then benchmark scoring.
        q = np.array(end['q'])
        x = MF.state(q)
        errors = []
        for cutoff in MF.CUTOFFS:
            pred = C.D.fields(MF.curve(q), x.permittivity/S.BACKGROUND_PERMITTIVITY,
                              pairs, C.D.context(cutoff))
            errors.append(float(np.sum(abs((pred-data)/C.T.ETA)**2)))
        np.testing.assert_allclose(errors, [end['M'], end['M_fine']], rtol=1e-6)
        limit = A.X.fitter.LINES['p95'](end['N'])
        assert (max(errors) <= limit) == end['passes']
        crossing = first_crossing(stages)
        record.update(status='complete', ended=utc(), iterations=original['warmup']['iterations'] +
                      sum(s['steps'] for s in stages), seconds=original['warmup']['seconds'] +
                      sum(s['seconds'] for s in stages), first_crossing=crossing)
        write(path, record)
        target = C.target(shape)
        assert digest(target) == manifest[str(target.relative_to(C.B.ROOT))]
        truth = S.State(curve_from(read(target)).coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)
        scores = [A.outline(M.L.stage_model(5), np.array(s['q']), truth) for s in stages]
        simple = all(c['simple'] for c in scores[-1]['outline_checks'].values())
        success = end['passes'] and simple and end['valid'] and end['stationary'] is True
        summary = dict(success=success, limit=limit, checked_misfits=errors, simple=simple,
                       settled=end['stationary'], contrast=scores[-1]['contrast'],
                       area_pct=100*scores[-1]['errors']['area_error'], first_crossing=crossing,
                       original_first_crossing=first_crossing(original['stages']))
        print(summary, flush=True)
        write(out / 'scores.json', dict(**summary, stages=scores, fit_sha256=digest(path)))
    except Exception:
        record.update(status='error', ended=utc(), error=traceback.format_exc())
        write(path, record)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shape', choices=('star', 'c_shape'))
    parser.add_argument('schedule', choices=SCHEDULES)
    args = parser.parse_args()
    run(args.shape, args.schedule)
