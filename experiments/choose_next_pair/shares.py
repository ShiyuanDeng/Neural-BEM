"""Is the best next pair the shape's own, or the same for all shapes? Read from saved tables. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.shares <run folder> <name> [<run folder> <name> ...]

``expected`` saved, for every shape and candidate pair, the error after a refit on six noise draws of the added pair.
The differences between candidates are split, on the logarithm of the error, into three parts:

- ``common``: what a pair is worth for every shape (the mean over shapes). A fixed layout can have this part.
- ``own``: what a pair is worth for this shape beyond that. Only a rule that looks at the shape can have this part.
- ``noise``: what one draw of the added pair's noise moves.

It also gives the room on that scale (geometric means over shapes, so that a few heavy shapes do not decide): an
average pair, the best single pair chosen on the other shapes, and the shape's best pair named on one half of the
draws and scored on the other.

Two-way layout with repeats: the noise is the spread within a cell; it is taken off the spread of the cell means.
As a check that needs no algebra, the draws are cut in two halves and each part is compared half against half.
Output: ``shares_<name>.json`` in the run folder. The errors read the truth; this is a look at the ceiling's table.
"""
import json
import sys
from pathlib import Path

import numpy as np

KEYS = ('area_error', 'image_error')
MEAN = 'mean'
FLOOR = 1e-4


def _ratio(logs):
    """Geometric mean and its 95% interval from 4000 resamples of the shapes."""
    draws = np.random.default_rng(20261226).choice(logs, (4000, len(logs))).mean(1)
    return dict(mean=float(np.exp(logs.mean())), low=float(np.exp(np.percentile(draws, 2.5))), high=float(np.exp(np.percentile(draws, 97.5))))


def split(folder, name):
    rows = [row for path in sorted(folder.glob(f'expected_{name}_[0-9]*.json')) for row in json.loads(path.read_text())]
    out = dict(name=name, shapes=len(rows), candidates=len(rows[0]['candidates']), draws=rows[0]['draws'])
    for key in KEYS:
        e = np.array([row[key] for row in rows], float)                              # shape, candidate, draw
        missing = np.isnan(e)
        x = np.log(np.maximum(np.where(missing, np.nanmean(e, 2, keepdims=True), e), FLOOR))
        shapes, candidates, draws = x.shape
        noise = x.var(2, ddof=1).mean()
        rest = x.mean(2)-x.mean((1, 2))[:, None]
        pair = rest.mean(0)
        between = ((rest-pair)**2).sum()/((shapes-1)*(candidates-1))
        own = max(between-noise/draws, 0.)
        common = max(pair.var(ddof=1)-between/shapes, 0.)
        halves = [x[:, :, part].mean(2) for part in (slice(0, draws//2), slice(draws//2, draws))]
        first, second = (half-half.mean(1, keepdims=True) for half in halves)
        repeat = [np.corrcoef(first[s]-first.mean(0), second[s]-second.mean(0))[0, 1] for s in range(shapes)]
        others = [np.corrcoef(rest[s], (rest.sum(0)-rest[s])/(shapes-1))[0, 1] for s in range(shapes)]
        cell, each = x.mean(2), np.arange(shapes)
        average = cell.mean(1)
        fixed = np.array([cell[s, np.argmin(cell.sum(0)-cell[s])] for s in range(shapes)])     # the pair chosen on the other shapes
        best = 0.5*sum(halves[1-a][each, np.argmin(halves[a], 1)] for a in (0, 1))               # named on one half, scored on the other
        room = dict(geometric_mean=dict(average_pair=_ratio(average), best_fixed_pair=_ratio(fixed), best_pair_of_the_shape=_ratio(best)),
                    best_fixed_pair_over_average_pair=_ratio(fixed-average), best_pair_of_the_shape_over_best_fixed_pair=_ratio(best-fixed))
        out[key] = dict(missing_draws=int(missing.sum()), common=float(common), own=float(own), noise_of_one_draw=float(noise), room_on_the_log_scale=room,
                        share_common=float(common/(common+own)), share_own=float(own/(common+own)),
                        sd_common=float(np.sqrt(common)), sd_own=float(np.sqrt(own)), sd_noise=float(np.sqrt(noise)),
                        half_against_half=dict(common=float(np.corrcoef(first.mean(0), second.mean(0))[0, 1]), own_median=float(np.median(repeat)),
                                               own_above_zero=int(sum(r > 0 for r in repeat))),
                        ranking_of_a_shape_against_the_other_shapes_median=float(np.median(others)))
    (folder/f'shares_{name}.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    for folder, name in zip(sys.argv[1::2], sys.argv[2::2]):
        out = split(Path(folder), name)
        for key in KEYS:
            t = out[key]
            print(f"{folder.split('/')[-1]} {name} {key}: {out['shapes']} shapes; common {t['share_common']:.0%} (sd {t['sd_common']:.2f}), own {t['share_own']:.0%} (sd {t['sd_own']:.2f}), "
                  f"noise sd {t['sd_noise']:.2f}; halves: common {t['half_against_half']['common']:.2f}, own {t['half_against_half']['own_median']:.2f} "
                  f"(above zero in {t['half_against_half']['own_above_zero']}); against the other shapes {t['ranking_of_a_shape_against_the_other_shapes_median']:.2f}")
            room = t['room_on_the_log_scale']
            a, b = room['best_fixed_pair_over_average_pair'], room['best_pair_of_the_shape_over_best_fixed_pair']
            print(f"   geometric means {', '.join(f'{k} {v[MEAN]:.3f}' for k, v in room['geometric_mean'].items())}; "
                  f"fixed over average {a['mean']-1:+.0%} [{a['low']-1:+.0%}, {a['high']-1:+.0%}]; shape's best over fixed {b['mean']-1:+.0%} [{b['low']-1:+.0%}, {b['high']-1:+.0%}]")
