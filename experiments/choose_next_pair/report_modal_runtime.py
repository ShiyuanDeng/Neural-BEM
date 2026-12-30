"""Summarise activity 28 and replay GPU stage endpoints on the CPU without refitting."""
import argparse
from pathlib import Path

import numpy as np
from bem_inverse import FourierCurve
from bem_inverse.io import read, write, digest
from . import continuous_data as D, ladder_a as L, scene as S, table as T
from .time_modal_placement import inputs, NODAL, MODAL, GPU, M


def saved_time(fits):
    stages = fits[0]['stages']+fits[1]['stages']
    return dict(seconds=fits[1]['seconds'], warmup=fits[0]['warmup']['seconds'],
                segments=[f['increment_seconds'] for f in fits], accepted=sum(s['steps'] for s in stages),
                tried=sum(s['trials'] for s in stages),
                stages=[{k: s[k] for k in ('free', 'trials', 'steps', 'seconds')} for s in stages])


def replay(row, q, pairs, data):
    model = L.stage_model(5)
    s = model.state(q)
    costs = []
    for cutoff in (24, 48):
        y = D.fields(FourierCurve(s.coefficients/S.LENGTH), s.permittivity/S.BACKGROUND_PERMITTIVITY,
                     pairs, D.context(cutoff))
        costs.append(np.sum(np.abs(y[:len(data)]-data)**2)/T.ETA**2)
    recorded = row['M'][1:]
    penalty = np.sum((q[9:-1]/model.SCALES)**2)
    np.testing.assert_allclose(costs, recorded, rtol=1.e-8, atol=1.e-9)
    np.testing.assert_allclose(np.asarray(costs)+penalty, np.asarray(recorded)+row['penalty'],
                               rtol=1.e-6, atol=1.e-12)
    return dict(misfits=costs, penalty=penalty, max_relative_difference=max(abs(np.asarray(costs)-recorded)/recorded))


def summarize(method, records, rows, refs):
    profile, *runs = [r for r in records if r['method'] == method]
    assert profile['repetition'] == 0 and len(runs) == 3
    all_runs = [profile, *runs]
    wall = [r['wall'] for r in runs]
    result = dict(wall=wall, median=np.median(wall), segments=np.median([r['segments'] for r in runs], axis=0),
                  profile=profile['profile']['seconds'], gain=profile['gain'])
    for key in ('decisions_ok', 'misfits_ok', 'costs_ok', 'carry_and_holds'):
        result[key] = all(r['checks'][key] and r['vs_fresh_cpu'][key] for r in all_runs)
    stages = [s for r in all_runs for s in r['checks']['stages']]
    for key in ('max_relative_misfit', 'max_relative_cost', 'max_same_label_mm', 'max_abs_q', 'max_shape_m',
                'contrast_shift', 'max_accepted_q_shift', 'max_accepted_move_shift'):
        result[key] = max(abs(s.get(key, 0.)) for s in stages)
    result['max_departure_from_fresh_cpu'] = max(r['vs_fresh_cpu']['max_abs_q'] for r in all_runs)
    result['max_repeat_q_difference'] = max(np.max(abs(np.array([s['q'] for s in r['checks']['stages']])-
        np.array([s['q'] for s in profile['checks']['stages']]))) for r in runs)
    if method in GPU:
        samples = np.array(profile['profile']['board_poll_200ms'])
        result['board'] = dict(n=len(samples), mean=samples.mean(0), peak=samples.max(0))
        result['cpu_replay'] = []
        saved = refs[MODAL][0]['stages']+refs[MODAL][1]['stages']
        for i, (r, ref) in enumerate(zip(runs[0]['checks']['stages'], saved, strict=True)):
            pairs, data, _ = rows[int(i == 5)]
            q = np.array(r['q'])
            mismatches = np.flatnonzero(~np.isclose(q, ref['q'], rtol=1.e-8, atol=1.e-12))
            result['cpu_replay'].append(dict(pairs=r['pairs'], free=r['free'],
                strict_mismatch_indices=mismatches, **replay(r, q, pairs, data[:min(i+1, 5)])))
    return result


def report(out):
    M.W.one_thread()
    rows, refs, _ = inputs()
    state = read(out/'state.json')
    assert state['status'] == 'complete' and all(digest(p) == h for p, h in state['sha256'].items())
    methods = {m: summarize(m, state['runs'], rows, refs) for m in state['methods']}
    for name, result in methods.items():
        result['speedup_from_modal'] = methods['modal']['median']/result['median']
        result['time_over_nodal'] = result['median']/methods['nodal']['median']
        print(name, result['wall'], result['speedup_from_modal'], result['max_repeat_q_difference'])
    saved = dict(nodal=saved_time(refs[NODAL]), modal=saved_time(refs[MODAL]))
    write(out/'summary.json', dict(saved=saved, methods=methods, state_sha256=digest(out/'state.json'),
                                  report_sha256=digest(__file__)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    report(parser.parse_args().out)
