"""The report of a finished run in words, tables and figures (plan 02). It reads ``report.json``, which the pinned ``numbers.py``
wrote, and nothing else of the run but the code that ``run.json`` names. It selects, scores and counts nothing: rows of no
case are left out, and a state that stands at several budgets is one line. So its wording and layout may change after the launch.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.report --out <run> --figures <folder>

It writes ``report.md`` in the run folder, with its own SHA-256 and commit, and three figures.
"""
import argparse
import hashlib
import json
from pathlib import Path

from . import outcomes as O                       # first: limits the threads

from . import cases as K
from . import inputs as I
from . import readings as Rd
from .readings import ERRORS, FAMILY_NAMES, METHOD_NAMES


# --- what it reads -----------------------------------------------------------------------------------------------------------

def read_numbers(out):
    """``report.json``. Refused if it is missing or if other pinned code than the run's wrote it."""
    for name, maker in (('run.json', 'the launcher'), ('report.json', 'numbers.py')):
        if not (out/name).exists():
            raise ValueError(f'{out/name} is missing: {maker} writes it.')
    s, kept = json.loads((out/'report.json').read_text()), json.loads((out/'run.json').read_text())
    if s['written_by'].get('code_but_the_report') != kept['code_but_the_report']:
        raise ValueError(f"{out/'report.json'} was not written by the pinned code that run.json names: run numbers.py again.")
    if not K.is_throwaway(out) and I.changed_in_git(I.REPORT):
        raise ValueError('uncommitted code: commit report.py first')
    return s


def provenance(out):
    """This file's digest and last commit, and whether it changed since the launch: all other code is what ``run.json`` names."""
    return dict(sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), commit=I.last_commit(I.REPORT), changed=I.code_digest() != json.loads((out/'run.json').read_text())['code'])


# --- markdown ----------------------------------------------------------------------------------------------------------------

def show(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, float):
        return f'{value:,.0f}' if abs(value) >= 1000 else f'{value:.3g}'
    if isinstance(value, (list, tuple)):
        return ', '.join(map(show, value))
    return f'{value:,}' if isinstance(value, int) else str(value)


def merged(items):
    """One line a state and role, with every budget at which it stands there."""
    found = {}
    for i in items:
        found.setdefault(tuple(i[k] for k in ('method', 'seed', 'layout', 'role', 'name', 'start')), dict(i, budget=[]))['budget'].append(i['budget'])
    return list(found.values())


def places(cases):
    return ', '.join(f'{c[0]} {c[1].upper()}' for c in cases) or 'none'


def markdown(s, own):
    """The report in words. ``own`` is the provenance of this file."""
    lines, first, last, r, t, pinned = [], s['first_step'], s['last'], s['readings'], s['tables'], s['pinned']
    add = lambda *text: lines.extend([*text, ''])

    def table(title, head, rows, note=None):
        rows = list(rows)
        add(f'### {title}')
        if note:
            add(note)
        if not rows:
            return add('None.')
        add('| '+' | '.join(map(str, head))+' |', '|'+'---|'*len(head), *('| '+' | '.join(show(v) for v in row)+' |' for row in rows))

    add("# The refit of E2's stuck cases in the fixed family")
    add(f"Worded by `experiments/refit_stuck_cases/report.py` (SHA-256 {own['sha256'][:12]}, commit {own['commit'][:9]}"+(', changed since the launch' if own['changed'] else '')+') '
        f"from the numbers in `report.json` (pinned code {s['written_by']['code_but_the_report'][:12]}, commit {s['written_by']['commit'][:9]}). All of it is descriptive. "
        f"The tolerances are working ones (area error below {pinned['shape']}, image error below {pinned['image']}); the user has not set them.")
    if s['development']:
        add(f"**A development run.** The lines of the readings are for the plan's {pinned['planned']['stuck']} cases ({pinned['planned']['many']} MANY) and are printed only to test the report.")

    add('## The readings')
    one, two, seven, control = r['1'], r['2'], r['7'], r['6']
    step, policy = two['first_step'], two['policy']
    say_wrong = lambda some: '; '.join(f"{w['seed']} {w['layout'].upper()} ({w['part']}: area error {w['area_error']:.3f}, image error {w['image_error']:.3f}, area ratio {w['area_ratio']:.2f})" for w in some) or 'none'
    add(f"- **2. Wrong returns at {first} starts:** {step['count']['wrong']}. {say_wrong(step['wrong'])}. **Under the policy to {last}:** {policy['count']['wrong']}. {say_wrong(policy['wrong'])}.",
        f"- **2. Differing pairs at {first} starts:** {step['count']['differing']}. {places(step['differing'])}. **Under the policy to {last}:** {policy['count']['differing']}. {places(policy['differing'])}.",
        f"- **1. A passing state in most cases:** any data pass at {first} starts in {one['count']} of {one['of']} MANY cases (the line is {one['line']} of {pinned['planned']['many']}: {'met' if one['holds'] else 'not met'}).",
        f"- **3. Recovered at {first} starts:** {r['3']['count']} of {r['3']['of']} cases: {r['3']['says']} (a majority of {pinned['planned']['stuck']} is {pinned['helps']}; {pinned['low_yield']} or fewer is low yield).",
        f"- **3b. Wrong returns against recovered cases at {first} starts:** {r['3b']['wrong']} against {r['3b']['recovered']}."+(' **A return cannot be trusted without the truth.**' if r['3b']['outnumber'] else ''),
        f"- **6. Control:** of {control['all']['cases']} cases, {control['all']['with_an_end']} had an end that does not pass, {control['all']['with_a_candidate']} a candidate from such an end, "
        f"{control['all']['with_a_differing_candidate']} a differing candidate"+(f": {places(control['named'])}." if control['named'] else '.'),
        f"- **7. No candidate of A through the extension:** {seven['count']} of the {seven['of']} cases whose truth passes (from {seven['line']} of {pinned['planned']['truth_passes']} on, the source's directed search is to be discussed): "
        f"{places(seven['cases'])}. Not recovered under the policy: {seven['not_recovered']} ({', '.join(f'{k}: {v}' for k, v in seven['split'].items()) or 'none'}). "
        f"Of these, the cold loop recovered {places(seven['recovered_by_cold'])}; the reference {places(seven['recovered_by_the_reference'])}; apart, the 9-number family {places(seven['recovered_by_the_wider_family'])}.",
        '- **4 and 5** are the paired counts and the bins below. No line says what does the work, and no threshold is read.')
    table(f'Beside reading 1, at {first} starts', ('Cases', 'Of', 'Any data pass', 'A candidate', 'Recovered'), [(k, v['cases'], v['data_pass'], v['candidate'], v['recovered']) for k, v in one['beside'].items() if v['cases']])

    add('## Part A: the refits of the stored ends')
    head = ('Starts', 'Cases', 'Of', *O.OUTCOMES, *(f'flag: {f}' for f in O.FLAGS), 'More than one group', 'Returned but not trusted')
    counted = lambda k, by: [(k, kind, v['cases'], *(v['outcomes'][o] for o in O.OUTCOMES), *(v['flags'][f] for f in O.FLAGS), v['more_than_one_group'], v['distrusted']) for kind, v in by.items() if v['cases']]
    table('Outcomes without the truth', head, [row for k in s['budgets'] for row in counted(k, t['main'][str(k)])], 'Each pool settled on its own.')
    table('Cases by the first tested budget with a candidate (0: none)', ('Cases', 'Budgets'), [(kind, ', '.join(f'{k}: {n}' for k, n in v.items())) for kind, v in t['first_budget'].items() if v])
    head = ('Starts', 'Cases', 'Of', *Rd.STANDINGS, *(f'wrong: {p}' for p in Rd.WRONG_PARTS), 'Returned', 'Shape recovered', *(f'area error below {x}' for x in pinned['shown']))
    stood = lambda k, by: [(k, kind, v['cases'], *(v['standings'][x] for x in Rd.STANDINGS), *(v['wrong_parts'][p] for p in Rd.WRONG_PARTS), v['returned'], v['shape_recovered'],
                            *(v['area_error_below'][str(x)] for x in pinned['shown'])) for kind, v in by.items() if v['cases']]
    table('Recovery', head, [row for k in s['budgets'] for row in stood(k, s['main'][str(k)])])
    table(f"The cases that went on past {first}, with their own denominator", head, [row for k in s['after'] for row in stood(k, s['went_on'][str(k)])])
    table(f'All cases under the policy "stop at {first} with a candidate, else go on"', head, [row for k in s['after'] for row in stood(k, s['policy'][str(k)])], 'These are not full pools for every case.')
    table('The work of the policy, the mean of a case', ('Starts', 'Cases', 'Added factorisations', 'Added seconds', 'From scratch, factorisations', 'From scratch, seconds'),
          [(k, kind, v['added']['factorisations'], v['added']['seconds'], v['scratch']['factorisations'], v['scratch']['seconds']) for k in s['after'] for kind, v in t['policy'][str(k)].items() if v['cases']])
    kinds = list(t['attempts'][K.MAIN])
    table(f'Single attempts of the first {first} starts', ('Method', *kinds), [(METHOD_NAMES[m], *(v[k] for k in kinds)) for m, v in t['attempts'].items()]
          + [(f"{METHOD_NAMES[K.MAIN]}, all {last} starts of the cases that went on", *(t['attempts_of_extension'][k] for k in kinds))])

    add('## Part B: the methods, pair by pair')
    add('Main is family A from E2\'s end. The methods differ in many things at once, so no cause is named.')
    for other in (K.COLD, K.DEFAULT, K.SMALLER):
        rows = sorted((p for p in s['pairs'] if p['other'] == other and p['of']), key=lambda p: (list(s['cases']).index(p['cases']), p['question'], p['budget']))
        table(f'Main against {METHOD_NAMES[other]}', ('Cases', 'Question', 'Starts', 'Of', *Rd.FOUR), [(p['cases'], p['question'], p['budget'], p['of'], *(p[x] for x in Rd.FOUR)) for p in rows])
        rows = sorted((p for p in s['work_of_pairs'] if p['other'] == other and p['of']), key=lambda p: (list(s['cases']).index(p['cases']), p['budget']))
        table(f'The work of the two, the mean of a case: main | {METHOD_NAMES[other]}',
              ('Cases', 'Starts', *(f'{w}, {c}, {u}' for c in ('added', 'scratch') for u in ('factorisations', 'seconds') for w in ('main', 'other')), 'Failed calls added, main', 'Failed calls added, other',
               'Fits with unknown work, other', 'Fits with lost counts, other'),
              [(p['cases'], p['budget'], *(p['cost'][f'{w}, {c}'][u] for c in ('added', 'scratch') for u in ('factorisations', 'seconds') for w in ('main', 'other')), p['cost']['main, added']['failed_calls'],
                *(p['cost']['other, added'][k] for k in ('failed_calls', 'fits_with_unknown_work', 'fits_with_lost_counts'))) for p in rows], 'The failed calls and the last two columns are sums over the cases.')
    table('Passing ends of the default method again', ('Seed', 'Data', 'End', 'S', 'Lowest of its case', f"Below {pinned['shape']} in area", f"Below {pinned['image']} in image", *ERRORS),
          [(d['seed'], d['layout'].upper(), d['name'], d['S'], d['lowest'], *d['clears'], *(d[e] for e in ERRORS)) for d in s['default']])

    add('## Part C: the family')
    table(f'Reach and recovery against the gap, within each family, at {first} starts', ('Family', 'Cases', 'Gap over the radius', 'Of', 'A candidate', 'Recovered'),
          [(FAMILY_NAMES[m], kind, b['bin'], b['cases'], b['candidate'], b['recovered']) for m, by in s['bins'].items() for kind, some in by.items() for b in some if b['cases']], 'Counts only: no distance threshold is read from them.')
    table('What the references from the truth say of the tested starts', ('Family of the reference', 'Tested', *Rd.VERDICTS), [(FAMILY_NAMES[v['family']], v['tested'], *(v[x] for x in Rd.VERDICTS)) for v in s['verdicts']],
          'Reached: a settled candidate group within 0.1 standard deviations of the checked, recovered reference. Open: the reference is no such point, so nothing is said of the family.')
    table('Search misses', ('Family', 'Seed', 'Data', 'Missed by', 'S of the reference', 'area_error', 'image_error'),
          [(FAMILY_NAMES[m['family']], m['seed'], m['layout'].upper(), m['missed_by'], m['S'], m['errors']['area_error'], m['errors']['image_error']) for m in s['search_misses']])
    table('A, then the 9-number family, from the lowest point above the limit', ('Pool that asks', 'Asked', 'The point is a minimum', 'A data pass', 'A checked candidate', 'Recovered'),
          [(k, v['asked'], v['point_is_a_minimum'], v['data_pass'], v['candidate'], s['wider_recovered'][k]) for k, v in t['wider'].items()], 'The truth lies in this family. Its successes are in no count of A.')
    table('Its cases', ('Seed', 'Data', 'Asked by the pools of', 'S in A', 'The point', 'area_error of the point', 'S in the wider family', 'Outcome', 'A checked candidate', *ERRORS),
          [(w['seed'], w['layout'].upper(), w['named_by'], w['point']['S'], 'a minimum above the limit' if w['point']['minimum'] else f"a stationary point: {w['point']['reason']}", w['point_errors']['area_error'], w['end']['S'],
            w['outcome'], w['candidate'], *(w['errors'][e] for e in ERRORS)) for w in s['wider']])

    add('## Part D: the control')
    keys = ('cases', 'with_an_end', 'with_a_candidate', 'with_a_differing_candidate', 'with_a_passing_state_alone', 'ends')
    table('Ends that do not pass, of the control cases', ('Data', *(k.replace('_', ' ') for k in keys)), [(k, *(control[k][x] for x in keys)) for k in ('many', 'middle', 'all')])
    table('Both sides of every differing candidate', ('Seed', 'Data', 'State', 'S', 'Area over the reference', 'Distance in standard deviations', *ERRORS),
          [(c['seed'], c['layout'].upper(), c['state'], c['S'], c['area_ratio_to_reference'], c['distance'], *(c[e] for e in ERRORS)) for c in s['control_differing']])
    table('Passing states that are no candidate', ('Seed', 'Data', 'End', 'Outcome', 'S', 'Area over the reference'), [(p['seed'], p['layout'].upper(), p['name'], p['outcome'], p['S'], p['area_ratio_to_reference']) for p in s['control_passing']])

    add('## Every case')
    short = {Rd.RECOVERED: 'recovered', Rd.WRONG: '**wrong return**', O.DIFFERING: '**differing pair**', O.PASSING_ONLY: 'passing state only', O.ABOVE: 'above the limit', O.UNCHECKED: 'not checked', O.NOTHING: 'nothing'}
    table(f'One line a case; the errors are those of the return under the policy to {last}', ('Seed', 'Data', 'Truth passes', 'Both layouts', 'c2 over radius', 'Gap A', 'Gap smaller', '1 start', f'{first} starts', 'Policy', 'First budget', 'S', *ERRORS,
                                                                                             'Half-width of log area', 'Not trusted', f'Cold, {first}', f'Smaller, {first}', 'Reference says of main', 'Wider'),
          [(c['seed'], c['layout'].upper(), c['truth_passes'], c['both_layouts'], c['c2'], c['gap'], c['gap_small'], *(short[c['standings'][x]] for x in ('1', 'first', 'last')), c['first_budget'], c['S'],
            *((c['errors'] or {}).get(e) for e in ERRORS), c['half_width'], '; '.join(c['distrust'] or []), short[c['standings'][K.COLD]], short[c['standings'][K.SMALLER]],
            c['says_of_the_last_pool'], '; '.join(f"{'recovered' if w['recovered'] else 'a candidate' if w['candidate'] else 'none'} from {show(w['named_by'])}" for w in c['wider'])) for c in s['table']])
    row = lambda i: (METHOD_NAMES[i['method']], i['seed'], i['layout'].upper(), i['budget'], i['role'], i['name'], i['start'], i['S'], *(i[e] for e in ERRORS))
    head = ('Method', 'Seed', 'Data', 'Starts', 'What', 'End', 'Start', 'S', *ERRORS)
    table('Candidate groups that miss the tolerances, beside the returned ones', head, map(row, merged(s['flagged'])))
    note = 'In the cold loop and the smaller family a point above the limit is provisional: it had no local check and is not called a minimum.'
    table('Passing states of cases without a candidate, and the lowest points above the limit', head, map(row, merged(s['shown'])), note)

    add('## Work and times')
    table('Work done, each task once', ('Part', 'Data', 'Records', 'Factorisations', 'Right-hand sides', 'Reciprocal', 'Failed calls', 'Unknown work', 'Lost counts', 'Core hours', 'Slowest, seconds'),
          [(part, layout.upper(), w['records'], w['factorisations'], w['forward_right_hand_sides'], w['reciprocal_right_hand_sides'], w['failed_calls'], w['fits_with_unknown_work'], w['fits_with_lost_counts'], w['seconds']/3600, w.get('slowest')) for part, by in
           [*s['work'].items(), ('references from the truth, charged apart', s['reference_work']), ('data checks of the simulated object, in no cost above', s['truth_check_work'])] for layout, w in by.items() if w['records']])
    table('Wall time of the parts', ('Part', 'Began', 'Seconds', 'Workers', 'Ended'), [(p['part'], p['began'], p['seconds'], p['workers'], p['ended']) for p in s['times']])
    return '\n'.join(lines)


# --- the figures ---------------------------------------------------------------------------------------------------------------

def figures(s, folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from experiments.join_measured_views import report as palette
    from experiments.quantify_shape_uncertainty.report import save, style
    shades = {Rd.RECOVERED: palette.BLUE, Rd.WRONG: palette.ORANGE, O.DIFFERING: '#f3b08f', O.PASSING_ONLY: palette.GREEN, O.ABOVE: palette.MUTED, O.UNCHECKED: '#d9c9a3', O.NOTHING: palette.SPINE}
    # 1. Where the cases stand at each budget.
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.6), facecolor=palette.SURFACE, squeeze=False)
    for kind, ax in zip(('MANY', 'MIDDLE'), axes[0]):
        bars = [(str(k), s['main'][str(k)][kind]) for k in s['budgets']]+[(f'to {k}', s['policy'][str(k)][kind]) for k in s['after']]
        for y, (_, v) in enumerate(bars):
            left = 0
            for name, colour in shades.items():
                n = v['standings'][name]
                if n:
                    ax.barh(y, n, left=left, color=colour, edgecolor=palette.SURFACE, height=.66, zorder=3)
                    ax.text(left+n/2, y, n, ha='center', va='center', fontsize=8.5, color=palette.INK if name in (O.DIFFERING, O.UNCHECKED, O.NOTHING) else palette.SURFACE, zorder=4)
                left += n
        style(ax, palette, f"{kind}, {s['cases'][kind]} cases")
        ax.set_yticks(range(len(bars)))
        ax.set_yticklabels([name for name, _ in bars])
        ax.invert_yaxis()
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_xlabel('stuck cases', fontsize=9.5, color=palette.MUTED)
        ax.set_ylabel('starts', fontsize=9.5, color=palette.MUTED)
    names = {O.PASSING_ONLY: 'a passing state only', O.ABOVE: 'above the limit'}
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=names.get(n, n)) for n, c in shades.items()], loc='lower center', ncol=7, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, "E2's stuck cases after the refit in family A", f"Pools up to {s['first_step']} starts; beyond, the policy \"stop at {s['first_step']} with a candidate, else go on\".", folder/'standings_by_starts.png', 1.05)
    # 2. The errors of the returned candidates.
    fig, ax = plt.subplots(1, 1, figsize=(8.2, 4.8), facecolor=palette.SURFACE)
    returned, shape, image = s['returned_errors'], s['pinned']['shape'], s['pinned']['image']
    for c in returned:
        colour = palette.BLUE if c['layout'] == 'many' else palette.GREEN
        ax.plot(c['area_error'], c['image_error'], marker='o', ms=6.5, ls='', color=colour if c['truth_passes'] else 'none', mec=colour, mew=1.2, alpha=.85, zorder=4)
    ax.axvline(shape, color=palette.INK, lw=1., ls=(0, (4, 3)), zorder=2)
    ax.axhline(image, color=palette.INK, lw=1., ls=(0, (4, 3)), zorder=2)
    style(ax, palette, '')
    ax.set_xlim(0, max([1.3*shape, *(1.08*c['area_error'] for c in returned)]))
    ax.set_ylim(0, max([1.2*image, *(1.08*c['image_error'] for c in returned)]))
    ax.set_xlabel('area error', fontsize=9.5, color=palette.MUTED)
    ax.set_ylabel('image error of the material map', fontsize=9.5, color=palette.MUTED)
    ax.grid(color=palette.SPINE, lw=.6, alpha=.6, zorder=1)
    dot = lambda colour, full, label: Line2D([], [], marker='o', ls='', ms=7, color=colour if full else 'none', mec=colour, label=label)
    fig.legend(handles=[dot(palette.BLUE, True, 'MANY'), dot(palette.GREEN, True, 'MIDDLE'), dot(palette.MUTED, False, 'the simulated object fails the check')], loc='lower center', ncol=3, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, f"The {s['policy'][str(s['last'])]['all']['returned']} returned candidates beside the simulated object", f'Dashed: the working tolerances {shape:.2f} and {image:.2f}. Recovered is the lower left corner.', folder/'errors_of_the_returns.png', 1.05)
    # 3. Reach against the work from scratch.
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.4), facecolor=palette.SURFACE, squeeze=False)
    colours = {K.MAIN: palette.BLUE, K.COLD: palette.ORANGE, K.SMALLER: palette.GREEN, K.DEFAULT: palette.MUTED}
    for cost, ax in zip(('added', 'scratch'), axes[0]):
        for method, colour in colours.items():
            points = [(work, cases) for _, work, cases in s['reach'][cost][method]]
            ax.plot(*zip(*points), marker='o', ms=6, lw=1.6, color=colour, label=METHOD_NAMES[method], zorder=4, clip_on=False)
        style(ax, palette, 'Added work' if cost == 'added' else 'From scratch')
        ax.set_xscale('log')
        ax.set_ylim(0, max(s['cases']['all'], 1))
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_xlabel('factorisations a case, mean', fontsize=9.5, color=palette.MUTED)
        ax.grid(color=palette.SPINE, lw=.6, alpha=.6, zorder=1)
    axes[0][0].set_ylabel(f"cases with a passing state, of {s['cases']['all']}", fontsize=9.5, color=palette.MUTED)
    fig.legend(*axes[0][0].get_legend_handles_labels(), loc='lower center', ncol=4, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, 'Cases reached against work', f"Each point is one budget: {', '.join(map(str, s['budgets']))} starts.", folder/'reach_against_work.png', 1.05)


# --- the program -----------------------------------------------------------------------------------------------------------------

def report(out, folder):
    s = read_numbers(out)
    (out/'report.md').write_text(markdown(s, provenance(out))+'\n')
    figures(s, folder)
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--figures', type=Path)
    a = parser.parse_args()
    try:
        report(a.out, a.figures or a.out)
    except ValueError as wrong:
        parser.error(str(wrong))
    print(f"written: {a.out/'report.md'}")


if __name__ == '__main__':
    main()
