"""Tables of one round: each arm's errors by the number of pairs, and paired differences from a reference arm.

Owner: investigator-pairs. Reads ``rows.jsonl`` of ``run_round``; the truth was read there, for the errors only.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.report <name> --reference fixed:even

Per arm and number of pairs n: the mean and the median of the area error and of the image error of the answer, the share
of shapes with area error below 0.10, the share with two answers (by area, by image), the share where the search was
stuck (a fit from the truth ends lower), and where a gap rule was triggered at the pick before.
The summary of an arm is its mean over the added pairs (the steps after the start). Paired differences from the
reference are over shapes, with a 95% bootstrap interval (10000 resamples of shapes, seed 0).
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from .run_round import OUT

CAP = 2.0                                                 # an error above this, or no valid state at all, counts as this
BELOW = 0.10


def read(name):
    return [json.loads(line) for line in (OUT/name/'rows.jsonl').read_text().splitlines()]


def value(row, name, answer='answer'):
    return min(row[answer][name], CAP) if answer in row else CAP


def interval(differences, resamples=10000):
    differences = np.asarray(differences, float)
    generator = np.random.default_rng(0)
    means = differences[generator.integers(0, len(differences), (resamples, len(differences)))].mean(1)
    return float(differences.mean()), float(np.quantile(means, .025)), float(np.quantile(means, .975))


def tables(rows, reference, answer='answer', keep=None):
    """(by arm and step, summary by arm). ``keep`` limits the shapes to a set of seeds."""
    rows = [r for r in rows if keep is None or r['seed'] in keep]
    arms, steps = list(dict.fromkeys(r['arm'] for r in rows)), sorted({r['step'] for r in rows})
    seeds = sorted({r['seed'] for r in rows})
    at = {(r['arm'], r['step'], r['seed']): r for r in rows}
    by, summary = defaultdict(dict), {}
    for arm in arms:
        for step in steps:
            own = [at[arm, step, seed] for seed in seeds]
            area, image = (np.array([value(r, name, answer) for r in own]) for name in ('area_error', 'image_error'))
            before = [at[arm, step-1, seed] for seed in seeds] if step else []
            by[arm][step] = dict(n=own[0]['n'], area_mean=float(area.mean()), area_median=float(np.median(area)), below=float((area < BELOW).mean()),
                                 image_mean=float(image.mean()), image_median=float(np.median(image)),
                                 two_answers=float(np.mean([r['two_answers'] for r in own])),
                                 two_answers_image=float(np.mean([r.get('two_answers_image', False) for r in own])),
                                 stuck=float(np.mean([r.get('stuck', False) for r in own])),
                                 no_pass=float(np.mean([r['passing'] == 0 for r in own])),
                                 triggered=float(np.mean([bool(r.get('gap_triggered')) for r in before])) if before else None,
                                 fit_seconds=float(np.mean([r['fit_seconds'] for r in own])),
                                 choose_seconds=float(np.mean([r.get('choose_seconds', 0.) for r in own])))
        added = [s for s in steps if s > 0]
        per_seed = {name: np.array([np.mean([value(at[arm, s, seed], name, answer) for s in added]) for seed in seeds])
                    for name in ('area_error', 'image_error')}
        summary[arm] = dict(per_seed=per_seed, area=float(per_seed['area_error'].mean()), image=float(per_seed['image_error'].mean()),
                            area_median=float(np.median(per_seed['area_error'])),
                            triggered=float(np.mean([bool(at[arm, s, seed].get('gap_triggered')) for s in steps[:-1] for seed in seeds])),
                            seconds=float(np.mean([sum(at[arm, s, seed]['fit_seconds']+at[arm, s, seed].get('choose_seconds', 0.) for s in steps) for seed in seeds])))
    for arm in arms:
        for name in ('area_error', 'image_error'):
            summary[arm][f'{name}_difference'] = interval(summary[arm]['per_seed'][name]-summary[reference]['per_seed'][name])
    return by, summary, seeds


def unstuck(rows):
    """The seeds where no arm at any step was stuck or without a valid state."""
    bad = {r['seed'] for r in rows if r.get('stuck', False) or 'answer' not in r}
    return sorted({r['seed'] for r in rows}-bad)


def text(rows, reference, answer='answer', keep=None, title=''):
    by, summary, seeds = tables(rows, reference, answer, keep)
    steps = sorted(next(iter(by.values())))
    lines = [f'### {title} ({len(seeds)} shapes; reference `{reference}`)', '',
             '| Arm | ' + ' | '.join(f'n={by[reference][s]["n"]}' for s in steps) + ' | mean over added pairs | difference from reference [95%] | image: mean, difference [95%] | triggered | seconds a shape |',
             '|---|' + '---|'*(len(steps)+5)]
    for arm, own in by.items():
        cells = [f'{own[s]["area_mean"]:.3f} / {own[s]["area_median"]:.3f} / {own[s]["below"]:.2f}' for s in steps]
        d, e, total = summary[arm]['area_error_difference'], summary[arm]['image_error_difference'], summary[arm]
        lines.append(f'| `{arm}` | ' + ' | '.join(cells) + f' | {total["area"]:.3f} | {d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}] | '
                     f'{total["image"]:.3f}, {e[0]:+.3f} [{e[1]:+.3f}, {e[2]:+.3f}] | {total["triggered"]:.2f} | {total["seconds"]:.2f} |')
    lines += ['', 'Cells by n: mean / median area error / share of shapes below 0.10.', '']
    return '\n'.join(lines)


def practice(rows, arm):
    """The pool statistics of one arm by step: what the practice check asks."""
    steps = sorted({r['step'] for r in rows})
    lines = ['| n | no passing state | two answers by area | two answers by image | answer has rival (area) | search stuck | passing of valid, mean |', '|---|---|---|---|---|---|---|']
    for step in steps:
        own = [r for r in rows if r['arm'] == arm and r['step'] == step]
        share = lambda f: f'{np.mean([f(r) for r in own]):.2f}'
        lines.append(f'| {own[0]["n"]} | {share(lambda r: r["passing"] == 0)} | {share(lambda r: r["two_answers"])} | {share(lambda r: r.get("two_answers_image", False))} | '
                     f'{share(lambda r: r["first_has_rival"])} | {share(lambda r: r.get("stuck", False))} | {np.mean([r["passing"] for r in own]):.1f} of {np.mean([r["valid"] for r in own]):.1f} |')
    return '\n'.join(lines)


def rival_kinds(rows, reference, near=0.05):
    """Per step of the reference arm: how often the pool has a rival by image, and whether that rival is the mirror twin
    of the answer (within ``near`` in image distance), where the pairs share a mirror line. For the mirrored start."""
    from . import scene as S, score as E, valley as V
    lines = ['| n | pairs share a mirror line | rival by image | of those: the mirror twin | another state | median distance of the rival from the exact twin |', '|---|---|---|---|---|---|']
    kinds = {}
    for step in sorted({r['step'] for r in rows}):
        own = [r for r in rows if r['arm'] == reference and r['step'] == step]
        shared = rival = twins = 0
        apart = []
        for r in own:
            angle = V.mirror_angle(r['pairs'])
            shared += angle is not None
            if 'rival_image' not in r:
                continue
            rival += 1
            if angle is not None:
                distance = E.image_distance(S.state(r['rival_image']['q']), V.mirrored(S.state(r['answer']['q']), angle))
                apart.append(distance)
                twins += distance < near
                kinds[r['seed'], step] = 'twin' if distance < near else 'other'
            else:
                kinds[r['seed'], step] = 'other'
        lines.append(f'| {own[0]["n"]} | {shared} of {len(own)} | {rival} | {twins} | {rival-twins} | {np.median(apart) if apart else float("nan"):.3f} |')
    return '\n'.join(lines), kinds


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('--reference', default='fixed:even')
    parser.add_argument('--also', nargs='*', default=[], help='other runs on the same shapes, starts and noise: their arms are added')
    parser.add_argument('--steps', type=int, help='read only the steps up to this one (a run that is not finished)')
    parser.add_argument('--rivals', action='store_true', help='also label each rival: mirror twin or another state')
    parser.add_argument('--split', help="a true/false field of the rows, e.g. pool_holds_truth_basin: two more tables, by the reference arm's value at the start")
    parser.add_argument('--out', default='tables.md', help='file name in the run folder')
    args = parser.parse_args()
    rows = read(args.name)
    for other in args.also:
        have, steps = {r['arm'] for r in rows}, {r['step'] for r in rows}
        seeds = {r['seed'] for r in rows}
        new = [r for r in read(other) if r['arm'] not in have and r['seed'] in seeds]
        if {r['seed'] for r in new} != seeds:
            raise SystemExit(f'{other} lacks shapes of {args.name}.')
        rows += [r for r in new if r['step'] in steps]
    if args.steps is not None:
        rows = [r for r in rows if r['step'] <= args.steps]
    whole = set.intersection(*({r['step'] for r in rows if r['arm'] == arm} for arm in {r['arm'] for r in rows}))
    rows = [r for r in rows if r['step'] in whole]                               # the steps every arm has
    free = unstuck(rows)
    parts = [text(rows, args.reference, title='All shapes'),
             text(rows, args.reference, keep=set(free), title='Shapes where no arm was stuck') if len(free) > 1 else '',
             text(rows, args.reference, answer='answer_bank', title='All shapes, answer from the bank starts only'),
             f'### Pools of `{args.reference}`', '', practice(rows, args.reference), '']
    if args.rivals:
        table, kinds = rival_kinds(rows, args.reference)
        parts += [f'### Rivals of `{args.reference}`', '', table, '']
        for kind in ('twin', 'other'):
            keep = {seed for (seed, step), k in kinds.items() if step == 0 and k == kind}
            if len(keep) > 1:
                parts.append(text(rows, args.reference, keep=keep, title=f'Shapes whose first rival is {"the mirror twin" if kind == "twin" else "another state"}'))
    if args.split:
        first = min(r['step'] for r in rows)
        flag = {r['seed']: bool(r.get(args.split, False)) for r in rows if r['arm'] == args.reference and r['step'] == first}
        for wanted, said in ((True, 'true'), (False, 'false')):
            keep = {seed for seed, value in flag.items() if value == wanted}
            if len(keep) > 1:
                parts.append(text(rows, args.reference, keep=keep, title=f'Shapes with `{args.split}` {said} at the start'))
    out = '\n'.join(parts)
    (OUT/args.name/args.out).write_text(out)
    print(out)


if __name__ == '__main__':
    main()
