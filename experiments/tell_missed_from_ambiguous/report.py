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

GROUP_NAMES = dict(missed='Missed', failed_with_agreeing_area='Default failed, area agrees', default_invalid='Default not valid',
                   default_exception='Default raised or unchecked', ambiguous='Ambiguous', found='Found (control)', stuck_everywhere='Stuck everywhere',
                   many_and_ambiguous='Many and ambiguous', few_and_unique='Few and unique', few_and_stuck='Few and stuck',
                   middle_and_ambiguous='Middle and ambiguous', middle_and_unique='Middle and unique', middle_and_stuck='Middle and stuck')
SEARCHING = ('rule', 'rule without finite changes', 'unseen minima')          # the last is a heuristic on area classes
FIXED = ('always compute', 'always measure', 'trace count')
LOCAL = ('cases', 'rule', 'gaps')
WORK = ('factorisations', 'forward_right_hand_sides', 'reciprocal_right_hand_sides')
TRUTH_SOLVES = 2*len(S.FREQUENCIES_HZ)         # factorisations that score the truth on one case, at both resolutions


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
                default_area_ratio=ratio(default.get('area')), default_kind=entry['default_kind'], lowest_area_ratio=ratio(low), highest_area_ratio=ratio(high),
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
                            default_ends=dict(Counter(c['default_kind'] for c in rows)))
    return result


# --- the plan's read-outs: pure functions of the committed tables ------------------------------------------

def readouts(labels, answers):
    """Per budget: what the short search already holds, what the finite changes add, where rivals came from, doubts.

    ``rule.readings`` has the counts per label; these are the plan's further ones.
    """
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
            ends={kind: sum(r['ends'][kind] for r in rows) for kind in C.KINDS})
    return result


def other_limits(labels):
    """The same cases at the other two limits: their labels, and how many change label, start 0's pass or right answer."""
    rows, result = [c for c in labels['cases'] if 'label' in c], {}
    for limit in ('discrepancy', 'p99'):
        pairs = [(c, c['without_verdict'][limit]) for c in rows]
        moves = lambda key: dict(Counter(f'{c[key]} -> {other[key]}' for c, other in pairs if c[key] != other[key]))
        result[limit] = dict(counts=dict(Counter(other['label'] for _, other in pairs)), default_passes=sum(other['default_passes'] for _, other in pairs),
                             moved=moves('label'), default_pass_changes=moves('default_passes'), right_answer_changes=moves('right_answer'))
    return result


def stuck_share(labels):
    """How often no start of a search passes, on the MANY cases searched, by how they were chosen: (chosen by, cases, stuck)."""
    chosen = dict(missed='start 0 fails the check', not_valid='start 0 is not valid', control='start 0 passes (cannot be stuck)')
    rows = [c for c in labels['cases'] if 'label' in c and c['layout'] == 'many']
    return {name: dict(cases=len(some), stuck=sum(c['outcome'] == 'stuck' for c in some))
            for group, name in chosen.items() for some in [[c for c in rows if c['group'] == group]]}


def ends_apart(kinds, outcomes):
    """The ends of some fits, each failure counted apart: the kinds of end, and the runner's numerical stops and exceptions.

    A numerical stop still returns a state, which has a kind of its own, so the last two counts overlap the first ones.
    """
    return dict({kind: kinds.count(kind) for kind in C.KINDS}, numerical_stops=outcomes.count('NUMERICAL_FAILURE'),
                runner_exceptions=outcomes.count('EXCEPTION'))


def table_work(path):
    """Work, fit time and ends of one table of fits. The fine checks and start 0's own solves are in the totals."""
    with gzip.open(path, 'rt') as lines:
        rows = list(csv.DictReader(lines))
    number = lambda key: sum(float(r[key]) for r in rows if r[key])
    seconds = np.array([float(r['seconds']) for r in rows if r['seconds']])
    total = lambda *parts, of: int(sum(number(part+of) for part in parts))
    return dict(fits=len(rows), factorisations=total('', 'fine_', 'start_', of='factorisations'), reciprocal_right_hand_sides=int(number('reciprocal_right_hand_sides')),
                forward_right_hand_sides=total('forward_', 'fine_', 'start_', of='right_hand_sides'),
                fine_check_factorisations=int(number('fine_factorisations')), unknown_work=int(number('unknown_work')), met_budget=int(number('met_budget')),
                ends=ends_apart([r['kind'] for r in rows], [r['outcome'] for r in rows]), hours=float((seconds.sum()+number('fine_seconds')+number('start_seconds'))/3600),
                longest_fit_seconds=float(seconds.max()) if len(seconds) else None, fits_over_60_s=int((seconds > 60).sum()),
                problems=dict(Counter(r['problem'] for r in rows if r['problem'])))


def gap_work(gaps):
    """Part C: its refits, and the solves that score states, apart."""
    refits, scoring = ([r[key] for r in gaps['cases'] if key in r] for key in ('cost', 'scoring'))
    lines = [f for r in gaps['cases'] for f in r.get('refits', [])]
    add = lambda rows, key: sum(r[key] for r in rows)
    return dict(
        part_c=dict({k: add(refits, k) for k in WORK}, fits=add(refits, 'fits'), hours=add(refits, 'fit_seconds')/3600, unknown_work=add(refits, 'fits_with_unknown_work'),
                    raised=sum(not f['ended'] for f in lines), left_out=dict(Counter(f['left_out'] for f in lines if f['left_out'])),
                    numerical_stops=sum(f['outcome'] == 'NUMERICAL_FAILURE' for f in lines)),
        part_c_scoring=dict(factorisations=add(scoring, 'factorisations'), forward_right_hand_sides=add(scoring, 'forward_right_hand_sides'), states=add(scoring, 'states'),
                            unknown_work=add(scoring, 'states_with_unknown_work')+gaps['summary']['pairs_that_could_not_be_scored']))


def other_work(labels, truths):
    """The nodal solves that made the data, and the solves of this module that score the truth."""
    made = labels['data_generation']
    return dict(data_generation=dict(factorisations=made['factorisations'], forward_right_hand_sides=made['forward_right_hand_sides'], hours=made['seconds']/3600,
                                     cases=made['cases'], cases_without_seconds=made['cases_without_seconds'], unknown_work=0),
                truth_scoring=dict(factorisations=TRUTH_SOLVES*len(truths), cases=len(truths), unknown_work=0,
                                   forward_right_hand_sides=TRUTH_SOLVES*sum(len(S.LAYOUTS[c['layout']]) for c in truths)))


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

WORK_NAMES = dict(data_generation='Data generation (nodal)', part_a='Part A: labels', part_b='Part B: the rule', part_c='Part C: refits',
                  part_c_scoring='Part C: scoring of states', truth_scoring='Truth scoring (this report)')


def middle_tables(middle, budget, policies, seeds=''):
    """(title, head, rows) of each table of one reading of the middle group; ``seeds`` names the seeds when not all are read."""
    if not middle:
        return []
    tables, answers, name = [], (C.MEASURE, C.STOP, C.COMPUTE), f'The middle group at {budget} starts{seeds}'
    for reading, title in ((middle, f"{middle['cases']} cases, {middle['stuck']} stuck"), (middle['without_stuck'], 'without the stuck cases')):
        if reading['reading']:
            tables.append((f'{name}, {title}', ('Right answer', 'Cases', 'Needed', *policies), [
                (side, r['cases'], r['needed'], *(r['correct'][p] for p in policies)) for side, r in reading['sides'].items()]+[
                ('reading', '', '', *(reading['reading'][p] for p in policies))]))
    tables.append((f'{name}: the right answer against the answer given', ('Policy', 'Right answer', *(f'gave "{a}"' for a in answers)), [
        (p, right, *(middle['table'][p][right][given] for given in answers)) for p in policies for right in answers]))
    return tables


def markdown(summary):
    lines, policies = ['# E2: labels, rule and permittivity gaps', '', 'Written by `experiments/tell_missed_from_ambiguous/report.py`.', ''], SEARCHING+FIXED

    def table(title, head, rows):
        lines.extend([f'## {title}', '', '| '+' | '.join(head)+' |', '|'+'---|'*len(head)]+['| '+' | '.join(map(str, r))+' |' for r in rows]+[''])

    labels = summary['labels']
    at = [labels['counts']]+[labels['other_limits'][k]['counts'] for k in ('discrepancy', 'p99')]         # a label may appear at one limit only
    order = [g for g in GROUP_NAMES if any(g in counts for counts in at)]
    count = lambda some: [sum(counts.get(g, 0) for g in some) for counts in at]
    rows = [('Default failed, search passed', *count(C.DEFAULT_FAILED))]+[('of these: '+GROUP_NAMES[g], *count([g])) for g in C.DEFAULT_FAILED]
    rows += [(GROUP_NAMES[g], *count([g])) for g in order if g not in C.DEFAULT_FAILED]
    others = [labels['other_limits'][k] for k in ('discrepancy', 'p99')]
    changes = lambda key: ['0']+[', '.join(f'{n} ({move})' for move, n in other[key].items()) or '0' for other in others]
    rows += [('start 0 passes', labels['default_passes'], *(other['default_passes'] for other in others)),
             ('cases whose right answer changes', *changes('right_answer_changes')), ("cases whose start 0 changes between passing (True) and not", *changes('default_pass_changes'))]
    table('Labels of the searched cases, and the same cases at two other limits (no verdict)', ('Label', 'Cases', '1.21 N', '99% point'), rows)
    percent = lambda r: f"{100*r['stuck']/r['cases']:.0f}%" if r['cases'] else ''
    table('The stuck share: how often no start passes, on the MANY cases searched', ('How the cases were chosen', 'Cases', 'Stuck', 'Share'), [
        (name, r['cases'], r['stuck'], percent(r)) for name, r in labels['stuck_share'].items()])
    for budget, part in summary['rule'].items():
        for key, title in (('pass_line', 'pass-line groups'), ('all_cases', 'all searched cases')):
            if part[key]:
                table(f'Right answers at {budget} starts, {title}', ('Label', 'Cases', *policies), [
                    (GROUP_NAMES[g], part[key][g]['cases'], *(part[key][g]['correct'][p] for p in policies)) for g in GROUP_NAMES if g in part[key]])
        table(f'What the budget of {budget} starts finds, all searched cases', (
            'Label', 'Cases', 'Holds a passing state', "A passing state differs from start 0's end", 'Finite changes alter the answer'), [
            (GROUP_NAMES[g], r['cases'], r['holds_a_passing_state'], f"{r['a_passing_state_differs_from_start_0']} of {r['start_0_has_a_valid_end']}",
             r['finite_changes_alter_the_answer']) for g in GROUP_NAMES if g in part['readings'] for r in [part['readings'][g]]])
        if part['costs']:
            at_one = part['failed_calls_at_one']
            table(f'Cost at {budget} starts over the pass-line cases, in factorisations', ('Price of 8 traces', *policies), [
                (name, *(f'{costs[p]:,.0f}' for p in policies)) for name, costs in part['costs'].items()]+[
                (f'{name}, each failed call at one factorisation', *(f'{costs[p]:,.0f}' for p in policies)) for name, costs in at_one['costs'].items()]+[
                ('failed calls behind it', *(at_one['failed_calls'][p] for p in policies)),
                ('fits with unknown work behind it', *(part['fits_with_unknown_work'][p] for p in policies)),
                ('of these, without any counts (no bound)', *(at_one['fits_without_counts'][p] for p in policies))])
        for tables in middle_tables(part['middle'], budget, policies), middle_tables(
                part['middle_first_40'], budget, policies, ', the first 40 seeds, as first planned'):
            for title, head, rows in tables:
                table(title, head, rows)
        if 'verdict' in part:
            table('The pass line', ('Part', 'Holds'), [(k.replace('_', ' '), 'yes' if v else 'no') for k, v in part['verdict'].items()]+[
                ('the cost test changes with each failed call at one factorisation', 'yes' if part['failed_calls_at_one']['cost_test_changes'] else 'no')]+[
                (f"{k.replace('_', ' ')}: whatever the failed calls cost", 'decided' if v else 'UNDECIDED')
                for k, v in part['failed_calls_at_one']['cost_test_decided'].items()]+[
                (f'fits with unknown work: {p}', part['fits_with_unknown_work'][p]) for p in ('rule', 'always compute', 'always measure')])
    gaps, listed = summary['gaps'], lambda counts: ', '.join(f'{n} {name}' for name, n in counts.items()) or 'none'
    three = lambda kind: f"{gaps['overstated']['fit'][kind]} of {gaps['complete_candidates']} (twice the resolution: {gaps['overstated']['fine'][kind]})"
    table('The permittivity gap', ('Read-out', 'Value'), [
        ('single-start G at least 3 times many-start G', three('gap')), ('the same for the excess', three('excess')),
        *((f"area of the state behind G over {name}'s: smallest, median, largest", ', '.join(f'{v:.2f}' for v in gaps['area_behind_the_gap'][key] or []) or 'none')
          for key, name in (('over_rival', 'the rival'), ('over_object_1', 'object 1'))),
        ('cases: all, eligible, without a rival, not scored', f"{gaps['cases']}, {gaps['eligible_cases']}, {gaps['without_rival']}, {gaps['pairs_that_could_not_be_scored']}"),
        ('candidates: all, complete', f"{gaps['candidates']}, {gaps['complete_candidates']}"), ('incomplete candidates', listed(gaps['incomplete'])),
        ('refits: all, raised, without an accepted step, at the cap on steps, at the budget on series terms',
         f"{gaps['refits']}, {gaps['refits_raised']}, {gaps['without_a_step']}, {gaps['ended_at_cap']}, {gaps['met_budget']}"),
        ('refits whose end is left out', listed(gaps['left_out'])), ('shared starts', listed(gaps['shared']))])
    show = lambda work, key, form='{:,}': form.format(work[key]) if key in work else ''
    table('Work', ('Part', 'Fits', 'Factorisations', 'Right-hand sides', 'Reciprocal', 'With unknown work', 'Core hours', 'Wall hours'), [
        (name, show(w, 'fits'), *(show(w, k) for k in WORK), w['unknown_work'], show(w, 'hours', '{:.1f}'), show(w, 'wall_hours', '{:.1f}'))
        for part, name in WORK_NAMES.items() for w in [summary['work'][part]]])
    ends = {name: dict(summary['work'][part]['ends'], met_budget=summary['work'][part]['met_budget']) for part, name in (('part_a', 'Part A'), ('part_b', 'Part B'))}
    table('Ends of the fits', ('Part', *C.KINDS, 'numerical stops', 'runner exceptions', 'met the budget'), [(name, *e.values()) for name, e in ends.items()])
    lines.append("A numerical stop returns a state, which is counted by its kind too. A fit that met the budget on its series terms is one of the numerical stops. Part C's refits: "
                 f"{summary['work']['part_c']['numerical_stops']} numerical stops, {gaps['refits_raised']} raised.\n")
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
    work = dict(part_a=table_work(out/'fits.csv.gz'), part_b=table_work(out/'rule_fits.csv.gz'), **gap_work(gaps), **other_work(labels, truths))
    for part in ('part_a', 'part_b', 'part_c'):
        work[part]['wall_hours'] = wall.get(part, 0)/3600
    rule = answers['summary']
    summary = dict(labels=dict(counts=labels['counts'], groups=labels['groups'], blocks=labels['blocks'], complete=labels['complete'],
                               default_passes=sum(c['default_passes'] for c in searched), stuck_share=stuck_share(labels), other_limits=other_limits(labels)),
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
