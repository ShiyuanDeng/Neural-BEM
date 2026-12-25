"""Development seeds only: read a file of ``default_stationarity.py`` lines, by how the stored fit stopped.

    python -m experiments.refit_stuck_cases.development_checks.read_stationarity <lines.jsonl.gz> [<end lines.jsonl.gz>]

With a file of ``refit_ends.py end`` lines it also says what the refit in family A made of the ends that are stationary.
"""
import gzip
import json
import sys
from collections import Counter, defaultdict

import numpy as np

LIMIT = 1e-6                                      # activity 01's limit on the predicted drop at a minimum


def main():
    lines = [json.loads(line) for line in gzip.open(sys.argv[1], 'rt')]
    refits = {}
    if len(sys.argv) > 2:
        refits = {(l['seed'], l['index']): l for l in map(json.loads, gzip.open(sys.argv[2], 'rt'))}
    print(len(lines), 'ends;', sum('error' in l for l in lines), 'could not be solved:', Counter(l['error'][:60] for l in lines if 'error' in l))
    lines = [l for l in lines if 'error' not in l]
    print('factorisations an end: mean %.0f; seconds mean %.2f' % (np.mean([l['work']['factorisations'] for l in lines]), np.mean([l['seconds'] for l in lines])))
    groups = defaultdict(list)
    for l in lines:
        groups[(l['kind'], l['stored_stop'])].append(l)
    q = lambda v: 'least %.2g, median %.2g, most %.2g' % (np.min(v), np.median(v), np.max(v))
    for key, ends in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        still = [l for l in ends if l['predicted_drop'] <= LIMIT]
        lower = [l for l in ends if l['lower'] is not None]
        skipped = [l for l in ends if all(s['too_small'] for s in l['own_steps']['steps'])]
        print(f"\n{key}: {len(ends)} ends")
        print(f"  predicted drop at most 1e-6: {len(still)}; {q([l['predicted_drop'] for l in ends])}")
        print(f"  the drop over S: {q([l['predicted_drop']/l['S'] for l in ends])}")
        print(f"  weakest singular value: {q([l['weakest'] for l in ends])}")
        print(f"  a shortened step lowers S: {len(lower)}; by more than 1e-6: {sum(l['S']-l['lower']['S'] > LIMIT for l in lower)}; "
              f"by more than 1: {sum(l['S']-l['lower']['S'] > 1 for l in lower)}; lengths tried {q([len(l['trials']) for l in ends])}")
        print(f"  the default's own rule would skip all five of its steps as too small: {len(skipped)}; "
              f"last stage: accepted {q([l['last_stage']['accepted'] or 0 for l in ends])}, rejected {q([l['last_stage']['rejected'] or 0 for l in ends])}")
        print(f"  drop for moves of the outline's own c_0, c_1, c_-1, c_-2: at most 1e-6 in {sum(l['family_drop'] <= LIMIT for l in ends)}; {q([l['family_drop'] for l in ends])}")
        if still:
            print(f"  the {len(still)} stationary ends: S over the limit {q([l['S']/l['limit'] for l in still]) if 'limit' in still[0] else q([l['S'] for l in still])}; "
                  f"family-move drop {q([l['family_drop'] for l in still])}")
            if refits:
                made = Counter(refits[(l['seed'], l['index'])]['outcome'] for l in still if (l['seed'], l['index']) in refits)
                print(f"  the refit in family A from them: {dict(made)}")
    by_case = defaultdict(list)
    for l in lines:
        if l['predicted_drop'] <= LIMIT:
            by_case[l['seed']].append(round(l['S'], 3))
    print('\nstationary ends a case, and their distinct S:')
    for seed, values in sorted(by_case.items()):
        print(f"  seed {seed}: {len(values)} ends, S {dict(Counter(values))}")


if __name__ == '__main__':
    main()
