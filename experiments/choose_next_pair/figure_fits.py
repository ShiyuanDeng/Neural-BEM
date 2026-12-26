"""The three kinds of doubt met in round 0, drawn from saved fits (no new solves). Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.figure_fits <run folder> <figure folder>

Panels: a mirror twin (pairs that share a mirror line), one wide valley (two close pairs, five frequencies), separate
rivals (six close pairs at 1.2 GHz only). Every drawn state passes the 95% line of its data. Reads the truth to draw it.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from . import poorer as P
from . import round0 as R
from . import scene as S
from . import valley as V

SURFACE, INK, MUTED, SPINE, AMBER = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eda100'
ANSWER, OTHER = '#2a78d6', '#eb6834'              # the fit's answer; other states that fit the same data
WINDOW = 0.15                                     # half width of a panel, metres


def closed(state):
    z = np.asarray(state.points(240))
    z = z[:, 0]+1j*z[:, 1] if z.ndim == 2 else z
    return np.r_[z, z[:1]]


def outline(ax, state, colour, dashed=False, width=2.):
    z = closed(state)
    ax.plot(z.real, z.imag, color=colour, lw=width, ls=(0, (4, 3)) if dashed else '-', solid_capstyle='round', zorder=2 if dashed else 3)


def panel(ax, title, detail, note, pairs, centre, half, corner):
    """One window of the scene around ``centre`` with the whole ring in a small frame at ``corner``."""
    ax.set_facecolor(SURFACE)
    ax.set_xlim(centre[0]-half, centre[0]+half), ax.set_ylim(centre[1]-half, centre[1]+half), ax.set_aspect('equal')
    ax.locator_params(nbins=4)
    ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
    for side in ax.spines.values():
        side.set_color(SPINE)
    ax.set_xlabel('metres', color=MUTED, fontsize=8)
    ax.set_title(title, loc='left', color=INK, fontsize=12, fontweight='bold', pad=36)
    ax.text(0, 1.025, detail, transform=ax.transAxes, color=MUTED, fontsize=8.5, va='bottom', linespacing=1.3)
    ax.text(0, -0.17, note, transform=ax.transAxes, color=MUTED, fontsize=8.5, va='top', linespacing=1.3)
    inset = ax.inset_axes([0.72 if 'right' in corner else 0.01, 0.72 if 'upper' in corner else 0.01, 0.27, 0.27])
    inset.set_facecolor(SURFACE), inset.set_aspect('equal'), inset.set_xticks([]), inset.set_yticks([]), inset.set_zorder(5)
    for side in inset.spines.values():
        side.set_color(SPINE)
    t = np.linspace(0, 2*np.pi, 200)
    inset.plot(S.RING_RADIUS*np.cos(t), S.RING_RADIUS*np.sin(t), color=SPINE, lw=1)
    for pair in pairs:
        xy = S.positions(np.array(pair))
        inset.plot(xy[:, 0], xy[:, 1], color=INK, lw=1, marker='o', ms=3)
    x, y = centre
    inset.plot([x-half, x+half, x+half, x-half, x-half], [y-half, y-half, y+half, y+half, y-half], color=AMBER, lw=1)
    inset.set_xlim(-0.36, 0.36), inset.set_ylim(-0.36, 0.36)


def label(ax, state, text, offset):
    z = closed(state).mean()
    ax.annotate(text, (z.real, z.imag), xytext=(z.real+offset[0], z.imag+offset[1]), color=INK, fontsize=8.5, ha='center', va='center',
                arrowprops=dict(arrowstyle='-', color=SPINE, lw=0.8, shrinkA=2, shrinkB=2))


def main(run, figures):
    read = lambda pattern: [row for path in sorted(run.glob(pattern)) for row in json.loads(path.read_text())]
    figure, axes = plt.subplots(1, 3, figsize=(13.2, 6.1), facecolor=SURFACE)
    # a mirror twin
    twin_pairs, truth = R.LAYOUTS['two_wide'], S.draw_truth(0)
    angle = V.mirror_angle(np.array(twin_pairs))
    twin = V.mirrored(truth, angle)
    panel(axes[0], 'A mirror twin', 'pairs (0,18),(36,54) share a mirror line:\nthe mirrored body gives the same data',
          'shape 0: the twin fits the clean data to 6e-15.\nSame area, another place. Two answers in 84 of 96\nshapes with such layouts.', twin_pairs, (0.055, 0.055), 0.085, 'upper right')
    axes[0].plot([-np.cos(angle), np.cos(angle)], [-np.sin(angle), np.sin(angle)], color=SPINE, lw=1, zorder=1)
    outline(axes[0], truth, MUTED, dashed=True), outline(axes[0], twin, OTHER)
    label(axes[0], truth, 'truth', (-0.045, 0.045)), label(axes[0], twin, 'its mirror twin', (0.04, -0.05))
    axes[0].text(-0.022, -0.016, 'mirror line', color=MUTED, fontsize=8, rotation=np.degrees(angle), rotation_mode='anchor')
    # one wide valley
    rows = [row for row in read('poorer_main_5_[0-9]*.json') if row['valley'] is not None and row['final']['passes']]
    row = min(rows, key=lambda row: abs(row['valley']['image']-0.66)+10*(row['seed'] > 15))
    truth, final, ends = S.draw_truth(row['seed']), S.state(np.array(row['final']['q'])), [S.state(np.array(q)) for q in row['valley']['ends']]
    centre = closed(final).mean()
    panel(axes[1], 'One wide valley', 'pairs (0,2),(24,26), five frequencies:\nthe answer and both ends of its valley fit',
          f"shape {row['seed']}: the ends are {row['valley']['image']:.2f} apart in image distance:\n"
          f"area ratio {row['valley']['area_ratio']:.2f}, permittivity {ends[0].permittivity:.1f} and {ends[1].permittivity:.1f}\n"
          f"(answer {final.permittivity:.1f}, truth {truth.permittivity:.1f}). No second minimum in 64 shapes.",
          P.LAYOUTS['main'], (centre.real, centre.imag), 0.07, 'upper right')
    outline(axes[1], truth, MUTED, dashed=True), outline(axes[1], final, ANSWER)
    for end in ends:
        outline(axes[1], end, OTHER, width=1.6)
    # separate rivals
    row = {row['seed']: row for row in read('poorer_close6_f4_[0-9]*.json')}[15]
    truth, final = S.draw_truth(15), S.state(np.array(row['final']['q']))
    panel(axes[2], 'Separate rivals', 'six close pairs, 1.2 GHz only:\nseparate minima fit; one is near the truth',
          f"shape 15: the lowest misfit belongs to a body\n{final.area/truth.area:.0f} times too large. Separate rivals in 14 of 32\nshapes here.", P.LAYOUTS['close6'], (0., 0.), 0.2, 'upper right')
    outline(axes[2], truth, MUTED, dashed=True), outline(axes[2], final, ANSWER)
    for other in row['others']:
        outline(axes[2], S.state(np.array(other['q'])), OTHER, width=1.6)
    handles = [plt.Line2D([], [], color=MUTED, lw=2, ls=(0, (4, 3)), label='truth'), plt.Line2D([], [], color=ANSWER, lw=2, label="the fit's answer (lowest misfit that passes)"),
               plt.Line2D([], [], color=OTHER, lw=2, label='other states that fit the same data')]
    figure.legend(handles=handles, loc='lower center', ncol=3, frameon=False, fontsize=9, labelcolor=INK, bbox_to_anchor=(0.5, 0.04))
    figure.text(0.5, 0.012, 'Development shapes; noise 5% of a typical echo; every drawn state passes the 95% line of its data. Saved fits of round 0, no new solves. '
                'Small frame: the ring, the opened pairs and the window shown.', color=MUTED, fontsize=8, ha='center')
    figure.subplots_adjust(left=0.045, right=0.99, top=0.85, bottom=0.3, wspace=0.16)
    figures.mkdir(parents=True, exist_ok=True)
    figure.savefig(figures/'fits_three_kinds_of_doubt.png', dpi=160, facecolor=SURFACE)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
