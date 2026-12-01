"""Report figures of activity 32, after unsealing. No solves.

zeros_copy_holes.png         every zero copy row where the network alone or the checked network (held-out arm) has a ring-sized hole
transfer_copy_holes.png      a sample of six and nine copy rows: added holes on nines, a few on sixes, and some removed
transfer_scene_scores.png    all 44 transfer scene scores, by digit
Each copy row: the truth of the copy with the ring's air outline, the network map on the measured inputs, the network map on the
held-out inputs with the holes the check tested, and the selected map with the call, gain and margins. Primary reading.
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_checked_network_blind.recount import RESULTS, STRATA, yes  # noqa: E402
from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402
from experiments.verify_learned_holes import verify as V  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])


def load(stratum):
    run = RESULTS/STRATA[stratum]
    with (run/'scores/per_observation.csv').open() as handle:
        by = {(r['method'], r['reading'], r['case']): r for r in csv.DictReader(handle)}
    calls = json.loads((run/'verifier/calls.json').read_text())['calls']
    observations = json.loads((run/'cohort_source.json').read_text())['observations']
    return run, by, calls, observations


def image(path, key='relative_permittivity'):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z[key], float)


def copy_rows(path, stratum, cases, title, subtitle):
    run, by, calls, observations = load(stratum)
    truths, grid_x, grid_y = S.truth_of(sorted({observations[c]['scene'] for c in cases}))
    x, y = S.axes(grid_x, grid_y)
    half = (len(cases)+1)//2
    height = 2.05*half+1.8
    fig, axes = plt.subplots(half, 9, figsize=(15.6, height), facecolor=SURFACE, gridspec_kw=dict(width_ratios=[1, 1, 1, 1, .1, 1, 1, 1, 1]))
    axes = np.atleast_2d(axes)
    fig.subplots_adjust(left=.012, right=.99, top=1-1.5/height, bottom=.85/height, hspace=.62, wspace=.08)
    for row in axes:
        row[4].axis('off')
    for n, case in enumerate(cases):
        i, block = n % half, 5*(n//half)
        o = observations[case]
        t = truths[o['scene']]
        net, checked = by['network', 'primary', case], by['checked_held_out', 'primary', case]
        call = calls[f'held_out/fresh/{case}']
        held = image(run/'verifier/maps_held_out/fresh'/f'{case}.npz')
        holes, _ = V.proposal(held)
        tested = np.any(holes, axis=0) if holes else None
        detail = (f'gain {call["gain"]:+.3f}\nmargins {call["margins"]["absolute_gain"]:+.3f}, {call["margins"]["relative_gain"]:+.3f}'
                  if 'gain' in call else 'no hole at its own half-peak')
        hole_after = yes(checked['copy_hole'])
        panels = [(t['control'], None, f'scene {o["scene"]}, digit {net["digit"]}, {"5% noise" if o["noise_level"] > 0 else "clean"}', INK),
                  (image(run/'maps/learned'/f'{case}.npz'), None, 'network alone: ' + ('ring-sized hole' if yes(net['copy_hole']) else 'kept solid'),
                   BAD if yes(net['copy_hole']) else GOOD),
                  (held, tested, f'held-out input: {len(holes)} hole{"s" if len(holes) != 1 else ""} tested', INK),
                  (image(run/'verifier/selected/held_out/fresh'/f'{case}.npz'), None,
                   f'{"cavity" if call.get("cavity") else "no cavity"} · {"hole" if hole_after else "kept solid"}\n{detail}', BAD if hole_after else GOOD)]
        for j, (shown, mask, text, colour) in enumerate(panels):
            ax = axes[i, block+j]
            bar_image = ax.imshow(shown, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, t['air'].astype(float), levels=[.5], colors=ORANGE, linewidths=.8, linestyles='--')
            if mask is not None and mask.any():
                ax.contour(x, y, mask.astype(float), levels=[.5], colors=GOOD, linewidths=1.1)
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.text(0, -.03, text, transform=ax.transAxes, fontsize=7, color=colour, va='top', linespacing=1.15,
                    fontweight='normal' if colour == INK else 'bold')
    for n in range(len(cases), 2*half):                    # an odd count leaves one empty slot
        for j in range(4):
            axes[n % half, 5*(n//half)+j].axis('off')
    heads = ['Copy, truth', 'Network, measured', 'Network, held-out', 'After the check']
    for block in (0, 5):
        for j, head in enumerate(heads):
            if axes[0, block+j].axison:
                axes[0, block+j].set_title(head, loc='left', fontsize=8.8, fontweight='bold', color=INK, pad=6)
    bar = fig.colorbar(bar_image, cax=fig.add_axes([.012, .38/height, .978, .09/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.012, 1-.42/height, title, fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.012, 1-.72/height, subtitle, fontsize=8.2, color=MUTED)
    fig.text(.012, 1-.96/height, "Primary reading: a ring-sized hole at the truth's wall level; a cavity call always counts as a hole in a copy. Green line: the holes "
             "the check tested. Dashes: the ring's air region, filled in the copy. Margins: absolute and relative gain over the frozen thresholds.",
             fontsize=7.8, color=MUTED)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=105, facecolor=SURFACE)
    plt.close(fig)


def scene_scores(path):
    summary = json.loads((RESULTS/STRATA['transfer']/'scores/summary.json').read_text())
    scores = summary['primary']['scene_scores']
    _, by, _, observations = load('transfer')
    digit = {o['scene']: by['network', 'primary', c]['digit'] for c, o in observations.items()}
    fig, axes = plt.subplots(2, 1, figsize=(12.8, 7.6), facecolor=SURFACE, gridspec_kw=dict(height_ratios=[1, 1.4]))
    fig.subplots_adjust(left=.07, right=.98, top=.82, bottom=.1, hspace=.6)
    for ax, d in zip(axes, ('6', '9')):
        mine = sorted((int(s), v) for s, v in scores.items() if digit[int(s)] == d)
        xs = np.arange(len(mine))
        values = [v for _, v in mine]
        ax.set_facecolor(SURFACE)
        ax.bar(xs, values, width=.7, color=[GOOD if v > 0 else BAD if v < 0 else SPINE for v in values])
        ax.axhline(0, color=MUTED, lw=.8)
        ax.set_xticks(xs, [str(s) for s, _ in mine], rotation=90, fontsize=7.2, color=MUTED)
        ax.set_yticks([-2, -1, 0, 1, 2])
        ax.set_ylim(-2.4, 2.4)
        ax.tick_params(axis='y', labelsize=8, colors=MUTED)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        for side in ('left', 'bottom'):
            ax.spines[side].set_color(SPINE)
        ax.grid(True, axis='y', color=SPINE, lw=.5, alpha=.6)
        ax.set_axisbelow(True)
        a = summary['by_digit'][d]['against_network']
        ax.set_title(f'{"Sixes" if d == "6" else "Nines"}: {len(mine)} scenes, sum {a["sum_of_scores"]:+d}, removed {len(a["copy_holes_removed"])}, '
                     f'added {len(a["copy_holes_added"])}, exact test {a["exact_two_sided_sign_flip_p"]:.3f}', loc='left', fontsize=9.5, color=INK, fontweight='bold')
    p = summary['primary']
    fig.text(.07, .94, 'Transfer stratum: scene scores of the checked network against the network alone', fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.07, .895, 'Score per scene: copy rows (clean and noisy) with a hole for the network alone, minus those with a hole after the check.',
             fontsize=8.2, color=MUTED)
    fig.text(.07, .87, f'All 44: sum {p["sum_of_scores"]:+d}, exact test {p["exact_two_sided_sign_flip_p"]:.3f}, verdict row {p["verdict_row"]}. '
             'Green: holes removed; orange: holes added.', fontsize=8.2, color=MUTED)
    fig.text(.07, .02, 'Scene number on the axis. Primary reading, held-out arm. Sixes and nines are reported apart; the strata are never pooled.', fontsize=7.8, color=MUTED)
    fig.savefig(path, dpi=110, facecolor=SURFACE)
    plt.close(fig)


def draw(folder):
    run, by, calls, observations = load('zeros')
    zeros = sorted((c for c, o in observations.items() if o['object'] == 'copy'
                    and (yes(by['network', 'primary', c]['copy_hole']) or yes(by['checked_held_out', 'primary', c]['copy_hole']))),
                   key=lambda c: (observations[c]['scene'], observations[c]['noise_level']))
    copy_rows(folder/'zeros_copy_holes.png', 'zeros', zeros, f'Zeros: every copy row with a ring-sized hole, network alone or checked ({len(zeros)} rows)',
              'The check removed 15 of the network\'s 17 copy holes and added 2 (scene 750). Held-out arm.')
    diagnosis = json.loads((RESULTS/STRATA['transfer']/'scores/transfer_diagnosis.json').read_text())['strata']['transfer']['rows']
    added9 = sorted((r for r in diagnosis if r['change'] == 'added' and r['digit'] == '9'), key=lambda r: r['gain'])
    sample = [r['case'] for r in added9[::2]]                                    # every other added nine, from the smallest gain up
    sample += [r['case'] for r in diagnosis if r['change'] == 'added' and r['digit'] == '6'][:2]
    sample += [r['case'] for r in diagnosis if r['change'] == 'removed' and r['digit'] == '9'][:3]
    _, _, _, transfer = load('transfer')
    sample = sorted(sample, key=lambda c: (transfer[c]['scene'], transfer[c]['noise_level']))
    copy_rows(folder/'transfer_copy_holes.png', 'transfer', sample, f'Sixes and nines: a sample of {len(sample)} copy rows the check changed',
              'Nine added holes on nines (every other one, by gain), two added on sixes, three removed on nines. In all 23 added rows the check called a '
              'cavity on a hole below ring size at the truth level.')
    scene_scores(folder/'transfer_scene_scores.png')
    print('zeros rows', len(zeros), '| transfer sample', len(sample))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, required=True)
    draw(parser.parse_args().folder)
