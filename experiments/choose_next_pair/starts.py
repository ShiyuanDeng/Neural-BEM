"""How many starts does the search need? Read from saved pools, no new solves. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.starts <run folder>

Every pool of round 0 (``pools_*.json``) holds the ends of all 32 bank starts of a shape. The bank is drawn at
random, so its first k starts are a search with k starts. For k = 1, 2, 4, 8, 16, 32 the final state is chosen by the
usual data-only rule (``round0.choose``) among the first k ends and scored against the truth. Output:
``starts_report.json``. The scores read the truth; the choice does not.
"""
import json
import sys
from pathlib import Path

import numpy as np

from . import expected as C
from . import round0 as R
from . import score as E
from . import scene as S
from . import table as T

COUNTS = (1, 2, 4, 8, 16, 32)
SAME = 0.05                                       # image distance under which two final states count as the same answer
WORST = 3.0                                       # error written for a shape with no valid end (as large as the worst seen)


def report(run):
    out = {}
    for layout in R.LAYOUTS:
        rows = [row for path in sorted(run.glob('pools_*[0-9].json')) for row in json.loads(path.read_text()) if row['layout'] == layout]
        if not rows:
            continue
        area, image, solves, same, passes = ({k: [] for k in COUNTS} for _ in range(5))
        for row in rows:
            truth = T.make_case(row['seed']).truth
            full = R.choose(row['fits'])
            for k in COUNTS:
                final = R.choose(row['fits'][:k])
                errors = R.scored(final, truth)
                area[k].append(WORST if errors is None else errors['area_error'])
                image[k].append(WORST if errors is None else errors['image_error'])
                solves[k].append(sum(r['solves'] for r in row['fits'][:k]))
                passes[k].append(bool(final and final['passes']))
                same[k].append(bool(final and full and E.image_distance(S.state(np.array(final['q'])), S.state(np.array(full['q']))) < SAME))
        last = COUNTS[-1]
        out[layout] = dict(shapes=len(rows), pairs=[list(map(int, p)) for p in R.LAYOUTS[layout]], counts={str(k): dict(
            area_error=dict(C._interval(area[k]), median=float(np.median(area[k]))), image_error=dict(C._interval(image[k]), median=float(np.median(image[k]))),
            area_error_minus_all_starts=C._interval(np.array(area[k])-np.array(area[last])), solves=float(np.mean(solves[k])),
            a_passing_end=int(sum(passes[k])), same_answer_as_all_starts=int(sum(same[k]))) for k in COUNTS})
    (run/'starts_report.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    for layout, entry in report(Path(sys.argv[1])).items():
        print(layout, entry['shapes'], 'shapes')
        for k, e in entry['counts'].items():
            g = e['area_error_minus_all_starts']
            print(f"  {k:>2} starts: area {e['area_error']['mean']:.3f} (median {e['area_error']['median']:.3f}) gap to 32 {g['mean']:+.3f} [{g['low']:+.3f}, {g['high']:+.3f}] "
                  f"image {e['image_error']['mean']:.3f} | passes {e['a_passing_end']} same answer {e['same_answer_as_all_starts']} | solves {e['solves']:.0f}")
