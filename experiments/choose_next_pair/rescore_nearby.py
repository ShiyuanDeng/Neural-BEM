"""Activity 14 post-run comparison of original, fit-only and shortened alternatives. No fits."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from bem_inverse.io import digest, read, write
from . import checked_fit as K
from . import checked_rule as G
from . import continuous as C
from . import cross_pair as X
from . import fitter
from . import scene as S
from . import table as T


def movement(a, b):
    """Match unordered endpoints on the circle to minimise the larger displacement."""
    return min(max(C.gap(pair) for pair in zip(a, order)) for order in (b, b[::-1]))


def compare(before, pick):
    pairs = S.AnglePairs(before['pairs'])
    fit, data = before['fit'], X.readings(before)
    line = fitter.LINES[K.SETTINGS.line](2*data.size)
    model = K.model(S.NUMBERS)
    current = C.Gain(model, pairs.degrees, fit['q'], fit['M'], T.ETA)
    q = current.states[0]
    saved = pick['pair']
    np.testing.assert_allclose(current([saved])[0], pick['gain'], rtol=1.e-8, atol=1.e-8)

    def evaluate(score):
        choice = C.search(score, pairs.degrees, 'free')
        old = score([saved])[0]
        new = choice['gain']
        # Signed differences expose any local search that missed a better saved point.
        return dict(pair=choice['pair'], move_deg=movement(saved, choice['pair']),
                    saved_score=old, new_score=new, loss=new-old,
                    original_loss=pick['gain']-current([choice['pair']])[0])

    def check(candidate):
        return G._check(candidate, pairs, data, T.ETA, line)

    assert (check(q)[0] is None) == fit['passes']
    states, past, attempts = [q], [current.past[0]], []
    alone = evaluate(C.MeanGain(model, states, past, T.ETA))
    if fit['passes']:
        for end in current.states[1:]:
            rejected, state, jac = G._side(q, end-q, states, check)
            attempts.append(dict(rejected=rejected, kept=state is not None))
            if state is not None:
                states.append(np.asarray(state['q']))
                past.append(jac)
    shortened = evaluate(C.MeanGain(model, states, past, T.ETA)) if len(states)>1 else alone
    return dict(pair=saved, gain=pick['gain'], passes=fit['passes'], attempts=attempts,
                fit_only=alone, shortened=shortened)


def run(root):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    start = perf_counter()
    out = root/'rescore_nearby.json'
    if out.exists():
        raise FileExistsError(out)
    assert read(root/'state.json')['initial'] == np.asarray(C.INITIAL).tolist()
    saved = X.baseline()
    inputs = [X.BASE/'steps.jsonl', Path(__file__)]
    records = []
    for gap in (0, 10):
        for shape in X.previous.SHAPES:
            for repeat in X.previous.REPEATS:
                if gap == 0:
                    files = [root/'fits'/f'{shape}_{repeat}_{n}_A.json' for n in range(3,7)]
                    inputs.extend(files)
                    rows = list(map(read, files))
                else:
                    rows = [saved[shape, repeat, n] for n in range(3,7)]
                for n,(before,after) in enumerate(zip(rows,rows[1:]),4):
                    assert before['pairs'] == after['pairs'][:-1]
                    assert after['pairs'][-1] == after['pick']['pair']
                    result = compare(before, after['pick'])
                    records.append(dict(start=gap, shape=shape, draw=repeat, pair_number=n, **result))
        print(gap, len(records), perf_counter()-start, flush=True)
    write(out, dict(records=records, fits=0, seconds=perf_counter()-start,
                    sha256={str(p):digest(p) for p in inputs}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    run(parser.parse_args().root)
