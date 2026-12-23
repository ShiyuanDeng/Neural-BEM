"""E2's read-outs, tables and figure. THE ONLY MODULE OF PARTS A TO C THAT READS THE TRUTH, to describe the cases.

It refuses to run until the labels, the answers and the gaps are written, and it changes none of them.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.report --out <run> [--figures <folder>]

Writes ``summary.json``, ``summary.md`` and ``local_records.sha256`` (one checksum per local case folder) in the run
folder, and ``share_correct.png`` in the figures folder (default: the run folder).
"""
import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402

GROUP_NAMES = dict(missed='Missed', failed_with_agreeing_area='Default failed, area agrees',
                   default_invalid='Default not valid', default_exception='Default raised or unchecked', ambiguous='Ambiguous', found='Found (control)', stuck_everywhere='Stuck everywhere',
                   many_and_ambiguous='Many and ambiguous', few_and_unique='Few and unique', few_and_stuck='Few and stuck',
                   middle_and_ambiguous='Middle and ambiguous', middle_and_unique='Middle and unique', middle_and_stuck='Middle and stuck')
SEARCHING = ('rule', 'rule without finite changes', 'unseen minima')
FIXED = ('always compute', 'always measure', 'trace count')
LOCAL = ('cases', 'rule', 'gaps')
WORK = ('factorisations', 'forward_right_hand_sides', 'reciprocal_right_hand_sides')


def median(values):
    return float(np.median(values)) if len(values) else None


# --- what the truth says about each case ---------------------------------------------------------------

def describe(out, entry, default):
    """The truth beside the label: the areas relative to the true one, and whether the truth itself passes."""
    case = (entry['seed'], entry['layout'])
    kept, truth = L.load_case(str(L.case_folder(out, case)/'case.json')), S.draw_truth(case[0])[0]
    count = 2*kept['data'].size
    fit, fine = (X.misfit(truth, kept['traces'], kept['data'], kept['eta'], L.SETTINGS, fine=fine) for fine in (False, True))
    ratio = lambda area: None if area is None else area/truth.area
    low, high = entry['area_range'] or (None, None)
    return dict(seed=case[0], layout=case[1], label=entry['label'], true_area_cm2=1e4*truth.area, true_permittivity=truth.permittivity,
                true_misfit_over_count=fit/count, truth_passes=C.passes(dict(valid=True, misfit=fit, misfit_fine=fine, count=count)),
                default_area_ratio=ratio(default.get('area')), default_problem=default['problem'], lowest_area_ratio=ratio(low), highest_area_ratio=ratio(high),
                contains_truth=None if low is None else low <= truth.area <= high,
                within_one_class=None if low is None else not (C.differs(low, truth.area) or C.differs(high, truth.area)))


def truth_summary(cases):
    result = {}
    for name in sorted({c['label'] for c in cases}):
        rows = [c for c in cases if c['label'] == name]
        known = [c for c in rows if c['lowest_area_ratio'] is not None]
        result[name] = dict(cases=len(rows), truth_passes=sum(c['truth_passes'] for c in rows),
                            passing_areas_contain_the_truth=sum(c['contains_truth'] for c in known),
                            passing_areas_all_within_1_3_of_the_truth=sum(c['within_one_class'] for c in known),
                            median_lowest_area_ratio=median([c['lowest_area_ratio'] for c in known]),
                            median_highest_area_ratio=median([c['highest_area_ratio'] for c in known]),
                            default_not_valid=sum(c['default_problem'] is not None for c in rows))
    return result


# --- the plan's read-outs: pure functions of the committed tables ------------------------------------------

def readouts(labels, answers):
    """Per budget: what the short search already holds, what the finite changes add, where rivals came from, doubts."""
    outcome, result = {(c['seed'], c['layout']): c['outcome'] for c in labels['cases'] if 'label' in c}, {}
    for budget in answers['budgets']:
        rows = [r for r in answers['cases'] if r['budget'] == budget]
        group = lambda name: [r for r in rows if r['label'] == name]
        holds = lambda r: r['passing_starts']+r['passing_changes'] > 0
        many = [outcome.get((r['seed'], 'many')) for r in group('ambiguous')]
        changes = [c for r in rows for c in r['changes']]
        result[budget] = dict(
            missed=dict(cases=len(group('missed')), budget_holds_a_passing_state=sum(map(holds, group('missed'))),
                        from_its_starts=sum(r['passing_starts'] > 0 for r in group('missed'))),
            stuck_everywhere=dict(cases=len(group('stuck_everywhere')), a_finite_change_passes=sum(r['passing_changes'] > 0 for r in group('stuck_everywhere')),
                                  a_start_passes=sum(r['passing_starts'] > 0 for r in group('stuck_everywhere'))),
            ambiguous=dict(cases=len(group('ambiguous')), differing_states_from=dict(Counter(str(r['differing_states_from']) for r in group('ambiguous'))),
                           same_seed_on_many=dict(Counter(str(m) if m else 'not searched' for m in many))),
            label_doubts=[[r['seed'], r['layout'], r['label']] for r in rows if r['label_doubt']],
            finite_changes=dict(cases_without_a_valid_state=sum(r['changed_state'] is None for r in rows), refitted=sum(c['skipped'] is None for c in changes),
                                skipped=dict(Counter(c['skipped'] for c in changes if c['skipped']))),
            fits_without_an_end=sum(r['failed_fits'] for r in rows))
    return result


def other_limits(labels):
    """The labels again at the other two limits: how many cases move, and where to."""
    rows = [c for c in labels['cases'] if 'label' in c]
    return {limit: dict(counts=dict(Counter(c['without_verdict'][limit]['label'] for c in rows)),
                        moved=dict(Counter(f"{c['label']} -> {c['without_verdict'][limit]['label']}" for c in rows if c['without_verdict'][limit]['label'] != c['label'])))
            for limit in ('discrepancy', 'p99')}


def table_work(path):
    """Work, fit time and problems of one table of fits."""
    with gzip.open(path, 'rt') as lines:
        rows = list(csv.DictReader(lines))
    number = lambda key: sum(float(r[key]) for r in rows if r[key])
    seconds = np.array([float(r['seconds']) for r in rows if r['seconds']])
    return dict(fits=len(rows), factorisations=int(number('factorisations')), forward_right_hand_sides=int(number('forward_right_hand_sides')),
                reciprocal_right_hand_sides=int(number('reciprocal_right_hand_sides')), fit_hours=float(seconds.sum()/3600),
                longest_fit_seconds=float(seconds.max()) if len(seconds) else None, fits_over_60_s=int((seconds > 60).sum()),
                problems=dict(Counter(r['problem'] for r in rows if r['problem'])))


def wall_seconds(log):
    """Seconds of each step from launch.log, relaunches added up."""
    total = Counter()
    for name, seconds in re.findall(r'^=== (\w+) ends with exit \d+ after (\d+) s', log, re.M):
        total[name] += int(seconds)
    return dict(total)


def checksums(out):
    """One line per local case folder: the SHA-256 of its sorted file names and contents."""
    lines = []
    for part in LOCAL:
        for folder in sorted(p for p in (out/part).glob('seed*') if p.is_dir()):
            digest, files = hashlib.sha256(), sorted(folder.glob('*.json'))
            for path in files:
                digest.update(path.name.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
            lines.append(f'{digest.hexdigest()}  {part}/{folder.name}  {len(files)} files')
    return '\n'.join(lines)+'\n'


# --- tables and figure -------------------------------------------------------------------------------------

def markdown(summary):
    lines = ['# E2: labels, rule and refitted gaps', '', 'Written by `experiments/tell_missed_from_ambiguous/report.py`.', '']

    def table(title, head, rows):
        lines.extend([f'## {title}', '', '| '+' | '.join(head)+' |', '|'+'---|'*len(head)]+['| '+' | '.join(map(str, r))+' |' for r in rows]+[''])

    order = [g for g in GROUP_NAMES if g in summary['labels']['counts']]
    table('Labels', ('Label', 'Cases', '1.21 N', '99% point'), [
        (GROUP_NAMES[g], summary['labels']['counts'][g], *(summary['labels']['other_limits'][k]['counts'].get(g, 0) for k in ('discrepancy', 'p99'))) for g in order])
    for budget, part in summary['rule'].items():
        for key, title in (('pass_line', 'pass-line cases'), ('all_cases', 'all searched cases')):
            if part[key]:
                table(f'Correct answers at {budget} starts, {title}', ('Label', 'Cases', *SEARCHING, *FIXED), [
                    (GROUP_NAMES[g], part[key][g]['cases'], *(part[key][g]['correct'][p] for p in SEARCHING+FIXED)) for g in order if g in part[key]])
        if part['costs']:
            table(f'Cost at {budget} starts over the pass-line cases, in factorisations', ('Price of 8 traces', *SEARCHING, *FIXED), [
                (name, *(f'{costs[p]:,.0f}' for p in SEARCHING+FIXED)) for name, costs in part['costs'].items()])
        if part['middle']:
            middle = part['middle']
            table(f'The middle group at {budget} starts', ('Right answer', 'Cases', *SEARCHING, *FIXED), [
                (answer, row['cases'], *(row['correct'][p] for p in SEARCHING+FIXED)) for answer, row in middle['by_right_answer'].items()]+[
                (f'reading: {side}', row['cases'], *(row['reading'][p] for p in SEARCHING+FIXED)) for side, row in middle['sides'].items()])
        if 'verdict' in part:
            table('The pass line', ('Part', 'Holds'), [(k.replace('_', ' '), 'yes' if v else 'no') for k, v in part['verdict'].items()])
    gaps = summary['gaps']
    table('Refitted gaps', ('Read-out', 'Value'), [
        ('cases, without a rival, incomplete', f"{gaps['cases']}, {gaps['without_rival']}, {gaps['incomplete']}"),
        ('candidates of complete cases', gaps['candidates']),
        ('single-start G at least 3 times many-start G', f"{gaps['overstated']['fit']['gap']} (twice the resolution: {gaps['overstated']['fine']['gap']})"),
        ('the same for the excess', f"{gaps['overstated']['fit']['excess']} (twice the resolution: {gaps['overstated']['fine']['excess']})"),
        ('against the lowest known label end too: G, excess', ', '.join(str(gaps['overstated_against_known']['fit'][k]) for k in ('gap', 'excess'))
         +' (twice the resolution: '+', '.join(str(gaps['overstated_against_known']['fine'][k]) for k in ('gap', 'excess'))+')'),
        ('candidates where a label end is below G', gaps['lowest_known_below_the_gap']),
        ('refits, at the cap, without a step', f"{gaps['refits']}, {gaps['ended_at_cap']}, {gaps['without_a_step']}")])
    table('Work', ('Part', 'Fits', 'Factorisations', 'Right-hand sides', 'Reciprocal', 'Fit hours', 'Wall hours'), [
        (part, w['fits'], *(f'{w[k]:,}' for k in WORK), f"{w['fit_hours']:.1f}", f"{w['wall_hours']:.1f}") for part, w in summary['work'].items()])
    return '\n'.join(lines)


def figure(rule, budgets, target):
    """Share of right answers of each policy by group and budget: one panel a group, all searched cases."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from experiments.join_measured_views import report as P
    # Dodged, and the second line dashed, so that equal shares stay visible.
    lines = {SEARCHING[0]: (P.BLUE, 'o', -.16, '-'), SEARCHING[1]: (P.GREEN, 's', 0., (0, (2, 1.4))), SEARCHING[2]: (P.ORANGE, 'D', .16, '-')}
    marks = {FIXED[0]: ('^', -.22), FIXED[1]: ('v', 0.), FIXED[2]: ('x', .22)}
    shares = {b: rule[b]['all_cases'] for b in budgets}
    groups = [g for g in GROUP_NAMES if g in shares[budgets[0]]]
    columns = min(4, len(groups))
    height = -(-len(groups)//columns)
    fig, axes = plt.subplots(height, columns, figsize=(3.3*columns+.9, 2.9*height+1.5), facecolor=P.SURFACE, sharey=True, squeeze=False)
    for ax in axes.ravel()[len(groups):]:
        ax.set_visible(False)
    for group, ax in zip(groups, axes.ravel()):
        ax.set_facecolor(P.SURFACE)
        share = lambda budget, policy: 100*shares[budget][group]['correct'][policy]/shares[budget][group]['cases']
        for policy, (colour, marker, offset, dash) in lines.items():
            ax.plot(np.arange(len(budgets))+offset, [share(b, policy) for b in budgets], color=colour, marker=marker, ls=dash, lw=2, ms=8,
                    mec=P.SURFACE, mew=1.5, zorder=4, clip_on=False)
        for policy, (marker, offset) in marks.items():
            ax.plot([len(budgets)+offset], [share(budgets[0], policy)], marker=marker, color=P.MUTED, ls='', ms=8, zorder=4, clip_on=False)
        if group in ('missed', 'ambiguous'):
            ax.axhline(80, color=P.INK, lw=1., ls=(0, (4, 3)), zorder=2)
        ax.set_title(f"{GROUP_NAMES[group]}, {shares[budgets[0]][group]['cases']} case{'s'*(shares[budgets[0]][group]['cases'] != 1)}", fontsize=10.5, fontweight='bold', color=P.INK, loc='left')
        ax.set_xticks(range(len(budgets)+1))
        ax.set_xticklabels([str(b) for b in budgets]+['no search'])
        ax.set_xlim(-.4, len(budgets)+.45)
        ax.set_ylim(-4, 104)
        ax.set_yticks(range(0, 101, 20))
        ax.tick_params(colors=P.MUTED, labelsize=8.5)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        for side in ('left', 'bottom'):
            ax.spines[side].set_color(P.SPINE)
        ax.grid(axis='y', color=P.SPINE, lw=.6, alpha=.6, zorder=1)
    for index, ax in enumerate(axes.ravel()[:len(groups)]):
        if index+columns >= len(groups):
            ax.set_xlabel('starts of the short search', fontsize=9.5, color=P.MUTED)
        if index % columns == 0:
            ax.set_ylabel('right answers (%)', fontsize=9.5, color=P.MUTED)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=c, marker=m, ls=dash, lw=2, ms=7, label=name) for name, (c, m, _, dash) in lines.items()]
    handles += [Line2D([], [], color=P.MUTED, marker=m, ls='', ms=7, label=name) for name, (m, _) in marks.items()]
    handles.append(Line2D([], [], color=P.INK, lw=1., ls=(0, (4, 3)), label='pass line (80%)'))
    tall = fig.get_figheight()
    fig.legend(handles=handles, loc='lower center', ncol=4, frameon=False, fontsize=9, labelcolor=P.INK)
    fig.suptitle('E2: how often each policy names the reason for the default fit', x=.02, y=1-.12/tall, ha='left', va='top',
                 fontsize=13, fontweight='bold', color=P.INK)
    fig.text(.02, 1-.42/tall, 'Labels from 200 starts; every searched case.', ha='left', va='top', fontsize=9.3, color=P.MUTED)
    fig.subplots_adjust(left=.65/fig.get_figwidth(), right=.985, top=1-.95/tall, bottom=1.1/tall, hspace=.42, wspace=.1)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=P.SURFACE)
    plt.close(fig)


def report(out, figures):
    missing = [name for name in ('labels.json', 'answers.json', 'gaps.json') if not (out/name).exists()]
    if missing:
        raise ValueError(f"The report reads the truth and comes last; not written yet: {', '.join(missing)}.")
    labels, answers, gaps = (json.loads((out/name).read_text()) for name in ('labels.json', 'answers.json', 'gaps.json'))
    searched = [c for c in labels['cases'] if 'label' in c]
    truths = [describe(out, c, json.loads((L.case_folder(out, (c['seed'], c['layout']))/'start_0000.json').read_text())) for c in searched]
    log = out/'launch.log'
    wall = wall_seconds(log.read_text()) if log.exists() else {}
    refits = [r['cost'] for r in gaps['cases'] if 'cost' in r]
    work = dict(part_a=table_work(out/'fits.csv.gz'), part_b=table_work(out/'rule_fits.csv.gz'), part_c=dict(
        {k: sum(r[k] for r in refits) for k in WORK}, fits=sum(r['fits'] for r in refits), fit_hours=sum(r['fit_seconds'] for r in refits)/3600))
    for part in work:
        work[part]['wall_hours'] = wall.get(part, 0)/3600
    rule = answers['summary']
    summary = dict(labels=dict(counts=labels['counts'], groups=labels['groups'], blocks=labels['blocks'], complete=labels['complete'],
                               other_limits=other_limits(labels)),
                   rule=rule, readouts=readouts(labels, answers), gaps=gaps['summary'], work=work, wall_seconds=wall,
                   truth=dict(reads_truth=True, by_label=truth_summary(truths), cases=truths))
    L.write_json(out/'summary.json', summary, indent=1)
    (out/'summary.md').write_text(markdown(summary))
    (out/'local_records.sha256').write_text(checksums(out))
    figure(rule, [str(b) for b in answers['budgets']], figures/'share_correct.png')
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--figures', type=Path)
    a = parser.parse_args()
    report(a.out, a.figures or a.out)
    print((a.out/'summary.md').read_text())


if __name__ == '__main__':
    main()
