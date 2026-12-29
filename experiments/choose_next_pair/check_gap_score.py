"""Rescore the saved free choices of a ring run against the gap between Tx and Rx. No fit runs here.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.check_gap_score --out <new directory>

See docs/iterations/choose_measurements_actively/13_explain_why_tx_and_rx_land_together/results.md.

Each ``old_free`` choice is scored again from the fit it was chosen from, with the original score
(``continuous.Gain``): the B7 rows of the experimental ring model over the fixed noise. Nothing here is on the
project's default path. Three scores of one candidate are compared:

- ``fixed``: the score as the rule uses it.
- ``relative``: the noise of a pair is proportional to its own predicted echo.
- ``equal``: every candidate's rows are scaled to one size in prior units, so only their directions differ.

The first candidate of a list is the unit of the two rescalings, so its score is the same in all three.
"""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from bem_inverse.io import digest, write

from . import checked_fit as K
from . import continuous as C
from . import model as M
from . import rules as R
from . import scene as S
from . import table as T

RUN = Path('results/active_sensing/2026-12-29_ring_pairs_no_material_limit')
KINDS = ('fixed', 'relative', 'equal')
GAPS = np.array([0., .5, 1., 2., 3., 5., 7.5, 10., 15., 20., 30., 45., 60., 90., 120., 150., 180.])
LOWERED = (10., 30., 60.)                                 # gaps whose far-field equal is a same-site pair at a lower frequency
RING_STEP, MAP_STEP, WIDE = 1., 5., 30.


def rows_at(model, score, degrees):
    """Fields (states, frequencies, n) and noise-unit Jacobian blocks (states, n, rows, numbers) at real angles."""
    angles, index = np.unique(S.canonical_degrees(degrees), return_inverse=True)
    tx, rx = index.reshape(-1, 2).T
    solution = model.solve(model.tensor(score.states), S.RING_RADIUS*np.exp(1j*np.deg2rad(angles)))
    field, J = (v.numpy() for v in model.rows(solution, tx, rx, jacobian=True))
    return field, np.concatenate((J.real, J.imag), axis=1).transpose(0, 2, 1, 3)/score.eta


def gains(score, field, blocks, kind):
    """The mean information over the retained states, with each candidate's rows rescaled as ``kind`` says."""
    if kind == 'fixed':
        scale = np.ones(blocks.shape[:2])
    elif kind == 'relative':
        echo = np.linalg.norm(field, axis=1)
        scale = echo[:, :1]/echo
    else:
        size = np.linalg.norm(blocks*R.PRIOR, axis=(2, 3))
        scale = size[:, :1]/size
    return np.mean([R.information(A, J*s[:, None, None]) for A, J, s in zip(score.past, blocks, scale)], axis=0)


def pair(middle, gap):
    return np.column_stack((middle-gap/2, middle+gap/2))


def lowered_models(nodes):
    """The ring model with every frequency multiplied by cos(gap/2)."""
    models = []
    for gap in LOWERED:
        model = M.Model(nodes, device='cpu')
        model.k_e = model.k_e*np.cos(np.deg2rad(gap/2))
        models.append(model)
    return models


def rescore(model, lowered, whole, step, previous):
    fit, saved = previous['fit'], step['pick']['candidates']
    if len(fit['q']) != S.NUMBERS:
        raise ValueError('The original score needs the ten-number state.')
    score = C.Gain(model, previous['pairs'], fit['q'], fit['M'], T.ETA)
    record = {name: step[name] for name in ('shape', 'repeat', 'n')}

    # The two saved candidates: the same site, then the rotated 10 degree pair.
    two = np.array([saved['same_site']['pair'], saved['rotate']['pair']])
    field, blocks = rows_at(model, score, two)
    values = {kind: gains(score, field, blocks, kind) for kind in KINDS}
    record['saved_difference'] = float(np.abs(values['fixed']-[saved['same_site']['gain'], saved['rotate']['gain']]).max())
    record['saved'] = {kind: float(v[0]-v[1]) for kind, v in values.items()}
    echo, size = np.linalg.norm(field[0], axis=0), np.linalg.norm(blocks[0]*R.PRIOR, axis=(1, 2))
    record['echo_ratio'], record['size_ratio'] = float(echo[0]/echo[1]), float(size[0]/size[1])

    # The best same site against the best 10 degree pair, each chosen again on a fine ring under each noise.
    sites = np.arange(0., 360., RING_STEP)
    field, blocks = rows_at(model, score, np.vstack((two[:1], pair(sites, 0.), pair(sites+5., 10.))))
    record['rechosen'] = {}
    for kind in KINDS:
        values = gains(score, field, blocks, kind)[1:]
        record['rechosen'][kind] = float(values[:len(sites)].max()-values[len(sites):].max())

    # The gap opened about the saved same-site angle.
    middle = float(np.mean(saved['same_site']['pair']))
    field, blocks = rows_at(model, score, pair(np.full(len(GAPS), middle), GAPS))
    record['sweep'] = {kind: gains(score, field, blocks, kind).tolist() for kind in KINDS}
    echo, size = np.linalg.norm(field[0], axis=0), np.linalg.norm(blocks[0]*R.PRIOR, axis=(1, 2))
    record['sweep_echo'], record['sweep_size'] = (echo/echo[0]).tolist(), (size/size[0]).tolist()

    # The far-field equal of a gap: the same site at frequencies times cos(gap/2).
    record['lowered'] = [float(gains(score, *rows_at(other, score, pair(np.array([middle]), 0.)), 'fixed')[0])
                         for other in lowered]

    # Every pair of a coarse ring, the equal-angle line included.
    gap = np.array([C.gap(p) for p in whole])
    values = score(whole)
    top = int(np.argmax(values))
    wide = np.where(gap >= WIDE, values, -np.inf)
    record['map'] = dict(top_pair=whole[top].tolist(), top_gap=float(gap[top]), top=float(values[top]),
                         best_by_gap=[float(values[gap == w].max()) for w in np.arange(0., 181., MAP_STEP)],
                         best_wide=float(wide.max()), best_wide_gap=float(gap[int(np.argmax(wide))]))
    return record


def jacobian_check(model, step, previous):
    """The model's Jacobian at zero gap and at 10 degrees against central differences of its own field."""
    q = np.asarray(previous['fit']['q'], float)
    middle = np.array([np.mean(step['pick']['candidates']['same_site']['pair'])])
    angles, index = np.unique(S.canonical_degrees(np.vstack((pair(middle, 0.), pair(middle, 10.)))), return_inverse=True)
    tx, rx = index.reshape(-1, 2).T
    ring = S.RING_RADIUS*np.exp(1j*np.deg2rad(angles))
    J = model.rows(model.solve(model.tensor(q), ring), tx, rx, jacobian=True)[1].numpy()[0]
    numeric = np.zeros_like(J)
    for p in range(S.NUMBERS):
        move = np.zeros(S.NUMBERS)
        move[p] = 1e-6*max(abs(q[p]), 1e-2)
        high, low = (model.rows(model.solve(model.tensor(q+sign*move), ring, derivative=False), tx, rx)[0].numpy()[0]
                     for sign in (1, -1))
        numeric[..., p] = (high-low)/(2*move[p])
    error = np.abs(J-numeric).max(axis=(0, 2))/np.abs(numeric).max(axis=(0, 2))
    return dict(zero_gap=float(error[0]), ten_degrees=float(error[1]))


def summary(records):
    def spread(values):
        return dict(median=float(np.median(values)), lowest=float(np.min(values)), highest=float(np.max(values)))

    out = dict(choices=len(records), saved_scores_reproduced_within=max(r['saved_difference'] for r in records),
               same_site_against_ten_degrees={}, sweep=dict(gaps=GAPS))
    for name in ('saved', 'rechosen'):
        out['same_site_against_ten_degrees'][name] = {
            kind: dict(same_site_wins=int(np.sum(np.array([r[name][kind] for r in records]) > 0)),
                       median_advantage=float(np.median([r[name][kind] for r in records]))) for kind in KINDS}
    out['echo_ratio_median'] = float(np.median([r['echo_ratio'] for r in records]))
    out['row_size_ratio_median'] = float(np.median([r['size_ratio'] for r in records]))
    fixed = np.array([r['sweep']['fixed'] for r in records])
    out['same_site_score_median'] = float(np.median(fixed[:, 0]))
    for kind in KINDS:
        change = np.array([r['sweep'][kind] for r in records])
        change = change-change[:, :1]
        out['sweep'][kind] = dict(median_change=np.median(change, 0), lowest=change.min(0), highest=change.max(0),
                                  gap_beats_same_site=np.sum(change > 1e-9, 0))
    out['sweep']['echo_median'] = np.median([r['sweep_echo'] for r in records], 0)
    out['sweep']['row_size_median'] = np.median([r['sweep_size'] for r in records], 0)
    out['lower_frequency'] = {}
    for column, gap in enumerate(LOWERED):
        real = fixed[:, list(GAPS).index(gap)]-fixed[:, 0]
        far = np.array([r['lowered'][column] for r in records])-fixed[:, 0]
        out['lower_frequency'][gap] = dict(real_change=spread(real)['median'], lower_frequency_change=spread(far)['median'])
    tops = np.array([r['map']['top_gap'] for r in records])
    below = [r['map']['best_wide']-r['map']['top'] for r in records]
    out['map'] = dict(step_degrees=MAP_STEP, top_at_zero_gap=int(np.sum(tops == 0)), other_top_gaps=tops[tops > 0],
                      best_wide_pair_from=WIDE, best_wide_pair_below_top=spread(below))
    return out


def run(out, folder):
    torch.set_num_threads(1)
    started = perf_counter()
    out.mkdir(parents=True, exist_ok=True)
    if (out/'saved_choices.json').exists():
        raise FileExistsError('This check was already written here.')
    steps = folder/'steps.jsonl'
    rows = [json.loads(line) for line in steps.read_text().splitlines()]
    index = {(x['shape'], x['repeat'], x['fit_id']): x for x in rows if not x['reused']}
    free = [x for x in rows if x['policy'] == 'old_free']
    model = K.model(S.NUMBERS)
    lowered = lowered_models(model.nodes)
    angles = np.arange(0., 360., MAP_STEP)
    i, j = np.meshgrid(angles, angles, indexing='ij')
    whole = np.column_stack((i[i <= j], j[i <= j]))
    previous = [index[x['shape'], x['repeat'], x['previous_id']] for x in free]
    records = [rescore(model, lowered, whole, x, before) for x, before in zip(free, previous)]
    report = dict(summary(records), jacobian_against_differences=jacobian_check(model, free[0], previous[0]),
                  steps=str(steps), steps_sha256=digest(steps), script_sha256=digest(Path(__file__)),
                  nodes=model.nodes, noise=T.ETA, cpu_threads=1, fits=0, seconds=perf_counter()-started)
    (out/'saved_choices.json').write_text(json.dumps(dict(gaps=GAPS.tolist(), records=records), allow_nan=False)+'\n')
    write(out/'saved_choices_summary.json', report)
    print(json.dumps({k: report[k] for k in ('choices', 'same_site_against_ten_degrees', 'map', 'seconds')}, default=str))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--run', type=Path, default=RUN, help='folder of the ring run with steps.jsonl')
    arguments = parser.parse_args()
    run(arguments.out, arguments.run)
