"""Activity 11, redrawn for the overnight one-page summary: the new policy against the full schedule, frame by frame.

Each point pair is one frame (1-4) that the full-schedule carry tracked: work units and end area error under the full
schedule (light) and under the new policy (dark), joined by a line. Values are parsed from the "Every sequence, frame by
frame" tables of summarise_results_output.md, so every point is a number printed there. No fit, no GPU.

Run from the repository root:
    ~/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/plot_slide_policy_against_full.py
It also prints, per sequence, which comparator frames the new policy kept (the page's grid is written from this).
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, LIGHT, ORANGE, GREEN = '#2a78d6', '#9cc7f2', '#eb6834', '#1baf7a'
FLOOR = .01            # % ; ends printed as 0.00 sit here
# Medians as printed in results.md, rule 4 table (5° and 15° steps), units new policy against full schedule.
MEDIANS = dict(clean='Median units a frame, 5° and 15° steps: 684 and 798 new, 1864 and 2719 full',
               noisy='Median units a frame, 5° and 15° steps: 684 and 798 new, 798 and 1197 full')


def end(cell):
    """'0.30c' -> (0.30, 'c'); 'n' or 'u' -> (None, 'n'/'u')."""
    cell = cell.strip()
    if cell in ('n', 'u') or cell.startswith('not'):
        return None, cell[0]
    return float(cell[:-1]), cell[-1]


def frames():
    text = (HERE/'summarise_results_output.md').read_text()
    block = text.split('## Every sequence, frame by frame')[1].split('\n## ')[0]
    out = []
    for part in block.split('\n### ')[1:]:
        name = part.splitlines()[0].strip()
        act, data, case = name.split()
        for line in part.splitlines():
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if not cells or not cells[0].isdigit():
                continue
            frame = int(cells[0])
            new_err, new_read = end(cells[1])
            full_err, full_read = end(cells[4])
            new_units = cells[2].split('·')[0].strip()
            full_units = cells[5].split('·')[0].strip()
            out.append(dict(act=act, data=data, case=case, frame=frame, new=new_err, new_read=new_read,
                            full=full_err, full_read=full_read,
                            new_units=float(new_units) if new_units not in ('–', '') else None,
                            full_units=float(full_units) if full_units not in ('–', '') else None))
    return out


def main():
    rows = frames()
    comp = [r for r in rows if 1 <= r['frame'] <= 4 and r['full_read'] in ('c', 'h')]
    fig, axes = plt.subplots(1, 2, figsize=(13.333, 5.6), facecolor=SURFACE, sharey=True)
    fig.subplots_adjust(left=.075, right=.985, top=.74, bottom=.22, wspace=.08)
    fig.text(.03, .955, 'Stopping after stage 3 with the 10% cut: about a third of the work, '
             'a little more error, two clean frames lost', fontsize=14.5, fontweight='bold', color=INK, va='top')
    fig.text(.03, .885, 'Activity 11 at contrast 4: every frame 1–4 of the 07 and 09 sequences that the full schedule '
             'tracked. Each frame is fitted from that arm\'s own last answer.', fontsize=10, color=MUTED, va='top')
    for ax, data, title in ((axes[0], 'clean', 'Clean data'), (axes[1], 'noisy', '1% noise, one draw')):
        group = [r for r in comp if r['data'] == data]
        lost = [r for r in group if r['new'] is None or r['new'] > 5]
        ax.set_facecolor(SURFACE)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        for side in ('left', 'bottom'):
            ax.spines[side].set_color(SPINE)
        ax.tick_params(colors=MUTED, labelsize=9)
        for r in group:
            y0, y1 = max(r['full'], FLOOR), max(r['new'], FLOOR)
            colour = ORANGE if r in lost else SPINE
            ax.plot([r['full_units'], r['new_units']], [y0, y1], color=colour, lw=1. if r in lost else .8, zorder=1)
            ax.plot(r['full_units'], y0, 'o', ms=6.5, mfc=LIGHT, mec=BLUE, mew=.6, zorder=2)
            ax.plot(r['new_units'], y1, 'o', ms=6.5, color=ORANGE if r in lost else BLUE, zorder=3)
        for r in lost:
            dx, dy = (-6, 8) if r['new_units'] < 800 else (10, 22)
            ax.annotate(f'{r["act"]} {r["case"]} frame {r["frame"]}: {r["new"]:.2f}%\n(full schedule {r["full"]:.2f}%)',
                        (r['new_units'], r['new']), xytext=(dx, dy), textcoords='offset points', fontsize=8.6,
                        color=INK, va='bottom', ha='left')
        ax.axhline(5, color=INK, lw=1., ls=(0, (2, 2)))
        ax.text(5200, 5*1.12, '5%', fontsize=8.6, color=INK, ha='right', va='bottom')
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_xlim(380, 5600)
        ax.set_ylim(FLOOR*.6, 100)
        ax.set_xticks([500, 1000, 2000, 5000])
        ax.set_xticklabels(['500', '1000', '2000', '5000'])
        ax.minorticks_off()
        ax.set_yticks([.01, .1, 1, 5, 10])
        ax.set_yticklabels(['≤0.01%', '0.1%', '1%', '5%', '10%'])
        kept = len(group)-len(lost)
        ax.set_title(f'{title}: {kept} of {len(group)} frames kept within 5%', fontsize=11, fontweight='bold',
                     color=INK, loc='left', pad=20)
        ax.text(0, 1.015, MEDIANS[data],
                transform=ax.transAxes, fontsize=9.3, color=MUTED, va='bottom')
        ax.set_xlabel('work units per frame (log; fit time follows, median 10 ms a unit)', fontsize=9.3, color=MUTED)
    axes[0].set_ylabel('end area error (log)', fontsize=9.3, color=MUTED)
    handles = [Line2D([], [], marker='o', lw=0, ms=7, mfc=LIGHT, mec=BLUE, mew=.6, label='full schedule (saved fit)'),
               Line2D([], [], marker='o', lw=0, ms=7, color=BLUE, label='new policy: stages 1–3, 10% loss cut'),
               Line2D([], [], marker='o', lw=0, ms=7, color=ORANGE, label='new policy, frame lost (above 5%)'),
               Line2D([], [], color=SPINE, lw=1, label='same frame')]
    fig.legend(handles=handles, loc='lower left', ncol=4, frameon=False, fontsize=9, labelcolor=INK,
               bbox_to_anchor=(.07, .075))
    fig.text(.03, .015, 'Area error: missing plus extra area over the true area, no alignment. Both lost frames were '
             'ones the full schedule reached only when the 120 s wall stopped it.\nSource: activity 11 '
             'summarise_results_output.md (frame-by-frame tables) and results.md (rule 4); records in '
             'results/bem/stop_rule_c4/2026-12-21.', fontsize=7.8, color=MUTED, va='bottom', linespacing=1.5)
    for suffix in ('png', 'pdf'):
        fig.savefig(HERE/'figures'/f'slide_policy_against_full.{suffix}', dpi=200, facecolor=SURFACE)
    plt.close(fig)

    print(f'{len(comp)} comparator frames; lost: '
          + ', '.join(f'{r["act"]} {r["data"]} {r["case"]} {r["frame"]}' for r in comp
                      if r['new'] is None or r['new'] > 5))
    for key in dict.fromkeys((r['act'], r['data'], r['case']) for r in rows):
        cells = []
        for f in range(1, 5):
            r = next(x for x in rows if (x['act'], x['data'], x['case']) == key and x['frame'] == f)
            if r['full_read'] not in ('c', 'h'):
                cells.append('-')
            else:
                cells.append('kept' if r['new'] is not None and r['new'] <= 5 else 'LOST')
        print(' '.join(key), cells)


if __name__ == '__main__':
    main()
