"""Report figure of activity 31: on the activity 29 rows, the clean copies where the network alone shows a ring-sized hole and
what the check did with each in both arms, and the rings the check refused. No solves."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402
from experiments.verify_learned_holes import verify as V  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
COHORT = 'open29'


def draw(figure):
    with (V.RUN/'scores/per_observation.csv').open() as handle:
        index = {(r['cohort'], r['arm'], r['method'], r['size'], r['case']): r for r in csv.DictReader(handle)}
    calls = json.loads((V.RUN/'calls.json').read_text())['calls']
    observations = json.loads((V.COHORTS[COHORT]['source']/'cohort_source.json').read_text())['observations']
    copies = sorted({(o['scene'], case) for case, o in observations.items() if o['object'] == 'copy' and o['noise_level'] == 0.
                     and any(index[COHORT, arm, 'network_alone', 'ring_sized', case]['copy_hole'] == 'True' for arm in V.ARMS)})
    refused = sorted({(o['scene'], case, arm) for case, o in observations.items() for arm in V.ARMS if o['object'] == 'ring'
                      and index[COHORT, arm, 'network_alone', 'ring_sized', case]['ring_found'] == 'True'
                      and index[COHORT, arm, 'checked', 'ring_sized', case]['ring_found'] == 'False'})
    rows = [(scene, case, 'copy') for scene, case in copies]+[(scene, case, 'ring') for scene, case in sorted({(s, c) for s, c, _ in refused})]
    S.SOURCE = V.COHORTS[COHORT]['source']
    truths, grid_x, grid_y = S.truth_of(sorted({r[0] for r in rows}))
    x, y = S.axes(grid_x, grid_y)
    height = 2.05*len(rows)+1.8
    fig, axes = plt.subplots(len(rows), 5, figsize=(12.8, height), facecolor=SURFACE)
    axes = np.atleast_2d(axes)
    fig.subplots_adjust(left=.015, right=.93, top=1-1.5/height, bottom=1.05/height, hspace=.62, wspace=.3)
    for i, (scene, case, kind) in enumerate(rows):
        o, t = observations[case], truths[scene]
        noise = '' if o['noise_level'] == 0. else ', 5% noise'
        panels = [(t['control'] if kind == 'copy' else t['truth'], None, f'scene {scene}, {"filled copy" if kind == "copy" else "ring"}{noise}', INK)]
        for arm in V.ARMS:
            with np.load(V.RUN/'selected'/arm/COHORT/f'{case}.npz', allow_pickle=False) as z:
                network, chosen = np.asarray(z['network_map'], float), np.asarray(z['relative_permittivity'], float)
            holes, _ = V.proposal(network)
            mask = np.any(holes, axis=0) if holes else np.zeros_like(network, bool)
            alone = index[COHORT, arm, 'network_alone', 'ring_sized', case]
            checked = index[COHORT, arm, 'checked', 'ring_sized', case]
            call = calls[f'{arm}/{COHORT}/{case}']
            if kind == 'copy':
                alone_text, alone_ok = ('ring-sized hole' if alone['copy_hole'] == 'True' else 'kept solid'), alone['copy_hole'] == 'False'
                checked_ok = checked['copy_hole'] == 'False'
                outcome = 'kept solid' if checked_ok else 'hole'
            else:
                alone_text, alone_ok = ('ring found' if alone['ring_found'] == 'True' else 'ring missed'), alone['ring_found'] == 'True'
                checked_ok = checked['ring_found'] == 'True'
                outcome = 'found' if checked_ok else 'missed'
            if 'gain' in call:
                m = call['margins']
                detail = f'gain {call["gain"]:+.3f} · margins {m["absolute_gain"]:+.3f}, {m["relative_gain"]:+.3f}'
            else:
                detail = 'no hole at its own half-peak'
            panels.append((network, mask, f'network: {alone_text}', GOOD if alone_ok else BAD))
            panels.append((chosen, None, f'{"cavity" if call["cavity"] else "no cavity"} · {outcome}\n{detail}', GOOD if checked_ok else BAD))
        for j, (shown, mask, text, colour) in enumerate(panels):
            ax = axes[i, j]
            image = ax.imshow(shown, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, t['air'].astype(float), levels=[.5], colors=ORANGE, linewidths=.8, linestyles='--')
            if mask is not None and mask.any():
                ax.contour(x, y, mask.astype(float), levels=[.5], colors=GOOD, linewidths=1.1)
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.text(0, -.03, text, transform=ax.transAxes, fontsize=7.3, color=colour, va='top', linespacing=1.2,
                    fontweight='normal' if colour == INK else 'bold')
    heads = {0: 'Truth', 1: 'Replay: network map', 2: 'Replay: after the check', 3: 'Held-out: network map', 4: 'Held-out: after the check'}
    for column, head in heads.items():
        axes[0, column].set_title(head, loc='left', fontsize=9, fontweight='bold', color=INK, pad=6)
    bar = fig.colorbar(image, cax=fig.add_axes([.015, .38/height, .93, .09/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.015, 1-.42/height, 'The learned model proposes, the measured row checks: activity 29 rows', fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.015, 1-.74/height, 'Rows: every clean filled copy where the network alone shows a ring-sized hole, then every ring the check refused. '
             'Green line: the holes the check tested. Margins: absolute and relative gain over the frozen thresholds.', fontsize=8.2, color=MUTED)
    fig.text(.015, 1-.98/height, 'Primary reading (ring-sized copy holes), truth level. The replay arm is not held out: the network saw every receiver the check uses. '
             'Dashes: the true air region. Open rows.', fontsize=8.0, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=110, facecolor=SURFACE)
    plt.close(fig)
    print('rows', rows, 'refused', refused)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
