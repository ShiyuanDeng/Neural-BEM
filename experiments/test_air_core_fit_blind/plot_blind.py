"""Report figure of activity 29, after unsealing: per scene, clean rows, ring and filled copy: truth, the air-core selection, the
two-fit selection and the learned map, each marked at its locked reading. The air-core false holes are framed; the two noisy ones
get their own rows at the end. Two image files of ten scenes each. No solves."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind'
SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
METHODS = (('air_core', 'Air-core fit'), ('two_fit', 'Two-fit rule'), ('learned', 'Learned network'))


def image(path, expected=None):
    if expected is not None and hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
        raise SystemExit(f'{path}: not the map the call signed.')
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z['relative_permittivity'], float)


def panels(case, kind, truth, lock, table, calls):
    out = [(truth['truth'] if kind == 'ring' else truth['control'], None, None, False)]
    for method, _ in METHODS:
        level, size = lock[method].split('/')
        r = table[method, level, size, case]
        if method == 'learned':
            shown, words = image(RUN/'maps/learned'/f'{case}.npz'), ''
        else:
            call = calls[method][case]
            nested = RUN/'air_core/cases'/case if method == 'air_core' else RUN/'cases/original'/case/'outer_plus_nested'
            folder = nested if call['selected_topology'] == 'outer_plus_nested' else RUN/'cases/original'/case/'outer_only'
            shown, words = image(folder/'prediction.npz', call['selected_map_sha256']), ('cavity · ' if call['cavity'] else 'no cavity · ')
        if kind == 'ring':
            good = r['ring_found'] == 'True'
            words += f'found · overlap {float(r["hole_iou"]):.2f}' if good else 'missed'
        else:
            good = r['copy_hole'] == 'False'
            words += 'kept solid' if good else 'hole'
        out.append((shown, words, GOOD if good else BAD, method == 'air_core' and kind == 'copy' and not good))
    return out


def draw_rows(path, rows, truths, x, y, lock, table, calls, title, subtitle):
    height = 1.95*len(rows)+1.75
    fig, axes = plt.subplots(len(rows), 9, figsize=(15.6, height), facecolor=SURFACE, gridspec_kw=dict(width_ratios=[1, 1, 1, 1, .12, 1, 1, 1, 1]))
    axes = np.atleast_2d(axes)
    fig.subplots_adjust(left=.015, right=.995, top=1-1.45/height, bottom=.75/height, hspace=.45, wspace=.05)
    for i, (label, pair) in enumerate(rows):
        axes[i, 4].axis('off')
        for block, (kind, case) in zip((0, 5), pair):
            if case is None:
                for j in range(4):
                    axes[i, block+j].axis('off')
                continue
            truth = truths[label[0]]
            for j, (shown, text, colour, false_hole) in enumerate(panels(case, kind, truth, lock, table, calls)):
                ax = axes[i, block+j]
                shown_image = ax.imshow(shown, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
                ax.contour(x, y, truth['air'].astype(float), levels=[.5], colors=ORANGE, linewidths=.8, linestyles='--')
                ax.set_xticks([])
                ax.set_yticks([])
                for side in ax.spines.values():
                    side.set_color(ORANGE if false_hole else SPINE)
                    side.set_linewidth(3. if false_hole else .8)
                if text is None:
                    text, colour = f'scene {label[0]}' + ('' if kind == 'ring' else ', filled copy') + label[1], INK
                elif false_hole:
                    text += ' · false hole'
                ax.text(0, -.03, text, transform=ax.transAxes, fontsize=7.4, color=colour, va='top', fontweight='normal' if colour == INK else 'bold')
    heads = ['Ring, truth', *[n for _, n in METHODS], '', 'Filled copy, truth', *[n for _, n in METHODS]]
    for column, head in enumerate(heads):
        if head and axes[0, column].axison:
            axes[0, column].set_title(head, loc='left', fontsize=9.2, fontweight='bold', color=INK, pad=6)
    bar = fig.colorbar(shown_image, cax=fig.add_axes([.015, .42/height, .98, .09/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.015, 1-.42/height, title, fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.015, 1-.72/height, subtitle, fontsize=8.4, color=MUTED)
    fig.text(.015, 1-.95/height, "Marked at each method's locked reading: truth level for ours, ring-sized copy holes only for the learned network. "
             "Orange frame: an air-core false hole. Dashes: the ring's air region, filled in the copy. Relative permittivity, one scale.",
             fontsize=8.0, color=MUTED)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=105, facecolor=SURFACE)
    plt.close(fig)


def draw(folder):
    lock = json.loads((RUN/'method_lock.json').read_text())['primary_reading']
    summary = json.loads((RUN/'scores/summary.json').read_text())
    with (RUN/'scores/per_observation.csv').open() as handle:
        table = {(r['method'], r['reading'], r['size'], r['case']): r for r in csv.DictReader(handle)}
    calls = dict(air_core={c: v['primary'] for c, v in json.loads((RUN/'calls_air_core.json').read_text())['calls'].items()},
                 two_fit={c: v['primary'] for c, v in json.loads((RUN/'calls_original.json').read_text())['calls'].items()})
    observations = json.loads((RUN/'cohort_source.json').read_text())['observations']
    case = {(o['scene'], o['object'], o['noise_level']): c for c, o in observations.items()}
    scenes = sorted({o['scene'] for o in observations.values()})
    truths, grid_x, grid_y = S.truth_of(scenes)
    x, y = S.axes(grid_x, grid_y)
    holes = sorted((r['scene'], r['noise_level']) for k, r in table.items()
                   if k[0] == 'air_core' and k[1] == 'truth_level' and r['object'] == 'copy' and r['copy_hole'] == 'True')
    noisy = [int(s) for s, level in holes if float(level) > 0]
    a, t, l = summary['air_core'], summary['comparators']['two_fit'], summary['comparators']['learned']
    words = (f'Scenes succeeding of 40: air-core {a["scenes_succeeding_of_40"]}, two-fit {t["scenes_succeeding_of_40"]}, '
             f'learned {l["scenes_succeeding_of_40"]}, BIM {summary["comparators"]["bim"]["scenes_succeeding_of_40"]}. '
             f'Verdict: {summary["verdicts"]["external"]["text"]}. Air-core false holes: {a["copy_holes_of_40"]} of 40 copy rows.')
    half = len(scenes)//2
    for part, chosen in ((1, scenes[:half]), (2, scenes[half:])):
        rows = [((s, ''), (('ring', case[s, 'ring', 0.]), ('copy', case[s, 'copy', 0.]))) for s in chosen]
        if part == 2:
            rows += [((s, ', 5% noise'), (('ring', None), ('copy', case[s, 'copy', .05]))) for s in noisy]
        title = f'Blind test on 20 fresh zeros, clean rows, part {part} of 2' + (': with the two noisy false-hole copies at the end' if part == 2 else '')
        draw_rows(folder/f'blind_test_{part}.png', rows, truths, x, y, lock, table, calls, title, words)
    print('false holes', holes, '->', [str(folder/f'blind_test_{p}.png') for p in (1, 2)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, required=True)
    draw(parser.parse_args().folder)
