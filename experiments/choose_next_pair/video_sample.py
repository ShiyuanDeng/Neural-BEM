"""How far the guess moves when the noise changes, after each pair: the uncertainty shown in the video of the pick rule.

Owner: coordinator. An illustration of shapes of the finished confirmation run; it tests nothing and picks nothing.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_sample 1282 1488

The pairs, and the guesses from three pairs on, are the saved ones of arm ``information@valley``. The guesses after one and
two pairs are fitted here, because the run starts at three.

Uncertainty: ``DRAWS`` refits a step, each on the same measured data with one more draw of the known noise (randomised
maximum likelihood: for a linear model these are exact draws of what the data leave open). A refit is the job's own
``fitter.fit_many`` from the guess, the draw of the step before and bank starts; of its valid ends one is kept, at random
with the weight exp(-(M - least M)/2). One pair gives ten numbers for ten unknowns and leaves many shapes open: there the
refits start from the bank alone and every end under the 95% line counts the same. Two sampling tries with a prior on the outline numbers were dropped: narrow limits shut out some fitted guesses (thin tails), wide ones
gave two repeats that did not agree. The truth is saved for the drawing only; no refit reads it.
"""
import argparse
import json
from dataclasses import replace
from time import perf_counter

import numpy as np
from scipy.stats import chi2

from . import fitter as X
from . import scene as S
from . import score as E
from . import table as T
from .run_round import OUT

ARM = 'information@valley'
DRAWS, FEW_PAIRS, BANK = 200, 2, {True: 14, False: 6}       # bank starts of a refit with at most FEW_PAIRS pairs, and with more
SETTINGS = replace(X.DEFAULT, fine=False)                   # the guesses keep the check at twice the nodes, the refits do not


def usable(records):
    return [r for r in records if r['valid'] and r['M'] is not None and np.isfinite(r['M'])]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('seeds', nargs='+', type=int)
    args = parser.parse_args()
    (OUT/'video').mkdir(exist_ok=True)
    for seed in args.seeds:
        started, generator = perf_counter(), np.random.default_rng([20261226, 9, seed])
        half = 'confirm_a' if seed < 1256 else 'confirm_b'
        saved = {r['n']: r for r in map(json.loads, open(OUT/half/'rows.jsonl')) if r['seed'] == seed and r['arm'] == ARM}
        case, pairs = T.make_case(seed), saved[max(saved)]['pairs']
        guesses, q, records, before = [], [], [], None
        for n in range(1, len(pairs)+1):
            now, y = np.array(pairs[:n]), case.measure(pairs[:n])
            if n in saved:
                guess = dict(q=saved[n]['answer']['q'], M=saved[n]['answer']['M'], source='saved')
            else:
                starts = np.vstack([S.draw_starts(seed, 160)]+([guesses[-1]['q']] if guesses else []))
                best = min(usable(X.fit_many([(now, y, case.eta, starts, None)])[0]), key=lambda r: (r['M'], r['start']))
                guess = dict(q=np.asarray(best['q']).tolist(), M=float(best['M']), source='fitted for the video')
            guess.update(E.errors(S.state(guess['q']), case.truth))
            jobs, bank = [], S.draw_starts(seed+10**6, DRAWS*BANK[n <= FEW_PAIRS]).reshape(DRAWS, -1, S.NUMBERS)
            for k in range(DRAWS):
                noise = case.eta*(generator.standard_normal(y.shape)+1j*generator.standard_normal(y.shape))
                starts = bank[k] if n == 1 else np.vstack([[guess['q']], bank[k], before[k][None]])
                jobs.append((now, y+noise, case.eta, starts, None))
            kept, misfit = [], []
            for ends in map(usable, X.fit_many(jobs, SETTINGS)):
                M = np.array([r['M'] for r in ends])
                weight = np.exp(-(M-M.min())/2)
                if n == 1:                                                       # as many unknowns as numbers: every end that fits counts the same
                    weight = (M <= max(M.min(), float(chi2.ppf(.95, 2*y.size)))).astype(float)
                chosen = ends[generator.choice(len(ends), p=weight/weight.sum())]
                kept.append(np.asarray(chosen['q'], float)), misfit.append(float(chosen['M']))
            before = np.array(kept)
            if n not in saved:                                                   # with few pairs the bank alone can miss the least misfit
                best = min([guess]+usable(X.fit_many([(now, y, case.eta, before, None)])[0]), key=lambda r: r['M'])
                guess.update(q=np.asarray(best['q'], float).tolist(), M=float(best['M']), **E.errors(S.state(best['q']), case.truth))
            guesses.append(guess), q.append(before)
            records.append(dict(n=n, median_misfit=float(np.median(misfit)), numbers=int(case.count(pairs[:n]))))
            print(seed, records[-1], f"guess M {guess['M']:.1f} area error {guess['area_error']:.3f}, {perf_counter()-started:.0f} s", flush=True)
        np.savez_compressed(OUT/'video'/f'shapes_{seed}.npz', q=np.array(q), truth=S.numbers(case.truth))
        note = dict(seed=seed, pairs=pairs, answers=guesses, refits=records, draws=DRAWS, seconds=perf_counter()-started)
        (OUT/'video'/f'shapes_{seed}.json').write_text(json.dumps(note, indent=1))


if __name__ == '__main__':
    main()
