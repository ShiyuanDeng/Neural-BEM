"""Schematic slide for activity 03: predict by the known turn, correct with our fit; beside the cold fit.

Uses the sealed TG-002 asymmetric outline (contrast 13.3 row) and the benchmark's centred start, turned
geometrically. The only numbers are area errors between outlines, plus one saved score quoted from
the 19 November default fit. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/03_test_tracking_a_turning_target_from_a_known_first_frame/plot_tracking_schematic.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from bem_inverse.continuation.geometry import FourierCurve, values  # noqa: E402
from bem_inverse.io import curve_record, read  # noqa: E402
from experiments.benchmark import campaign  # noqa: E402
from experiments.benchmark import scenes as S  # noqa: E402
from experiments.comparison import check_truth_band_starts as T  # noqa: E402
from experiments.comparison.report_truth_band_starts import (  # noqa: E402
    BLUE, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE)

HERE = Path(__file__).resolve().parent
OUTPUT = HERE/'figures/tracking_schematic.png'
SAVED_COLD = campaign.ROOT/'results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/asymmetric__c13.3.json'
AMBER, FAINT = '#eda100', '#b9b8b2'
TURNS = (5, 15)
SHOWN = 15                                        # the turn drawn in the loop


def mm(curve, count=1024):
    z = 50.*values(curve.coefficients, count)    # mm about the scene centre
    return np.r_[z, z[:1]]


def turned(curve, degrees, pivot):
    """The similarity rule for a pure turn: every coefficient times e^{i theta}, the constant term about the pivot."""
    turn = np.exp(1j*np.radians(degrees))
    coefficients = curve.coefficients*turn
    coefficients[curve.band] = pivot+turn*(curve.coefficients[curve.band]-pivot)
    return FourierCurve(coefficients)


def area_error(curve, truth):
    return T.area_score(curve_record(curve), T.curve_region(truth))


def main():
    truth0 = T.truth_curve('asymmetric')
    centroid = T.polygon(truth0).centroid
    pivot = complex(centroid.x, centroid.y)
    disc = S.start_fixture()
    frames = {d: turned(truth0, d, pivot) for d in TURNS}
    errors = {d: dict(as_is=area_error(truth0, frames[d]), turned=area_error(turned(truth0, d, pivot), frames[d]),
                      cold=area_error(disc, frames[d])) for d in TURNS}
    saved = read(SAVED_COLD)
    cold_error = float(saved['area_error'])

    shapes = [mm(c) for c in (truth0, disc, *frames.values())]
    every = np.concatenate(shapes)
    centre = (every.real.min()+every.real.max())/2+1j*(every.imag.min()+every.imag.max())/2
    half = .56*max(np.ptp(every.real), np.ptp(every.imag))

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)
    renderer = fig.canvas.get_renderer()

    def box(x, y_top, size):
        """An axes of side ``size`` inches, x from the left and its top y_top inches from the top."""
        ax = fig.add_axes([x/width, 1-(y_top+size)/height, size/width, size/height])
        ax.set_facecolor(SURFACE), ax.set_xticks([]), ax.set_yticks([])
        for side in ax.spines.values():
            side.set_color(SPINE)
        ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
        ax.set_aspect('equal')
        return ax

    def text(x, y_top, s, **kw):
        return fig.text(x/width, 1-y_top/height, s, **kw)

    def curve(ax, z, kind):
        style = dict(truth=dict(color=MUTED, lw=1.1, ls=(0, (3, 2)), zorder=3),
                     answer=dict(color=GREEN, lw=2.4, zorder=4),
                     start=dict(color=BLUE, lw=1.6, zorder=5),
                     before=dict(color=FAINT, lw=1.3, zorder=2))[kind]
        ax.plot(z.real, z.imag, solid_joinstyle='round', **style)

    def pin(ax):
        ax.plot(50*pivot.real, 50*pivot.imag, marker='+', ms=7, mew=1.3, color=AMBER, zorder=6)

    def arrow(x0, x1, y, curved=0.):
        fig.patches.append(FancyArrowPatch((x0/width, 1-y/height), (x1/width, 1-y/height), transform=fig.transFigure,
                                           arrowstyle='-|>,head_width=4,head_length=8', color=INK, lw=1.6,
                                           connectionstyle=f'arc3,rad={curved}'))

    # Title, detail and tag.
    left = .45
    text(left, .38, 'Tracking: turn the last answer by the known angle, then let our fit correct it', fontsize=19,
         fontweight='bold', color=INK, va='top')
    text(left, .86, 'Activity 03 schematic; its results follow. The TG-002 asymmetric outline (contrast 13.3) turns about its area centre; '
         'the acquisition stays fixed.', fontsize=10.5, color=MUTED, va='top')
    tag_w = 2.0
    fig.patches.append(FancyBboxPatch(((width-left-tag_w)/width, 1-1.24/height), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none',
                                      transform=fig.transFigure))
    text(width-left-tag_w/2, 1.08, 'SCHEMATIC · no fits', fontsize=9.5, fontweight='bold', color=INK, ha='center',
         va='center')

    size, step = 1.58, 3.12                        # loop panels and their spacing, inches
    xs = [left+k*step for k in range(3)]
    lanes = (1.6, 4.5)                            # heading baselines, inches from the top

    def lane(y, title, detail):
        t = text(left, y, title, fontsize=12.5, fontweight='bold', color=INK, va='baseline')
        text(t.get_window_extent(renderer).x1/fig.dpi+.14, y, detail, fontsize=10, color=MUTED, va='baseline')

    def panel_title(x, y_top, title, detail):
        text(x, y_top-.22, title, fontsize=9.5, fontweight='bold', color=INK, va='baseline')
        text(x, y_top-.05, detail, fontsize=8.5, color=MUTED, va='baseline')

    # Lane 1: tracking with the known turn.
    lane(lanes[0], 'Tracking from a known first frame', 'each new frame starts from the last answer')
    top = lanes[0]+.62
    ax = box(xs[0], top, size)
    curve(ax, mm(truth0), 'answer'), pin(ax)
    panel_title(xs[0], top, 'Frame n · answer', 'frame 0 is given')
    ax = box(xs[1], top, size)
    curve(ax, mm(truth0), 'before'), curve(ax, mm(frames[SHOWN]), 'truth'), curve(ax, mm(turned(truth0, SHOWN, pivot)), 'start')
    pin(ax)
    panel_title(xs[1], top, f'Frame n+1 · prediction', f'the answer turned {SHOWN}°')
    ax = box(xs[2], top, size)
    curve(ax, mm(frames[SHOWN]), 'truth')
    ax.text(.5, .5, '?', transform=ax.transAxes, ha='center', va='center', fontsize=30, color=FAINT, fontweight='bold')
    ax.text(.5, .05, 'measured in activity 03', transform=ax.transAxes, ha='center', fontsize=8, color=MUTED)
    panel_title(xs[2], top, 'Frame n+1 · answer', 'contrast recovered, not given')
    mid = top+size/2
    for k, (word, lines) in enumerate((('predict', 'turn by the known angle:\n'
                                         r'$c_k \to e^{i\theta}c_k$'+'\nevery Fourier coefficient,\nthe centre about the pivot'),
                                        ('correct', "our BEM fit on the\nnew frame's data alone,\n"
                                         '19 frequencies at once'))):
        x0, x1 = xs[k]+size+.12, xs[k+1]-.12
        arrow(x0, x1, mid)
        text((x0+x1)/2, mid-.12, word, fontsize=11, fontweight='bold', color=INK, ha='center', va='bottom')
        text((x0+x1)/2, mid+.1, lines, fontsize=8, color=MUTED, ha='center', va='top', linespacing=1.3)
    bottom = top+size
    arrow(xs[2]+size/2, xs[0]+size/2, bottom+.1, curved=-.05)
    text((xs[0]+xs[2]+size)/2, bottom+.42, 'the answer starts the next frame', fontsize=9, color=MUTED,
         ha='center', va='center', style='italic')

    # Lane 2: the cold fit.
    lane(lanes[1], 'Cold fit, the benchmark default', 'every frame starts again from the centred circle')
    top = lanes[1]+.62
    text(xs[0], top+.15, 'No memory of earlier frames.\nEach frame is fitted from the\nbenchmark\'s centred 65 mm\n'
         'circle with contrast unknown:\nband-1 warm-up at 0.25 GHz,\nladder, then the full catalog.',
         fontsize=9, color=MUTED, va='top', linespacing=1.4)
    ax = box(xs[1], top, size)
    curve(ax, mm(frames[SHOWN]), 'truth'), curve(ax, mm(disc), 'start')
    panel_title(xs[1], top, 'Frame n+1 · cold start', f'{100*errors[SHOWN]["cold"]:.0f}% area error at {SHOWN}°')
    ax = box(xs[2], top, size)
    curve(ax, mm(frames[SHOWN]), 'truth')
    ax.text(.5, .5, '?', transform=ax.transAxes, ha='center', va='center', fontsize=30, color=FAINT, fontweight='bold')
    ax.text(.5, .05, 'measured in activity 03', transform=ax.transAxes, ha='center', fontsize=8, color=MUTED)
    panel_title(xs[2], top, 'Frame n+1 · answer', 'the default fit, unchanged')
    x0, x1 = xs[1]+size+.12, xs[2]-.12
    arrow(x0, x1, top+size/2)
    text((x0+x1)/2, top+size/2-.12, 'fit', fontsize=11, fontweight='bold', color=INK, ha='center', va='bottom')
    text((x0+x1)/2, top+size/2+.1, f'at 0°, this case\nmissed: {100*cold_error:.0f}% area\nerror (saved fit,\n'
         '19 November)', fontsize=8.5, color=MUTED, ha='center', va='top', linespacing=1.3)

    # Right: how far each start is from the turned target.
    rx, small, sgap = 9.05, 1.2, .14
    text(rx, lanes[0], 'How close each start is', fontsize=12.5, fontweight='bold', color=INK,
         va='baseline')
    text(rx, lanes[0]+.24, 'Area error against the turned truth. Geometry only, no fit.', fontsize=10, color=MUTED,
         va='baseline')
    columns = (('as_is', 'last answer,\nnot turned'), ('turned', 'last answer,\nturned'), ('cold', 'cold:\ncentred circle'))
    first = lanes[0]+.95
    for c, (key, head) in enumerate(columns):
        text(rx+c*(small+sgap), first-.06, head, fontsize=9, fontweight='bold', color=INK, va='bottom', linespacing=1.15)
    for r, d in enumerate(TURNS):
        y = first+r*(small+.32)
        text(rx-.12, y+small/2, f'turned {d}°', fontsize=9.5, fontweight='bold', color=INK, ha='right', va='center',
             rotation=90)
        for c, (key, _) in enumerate(columns):
            ax = box(rx+c*(small+sgap), y, small)
            curve(ax, mm(frames[d]), 'truth')
            start = dict(as_is=truth0, turned=turned(truth0, d, pivot), cold=disc)[key]
            curve(ax, mm(start), 'start')
            ax.text(.05, .05, f'{100*errors[d][key]:.1f}%', transform=ax.transAxes, fontsize=9.5, fontweight='bold',
                    color=INK, zorder=8, bbox=dict(fc=SURFACE, ec='none', pad=1.5, alpha=.9))
    y = first+2*(small+.32)-.12
    text(rx, y, 'In the earlier start study, at contrast 13.3:\n'
         'every exact start held (15 of 15), and so did\nthree of three within 2.2%. Asymmetric missed\n'
         'from 9.7%. Here frame n is taken as exact,\nso the turned start is exact too.',
         fontsize=9, color=MUTED, va='top', linespacing=1.4)

    fig.legend(handles=[Line2D([], [], color=MUTED, lw=1.1, ls=(0, (3, 2)), label='truth at the new angle'),
                        Line2D([], [], color=BLUE, lw=1.6, label='start for the new frame'),
                        Line2D([], [], color=GREEN, lw=2.4, label='known answer'),
                        Line2D([], [], color=FAINT, lw=1.3, label='frame n, before the turn'),
                        Line2D([], [], color=AMBER, marker='+', ms=7, mew=1.3, lw=0, label='pivot: area centre')],
               loc='center left', ncol=5, frameon=False, fontsize=9.5, labelcolor=INK,
               bbox_to_anchor=(left/width-.008, 1-6.98/height), handlelength=2.2, columnspacing=1.6)
    text(left, 7.27, 'Outlines: the sealed TG-002 truth and the benchmark start, turned by geometry; same lab-frame '
         'limits in every panel. The cold 0° score is quoted from the saved default fit. No new solves or fits.',
         fontsize=8, color=MUTED, va='top')
    OUTPUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT)
    for d in TURNS:
        print(f'   {d:2d} deg: last answer not turned {errors[d]["as_is"]:.4f}, turned {errors[d]["turned"]:.4f}, '
              f'cold circle {errors[d]["cold"]:.4f}')
    print(f'   saved cold fit at 0 deg: {cold_error:.4f}, {saved["outcome"]}')


if __name__ == '__main__':
    main()
