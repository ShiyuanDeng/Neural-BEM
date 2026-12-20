"""Slide figures from saved tracking records only."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from . import track_turning_target as T

FIGURES = (T.C.ROOT/'docs/iterations/assess_shape_tracking_ideas'/
           '03_test_tracking_a_turning_target_from_a_known_first_frame/figures')
LABELS = ('Previous fit', 'Known turn', 'Cold fit')
COLORS = ('#0072B2', '#009E73', '#D55E00')


def percent(value):
    return '—' if value is None else f'{100*value:.1f}'


def score_pair(row):
    return f"{percent(row['start_area_error'])} → {percent(row['area_error'])}"


def heatmap(root):
    matrix = np.full((len(T.starts.SCENES), 1+len(T.MOVES)), np.nan)
    fig, ax = plt.subplots(figsize=(13, 7), layout='constrained')
    ranges = {}
    for i, scene in enumerate(T.starts.SCENES):
        anchor = T.read(T.starts.OUT/'2026-12-19'/f'{scene}__c13.3__truth.json')
        a, b = anchor['start']['area_error'], anchor['area_error']
        records = [dict(start_area_error=a, area_error=b, reading=T.reading(a, b))]
        tested = {'shift': [], 'turn': []}
        for kind, n in T.MOVES:
            path = root/'moves'/scene/f'{kind}-{n}'/'record.json'
            record = T.read(path) if path.is_file() else None
            records.append(record)
            if record is not None:
                tested[kind].append((n, record))
        ranges[scene] = {kind: T.corrected_range(rows) for kind, rows in tested.items()}
        for j, record in enumerate(records):
            label = 'Pending'
            if record is not None:
                end = record['area_error']
                matrix[i,j] = np.nan if end is None else float(end > T.starts.RECOVERY)
                label = score_pair(record) + '\n' + record['reading']
            ax.text(j, i, label, ha='center', va='center', fontsize=9)
    T.write(root/'corrected_ranges.json', ranges)
    ax.imshow(np.ma.masked_invalid(matrix), cmap=matplotlib.colors.ListedColormap(['#a7dbc8', '#ffcfa8']),
              vmin=0, vmax=1, aspect='auto')
    ax.set_xticks(range(8), ['0 (anchor)']+[f'{n} mm' if k == 'shift' else f'{n}° CW' for k, n in T.MOVES])
    ax.set_yticks(range(9), T.starts.SCENES)
    ax.set_title('Start → end area error (%) · green ends within 5%')
    return fig


def sequence(root, scene, last):
    fig = plt.figure(figsize=(13, 7.3), layout='constrained')
    grid = fig.add_gridspec(4, len(T.ANGLES), height_ratios=[1, 1, 1, 1.2])
    trace = fig.add_subplot(grid[3, :])
    panels = []
    for i, arm in enumerate(T.ARMS):
        errors = []
        for frame, angle in enumerate(T.ANGLES):
            ax = fig.add_subplot(grid[i, frame])
            panels.append(ax)
            ax.set_aspect('equal')
            ax.set_xticks([])
            ax.set_yticks([])
            if i == 0:
                ax.set_title(f'Frame {frame} · {angle}°')
            if frame == 0:
                ax.set_ylabel(LABELS[i])
            if frame > last:
                ax.text(.5, .5, 'Pending', transform=ax.transAxes, ha='center')
                continue
            truth_file = root/'frames'/scene/str(frame)/'truth.json' if frame else T.sealed_paths(scene)[0]
            r = T.read(root/'sequence'/scene/str(frame)/arm/'record.json')
            for curve, style, color in [(r.get('final_curve'), '-', COLORS[i]), (T.read(truth_file), '--', '#272727')]:
                if curve:
                    z = T.curve_from(curve).values(1024) * (1000*T.C.S.LENGTH)
                    z = np.r_[z, z[0]]
                    ax.plot(z.real, z.imag, style, color=color, lw=1.6)
            errors.append(np.nan if r['area_error'] is None else 100*r['area_error'])
            ax.set_xlabel(f"{score_pair(r)}% · {r['reading']}", fontsize=8)
        trace.plot(range(last+1), errors, 'o-', color=COLORS[i], label=LABELS[i])
    limits = [axis.dataLim.extents for axis in panels if axis.has_data()]
    xmin, ymin = np.min(limits, axis=0)[:2]
    xmax, ymax = np.max(limits, axis=0)[2:]
    pad = .06*max(xmax-xmin, ymax-ymin)
    for ax in panels:
        ax.set(xlim=(xmin-pad, xmax+pad), ylim=(ymin-pad, ymax+pad))
    trace.axhline(5, color='#333333', ls=':', label='5% limit')
    trace.set(xlabel='Frame', ylabel='Area error (%)', xticks=range(len(T.ANGLES)), xlim=(-.15, 5.15))
    trace.legend(ncol=4)
    fig.suptitle(f'{scene.replace("_", " ").title()} · truth dashed, fitted outline solid')
    return fig


def plot(root, scene, frame=None):
    fig = heatmap(root) if scene == 'moves' else sequence(root, scene, frame)
    FIGURES.mkdir(parents=True, exist_ok=True)
    for suffix in ('png', 'pdf'):
        fig.savefig(FIGURES/f'{scene}.{suffix}', dpi=160)
    plt.close(fig)
