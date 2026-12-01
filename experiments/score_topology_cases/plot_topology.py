"""Report figure of the made-up topology diagnostic, drawn from the frozen maps and saved scores. No solves.

One row per scene. The finalist's map is always one of its two constituents; the one it kept is framed.
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_score_topology_cases'
sys.path.insert(0, str(HERE))
import manufactured_scenes as M  # noqa: E402

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE = '#2a78d6', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
ROWS = (('solid', 'Solid control'), ('two_cylinders', 'Two cylinders'), ('cavity_centred', 'Centred cavity'),
        ('cavity_offset', 'Offset cavity'))
COLUMNS = (('clean', 'bounded_raw', 'Boundary fit, clean'), ('clean', 'april_clipped', 'April, clean'),
           ('noise05', 'bounded_raw', 'Boundary fit, 5% noise'), ('noise05', 'april_clipped', 'April, 5% noise'))


def verdict(row, scene):
    if row['mean_permittivity_in_true_material'] == 1.:
        return 'empty map'
    objects = f'objects {row["actual_found"]} of {row["actual_true_objects"]}'
    if row['actual_false']:
        objects += f', {row["actual_false"]} false'
    objects += f'; overlap {row["actual_iou"]:.2f}'
    holes = len(row['actual_false_holes'])
    if scene['cavity'] is None:
        return objects+'\n'+(f'{holes} false hole'+'s'*(holes > 1) if holes else 'no hole')
    return (f'{objects}\ncavity {"seen" if row["actual_cavity_true"] else "missed"}: '
            f'{row["mean_permittivity_in_cavity"]:.2f} inside, wall {row["mean_permittivity_in_wall"]:.2f}')


def draw(figure):
    summary = json.loads((RUN/'scores/summary.json').read_text())
    source = json.loads((RUN/'manufactured_source.json').read_text())
    freeze = json.loads((RUN/'freeze.json').read_text())
    files = {(e['condition'], e['case'], e['arm']): RUN/e['file'] for e in freeze['entries']}
    rows = {(r['condition'], r['scene'], r['arm']): r for r in summary['rows']}
    fig, axes = plt.subplots(len(ROWS), 5, figsize=(13.2, 12.2), facecolor=SURFACE)
    fig.subplots_adjust(left=.07, right=.985, top=.875, bottom=.125, hspace=.4, wspace=.12)
    for i, (name, title) in enumerate(ROWS):
        scene, case = M.SCENES[name], summary['case_of_scene'][name]
        truth = np.array(source['cases'][case]['relative_permittivity'])
        panels = [(truth, title, '', False)]
        for condition, arm, label in COLUMNS:
            with np.load(files[condition, case, arm], allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'], float)
            kept = rows[condition, name, 'finalist']['finalist_choice'] == arm
            panels.append((image, label if i == 0 else '', verdict(rows[condition, name, arm], scene), kept))
        for j, (image, head, note, kept) in enumerate(panels):
            ax = axes[i, j]
            shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=1.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.set_xticks([-1, 0, 1] if i == len(ROWS)-1 else [])
            ax.set_yticks([-1, 0, 1] if j == 0 else [])
            ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
            for side in ax.spines.values():
                side.set_color(BLUE if kept else SPINE)
                side.set_linewidth(2.6 if kept else .8)
            if j:                                           # the true outlines, for reading the maps
                for d in scene['discs']+([scene['cavity']] if scene['cavity'] else []):
                    ax.add_patch(Circle(d['centre'], d['radius'], fill=False, ec=ORANGE, lw=1., ls=(0, (4, 3))))
            if head:
                ax.set_title(head, loc='left', fontsize=10, fontweight='bold', color=INK, pad=31 if j else 8)
            if j:
                ax.text(0, 1.03, note, transform=ax.transAxes, fontsize=8.2, color=MUTED, va='bottom', linespacing=1.25)
                if kept:
                    ax.text(.97, .04, 'finalist', transform=ax.transAxes, fontsize=8.5, color=SURFACE, ha='right', va='bottom',
                            bbox=dict(boxstyle='round,pad=.25', fc=BLUE, ec='none'))
    bar = fig.colorbar(shown, cax=fig.add_axes([.07, .078, .915, .011]), orientation='horizontal')
    bar.set_label('Relative permittivity, one scale for all maps', color=MUTED, fontsize=9)
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.07, .972, 'The locked finalist on four made-up scenes', fontsize=13, fontweight='bold', color=INK)
    fig.text(.07, .95, 'Left: the truth. Blue frame: the map the finalist kept. Orange dashes: the true outlines. '
             'Counts read a map at contrast 0.15, half the true material contrast.', fontsize=9, color=MUTED)
    fig.text(.07, .014, 'Made-up scenes with one material value (1.30) on the SingleTX-EISP grid: one transmitter at (3, 0) m, 32 receivers, 0.4 GHz. '
             f'Maps frozen at {summary["freeze_commit"][:9]} before the truth was opened.\nOne run each. Not held-out evidence and not a rate. '
             'Drawn from saved outputs; no new solves.', fontsize=8, color=MUTED, linespacing=1.4)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=150, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
