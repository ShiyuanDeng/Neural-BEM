"""Does the score still peak at zero gap when the fitted body is changed? No fit runs here.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.check_gap_changed_states --out <new directory>

See docs/iterations/choose_measurements_actively/13_explain_why_tx_and_rx_land_together/results.md.

The saved three-pair fits of a ring run are the starting states. Their contrast is replaced and their outline is
shrunk about its centre. These states are not fits of any data: they only ask whether the place of the highest
score depends on the body. The score is the original one (``continuous.Gain``) on every pair of a 5 degree ring,
the equal-angle line included. It reads the B7 rows of the experimental ring model, not the default path.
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
from . import scene as S
from . import table as T
from .check_gap_score import RUN

CONTRASTS = (1.5, 2.5, None, 6.)                          # None keeps the fitted one, near 4
SIZES = (.5, 1.)
STEP = 5.
SHOWN = (10., 30., 60., 90., 180.)


def changed(q, contrast, size):
    q = np.array(q, float)
    q[2:-1] *= size
    if contrast is not None:
        q[-1] = np.log(contrast*S.BACKGROUND_PERMITTIVITY)
    return q


def run(out, folder):
    torch.set_num_threads(1)
    started = perf_counter()
    out.mkdir(parents=True, exist_ok=True)
    if (out/'changed_states.json').exists():
        raise FileExistsError('This check was already written here.')
    steps = folder/'steps.jsonl'
    shared = [x for x in map(json.loads, steps.read_text().splitlines()) if x['policy'] == 'shared']
    model = K.model(S.NUMBERS)
    angles = np.arange(0., 360., STEP)
    i, j = np.meshgrid(angles, angles, indexing='ij')
    whole = np.column_stack((i[i <= j], j[i <= j]))
    gap = np.array([C.gap(p) for p in whole])
    widths = np.arange(0., 181., STEP)
    records = []
    for x in shared:
        for contrast in CONTRASTS:
            for size in SIZES:
                q = changed(x['fit']['q'], contrast, size)
                if S.problem(q) is not None:
                    raise ValueError('A changed state is not allowed.')
                values = C.Gain(model, x['pairs'], q, x['fit']['M'], T.ETA)(whole)
                top = int(np.argmax(values))
                records.append(dict(shape=x['shape'], repeat=x['repeat'], contrast=contrast, size=size,
                                    radius=float(q[2]), permittivity=float(np.exp(q[-1])),
                                    top_pair=whole[top].tolist(), top_gap=float(gap[top]), top=float(values[top]),
                                    best_by_gap=[float(values[gap == w].max()) for w in widths]))
    groups = []
    for contrast in CONTRASTS:
        for size in SIZES:
            block = [r for r in records if r['contrast'] == contrast and r['size'] == size]
            best = np.array([r['best_by_gap'] for r in block])
            tops = np.array([r['top_gap'] for r in block])
            groups.append(dict(contrast='as fitted' if contrast is None else contrast, size=size, states=len(block),
                               top_at_zero_gap=int(np.sum(tops == 0)), top_within_one_step=int(np.sum(tops <= STEP)),
                               top_gaps=np.sort(tops),
                               median_best_at_gap_minus_zero_gap={
                                   w: float(np.median(best[:, list(widths).index(w)]-best[:, 0])) for w in SHOWN}))
    report = dict(states=len(records), top_within_one_step=sum(g['top_within_one_step'] for g in groups),
                  step_degrees=STEP, groups=groups, steps=str(steps), steps_sha256=digest(steps),
                  script_sha256=digest(Path(__file__)), nodes=model.nodes, noise=T.ETA, cpu_threads=1, fits=0,
                  seconds=perf_counter()-started)
    (out/'changed_states.json').write_text(json.dumps(dict(widths=widths.tolist(), records=records), allow_nan=False)+'\n')
    write(out/'changed_states_summary.json', report)
    print(report['top_within_one_step'], 'of', report['states'], 'tops within one map step of zero gap, in',
          round(report['seconds'], 1), 's')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--run', type=Path, default=RUN, help='folder of the ring run with steps.jsonl')
    arguments = parser.parse_args()
    run(arguments.out, arguments.run)
