"""Checks beside the confirmation's report: are the rows complete, and what does the error say without its cap?

Owner: investigator-pairs. Asked for by ``reviewer-codex`` and the coordinator on 26 December 2026 (plan.md, "Before the
launch"). It changes nothing in the frozen report ``confirm_report.py``; it reads the same rows.

    python -m experiments.choose_next_pair.confirm_check <run> [<run> ...] --seeds 1000-1511 [--out <file.md>]

1. Completeness. A verdict may be read only if there is exactly one row for every (seed, arm, count) of the listed seeds,
   the four arms and the counts 3 to 6, and every run ended with exit 0 in the GPU queue's log. Otherwise the frozen
   report is void: resume the broken run with ``--resume`` and report again. Exit status 1 when incomplete.
2. The error without its cap, a second read-out. The frozen primary cuts each area error at 2 and counts a missing
   answer as 2 (``report.CAP``). Here the same paired difference is given with the values as they are (a missing answer
   still counts 2: it has no value), with the number of missing answers and of cut values for each arm.
3. The second search by stage: how many pools were fitted again round the best end only, and how many also from the grid.
"""
import argparse
import json
import re
import sys
from collections import Counter

import numpy as np

from . import report as P
from .confirm_report import BAND, COUNTS, FREE, RANDOM, RULE, SWAPPED
from .run_round import OUT, parse_seeds

ARMS = (FREE, RULE, SWAPPED, RANDOM)
ALL_COUNTS = (3,)+COUNTS


def raw(row, name='area_error'):
    return float(row['answer'][name]) if 'answer' in row else P.CAP


def reading(low, high):
    verdict = []
    if high < 0:
        verdict.append('the rule is more precise')
    if -BAND < low and high < BAND:
        verdict.append('the rule is as good as the fixed layouts for practice')
    return ' and '.join(verdict) if verdict else 'undecided'


def exits(names):
    """The exit status of each run in the GPU queue's log (the last line that names it), or None if it has none."""
    found = {}
    log = OUT/'gpu_queue.log'
    for line in (log.read_text().splitlines() if log.exists() else []):
        match = re.search(r'free \(exit (-?\d+)\):.*run_round (\S+) ', line)
        if match and match.group(2) in names:
            found[match.group(2)] = int(match.group(1))
    return {name: found.get(name) for name in names}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='+')
    parser.add_argument('--seeds', required=True, help='the seeds that must all be there, e.g. 1000-1511')
    parser.add_argument('--out')
    args = parser.parse_args()
    seeds = parse_seeds(args.seeds)
    rows = [r for name in args.names for r in P.read(name) if r['n'] in ALL_COUNTS and r['arm'] in ARMS]
    keys = Counter((r['seed'], r['arm'], r['n']) for r in rows)
    wanted = {(seed, arm, n) for seed in seeds for arm in ARMS for n in ALL_COUNTS}
    missing, doubled, foreign = sorted(wanted-set(keys)), sorted(k for k, c in keys.items() if c > 1), sorted(set(keys)-wanted)
    status = exits(args.names)
    complete = not missing and not doubled and not foreign and all(code == 0 for code in status.values())
    lines = [f'Runs {", ".join(args.names)}; seeds {args.seeds} ({len(seeds)} shapes), arms {", ".join(ARMS)}, counts 3 to 6.', '',
             '## Completeness', '',
             f'- Rows wanted: {len(wanted)} = {len(seeds)} seeds x {len(ARMS)} arms x {len(ALL_COUNTS)} counts. Unique rows found: {len(set(keys) & wanted)}.',
             f'- Missing: {len(missing)}' + (f' (first: {missing[:5]})' if missing else '') + f'. Doubled: {len(doubled)}. Rows of other seeds: {len(foreign)}.',
             '- Exit status in the GPU queue log: ' + ', '.join(f'`{name}` {code}' for name, code in status.items()) + '.',
             f'- **{"COMPLETE: the frozen report may be read." if complete else "INCOMPLETE: the frozen report is void; resume and report again."}**', '']
    if not missing:
        at = {(r['arm'], r['n'], r['seed']): r for r in rows}
        mean_over = lambda arm, value: np.array([np.mean([value(at[arm, n, seed]) for n in COUNTS]) for seed in seeds])
        capped = P.interval(mean_over(RULE, lambda r: P.value(r, 'area_error'))-mean_over(FREE, lambda r: P.value(r, 'area_error')))
        uncut = P.interval(mean_over(RULE, raw)-mean_over(FREE, raw))
        lines += ['## The error without its cap (second read-out)', '',
                  f'- Frozen primary (each area error cut at {P.CAP:g}, a missing answer counts {P.CAP:g}): {capped[0]:+.4f} [{capped[1]:+.4f}, {capped[2]:+.4f}]: {reading(capped[1], capped[2])}.',
                  f'- The same with the values as they are (a missing answer still counts {P.CAP:g}): {uncut[0]:+.4f} [{uncut[1]:+.4f}, {uncut[2]:+.4f}]: {reading(uncut[1], uncut[2])}.',
                  f'- The two readings {"AGREE" if reading(capped[1], capped[2]) == reading(uncut[1], uncut[2]) else "DISAGREE: results.md says so in its first lines"}.', '',
                  '| Arm | answers, n = 4 to 6 | missing | cut at 2 | largest area error | mean, cut | mean, as it is |', '|---|---|---|---|---|---|---|']
        for arm in ARMS:
            own = [at[arm, n, seed] for n in COUNTS for seed in seeds]
            values = [raw(r) for r in own if 'answer' in r]
            lines.append(f'| `{arm}` | {len(own)} | {sum("answer" not in r for r in own)} | {sum(v > P.CAP for v in values)} | {max(values):.2f} | '
                         f'{np.mean([P.value(r, "area_error") for r in own]):.4f} | {np.mean([raw(r) for r in own]):.4f} |')
        lines += ['', '## The second search by stage', '', '| Arm | pools, n = 3 to 6 | no passing state before it | round the best end only | also from the grid | still no passing state |', '|---|---|---|---|---|---|']
        for arm in ARMS:
            own = [at[arm, n, seed] for n in ALL_COUNTS for seed in seeds]
            stages = [tuple(r.get('retries') or ()) for r in own]
            lines.append(f'| `{arm}` | {len(own)} | {sum(bool(s) for s in stages)} | {sum(bool(s) and "the grid" not in s for s in stages)} | {sum("the grid" in s for s in stages)} | {sum(r["passing"] == 0 for r in own)} |')
        lines += ['', "Labels of the frozen report: its column 'fitted again from the grid' counts a pool fitted again in either stage; 'two answers' means the answer "
                  'and another passing state 0.5 or more apart in image (not any two passing states); the bank-only answer has 16 bank starts at the counts 4 to 6.', '']
    out = '\n'.join(lines)
    if args.out:
        open(args.out, 'w').write(out+'\n')
        (OUT/args.names[0]/'confirm_check.json').write_text(json.dumps(dict(complete=bool(complete), wanted=len(wanted), found=len(set(keys) & wanted), missing=len(missing),
                                                                             doubled=len(doubled), exits=status)))
    print(out)
    sys.exit(0 if complete else 1)


if __name__ == '__main__':
    main()
