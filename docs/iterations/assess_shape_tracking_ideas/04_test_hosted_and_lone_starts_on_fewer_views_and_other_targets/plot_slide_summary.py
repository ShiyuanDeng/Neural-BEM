"""One 16:9 summary slide of activity 04 across the three measured targets, with a Part A strip.

Reads the run's summary.json (the chosen scenes, their misfits and image errors, Part A means), the chosen
scenes' saved maps and records, and activity 37's saved single-view maps. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plot_slide_summary.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

from experiments.join_measured_views import candidates as C  # noqa: E402
from experiments.join_measured_views import report as P  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets import truth as T  # noqa: E402

HERE = Path(__file__).resolve().parent
RUN = J.OUT/'2026-12-20_test_start_topologies'
OUTPUT = HERE/'figures/slide_three_targets.png'
SURFACE, INK, MUTED, SPINE = P.SURFACE, P.INK, P.MUTED, P.SPINE
BLUE, GREEN, ORANGE, AMBER = P.BLUE, P.GREEN, P.ORANGE, '#eda100'
CMAP = LinearSegmentedColormap.from_list('permittivity', [SURFACE, '#9cc3ee', BLUE, '#123a6b'])   # as joined_views.png
TARGETS = (('FoamDielInt', 'rod inside\nthe foam', 8), ('FoamDielExt', 'rod outside,\ntouching the foam', 8),
           ('FoamTwinDiel', 'one rod inside,\none touching', 18))
LABELS = dict(   # from reviewer-claude's review of activity 04 (b83944c90)
    FoamDielInt='choice known before the run (chosen after seeing this target)',
    FoamTwinDiel='the 5% guard decided the choice (the lowest misfit alone: a three-wall scene at {lowest:.2f})')
EIGHT_VIEW_HOST = 'rod_in_host'                        # activity 02's eight-view host arm, for the Part A strip


def main():
    summary = json.loads((RUN/'summary.json').read_text())
    eight = json.loads((J.OUT/'2026-12-20_join_measured_views/summary.json').read_text())['arms'][EIGHT_VIEW_HOST]
    x, y = R.grid_axes()
    extent = 1e3*np.array([x[0]-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2, y[-1]+(y[1]-y[0])/2, y[0]-(y[1]-y[0])/2])

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), 'Joined views with a chosen start help on the nested target; the misfit itself flags the other two',
             fontsize=16.5, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, .74), 'Three measured Fresnel targets, 5 GHz. Our fit on all views at once, its start chosen by the lowest '
             'misfit, without the truth.', fontsize=10.5, color=MUTED, va='top')
    fig.text(*at(.45, .95), 'The rule is tested on two targets: FoamDielExt (fails) and FoamTwinDiel (passes through the guard).',
             fontsize=10.5, color=INK, va='top')
    tag_w = 2.95
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.41), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none', transform=fig.transFigure))
    fig.text(*at(width-.45-tag_w/2, 1.25), 'DEVELOPMENT ROWS · under review', fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    size, gap, map_x = 1.5, .14, 2.0
    xs = [map_x+k*(size+gap) for k in range(3)]
    bars_x, bars_w = 7.85, 2.15
    fit_x, fit_w = 10.45, 2.43
    tops = (1.72, 3.42, 5.12)
    heads = (('Truth', xs[0]), ('One view alone', xs[1]), ('All views, chosen', xs[2]),
             ('Image error (needs the truth)', bars_x-.55), ('Misfit on all rows (no truth)', fit_x))
    for text, x0 in heads:
        fig.text(*at(x0, tops[0]-.12), text, fontsize=10.5, fontweight='bold', color=INK, va='baseline')

    for r, (target, kind, views) in enumerate(TARGETS):
        top = tops[r]
        reading = summary['part_b'][target]
        chosen = reading['chosen']
        folder = J.OUT/chosen['fit_folder']
        scene = json.loads((folder/'record.json').read_text())['scene']
        published = T.PUBLISHED[target]
        fig.text(*at(.45, top+.22), target, fontsize=12, fontweight='bold', color=INK, va='baseline')
        fig.text(*at(.45, top+.45), f'{kind}\n{views} views', fontsize=9, color=MUTED, va='top', linespacing=1.35)
        first = next(view for view in range(1, views+1) if C.saved_scene(target, view)[0] is not None)
        single = np.load(J.SAVED/'maps/boundary_fit'/f'{target}_tx{first:02d}'/'map.npz')['relative_permittivity']
        panels = ((T.raster(published), None, None),
                  (single, None, f'{reading["each_view_alone"]:.2f}'),
                  (np.load(folder/'map.npz')['relative_permittivity'], scene, f'{chosen["image_error"]:.2f}'))
        for c, (image, walls, error) in enumerate(panels):
            ax = fig.add_axes([xs[c]/width, 1-(top+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            ax.imshow(T.clip(image), cmap=CMAP, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=extent, interpolation='nearest')
            for cx, cy, radius, _ in published:
                ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=INK, lw=1., ls=(0, (4, 2.5)), zorder=5))
            for z, permittivity in (P.outlines(walls) if walls else ()):
                ax.plot(z.real, z.imag, color=ORANGE if permittivity > 2.2 else GREEN, lw=1.5, zorder=6)
            ax.set_xlim(-75, 75), ax.set_ylim(-75, 75), ax.set_aspect('equal')
            ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            if error is not None:
                ax.text(.04, .96, error, transform=ax.transAxes, va='top', fontsize=10, fontweight='bold', color=INK,
                        zorder=8, bbox=dict(fc=SURFACE, ec='none', pad=1.2, alpha=.85))
            if c == 1:
                ax.text(.04, .04, f'view {first} of {views} shown', transform=ax.transAxes, fontsize=7.5, color=MUTED, zorder=8,
                        bbox=dict(fc=SURFACE, ec='none', pad=1., alpha=.85))

        # Image errors: one view alone, our single-view maps averaged, all views with the chosen scene.
        ax = fig.add_axes([bars_x/width, 1-(top+size-.12)/height, bars_w/width, (size-.3)/height])
        ax.set_facecolor(SURFACE)
        rows = (('one view, mean', reading['each_view_alone'], SPINE), ('maps averaged', reading['paper_bar'], SPINE),
                ('joined, chosen', chosen['image_error'], BLUE))
        for k, (label, value, colour) in enumerate(rows):
            ax.barh(k, value, height=.62, color=colour)
            ax.text(-.03, k, label, ha='right', va='center', fontsize=8.5, color=INK)
            ax.text(value+.03, k, f'{value:.2f}', ha='left', va='center', fontsize=9, color=INK)
        ax.axvline(1., color=MUTED, lw=.8, ls=(0, (2, 2)))
        if r == 0:
            ax.text(1.0, -.75, 'empty map = 1', ha='center', va='bottom', fontsize=7.5, color=MUTED)
        ax.set_xlim(0, 1.32), ax.set_ylim(2.6, -.6)
        ax.set_axis_off()
        candidates = [row for row in summary['slots'] if row['part'] == 'part_b' and row['target'] == target and row.get('misfit')]
        lowest = min(candidates, key=lambda row: row['misfit'])
        best = f'best scene by the truth {reading["oracle"]["image_error"]:.2f}'
        if target in LABELS:
            fig.text(*at(xs[2], top+size+.04), LABELS[target].format(lowest=lowest['image_error']) + '; ' + best,
                     fontsize=8.3, fontweight='bold', color=INK, va='top')
        else:
            verdict = 'helps' if reading['helps'] else 'no better than the maps averaged'
            fig.text(*at(xs[2], top+size+.04), f'chosen {verdict}; {best}', fontsize=8, color=MUTED, va='top')

        # The misfit of the chosen scene on every row: the flag that needs no truth.
        ax = fig.add_axes([fit_x/width, 1-(top+.78)/height, fit_w/width, .36/height])
        ax.set_facecolor(SURFACE)
        explained = chosen['misfit'] < .2
        ax.barh(0, chosen['misfit'], height=.7, color=GREEN if explained else ORANGE)
        ax.text(chosen['misfit']+.012, 0, f'{chosen["misfit"]:.2f}', ha='left', va='center', fontsize=10.5, fontweight='bold',
                color=INK)
        ax.set_xlim(0, .55), ax.set_ylim(-.6, .6)
        ax.set_axis_off()
        ax.plot([0, .55], [-.6, -.6], color=SPINE, lw=.8, clip_on=False)
        note = ('the scene explains every row' if explained else
                'no candidate explains the rows:\noutside our scene model (bodies\nmust not touch)')
        fig.text(*at(fit_x, top+1.02), note, fontsize=9, color=INK if explained else MUTED, va='top', linespacing=1.3,
                 fontweight='bold' if explained else 'normal')

    # Part A strip: FoamDielInt with the host offered, by the number of views joined.
    strip = 6.92
    fig.text(*at(.45, strip), 'FoamDielInt, host offered, mean image error:', fontsize=10, fontweight='bold',
             color=INK, va='center')
    part_a = (('1 view', summary['part_a']['host_1view']['mean_image_error']),
              ('2 views', summary['part_a']['host_2views']['mean_image_error']),
              ('4 views', summary['part_a']['host_4views']['mean_image_error']),
              ('8 views', float(np.mean([row['image_error'] for row in eight]))))
    x0 = 5.15
    for label, value in part_a:
        fig.text(*at(x0, strip), label, fontsize=9.5, color=INK, va='center', ha='right')
        ax = fig.add_axes([(x0+.08)/width, 1-(strip+.09)/height, .6/width, .18/height])
        ax.barh(0, value, height=1., color=BLUE)
        ax.set_xlim(0, 1.), ax.set_ylim(-.5, .5), ax.set_axis_off()
        fig.text(*at(x0+.08+.6*value+.05, strip), f'{value:.3f}', fontsize=9.5, color=INK, va='center')
        x0 += 1.65
    fig.text(*at(x0-.3, strip), 'the added rows decide', fontsize=9, color=MUTED, va='center', style='italic')

    fig.legend(handles=[Line2D([], [], color=INK, lw=1., ls=(0, (4, 2.5)), label='published'),
                       Line2D([], [], color=ORANGE, lw=1.5, label='fitted wall, dense body'),
                       Line2D([], [], color=GREEN, lw=1.5, label='fitted wall, weak body or host')],
               loc='center left', ncol=3, frameon=False, fontsize=8.5, labelcolor=INK, borderaxespad=0, columnspacing=1.6,
               bbox_to_anchor=at(.4, 1.25), handlelength=2.)
    fig.text(*at(.45, 7.2), 'All three targets were scored on 2 December: development rows, not an advantage claim. The host rule '
             'was chosen after seeing the nested target. Maps averaged: our saved single-view maps; no comparator ran on all views.', fontsize=7.8, color=MUTED, va='top')
    fig.text(*at(.45, 7.37), 'Drawn from activity 04\'s saved summary, maps and records (20 December 2026) and activity 37\'s '
             'single-view maps; no new fits. Image error: map minus truth over truth minus background; an empty map scores 1.',
             fontsize=7.8, color=MUTED, va='top')
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT)
    for target, _, _ in TARGETS:
        c = summary['part_b'][target]['chosen']
        print(f'   {target:13s} chosen {c["name"]} view {c["view"]}: misfit {c["misfit"]:.3f}, image error {c["image_error"]:.3f}')
    print('   part A:', ', '.join(f'{label} {value:.3f}' for label, value in part_a))


if __name__ == '__main__':
    main()
