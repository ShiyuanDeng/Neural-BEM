"""The report of the confirmation run: the one primary comparison in bands fixed beforehand, then the second read-outs.

Owner: investigator-pairs. Terms: the coordinator's message of 26 December 2026, 06:10 UTC, kept in ``plan.md``
(section "Confirmation"). It reads finished runs of ``run_round`` on disjoint seeds and writes one Markdown file.

    python -m experiments.choose_next_pair.confirm_report <run> [<run> ...] --out <file.md>

Primary, one: the rule less the fixed layouts, mean area error over n = 4 to 6, paired 95% interval over shapes.
Bands: wholly below zero = the rule is more precise; wholly inside -0.01 to +0.01 = as good for practice; both can hold;
otherwise undecided. Everything after it is a second read-out and is named so.
"""
import argparse
import json

import numpy as np
from scipy.stats import beta

from . import report as P
from .run_round import OUT

FREE, RULE, SWAPPED, RANDOM = 'layout:free', 'information@valley', 'given:swapped', 'random'
COUNTS = (4, 5, 6)
BAND = 0.01
NAMES = {FREE: 'fixed layout of each count', RULE: 'the rule', SWAPPED: "another shape's picks", RANDOM: 'random pairs'}


def per_shape(at, arm, seeds, name='area_error', answer='answer'):
    return np.array([np.mean([P.value(at[arm, n, seed], name, answer) for n in COUNTS]) for seed in seeds])


def difference(at, a, b, seeds, name='area_error', answer='answer'):
    d = per_shape(at, a, seeds, name, answer)-per_shape(at, b, seeds, name, answer)
    mean, low, high = P.interval(d)
    return d, f'{mean:+.4f} [{low:+.4f}, {high:+.4f}]', (mean, low, high)


def upper(k, n, level=0.975):
    """The upper limit of the exact two-sided 95% interval of a share k of n."""
    return 1. if k == n else float(beta.ppf(level, k+1, n-k))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='+')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    rows = [r for name in args.names for r in P.read(name)]
    arms = [arm for arm in (FREE, RULE, SWAPPED, RANDOM) if any(r['arm'] == arm for r in rows)]
    seeds = sorted(set.intersection(*({r['seed'] for r in rows if r['arm'] == arm and r['n'] == COUNTS[-1]} for arm in arms)))
    at = {(r['arm'], r['n'], r['seed']): r for r in rows}
    lines = [f'Runs {", ".join(args.names)}: {len(seeds)} shapes (seeds {seeds[0]} to {seeds[-1]}), arms {", ".join(arms)}.', '']

    d, text, (mean, low, high) = difference(at, RULE, FREE, seeds)
    verdict = []
    if high < 0:
        verdict.append('the rule is more precise')
    if -BAND < low and high < BAND:
        verdict.append('the rule is as good as the fixed layouts for practice')
    lines += ['## Primary', '', f'The rule less the fixed layouts, mean area error over n = 4 to 6: **{text}**.',
              f'Bands fixed beforehand: wholly below zero = more precise; wholly inside -{BAND} to +{BAND} = as good for practice. '
              f'Reading: **{" and ".join(verdict) if verdict else "undecided"}**.', '']

    lines += ['## Second read-outs', '']
    lines.append(f'- Image error, the rule less the fixed layouts: {difference(at, RULE, FREE, seeds, "image_error")[1]}.')
    lines.append(f'- With the answer from the bank starts only: {difference(at, RULE, FREE, seeds, answer="answer_bank")[1]}.')
    lines.append(f'- Share of shapes where the rule is better: {np.mean(d < 0):.3f}; level: {np.mean(d == 0):.3f}. Median of the paired differences: {np.median(d):+.4f}.')
    if RANDOM in arms:
        lines.append(f'- The fixed layouts less random pairs: {difference(at, FREE, RANDOM, seeds)[1]}; image error {difference(at, FREE, RANDOM, seeds, "image_error")[1]}.')
        lines.append(f'- The rule less random pairs: {difference(at, RULE, RANDOM, seeds)[1]}.')
    if SWAPPED in arms:
        own, text, _ = difference(at, RULE, SWAPPED, seeds)
        lines.append(f"- The rule less another shape's picks of the same rule: {text}; better in {np.mean(own < 0):.3f} of the shapes. "
                     f"Another shape's picks less the fixed layouts: {difference(at, SWAPPED, FREE, seeds)[1]}.")
    lines += ['', '| Arm | ' + ' | '.join(f'n={n}' for n in (3,)+COUNTS) + ' | mean over n = 4 to 6 | median over shapes |', '|---|---|---|---|---|---|---|']
    for arm in arms:
        cells = []
        for n in (3,)+COUNTS:
            area = np.array([P.value(at[arm, n, seed], 'area_error') for seed in seeds])
            cells.append(f'{area.mean():.3f} / {np.median(area):.3f} / {np.mean(area < P.BELOW):.2f}')
        own = per_shape(at, arm, seeds)
        lines.append(f'| {NAMES[arm]} (`{arm}`) | ' + ' | '.join(cells) + f' | {own.mean():.4f} | {np.median(own):.4f} |')
    lines += ['', 'Cells by n: mean / median area error / share of shapes below 0.10.', '']

    lines += ['| Arm | n | pools | two answers far apart in image | upper 95% limit | two answers by area | no passing state | fitted again from the grid | search stuck (truth diagnosis) |',
              '|---|---|---|---|---|---|---|---|---|']
    for arm in arms:
        for n in (3,)+COUNTS:
            own = [at[arm, n, seed] for seed in seeds]
            k = sum(bool(r.get('two_answers_image', False)) for r in own)
            share = lambda name: f'{np.mean([bool(r.get(name, False)) for r in own]):.3f}'
            lines.append(f'| `{arm}` | {n} | {len(own)} | {k/len(own):.3f} | {upper(k, len(own)):.3f} | {share("two_answers")} | {np.mean([r["passing"] == 0 for r in own]):.3f} | '
                         f'{share("retried")} | {share("stuck")} |')
    own = [at[arm, n, seed] for arm in (FREE,) for n in (3,)+COUNTS for seed in seeds]
    any_shape = sum(any(at[FREE, n, seed].get('two_answers_image', False) for n in (3,)+COUNTS) for seed in seeds)
    lines += ['', f'Shapes with two answers far apart in image at any count of the fixed layouts: {any_shape} of {len(seeds)} '
              f'({any_shape/len(seeds):.3f}, upper 95% limit {upper(any_shape, len(seeds)):.3f}). For these layouts and five frequencies only.', '']

    work = {arm: (np.mean([sum(at[arm, n, seed]['fit_solves'] for n in (3,)+COUNTS) for seed in seeds]),
                  np.mean([sum(at[arm, n, seed].get('choose_states', 0) for n in (3,)+COUNTS) for seed in seeds])) for arm in arms}
    lines += ['Work a shape, pairs 3 to 6: ' + '; '.join(f'`{arm}` {solves:.0f} fit solves and {states:.1f} states scored for the picks' for arm, (solves, states) in work.items())
              + '. The fixed layout of six pairs alone needs one fit: '
              + f'{np.mean([at[FREE, 6, seed]["fit_solves"] for seed in seeds]):.0f} solves.', '']
    out = '\n'.join(lines)
    open(args.out, 'w').write(out+'\n')
    (OUT/args.names[0]/'confirm_report.json').write_text(json.dumps(dict(shapes=len(seeds), primary=dict(mean=mean, low=low, high=high), verdict=verdict)))
    print(out)


if __name__ == '__main__':
    main()
