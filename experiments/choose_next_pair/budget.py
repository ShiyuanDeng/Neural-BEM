"""Another pair or stop: go on while the fit's own predicted area error is above a line.

Owner: investigator-pairs. Round 2. It reads a run of ``run_round`` with one arm that follows a fixed order of pairs,
and tries stop lines on the saved answers without new fits.

- The predicted area error of an answer is ``rules.predicted_area_error`` in the linear model at the answer, with the
  answer's own Jacobian on its measured pairs and the weak prior of the information rules. It reads no truth and no
  unopened pair. ``predict`` works it out once a (shape, count) and keeps it in ``predicted.json`` of the run.
- The stop rule of a line: a shape stops at the first count whose predicted area error is at or below the line, or at
  the last count of the run.
- The opponent is the same count for every shape. Between two whole counts it is the mix of them with the same mean
  count, shape by shape, so both sides spend the same number of pairs.

    python -m experiments.choose_next_pair.budget predict <run> [--arm fixed:close12] [--workers 4]
    python -m experiments.choose_next_pair.budget report  <run> [--tune <seeds>] [--test <seeds>]
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import report as P
from . import rules as R
from . import scene as S
from . import table as T
from .run_round import OUT, parse_seeds

CAP = P.CAP


def predicted(q, pairs, eta=T.ETA):
    """The predicted area error and the standard deviation of log area of an answer on its pairs. No truth."""
    q, pairs = np.asarray(q, float), np.asarray(pairs)
    _, jacobian = T.modal_jacobian(q)
    A = R.stacked(jacobian, pairs, eta)
    C = np.linalg.inv(A.T@A+np.diag(1/R.PRIOR**2))
    g = R.F.log_area_gradient(q, S.FAMILY)
    return float(R.predicted_area_error(C, q)), float(np.sqrt(g@C@g))


def _one(item):
    seed, n, q, pairs = item
    return seed, n, predicted(q, pairs)


def predict(name, arm, workers=4):
    rows = [r for r in P.read(name) if r['arm'] == arm]
    path = OUT/name/'predicted.json'
    kept = json.loads(path.read_text()) if path.exists() else {}
    todo = [(r['seed'], r['n'], r['answer']['q'], r['pairs']) for r in rows if 'answer' in r and f'{r["seed"]} {r["n"]}' not in kept.get(arm, {})]
    own = kept.setdefault(arm, {})
    with ProcessPoolExecutor(workers) as pool:
        for seed, n, (area, log_area) in pool.map(_one, todo, chunksize=4):
            own[f'{seed} {n}'] = dict(predicted_area_error=area, log_area_sd=log_area)
    path.write_text(json.dumps(kept))
    print(f'{len(todo)} answers predicted, {len(own)} kept in {path}')


def curves(name, arm, seeds=None, guessed=True):
    """(seeds, counts, area error, image error, predicted area error), arrays (shapes, counts). No answer: the cap, predicted infinite."""
    rows = [r for r in P.read(name) if r['arm'] == arm and (seeds is None or r['seed'] in seeds)]
    kept = json.loads((OUT/name/'predicted.json').read_text())[arm] if guessed else {}
    seeds, counts = sorted({r['seed'] for r in rows}), sorted({r['n'] for r in rows})
    area, image, guess = (np.full((len(seeds), len(counts)), value) for value in (CAP, CAP, np.inf))
    for r in rows:
        at = seeds.index(r['seed']), counts.index(r['n'])
        if 'answer' in r:
            area[at], image[at] = min(r['answer']['area_error'], CAP), min(r['answer']['image_error'], CAP)
            if guessed:
                guess[at] = kept[f'{r["seed"]} {r["n"]}']['predicted_area_error']
    return seeds, np.array(counts), area, image, guess


def stops(guess, line):
    """The index of the count at which each shape stops under a line."""
    below = guess <= line
    return np.where(below.any(1), below.argmax(1), guess.shape[1]-1)


def same_count(values, counts, mean_count):
    """Each shape's value under the same count for all, mixed between the two whole counts around ``mean_count``."""
    low = int(np.clip(np.searchsorted(counts, mean_count, side='right')-1, 0, len(counts)-2))
    weight = (mean_count-counts[low])/(counts[low+1]-counts[low])
    return (1-weight)*values[:, low]+weight*values[:, low+1]


def compare(counts, area, image, guess, line, against=None):
    """The stop rule of one line against the same count for all at its own mean count.

    ``against``: (counts, area, image) of another arm on the same shapes, the best fixed layout of each count; the rule
    is then also set against that arm at the rule's mean count, where its counts reach.
    """
    at = stops(guess, line)
    rows, used = np.arange(len(at)), counts[at]
    out = dict(line=float(line), mean_count=float(used.mean()), most=int(used.max()), share_at_last=float((at == len(counts)-1).mean()),
               stopped_at={int(c): int((used == c).sum()) for c in counts})
    for name, values in (('area', area), ('image', image)):
        own, other = values[rows, at], same_count(values, counts, used.mean())
        out[name] = dict(rule=float(own.mean()), same_count=float(other.mean()), difference=P.interval(own-other),
                         rule_median=float(np.median(own)), same_count_median=float(np.median(other)),
                         rule_below=float((own < P.BELOW).mean()), same_count_below=float((other < P.BELOW).mean()))
        if against is not None and against[0][0] <= used.mean() <= against[0][-1]:
            best = same_count(against[1 if name == 'area' else 2], against[0], used.mean())
            out[name].update(layout=float(best.mean()), layout_difference=P.interval(own-best))
    return out


def line_for(counts, guess, mean_count):
    """The lowest line whose mean count is at most ``mean_count``: the rule then spends no more pairs than asked."""
    best = np.inf
    for line in np.unique(guess[np.isfinite(guess)])[::-1]:
        if counts[stops(guess, line)].mean() > mean_count:
            break
        best = float(line)
    return best


def text(found, title):
    lines = [f'### {title}', '', '| line | mean pairs | area error: rule | same count | difference [95%] | best layout | difference [95%] | image error: rule | same count | difference [95%] | best layout | difference [95%] | below 0.10: rule, same | at the last count |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    cell = lambda d: f'{d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}]'
    for f in found:
        a, i = f['area'], f['image']
        layout = lambda x: f'{x["layout"]:.3f} | {cell(x["layout_difference"])}' if 'layout' in x else '- | -'
        lines.append(f'| {f["line"]:.3f} | {f["mean_count"]:.2f} | {a["rule"]:.3f} | {a["same_count"]:.3f} | {cell(a["difference"])} | {layout(a)} | '
                     f'{i["rule"]:.3f} | {i["same_count"]:.3f} | {cell(i["difference"])} | {layout(i)} | '
                     f'{a["rule_below"]:.2f}, {a["same_count_below"]:.2f} | {f["share_at_last"]:.2f} |')
    return '\n'.join(lines+[''])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('what', choices=('predict', 'report'))
    parser.add_argument('name')
    parser.add_argument('--arm', default='fixed:close12')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--tune', help='seeds on which the lines are set (default: all of the run)')
    parser.add_argument('--test', help='other seeds of the run on which those lines are then read')
    parser.add_argument('--means', type=float, nargs='*', default=[3, 4, 5, 6, 8])
    parser.add_argument('--against', help='<run>:<arm> of the best fixed layout of each count on the same shapes, e.g. round1_free_layouts:layout:free')
    parser.add_argument('--lines', type=float, nargs='*', help='frozen lines to read, in place of lines set here')
    args = parser.parse_args()
    if args.what == 'predict':
        return predict(args.name, args.arm, args.workers)
    tune = set(parse_seeds(args.tune)) if args.tune else None
    seeds, counts, area, image, guess = curves(args.name, args.arm, tune)
    parts = [f'Run `{args.name}`, arm `{args.arm}`, {len(seeds)} shapes, counts {counts[0]} to {counts[-1]}.', '',
             '| pairs | ' + ' | '.join(str(c) for c in counts) + ' |', '|---|' + '---|'*len(counts),
             '| mean area error | ' + ' | '.join(f'{v:.3f}' for v in area.mean(0)) + ' |',
             '| median area error | ' + ' | '.join(f'{v:.3f}' for v in np.median(area, 0)) + ' |',
             '| mean image error | ' + ' | '.join(f'{v:.3f}' for v in image.mean(0)) + ' |',
             '| median predicted area error | ' + ' | '.join(f'{v:.3f}' for v in np.median(guess, 0)) + ' |', '']
    def opponent(keep):
        if not args.against:
            return None
        run, _, arm = args.against.partition(':')
        seeds2, counts2, area2, image2, _ = curves(run, arm, keep, guessed=False)
        return counts2, area2, image2

    other = opponent(set(seeds))
    if other is not None:
        parts += ['| best layout of each count | ' + ' | '.join(f'{v:.3f}' for v in other[1].mean(0)) + f' | (counts {other[0][0]} to {other[0][-1]}, mean area error)', '']
    lines = args.lines or [line_for(counts, guess, mean) for mean in args.means]
    found = [compare(counts, area, image, guess, line, other) for line in lines]
    parts.append(text(found, f'Frozen lines {lines}' if args.lines else f'Lines set on these {len(seeds)} shapes for a mean of {args.means} pairs'))
    result = dict(seeds=len(seeds), counts=counts.tolist(), tuned=found)
    if args.test:
        keep = set(parse_seeds(args.test))
        seeds2, counts2, area2, image2, guess2 = curves(args.name, args.arm, keep)
        tested = [compare(counts2, area2, image2, guess2, line, opponent(keep)) for line in lines]
        parts.append(text(tested, f'The same lines on {len(seeds2)} other shapes'))
        result['tested'] = tested
    out = '\n'.join(parts)
    (OUT/args.name/'budget.md').write_text(out)
    (OUT/args.name/'budget.json').write_text(json.dumps(result, indent=1))
    print(out)


if __name__ == '__main__':
    main()
