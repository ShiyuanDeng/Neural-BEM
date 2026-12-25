"""The read-outs of U1 and U2 (plan 01, Parts B and C). THE ONLY CODE HERE THAT READS THE TRUTH, and only to describe.

It reads the committed tables of a finished run and changes none of them.

    PYTHONPATH=solvers:. python -m experiments.quantify_shape_uncertainty.report --out <run> [--figures <folder>]

Writes ``summary.json`` and ``summary.md`` in the run folder and three figures in the figures folder (default: the run
folder). Every number stands with its count, all pools beside trusted pools, and FEW apart.
"""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

from . import pools as P                          # first: limits the threads

import numpy as np

from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous.pool import write_json
from experiments.tell_missed_from_ambiguous.report import GROUP_NAMES

from . import rule_again as RA
from .refit import OUTCOMES

LAYOUTS = ('few', 'middle', 'many')
NO_ROW = 'no supported answer'
ROW_ORDER = (1, 2, 3, 4, 5, P.EMPTY, NO_ROW)
W2_ORDER = ('above 0.05', 'above 0.01', 'equal to 0.01', 'below 0.01', 'no pair', NO_ROW, 'no candidate')


def packed(path):
    with gzip.open(path, 'rt') as handle:
        return json.load(handle)


def flat(case, density=P.FLAT, resolution='fit'):
    return case['reading']['readings'][resolution]['densities'][density]


def row_name(case, density=P.FLAT, resolution='fit'):
    row = flat(case, density, resolution)['row']
    return NO_ROW if row is None else row


def trusted(cases):
    return [c for c in cases if c['reading']['trusted']]


def quartiles(values):
    """(count, smallest, quartiles, largest), or None."""
    return dict(count=len(values), values=[float(v) for v in np.percentile(values, (0, 25, 50, 75, 100))]) if len(values) else None


def by_layout(cases, function):
    return {layout: function([c for c in cases if c['layout'] == layout]) for layout in LAYOUTS}


# --- Part B: U1 ---------------------------------------------------------------------------------------------

def outcomes(cases):
    """1. The five outcomes, the pools and their groups, by data size and E2's label."""
    result = {}
    for layout in LAYOUTS:
        for label in GROUP_NAMES:
            some = [c['reading'] for c in cases if (c['layout'], c['label']) == (layout, label)]
            if some:
                total = sum((Counter(r['outcomes']) for r in some), Counter())
                result[f'{layout}: {GROUP_NAMES[label]}'] = dict(
                    pools=len(some), ends=sum(r['passing_ends'] for r in some), outcomes={o: total[o] for o in OUTCOMES},
                    reasons=dict(sum((Counter(r['reasons']) for r in some), Counter())),
                    **{s: sum(r['status'] == s for r in some) for s in (P.COMPLETE, P.PARTIAL, P.EMPTY)},
                    groups=dict(sorted(Counter(len(r['groups']) for r in some if r['passing_ends']).items())),
                    pairs=sum(bool(r['pairs']) for r in some), multiple_matches=sum(len(r['multiple_matches']) for r in some),
                    ends_moved_apart=sum(r['ends_moved_apart'] for r in some))
    return result


def rows_of(cases):
    """3. The rows of these pools; rows 1 and 2 split by complete and partial."""
    result = {}
    for density in P.DENSITIES:
        for resolution in P.RESOLUTIONS:
            names = Counter(row_name(c, density, resolution) for c in cases)
            split = Counter((row_name(c, density, resolution), c['reading']['status']) for c in cases)
            result[f'{density}, {resolution}'] = dict(counts={str(n): names[n] for n in ROW_ORDER},
                                                      partial={str(n): split[n, P.PARTIAL] for n in (1, 2)})
    return result


def w2_counts(cases):
    """Step 4: the classes of w2 of the cases labelled ambiguous, under each density."""
    def name(c, density, resolution):
        one = flat(c, density, resolution)
        return 'no candidate' if one['supported_answer'] is None else NO_ROW if not one['supported_answer'] else P.w2_class(one['w2'])
    counted = lambda density, resolution: Counter(name(c, density, resolution) for c in cases)
    return {f'{density}, {resolution}': {n: counted(density, resolution)[n] for n in W2_ORDER} for density in P.DENSITIES for resolution in P.RESOLUTIONS}


def row_changes(cases):
    """Pools whose row changes between densities, among those read under all three, and between the resolutions."""
    read = [c for c in cases if all(flat(c, d)['supported_answer'] for d in P.DENSITIES)]
    listed = lambda some, other: [[c['seed'], c['layout'], c['label'], row_name(c), row_name(c, *other)] for c in some if row_name(c) != row_name(c, *other)]
    return dict(pools_read_under_all_three=len(read), **{d: listed(read, (d, 'fit')) for d in P.DENSITIES if d != P.FLAT},
                twice_the_resolution=listed(cases, (P.FLAT, 'fine')))


def case_line(case):
    """One case of the full table."""
    r, fit = case['reading'], case['reading']['readings']['fit']
    return dict(seed=case['seed'], layout=case['layout'], label=case['label'], status=r['status'], ends=r['passing_ends'], groups=len(r['groups']),
                pairs=len(r['pairs']), rows={d: row_name(case, d) for d in P.DENSITIES}, w2={d: flat(case, d)['w2'] for d in P.DENSITIES},
                second={d: flat(case, d)['second'] for d in P.DENSITIES}, log_odds={d: flat(case, d)['log_odds'] for d in P.DENSITIES}, width=fit['width'],
                passing_span=fit['passing_span'], area_span=r['area_span'], trusted=r['trusted'], near_support_edge=any(g['near_support_edges'] for g in r['groups']),
                one_answer=r['status'] == P.COMPLETE and len(r['groups']) == 1, reasons=r['reasons'])


def gap_counts(cases):
    """5. The gaps in S, added up over the pools."""
    result = {}
    for resolution in P.RESOLUTIONS:
        for kind in ('stored', 'candidates', 'across'):
            some = [c['gaps'][resolution][kind] for c in cases if c['gaps'][resolution][kind]]
            result[f'{kind}, {resolution}'] = dict(pools=len(some), **{k: sum(g[k] for g in some) for k in ('ends', 'above_c95_1', 'above_c95_p', 'negative')},
                                                   highest=max((g['highest'] for g in some), default=None))
    return result


def family_counts(families):
    """6. The pairs that A and D find, both ways, and check C beside A."""
    rows = families['D']
    by = {layout: dict(Counter(r['pair'] for r in rows if r['layout'] == layout)) for layout in LAYOUTS}
    differ = [r for r in rows if r['pair'] in ('in A only', 'in D only')]
    compared = [r for r in rows if r['row_agrees'] is not None]
    both = [r for r in families['C'] if r['C'] and r['outcome'] == OUTCOMES[0]]
    ratio = [r['C']['area']/r['A']['area'] for r in both]
    nothing = [[r['seed'], r['layout']] for r in rows if not r['D']['groups']]
    return dict(pairs=by, cases_without_a_candidate_in_D=nothing, cases_that_differ=[[r['seed'], r['layout'], r['pair'], r['D']['status']] for r in differ],
                D_row_compared=len(compared), D_row_agrees=sum(r['row_agrees'] for r in compared), sampled=sum(r['sampled'] for r in rows),
                C=dict(cases=len(families['C']), outcomes=dict(Counter(r['outcome'] for r in families['C'])), S_lower_by=quartiles([r['A']['S']-r['C']['S'] for r in both]),
                       area_over_A=quartiles(ratio), width_over_A=quartiles([r['C']['width']/r['A']['width'] for r in both])))


# --- Part C: U2 ---------------------------------------------------------------------------------------------

def spreads_of(spreads):
    """The spread at the best candidates of some pools."""
    inside = lambda key: quartiles([s[key]/s['draws'] for s in spreads if s[key] is not None])
    of = lambda key: quartiles([s[key] for s in spreads if s[key] is not None])
    return dict(pools=len(spreads), full_width_log_area=of('full_width_log_area'), at_least_log_1_3=sum(s['full_width_log_area'] >= P.WIDE for s in spreads),
                half_width_log_area=of('half_width_log_area'), sd_log_permittivity=of('sd_log_permittivity'), correlation=of('correlation'), multiplier=of('multiplier'),
                inside_at_multiplier=inside('inside_at_multiplier'), at_least_94_5_percent=sum(s['inside_at_multiplier'] is not None and s['inside_at_multiplier'] >= .945*s['draws'] for s in spreads),
                inside_at_1_96=inside('inside_at_1_96'), largest_sd_move_over_radius=quartiles([s['largest_sd_move']/s['radius'] for s in spreads]),
                sd_log_area_permittivity_held=of('sd_log_area_permittivity_held'), sd_log_permittivity_area_held=of('sd_log_permittivity_area_held'),
                area_growth=of('area_growth'), permittivity_growth=of('permittivity_growth'), sd_log_permittivity_outline_held=of('sd_log_permittivity_outline_held'))


def spread_tables(spreads):
    result = {}
    for status in (P.COMPLETE, P.PARTIAL):
        for name, keep in (('all', lambda s: True), ('trusted', lambda s: not s['distrust'])):
            some = [s for s in spreads if s['status'] == status and keep(s)]
            result[f'{status}, {name}'] = dict(by_layout=by_layout(some, spreads_of), by_label={f"{layout}: {GROUP_NAMES[label]}": spreads_of(rows) for layout in LAYOUTS for label in GROUP_NAMES
                                               for rows in [[s for s in some if (s['layout'], s['label']) == (layout, label)]] if rows})
    return result


# --- the truth, to describe ------------------------------------------------------------------------------------

def beside_truth(cases):
    """The area of each candidate over the true area, and whether the heavier side of the pair behind w2 is the nearer one."""
    ratios, pairs = {layout: [] for layout in LAYOUTS}, []
    for case in cases:
        groups = case['reading']['groups']
        true = S.draw_truth(case['seed'])[0].area
        ratio = [g['area']/true for g in groups]
        ratios[case['layout']] += ratio
        weights = flat(case)['weights']
        apart = P.pairs([g['area'] for g in groups])
        if apart:
            i, j = sorted(max(apart, key=lambda p: min(weights[p[0]], weights[p[1]])), key=lambda k: -weights[k])
            pairs.append(dict(seed=case['seed'], layout=case['layout'], heavier=ratio[i], lighter=ratio[j], weights=[weights[i], weights[j]],
                              heavier_is_nearer=abs(np.log(ratio[i])) < abs(np.log(ratio[j]))))
    return dict(area_over_true={layout: quartiles(r) for layout, r in ratios.items()}, pairs=pairs,
                heavier_is_nearer=f"{sum(p['heavier_is_nearer'] for p in pairs)} of {len(pairs)}")


# --- the summary --------------------------------------------------------------------------------------------------

def summarise(out):
    pools, rule, spreads = packed(out/'pools.json.gz'), json.loads((out/'rule_again.json').read_text()), packed(out/'spreads.json.gz')
    families, work = json.loads((out/'families.json').read_text()), json.loads((out/'work.json').read_text())
    label = pools['label']
    ambiguous = [c for c in label if c['outcome'] == 'ambiguous']
    both = lambda cases, function: dict(all=by_layout(cases, function), trusted=by_layout(trusted(cases), function))
    checks = packed(out/'checks.json.gz')
    with_J = [max((e for e in c['J_errors'] if e is not None), default=None) for c in checks if 'J_errors' in c]
    return dict(
        cases=len(label), ambiguous=len(ambiguous), outcomes=outcomes(label), rows=both(label, rows_of), rows_ambiguous=both(ambiguous, rows_of),
        w2_ambiguous=both(ambiguous, w2_counts), row_changes=row_changes(label), table=[case_line(c) for c in sorted(label, key=lambda c: (c['outcome'] != 'ambiguous', LAYOUTS.index(c['layout']), c['seed']))],
        rule=rule['budgets'], gaps=by_layout(label, gap_counts), families=family_counts(families), families_by_case=families['D'], C_by_case=families['C'],
        rare_ends=families['rare_ends'],
        rule_pools={budget: dict(status=dict(Counter(c['reading']['status'] for c in cases)), groups=dict(sorted(Counter(len(c['reading']['groups']) for c in cases).items())),
                                 outcomes=dict(sum((Counter(c['reading']['outcomes']) for c in cases), Counter()))) for budget, cases in pools.items() if budget != 'label'},
        checks=dict(candidates=len(checks), minimum=sum(c['minimum'] for c in checks), reasons=dict(Counter(c['reason'] for c in checks if c['reason'])),
                    largest_J_error=max((e for e in with_J if e is not None), default=None), J_errors_above_1e_6=sum(e is not None and e > 1e-6 for e in with_J),
                    columns_without_a_difference=sum(e is None for c in checks for e in c.get('J_errors', ())),
                    largest_H_difference=max((c['H_difference'] for c in checks if 'H_difference' in c), default=None),
                    small_steps_missing=sum(16-c['small_steps'] for c in checks if 'small_steps' in c),
                    near_a_slide=sum(c['normal_move_ratio'] < 0.05 or c['normal_move_rank'] < 7 for c in checks if 'normal_move_rank' in c),
                    normal_move_ratio=quartiles([c['normal_move_ratio'] for c in checks if 'normal_move_ratio' in c])),
        spreads=spread_tables(spreads), work=work, truth=dict(reads_truth=True, **beside_truth(label)))


# --- markdown -------------------------------------------------------------------------------------------------------

def show(value, form='{:.3g}'):
    if value is None:
        return ''
    if isinstance(value, dict) and 'values' in value:
        return f"{' / '.join(form.format(v) for v in value['values'])} ({value['count']})"
    if isinstance(value, dict):
        return ', '.join(f'{k}: {v}' for k, v in value.items()) or 'none'
    return form.format(value) if isinstance(value, float) else str(value)


def markdown(s):
    lines = ['# U1 and U2: weights and spreads of the candidates in the 7-number family', '', 'Written by `experiments/quantify_shape_uncertainty/report.py`. '
             'Descriptive only: no E2 label changes. Five numbers in a cell are the smallest, the quartiles and the largest, with their count.', '']

    def table(title, head, rows):
        lines.extend([f'## {title}', '', '| '+' | '.join(head)+' |', '|'+'---|'*len(head)]+['| '+' | '.join(show(v) for v in r)+' |' for r in rows]+[''])

    differ = s['families']['cases_that_differ']
    lines += [f"**Check D:** {len(differ)} case{'s' if len(differ) != 1 else ''} where A and D differ in the pairs they find"
              + (': '+'; '.join(f'{seed} {layout} ({pair}, D {status})' for seed, layout, pair, status in differ) if differ else '')+'.', '']
    nothing = s['families']['cases_without_a_candidate_in_D']
    if nothing:
        lines += [f"In {len(nothing)} of {len(s['families_by_case'])} cases D has no candidate, so it says nothing of a pair there: "+', '.join(f'{seed} {layout}' for seed, layout in nothing)+'.', '']
    table('1. Outcomes of the refits in the label pools', ('Data and label', 'Pools', 'Ends', *OUTCOMES, 'Complete', 'Partial', 'Empty', 'Groups a pool', 'Pools with a pair', 'Moved 1.3 apart'), [
        (name, r['pools'], r['ends'], *(r['outcomes'][o] for o in OUTCOMES), r[P.COMPLETE], r[P.PARTIAL], r[P.EMPTY], r['groups'], r['pairs'], r['ends_moved_apart']) for name, r in s['outcomes'].items()])
    for key, title in (('rows_ambiguous', "cases labelled ambiguous"), ('rows', 'all label pools')):
        for kind in ('all', 'trusted'):
            table(f'3. Rows, {title}, {kind} pools', ('Data', 'Density and resolution', *(str(n) for n in ROW_ORDER), 'of 1 and 2: partial'), [
                (layout, name, *(r['counts'][str(n)] for n in ROW_ORDER), f"{r['partial']['1']} and {r['partial']['2']}") for layout in LAYOUTS for name, r in s[key][kind][layout].items()])
    lines += ['Rows: '+'; '.join(f'{k} = {v}' for k, v in P.ROWS.items())+'.', '']
    table('Step 4: the largest weaker side of a differing pair, cases labelled ambiguous', ('Data', 'Density and resolution', *W2_ORDER), [
        (layout, name, *(r[n] for n in W2_ORDER)) for layout in LAYOUTS for name, r in s['w2_ambiguous']['all'][layout].items()])
    changes = s['row_changes']
    lines += [f"Rows between densities, {changes['pools_read_under_all_three']} pools read under all three: "+'; '.join(
        f'{name}: {len(changes[name])} change' for name in (P.SIZE, P.SIMULATION))+f". At twice the resolution: {len(changes['twice_the_resolution'])} change.", '']
    number = lambda d: ' / '.join(show(d[k]) or '-' for k in P.DENSITIES)
    table('Every pool with passing ends', ('Case', 'Label', 'Pool', 'Ends', 'Groups', 'Rows', 'w2', 'Second weight', 'Log odds', 'Width', 'Passing span (diagnostic)', 'Span across groups', 'Trusted'), [
        (f"{c['seed']} {c['layout']}", GROUP_NAMES[c['label']], c['status'], c['ends'], c['groups'], ' / '.join(str(c['rows'][d]) for d in P.DENSITIES), number(c['w2']), number(c['second']),
         number(c['log_odds']), c['width'], c['passing_span'], c['area_span'], {True: 'yes', False: 'no', None: ''}[c['trusted']]) for c in s['table'] if c['ends']])
    lines += [f"Densities in this order: {', '.join(P.DENSITIES)}. {sum(not c['ends'] for c in s['table'])} further pools have no passing end.", '']
    for budget, part in s['rule'].items():
        for key, title in (('against_e2_labels', "all cases, against E2's labels"), ('without_fallback', 'without the partial pools')):
            t = part[key]
            if not t:
                continue
            policies = list(next(iter(t['all_cases'].values()))['correct'])
            table(f'4. The rule at {budget} starts, {title}', ('Label', 'Cases', *policies), [
                (GROUP_NAMES[g], t['all_cases'][g]['cases'], *(t['all_cases'][g]['correct'][p] for p in policies)) for g in GROUP_NAMES if g in t['all_cases']]+[
                (f'cost, {price} price', '', *(f'{costs[p]:,.0f}' for p in policies)) for price, costs in (t['costs'] or {}).items()])
            if t['middle'] and t['middle']['reading']:
                table(f'The middle group at {budget} starts, {title}', ('Right answer', 'Cases', 'Needed', *policies), [
                    (side, r['cases'], r['needed'], *(r['correct'][p] for p in policies)) for side, r in t['middle']['sides'].items()]+[('reading', '', '', *(t['middle']['reading'][p] for p in policies))])
        w, changed = part['against_weighted_reference'], part['changed']
        lines += [f"At {budget} starts: "+', '.join(f'{n} on {basis}' for basis, n in part['bases'].items())+f". Against E2's rule {changed['against_E2']['cases']} answers change. On top: "
                  + '; '.join(f"{name}: {changed[name]['cases']} change, {changed[name]['no_supported_answer']} without a supported answer" for name in RA.OTHERS)+'.', '']
        policies = list(next(iter(w['all_cases'].values()))['correct']) if w['all_cases'] else []
        table(f"Against the weighted reference at {budget} starts ({w['left_out_partial']} partial left out, {w['empty_keep_e2s']} empty keep E2's)", ('Right answer', 'Cases', *policies), [
            (name, r['cases'], *(r['correct'][p] for p in policies)) for name, r in w['by_right_answer'].items()])
    table('5. Gaps in S', ('Data', 'Gap and resolution', 'Pools', 'Ends', 'Above 3.84', 'Above 15.51', 'Negative', 'Highest'), [
        (layout, name, g['pools'], g['ends'], g['above_c95_1'], g['above_c95_p'], g['negative'], g['highest']) for layout in LAYOUTS for name, g in s['gaps'][layout].items()])
    d = s['families']
    table('6. Pairs found in A and in D', ('Data', *('in A only', 'in D only', 'in both', 'in neither')), [(layout, *(d['pairs'][layout].get(n, 0) for n in ('in A only', 'in D only', 'in both', 'in neither'))) for layout in LAYOUTS])
    lines += [f"D read every end in {d['D_row_compared']} cases; its row agrees in {d['D_row_agrees']}. {d['sampled']} cases are sampled and never complete in D.",
              'D is read under the flat density only: the other two are defined for the 7 numbers of family A.', '',
              f"Check C: {d['C']['cases']} cases, outcomes {show(d['C']['outcomes'])}; S lower by {show(d['C']['S_lower_by'])}; area over A {show(d['C']['area_over_A'], '{:.4f}')}; width over A {show(d['C']['width_over_A'])}.", '']
    table('7. The ends on which a label rests alone', ('Case', 'End', 'Outcome of its refit', 'Group', 'Its weight', 'Pool', 'Trusted'), [
        (f"{r['seed']} {r['layout']}", r['name'], r['outcome'][0], r['group'] or '', number(r['weights']['fit']) if r['weights'] else '', r['pool'], str(r['trusted'])) for r in s['rare_ends']])
    table('8. New work', ('Part', 'Data', 'Records', 'Attempts', 'Retries', 'Factorisations', 'at twice the resolution', 'Right-hand sides', 'Reciprocal', 'Failed calls', 'Core hours'), [
        (part, layout, w['records'], w.get('attempts', ''), w.get('retries', ''), w['fit']['factorisations'], w['fine']['factorisations'],
         w['fit']['forward_right_hand_sides']+w['fine']['forward_right_hand_sides'], w['fit']['reciprocal_right_hand_sides']+w['fine']['reciprocal_right_hand_sides'],
         sum(w[k][n] for k in ('fit', 'fine') for n in ('failed_solves', 'failed_reciprocal_solves')), w['seconds']/3600) for part, one in s['work'].items() if isinstance(one, dict) for layout, w in one.items()])
    checks = s['checks']
    lines += [f"The checks at {checks['candidates']} first members: {checks['minimum']} are minima, not: {show(checks['reasons'])}. Largest relative error of a column of J {show(checks['largest_J_error'])}, "
              f"{checks['J_errors_above_1e_6']} above 1e-6; H at twice the resolution within {show(checks['largest_H_difference'])}.", '']
    for name, part in s['spreads'].items():
        kinds = [(layout, r) for layout, r in part['by_layout'].items()]+list(part['by_label'].items())
        table(f'U2: the best candidate of each label pool, {name}', ('Data', 'Pools', 'Full 95% width of log area', 'At 0.262 or more', 'sd log permittivity', 'Correlation', 'Multiplier', 'Inside at it', 'Inside at 1.96', 'Growth'), [
            (kind, r['pools'], r['full_width_log_area'], r['at_least_log_1_3'], r['sd_log_permittivity'], r['correlation'], r['multiplier'], r['inside_at_multiplier'], r['inside_at_1_96'], r['area_growth']) for kind, r in kinds])
    truth = s['truth']
    table('Beside the truth (description only)', ('Data', 'Area of the candidates over the true area'), [(layout, truth['area_over_true'][layout]) for layout in LAYOUTS])
    lines += [f"The heavier side of the pair behind w2 is the nearer one in {truth['heavier_is_nearer']}.", '']
    return '\n'.join(lines)


# --- the figures ------------------------------------------------------------------------------------------------------

def style(ax, palette, title):
    ax.set_facecolor(palette.SURFACE)
    ax.set_title(title, fontsize=10.5, fontweight='bold', color=palette.INK, loc='left')
    ax.tick_params(colors=palette.MUTED, labelsize=8.5)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(palette.SPINE)


def save(fig, palette, title, note, target, bottom, wspace=.16, left=.75):
    import matplotlib.pyplot as plt
    tall, wide = fig.get_figheight(), fig.get_figwidth()
    fig.suptitle(title, x=.02, y=1-.12/tall, ha='left', va='top', fontsize=13, fontweight='bold', color=palette.INK)
    fig.text(.02, 1-.42/tall, note, ha='left', va='top', fontsize=9.3, color=palette.MUTED)
    fig.subplots_adjust(left=left/wide, right=.985, top=1-.98/tall, bottom=bottom/tall, wspace=wspace)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=palette.SURFACE)
    plt.close(fig)


def figures(s, folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    from experiments.join_measured_views import report as palette
    rows = [c for c in s['table']]
    # 1. Rows by data size and label: one bar a label, one segment a row.
    shades = {1: palette.ORANGE, 2: '#f3b08f', 3: palette.GREEN, 4: palette.BLUE, 5: palette.MUTED, P.EMPTY: palette.SPINE}
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.4), facecolor=palette.SURFACE, squeeze=False)
    for layout, ax in zip(LAYOUTS, axes[0]):
        some = [c for c in rows if c['layout'] == layout]
        labels = [g for g in GROUP_NAMES if any(c['label'] == g for c in some)]
        for y, label in enumerate(labels):
            left, counts = 0, Counter(c['rows'][P.FLAT] for c in some if c['label'] == label)
            for name, colour in shades.items():
                if counts[name]:
                    ax.barh(y, counts[name], left=left, color=colour, edgecolor=palette.SURFACE, height=.62, zorder=3)
                    ax.text(left+counts[name]/2, y, counts[name], ha='center', va='center', fontsize=8.5, color=palette.SURFACE if name in (1, 3, 4, 5) else palette.INK, zorder=4)
                left += counts[name]
        style(ax, palette, f'{layout.upper()}, {len(some)} pools')
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels([GROUP_NAMES[g].replace(f'{layout.capitalize()} and ', '').capitalize().replace(', ', ',\n') for g in labels])
        ax.invert_yaxis()
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_xlabel('label pools', fontsize=9.5, color=palette.MUTED)
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=f'{name}: {P.ROWS[name]}' if name != P.EMPTY else P.ROWS[name]) for name, c in shades.items()], loc='lower center', ncol=3,
               frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, "What stands behind E2's labels in the 7-number family", 'Rows of the plan, flat density. No label changes.', folder/'rows_by_label.png', 1.25, wspace=.55, left=1.5)
    fig_axes = plt.subplots(1, 1, figsize=(8.2, 4.4), facecolor=palette.SURFACE)
    # 2. The full 95% widths by data size; complete and partial pools, trusted or not.
    fig, ax = fig_axes
    generator = np.random.default_rng(0)
    for x, layout in enumerate(LAYOUTS):
        for c in (c for c in rows if c['layout'] == layout and c['width'] is not None):
            colour = palette.BLUE if c['status'] == P.COMPLETE else palette.ORANGE
            ax.plot(x+generator.uniform(-.24, .24), c['width'], marker='o', ms=6.5, ls='', color=colour if c['trusted'] else 'none', mec=colour, mew=1.2, alpha=.85, zorder=4)
    ax.axhline(P.WIDE, color=palette.INK, lw=1., ls=(0, (4, 3)), zorder=2)
    ax.text(2.45, P.WIDE, 'log 1.3', ha='right', va='bottom', fontsize=9, color=palette.INK)
    style(ax, palette, '')
    ax.set_yscale('log')
    ax.set_xticks(range(3))
    ax.set_xticklabels([f"{layout.upper()}\n{sum(c['layout'] == layout and c['width'] is not None for c in rows)} pools" for layout in LAYOUTS])
    ax.set_xlim(-.5, 2.5)
    ax.set_ylabel('full 95% width of log area', fontsize=9.5, color=palette.MUTED)
    ax.grid(axis='y', color=palette.SPINE, lw=.6, alpha=.6, zorder=1)
    from matplotlib.lines import Line2D
    dot = lambda colour, full, name: Line2D([], [], marker='o', ls='', ms=7, color=colour if full else 'none', mec=colour, label=name)
    fig.legend(handles=[dot(palette.BLUE, True, 'complete pool, trusted'), dot(palette.BLUE, False, 'complete, not trusted'), dot(palette.ORANGE, True, 'partial pool, trusted'), dot(palette.ORANGE, False, 'partial, not trusted')],
               loc='lower center', ncol=4, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, 'The spread of the area at the best candidate', 'By the local formula; no physical width is concluded where it is not trusted.', folder/'widths_by_data_size.png', .95)
    # 3. w2 of the cases labelled ambiguous, under the three densities.
    some = [c for c in rows if 'ambiguous' in c['label']]
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.2), facecolor=palette.SURFACE, sharey=True, squeeze=False)
    floor = 1e-6
    for layout, ax in zip(LAYOUTS, axes[0]):
        here = [c for c in some if c['layout'] == layout]
        with_pair = sorted((c for c in here if c['pairs']), key=lambda c: -c['w2'][P.FLAT])
        for x, c in enumerate(with_pair):
            for density, colour, marker, offset in zip(P.DENSITIES, (palette.BLUE, palette.GREEN, palette.ORANGE), 'osD', (-.18, 0., .18)):
                if c['w2'][density] is not None:
                    ax.plot(x+offset, max(c['w2'][density], floor), marker=marker, color=colour, ls='', ms=7, mec=palette.SURFACE, zorder=4, clip_on=False)
        for limit in (P.HEAVY, P.NEGLIGIBLE):
            ax.axhline(limit, color=palette.INK, lw=1., ls=(0, (4, 3)), zorder=2)
        style(ax, palette, f'{layout.upper()}: {len(with_pair)} of {len(here)} with a pair')
        ax.set_yscale('log')
        ax.set_ylim(floor*.7, 1)
        ax.set_xticks(range(len(with_pair)))
        ax.set_xticklabels([str(c['seed']) for c in with_pair])
        ax.set_xlabel('seed', fontsize=9.5, color=palette.MUTED)
        ax.grid(axis='y', color=palette.SPINE, lw=.6, alpha=.6, zorder=1)
    axes[0][0].set_ylabel('weight of the weaker side (w2)', fontsize=9.5, color=palette.MUTED)
    fig.legend(handles=[Line2D([], [], color=c, marker=m, ls='', ms=7, label=d) for d, c, m in zip(P.DENSITIES, (palette.BLUE, palette.GREEN, palette.ORANGE), 'osD')], loc='lower center', ncol=3,
               frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, 'The weaker side of a differing pair, cases labelled ambiguous', 'Dashed: 0.05 and 0.01. Points at the bottom are 1e-6 or less; a density without support for any candidate has no point.', folder/'weaker_side.png', .95)


def report(out, folder):
    missing = [name for name in ('pools.json.gz', 'rule_again.json', 'spreads.json.gz', 'families.json', 'work.json', 'checks.json.gz') if not (out/name).exists()]
    if missing:
        raise ValueError(f"The report reads the truth and comes last; not written yet: {', '.join(missing)}.")
    s = summarise(out)
    write_json(out/'summary.json', s, indent=1, allow_nan=False)
    (out/'summary.md').write_text(markdown(json.loads(json.dumps(s))))
    figures(s, folder)
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--figures', type=Path)
    a = parser.parse_args()
    report(a.out, a.figures or a.out)
    print((a.out/'summary.md').read_text())


if __name__ == '__main__':
    main()
