"""The rules' picks against investigator-fits' fair ceiling: each candidate's area error as the mean over fresh noise draws.

Owner: investigator-pairs. The ceiling files are investigator-fits' (``round0/expected_<layout>_<seed>.json``): for each
shape and each candidate added to the start layout, the area and image error on several noise draws of the added pair,
with the start pairs' noise fixed. A rule's pick is scored by the mean over the draws, which is far less noisy than one
refit. The rules read the pool of the start pairs only; the scoring reads the truth.

    python -m experiments.choose_next_pair.against_expected main 0,2 24,26 [--untuned 48,50] [--workers 3]
"""
import argparse
import glob
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import fitter as X
from . import report as P
from . import rules as R
from . import run_round as D

RULES = ('information', 'outline_information', 'area_information', 'information@valley', 'outline_information@valley',
         'profiled@valley', 'held@valley', 'raw@valley', 'mixture@valley', 'profiled@image', 'raw@image', 'aimed', 'oracle')


def _picks(item):
    seed, start, candidates, starts, device = item
    round_ = D.Round([seed], starts, X.Settings(device=device), truth_start=False)
    one = (seed, start, None)
    round_.fit([one])
    round_.score([one], candidates, oracle=True)
    scores, pool = round_.scores[one], round_.pools[one]['pool']
    answer = R.judge(pool)['first']
    if answer is not None:
        scores['aimed'] = R.aimed_scores(pool[answer]['q'], np.array(start), candidates)
    return seed, ({rule: candidates[R.pick(scores[rule], candidates, start)].tolist() for rule in RULES
                   if rule in scores and np.isfinite(scores[rule]).any()},
                  {rule: np.asarray(scores[rule], float).tolist() for rule in RULES if rule in scores})


def _rank(values, errors):
    """Spearman correlation of a rule's scores with minus the table's mean error, over the candidates with a score."""
    from scipy.stats import spearmanr
    use = np.isfinite(values)
    if use.sum() < 10 or np.ptp(values[use]) == 0:
        return None
    return float(spearmanr(values[use], -errors[use])[0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layout')
    parser.add_argument('start', nargs='+', help='the start pairs, as i,j')
    parser.add_argument('--untuned', default='48,50', help='the fixed pair every rule is set against')
    parser.add_argument('--starts', type=int, default=32)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--frequencies', type=int, nargs='*')
    args = parser.parse_args()
    start, untuned = D.key([tuple(int(v) for v in p.split(',')) for p in args.start]), tuple(int(v) for v in args.untuned.split(','))
    cases = [c for path in sorted(glob.glob(str(D.OUT/'round0'/f'expected_{args.layout}_[0-9]*.json'))) for c in json.loads(open(path).read())]
    number = lambda rows: np.minimum(np.array([[P.CAP if v is None else v for v in row] for row in rows], float), P.CAP)
    candidates = np.array(cases[0]['candidates'])
    with ProcessPoolExecutor(args.workers) as pool:
        found = dict(pool.map(_picks, [(c['seed'], start, candidates, args.starts, 'cpu') for c in cases]))
    picks, scores = {seed: f[0] for seed, f in found.items()}, {seed: f[1] for seed, f in found.items()}
    table, generator = {}, np.random.default_rng(0)
    logs = np.log(np.array([number(c['area_error']).mean(1) for c in cases]))    # (shape, candidate): what a pair is worth for a shape
    for at, c in enumerate(cases):
        named, area, image = [tuple(p) for p in c['candidates']], number(c['area_error']), number(c['image_error'])
        half = generator.permutation(area.shape[1])
        first, second = half[:len(half)//2], half[len(half)//2:]
        best = int(np.argmin(area[:, first].mean(1)))                            # named on half of the draws, scored on the others
        table[c['seed']] = dict(untuned=float(area[named.index(untuned)].mean()), average=float(area.mean()), ceiling=float(area[best, second].mean()),
                                untuned_image=float(image[named.index(untuned)].mean()), flattered=float(area.mean(1).min()),
                                rules={rule: dict(pick=pair, area_error=float(area[named.index(tuple(pair))].mean()), image_error=float(image[named.index(tuple(pair))].mean()),
                                                  place=float(np.mean(area.mean(1) < area[named.index(tuple(pair))].mean()))) for rule, pair in picks[c['seed']].items()},
                                ranks={rule: _rank(np.array(values), area.mean(1)) for rule, values in scores[c['seed']].items()})
        others = np.delete(logs, at, 0).mean(0)                                  # the pair's worth for the other shapes: the common part
        table[c['seed']]['own_ranks'] = {rule: _rank(np.array(values), logs[at]-others) for rule, values in scores[c['seed']].items()}
        table[c['seed']]['common_rank'] = _rank(-others, logs[at])
    out = D.OUT/'round0'/f'rules_against_expected_{args.layout}.json'
    out.write_text(json.dumps(table, indent=1))
    column = lambda name: np.array([t[name] for t in table.values()])
    lines = [f'{len(table)} shapes, start {start}, each candidate scored by its mean over {area.shape[1]} noise draws of the added pair.',
             f'Area error: the fixed pair {untuned} {column("untuned").mean():.3f}; an average candidate {column("average").mean():.3f}; '
             f'the best pair of the shape, named on half of the draws and scored on the others, {column("ceiling").mean():.3f} (named and scored on all: {column("flattered").mean():.3f}).', '',
             '| Rule | shapes with a pick | area error at its pick | less the fixed pair [95%] | image error at its pick | less the fixed pair [95%] | '
             "share of candidates better than its pick | rank correlation of its scores with the table [95%] | the same with the shape's own part only [95%] |", '|---|---|---|---|---|---|---|---|---|']
    for rule in RULES:
        own = [(t['rules'][rule], t) for t in table.values() if rule in t['rules']]
        if own:
            a, i = P.interval([o['area_error']-t['untuned'] for o, t in own]), P.interval([o['image_error']-t['untuned_image'] for o, t in own])
            ranks = [t['ranks'][rule] for t in table.values() if t['ranks'].get(rule) is not None]
            r = P.interval(ranks) if len(ranks) > 1 else (np.nan,)*3
            owns = [t['own_ranks'][rule] for t in table.values() if t['own_ranks'].get(rule) is not None]
            w = P.interval(owns) if len(owns) > 1 else (np.nan,)*3
            lines.append(f'| `{rule}` | {len(own)} | {np.mean([o["area_error"] for o, _ in own]):.3f} | {a[0]:+.3f} [{a[1]:+.3f}, {a[2]:+.3f}] | '
                         f'{np.mean([o["image_error"] for o, _ in own]):.3f} | {i[0]:+.3f} [{i[1]:+.3f}, {i[2]:+.3f}] | '
                         f'{np.mean([o["place"] for o, _ in own]):.2f} | {r[0]:+.2f} [{r[1]:+.2f}, {r[2]:+.2f}] | {w[0]:+.2f} [{w[1]:+.2f}, {w[2]:+.2f}] |')
    common = P.interval([t['common_rank'] for t in table.values() if t['common_rank'] is not None])
    lines += ['', f"The shape's own part: the logarithm of a candidate's mean area error for the shape, less its mean over the other shapes (investigator-fits' split). "
              f'The mean ranking of the other shapes alone has a rank correlation of {common[0]:+.2f} [{common[1]:+.2f}, {common[2]:+.2f}] with a shape\'s table.']
    text = '\n'.join(lines)
    (D.OUT/'round0'/f'rules_against_expected_{args.layout}.md').write_text(text+'\n')
    print(text)


if __name__ == '__main__':
    main()
