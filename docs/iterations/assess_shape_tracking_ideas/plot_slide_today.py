"""One summary slide of the results of 20 December 2026 for the deck: three panels, each a thumbnail, one line and its caveat.

Panel 1 reads activity 02's saved host fit, the saved single-view map and the run summaries of activities 02 and 04.
Panel 2 reads activity 03's Part A records, the 19 November cold records and the asymmetric sequence records.
Panel 3 reads activity 04's summary. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/plot_slide_today.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

from bem_inverse.continuation.geometry import values  # noqa: E402
from bem_inverse.io import curve_from  # noqa: E402
from experiments.benchmark import campaign  # noqa: E402
from experiments.comparison import check_truth_band_starts as TB  # noqa: E402
from experiments.join_measured_views import report as P  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets import truth as T  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTPUT = HERE/'figures/slide_today.png'
SURFACE, INK, MUTED, SPINE, BLUE, GREEN, ORANGE = P.SURFACE, P.INK, P.MUTED, P.SPINE, P.BLUE, P.GREEN, P.ORANGE
AMBER = '#eda100'
CMAP = LinearSegmentedColormap.from_list('permittivity', [SURFACE, '#9cc3ee', BLUE, '#123a6b'])
HOST = J.OUT/'2026-12-20_join_measured_views'
TOPOLOGIES = J.OUT/'2026-12-20_test_start_topologies'
TRACK = campaign.ROOT/'results/bem/turning_target/2026-12-20'
COLD = campaign.ROOT/'results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup'


def mm(record, count=1024):
    z = 1e3*campaign.S.LENGTH*values(curve_from(record).coefficients, count)
    return np.r_[z, z[:1]]


def numbers():
    host = json.loads((HOST/'summary.json').read_text())['arms']['rod_in_host']
    topologies = json.loads((TOPOLOGIES/'summary.json').read_text())
    moves = {}
    for record in (TRACK/'moves').glob('*/*/record.json'):
        r = json.loads(record.read_text())
        moves.setdefault(r['arm'], []).append(r['area_error'] <= .05)
    cold = [json.loads(p.read_text())['area_error'] <= .05 for p in COLD.glob('*__c13.3.json')]
    return dict(host=float(np.mean([row['image_error'] for row in host])), alone=topologies['part_b']['FoamDielInt']['each_view_alone'],
                one_host=topologies['part_a']['host_1view']['mean_image_error'],
                misfit={t: topologies['part_b'][t]['chosen']['misfit'] for t in ('FoamDielInt', 'FoamDielExt', 'FoamTwinDiel')},
                shift8=(sum(moves['shift-8']), len(moves['shift-8'])), turn15=(sum(moves['turn-15']), len(moves['turn-15'])),
                cold=(sum(cold), len(cold)))


def main():
    n = numbers()
    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), 'Started near the answer, our fit recovers the target; its misfit flags when the model cannot',
             fontsize=16.5, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, 1.06), 'On unopened 4 and 6 GHz rows (activity 05, under review), MR-CSI ties with us on the nested target and leads on '
             'the touching one.', fontsize=10.5, color=INK, va='top')
    fig.text(*at(.45, .82), 'Three results from 20 December 2026, drawn from saved records and reviewed: none is an advantage claim.',
             fontsize=10.5, color=MUTED, va='top')

    col_w, xs, head_y, thumb_y, thumb_h = 3.95, (.45, 4.69, 8.93), 1.75, 2.45, 2.3

    def column(x0, heading, tag, line, caveat):
        fig.text(*at(x0, head_y), heading, fontsize=13, fontweight='bold', color=INK, va='baseline')
        w = .085*len(tag)+.3
        fig.patches.append(FancyBboxPatch(at(x0, head_y+.47), w/width, .27/height, boxstyle='round,pad=0,rounding_size=0.01',
                                          fc=AMBER, ec='none', transform=fig.transFigure))
        fig.text(*at(x0+w/2, head_y+.335), tag, fontsize=8.5, fontweight='bold', color=INK, ha='center', va='center')
        fig.text(*at(x0, thumb_y+thumb_h+.32), line, fontsize=11.5, color=INK, va='top', linespacing=1.35, fontweight='bold')
        fig.text(*at(x0, thumb_y+thumb_h+1.15), caveat, fontsize=9.5, color=MUTED, va='top', linespacing=1.35)

    def square(x0, y0, size):
        ax = fig.add_axes([x0/width, 1-(y0+size)/height, size/width, size/height])
        ax.set_facecolor(SURFACE), ax.set_xticks([]), ax.set_yticks([]), ax.set_aspect('equal')
        for side in ax.spines.values():
            side.set_color(SPINE)
        return ax

    # Panel 1: one view alone against eight views with a host, on the measured rod in foam.
    x, y = R.grid_axes()
    extent = 1e3*np.array([x[0]-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2, y[-1]+(y[1]-y[0])/2, y[0]-(y[1]-y[0])/2])
    record = json.loads((HOST/'rod_in_host/rod_in_host_tx01/record.json').read_text())
    images = ((np.load(J.SAVED/'maps/boundary_fit/FoamDielInt_tx01/map.npz')['relative_permittivity'], None,
               f'one view: {n["alone"]:.2f}'),
              (np.load(HOST/'rod_in_host/rod_in_host_tx01/map.npz')['relative_permittivity'], record['fit_scene'],
               f'8 views, host: {n["host"]:.2f}'))
    size = 1.88
    for k, (image, scene, label) in enumerate(images):
        ax = square(xs[0]+k*(size+.17), thumb_y+.25, size)
        ax.imshow(T.clip(image), cmap=CMAP, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=extent, interpolation='nearest')
        for cx, cy, radius, _ in T.PUBLISHED['FoamDielInt']:
            ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=INK, lw=.9, ls=(0, (3.5, 2.2)), zorder=5))
        for z, permittivity in (P.outlines(scene) if scene else ()):
            ax.plot(z.real, z.imag, color=ORANGE if permittivity > 2.2 else GREEN, lw=1.4, zorder=6)
        ax.set_xlim(-60, 60), ax.set_ylim(-60, 60)
        ax.text(0, 1.04, label, transform=ax.transAxes, fontsize=9.5, color=INK, va='bottom', fontweight='bold' if k else 'normal')
    column(xs[0], 'Joined views, measured rod in foam', 'DIAGNOSTIC · development rows',
           f'With a host offered, eight views end at\nimage error {n["host"]:.2f}, against {n["alone"]:.2f} for one view.',
           'The host rule was chosen after seeing this target,\nand most of the gain is the host: one view with\n'
           f'the host scores {n["one_host"]:.2f}. Development rows,\nscored before; maps compared, not joint runs.')

    # Panel 2: tracking, asymmetric at frame 4: the last fit against the cold fit.
    truth = mm(json.loads((TRACK/'frames/asymmetric/4/truth.json').read_text()))
    arms = [(json.loads((TRACK/f'sequence/asymmetric/4/{arm}/record.json').read_text()), colour, name)
            for arm, colour, name in (('previous', BLUE, 'last fit'), ('cold', ORANGE, 'cold fit'))]
    every = np.concatenate([truth] + [mm(r['final_curve']) for r, *_ in arms])
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .53*max(np.ptp(every.real), np.ptp(every.imag))
    for k, (r, colour, name) in enumerate(arms):
        ax = square(xs[1]+k*(size+.17), thumb_y+.25, size)
        z = mm(r['final_curve'])
        ax.plot(truth.real, truth.imag, color=INK, lw=1., ls=(0, (3.5, 2.2)), zorder=5)
        ax.plot(z.real, z.imag, color=colour, lw=1.8, zorder=4)
        ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
        error = r['area_error']
        ax.text(0, 1.04, f'{name}: {100*error:.2f}%' if error < .01 else f'{name}: {100*error:.0f}%', transform=ax.transAxes,
                fontsize=9.5, color=colour, va='bottom', fontweight='bold')
    fig.text(*at(xs[1], thumb_y+.25+size+.17), 'asymmetric turning, frame 4 (40°)', fontsize=8.5, color=MUTED, va='top')
    column(xs[1], 'Tracking at contrast 13.3', 'REVIEWED · fixes being applied',
           f'A start in the right place comes back from\n8 mm ({n["shift8"][0]} of {n["shift8"][1]}) and 15° '
           f'({n["turn15"][0]} of {n["turn15"][1]});\nthe centred start recovers {n["cold"][0]} of {n["cold"][1]}.',
           'Each start is the exact outline at the true\ncontrast, only moved: pose error only, from a\n'
           'known first frame. Clean data. In sequences\nthe 45° step fails for both cases.')

    # Panel 3: the misfit of the chosen scene on each measured target.
    ax = fig.add_axes([(xs[2]+1.3)/width, 1-(thumb_y+.25+1.95)/height, 2.35/width, 1.95/height])
    ax.set_facecolor(SURFACE)
    labels = dict(FoamDielInt='nested (rod inside)', FoamDielExt='touching (rod outside)', FoamTwinDiel='touching (two rods)')
    for k, (target, misfit) in enumerate(n['misfit'].items()):
        ax.barh(k, misfit, height=.55, color=GREEN if misfit < .2 else ORANGE)
        ax.text(misfit+.012, k, f'{misfit:.2f}', va='center', fontsize=10.5, fontweight='bold', color=INK)
        ax.text(-.02, k-.12, target, ha='right', va='center', fontsize=9.5, color=INK)
        ax.text(-.02, k+.2, labels[target], ha='right', va='center', fontsize=7.8, color=MUTED)
    ax.set_xlim(0, .56), ax.set_ylim(2.6, -.6), ax.set_axis_off()
    ax.plot([0, 0], [-.45, 2.45], color=SPINE, lw=.8)
    fig.text(*at(xs[2], thumb_y+.2), 'misfit on all rows of the chosen scene (needs no truth)', fontsize=8.5, color=MUTED,
             va='top')
    column(xs[2], 'The misfit flags the model', 'REVIEWED · development rows',
           f'Without the truth, the misfit flags the two\ntouching targets ({n["misfit"]["FoamDielExt"]:.2f}, '
           f'{n["misfit"]["FoamTwinDiel"]:.2f} against\n{n["misfit"]["FoamDielInt"]:.2f}) as outside our scene model.',
           'Our bodies must not touch, so no candidate\nexplains those rows. On unopened 4 and 6 GHz\n'
           'rows it warns again (0.39, 0.49 against 0.04,\n0.08; under review). Read on the fitted rows.')

    fig.text(*at(.45, 7.28), 'Sources: activities 02 and 04 (joined views; results reviewed with fixes) and activity 03 (tracking; reviewed, fixes being applied) and 05 (unopened rows; under review) of '
             'assess_shape_tracking_ideas, 20 December 2026. No new fits.', fontsize=8, color=MUTED, va='top')
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT)
    print('  ', {k: v for k, v in n.items()})


if __name__ == '__main__':
    main()
