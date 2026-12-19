"""Tables for the results of the truth-band starts (plan 02 of assess_shape_encoding_ideas). No fit.

Reads the run folder through ``check_truth_band_starts.summarize``, which applies the plan's fixed
reading rules, and prints Markdown. Writes ``summary.json`` and ``summary.md`` in the run folder.

    PYTHONPATH=solvers:. python -m experiments.comparison.report_truth_band_starts --run-date 2026-12-19
"""
import argparse

import numpy as np

from bem_inverse.continuation.geometry import values
from bem_inverse.io import curve_from, read, write
from experiments.benchmark import campaign
from experiments.comparison import check_truth_band_starts as T

FIGURE = (campaign.ROOT / 'docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be'
          / 'figures/starts_and_ends.png')
# The project's figure palette. Blue, green and orange pass the colour-vision check together; every
# panel also names its reading in words, so no reading rests on colour alone.
SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, GREEN, ORANGE = '#2a78d6', '#1baf7a', '#eb6834'

ENTRY = dict(default='whole default', ladder='first ladder stage', full='full catalog')


def percent(value, digits=2):
    return '–' if value is None else f'{100*value:.{digits}f}%'


def arm_rows(summary):
    lines = ['| Case | Arm | Start error | Enters at | Ended | Last stage | End error | Contrast | Seconds | Reading |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for row in summary['arms']:
        scene = row['case'].split('__')[0]
        if row['kind'] == 'no_valid_start':
            lines.append(f'| `{scene}` | `{row["arm"]}` | – | – | no valid start | – | – | – | – | no valid start |')
            continue
        note = f' (as `{row["pointer"]}`)' if row.get('pointer') else ''
        kind = ', the truth' if row['is_truth'] else ', a disc' if row['is_disc'] and row['arm'] != 'disc' else ''
        if row['reading'] == 'not run':
            lines.append(f'| `{scene}` | `{row["arm"]}` | {percent(row["start_error"], 1)}{kind} | {ENTRY[row["entry"]]} | not run | | | | | |')
            continue
        ended = dict(finished='finished', not_finished='not finished', failed='failed').get(row['ending'], row['ending'])
        lines.append(f'| `{scene}` | `{row["arm"]}`{note} | {percent(row["start_error"], 1)}{kind} | {ENTRY[row["entry"]]} | '
                     f'{ended}: `{row["outcome"]}` | `{row["last_stage"]}` | {percent(row["end_error"])} | '
                     f'{row["contrast"]:.2f} | {row["seconds"]:.0f} | **{row["reading"]}** |')
    return lines


def case_rows(summary):
    arms = {(r['case'].split('__')[0], r['arm']): r for r in summary['arms']}
    lines = ['| Case | Truth start: last stages / after the warm-up / whole default | Right disc | Turned disc | Outline starts | '
             'Question 2, unchanged default | Counts towards closing |', '|---|---|---|---|---|---|---|']
    for case in summary['cases']:
        scene, q1, q2 = case['scene'], case['question_1'], case['question_2']
        three = ' / '.join(q1.get(arm, '–') for arm in ('truth', 'band8', 'band3'))
        turned = ', '.join(f'`{a}` {r}' for a, r in case['turned_disc'].items()) or '–'
        if case['parameter_origin_matters']:
            turned += ' (**the parameter origin matters**)'
        outline = ', '.join(f'`{a}` {percent(arms[scene, a]["start_error"], 1)} {r}' for a, r in case['outline_starts'].items()) or 'none'
        if not q2['ordered']:
            text = 'not ordered'
        else:
            text = (f'recovers from {percent(q2["recovers_from"], 1)}' if q2['recovers_from'] is not None else 'recovers from none')
            text += f', misses from {percent(q2["misses_from"], 1)}' if q2['misses_from'] is not None else ', no miss'
        # The plan names both kinds of skipped start: a fit that did not finish and a cut with no valid curve.
        skipped = q2['skipped'] + [a for a in ('band1', 'band3', 'band4') if (scene, a) in arms
                                   and arms[scene, a]['kind'] == 'no_valid_start']
        if skipped:
            text += '; skipped ' + ', '.join(f'`{a}` ({arms[scene, a]["reading"]})' for a in skipped)
        closing = 'left out' if scene == 'kite' else 'yes' if case['counts_towards_closing'] else 'no'
        lines.append(f'| `{scene}` | {three} | {case["disc"]} | {turned} | {outline} | {text} | {closing} |')
    return lines


def stage_paths(folder, summary):
    """Area error and contrast after each stage of every fit: where a start is kept or lost."""
    lines = ['| Case | Arm | After each stage: area error (contrast) |', '|---|---|---|']
    for row in summary['arms']:
        if row['kind'] != 'fit' or row['reading'] == 'not run':
            continue
        saved = read(folder / f'{row["case"]}__{row["arm"]}.json')
        path = ' → '.join(f'{s["stage"].replace("_real", "").replace("warmup", "warm-up")} {100*s["area_error"]:.1f}% ({s["contrast"]:.1f})'
                          for s in saved['stages'])
        lines.append(f'| `{row["case"].split("__")[0]}` | `{row["arm"]}` | {path} |')
    return lines


def outline(record, count=1024):
    z = 50.*values(curve_from(record).coefficients, count)       # mm about the scene centre
    return np.r_[z, z[:1]]


def figure(folder, summary, path=FIGURE):
    """Every arm of every case: the truth, the start and where the fit ended."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from bem_inverse.io import curve_record
    arms = {(r['case'].split('__')[0], r['arm']): r for r in summary['arms']}
    fig, axes = plt.subplots(len(T.SCENES), len(T.ARMS), figsize=(13.2, 2.25*len(T.SCENES)), facecolor=SURFACE)
    heads = dict(disc='disc', band1='band 1 (peanut only)', band3='band 3', band4='band 4', band8='band 8', truth='truth')
    enters = dict(default='whole default', ladder='enters at the first ladder stage', full='enters at the full catalog')
    for i, scene in enumerate(T.SCENES):
        truth = outline(curve_record(T.truth_curve(scene)))
        centre, half = (truth.real.min()+truth.real.max())/2+1j*(truth.imag.min()+truth.imag.max())/2, \
            .9*max(np.ptp(truth.real), np.ptp(truth.imag))
        for j, arm in enumerate(T.ARMS):
            ax = axes[i, j]
            ax.set_facecolor(SURFACE)
            ax.set_xticks([]), ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_color(SPINE)
            ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
            ax.set_aspect('equal')
            if i == 0:
                ax.set_title(f'{heads[arm]}\n', fontsize=10, fontweight='bold', color=INK, pad=14)
                ax.text(.5, 1.13, enters[T.ENTRY[arm]], transform=ax.transAxes, ha='center', fontsize=7.5, color=MUTED)
            if j == 0:
                ax.set_ylabel(scene.replace('_', ' '), fontsize=10, fontweight='bold', color=INK)
            row = arms.get((scene, arm))
            if row is None:
                ax.axis('off')
                continue
            ax.plot(truth.real, truth.imag, color=MUTED, lw=1., ls=(0, (3, 2)), zorder=3)
            if row['kind'] == 'no_valid_start':
                ax.text(.5, .06, 'no valid start:\nthe cut crosses itself', transform=ax.transAxes, ha='center', fontsize=7.5, color=MUTED)
                continue
            source = arms[scene, row['pointer']] if row.get('pointer') else row
            path_ = folder / f'{source["case"]}__{source["arm"]}.json'
            if not path_.exists():
                continue
            saved = read(path_)
            start, end = outline(saved['start']['curve']), outline(saved['final_curve'])
            colour = dict(recovers=GREEN, holds=GREEN, misses=ORANGE).get(row['reading'], MUTED)
            ax.plot(start.real, start.imag, color=BLUE, lw=1., zorder=2)
            ax.plot(end.real, end.imag, color=colour, lw=2., zorder=4, solid_joinstyle='round')
            label = row['reading'] + (f' (as band {row["pointer"][-1]})' if row.get('pointer') else '')
            ax.text(.03, .965, label, transform=ax.transAxes, va='top', fontsize=8.5, fontweight='bold', color=INK)
            ax.text(.03, .03, f'start {percent(row["start_error"], 1)} → end {percent(row["end_error"], 1)}\n'
                    f'contrast {row["contrast"]:.1f}, {row["last_stage"].replace("_real", "")}',
                    transform=ax.transAxes, va='bottom', fontsize=6.8, color=MUTED, linespacing=1.25)
    fig.legend(handles=[Line2D([], [], color=MUTED, lw=1., ls=(0, (3, 2)), label='truth'),
                        Line2D([], [], color=BLUE, lw=1., label='start'),
                        Line2D([], [], color=GREEN, lw=2., label='end: within 5% area error'),
                        Line2D([], [], color=ORANGE, lw=2., label='end: a miss'),
                        Line2D([], [], color=MUTED, lw=2., label='end: not finished')],
               loc='upper center', ncol=5, frameon=False, fontsize=9, bbox_to_anchor=(.5, .984), labelcolor=INK)
    fig.suptitle('Starts read from the truth at contrast 13.3, and where each fit ended', x=.5, y=.995,
                 fontsize=13, fontweight='bold', color=INK)
    fig.text(.5, .004, 'Clean TG-002 data, 19 frequencies, true contrast 13.3 in every start. Fits of 19 December 2026. '
             'Percentages are area errors against the truth; "contrast" is the fitted value and the last stage follows it.\n'
             'Every start is read from the truth: a diagnostic, not a benchmark result. An outline that leaves a panel is cut at its frame.',
             ha='center', fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, .016, 1, .972), h_pad=.6, w_pad=.5)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--run-date', required=True)
    args = parser.parse_args()
    folder = T.OUT / args.run_date
    summary = T.summarize(folder)
    fits = [r for r in summary['arms'] if r['kind'] == 'fit' and r['reading'] != 'not run']
    checks = [r['entry_check'] for r in fits]
    summary['run'] = dict(
        fits=len(fits), pointers=sum(r['kind'] == 'pointer' for r in summary['arms']),
        no_valid_start=sum(r['kind'] == 'no_valid_start' for r in summary['arms']),
        not_run=sum(r['reading'] == 'not run' for r in summary['arms']),
        seconds=sum(r['seconds'] for r in fits), longest_seconds=max((r['seconds'] for r in fits), default=None),
        largest_entry_difference=max((d for c in checks for d in (c['configuration_difference'], c['accepted_state_0_difference'])
                                      if d is not None), default=None),
        entry_state_missing=[f'{r["case"]} {r["arm"]}' for r in fits if r['entry_check']['accepted_state_0_difference'] is None],
        endings={k: sum(r['ending'] == k for r in fits) for k in sorted({r['ending'] for r in fits})},
        readings={k: sum(r['reading'] == k for r in summary['arms']) for k in sorted({r['reading'] for r in summary['arms']})})
    write(folder / 'summary.json', summary)
    text = ['## Run', '', str(summary['run']), '', '## Verdict', '', str(summary['verdict']), '', '## Cases', '',
            *case_rows(summary), '', '## Arms', '', *arm_rows(summary), '', '## Stage by stage', '', *stage_paths(folder, summary), '']
    (folder / 'summary.md').write_text('\n'.join(text))
    print('\n'.join(text))
    print('figure:', figure(folder, summary))


if __name__ == '__main__':
    main()
