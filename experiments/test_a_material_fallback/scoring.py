"""Report paired scores and the dispositions of material-triggered cases."""
from collections import Counter
from itertools import combinations

from experiments.tell_missed_from_ambiguous import line_scene
from experiments.test_one_refit_after_a_failed_search import arms as prior_arms, budget
from experiments.test_one_refit_after_a_failed_search import cases as prior_cases
from experiments.test_one_refit_after_a_failed_search import run as storage, scoring as prior

from . import arms, run


def load_routes(folder, default):
    """Charge exactly the receipts used by each arm."""
    hybrid = [default]
    fallback = [default]
    trigger = 'no eligible failed default'
    if prior_arms.rescue_allowed(default):
        projection = storage.read_record(folder / 'projection.json')
        hybrid.append(projection)
        fallback.append(projection)
        if projection['status'] == 'done':
            trigger = 'triggered' if projection['value']['material_trigger'] else 'within material limits'
        else:
            trigger = f"projection {projection['status']}"
        name, _ = arms.next_fit(default, projection)
        if name:
            fitted = storage.read_record(folder / f'{name}.json')
            fallback.append(fitted)
            if name == 'rescue':
                hybrid.append(fitted)
    return dict(default=[default], hybrid=hybrid, material_fallback=fallback), trigger


def disposition(receipts, scored):
    if scored['outcome'] != prior.ABSTENTION or not receipts:
        return scored['reason']
    terminal = receipts[-1]['value'] or {}
    problem = terminal.get('problem') or (terminal.get('end') or {}).get('problem')
    if problem:
        return f"{scored['reason']} / {problem}"
    stop = terminal.get('detail', {}).get('stop')
    if stop:
        return f"{scored['reason']} / {stop}"
    return scored['reason']


def load_subject(folder):
    generated = storage.read_record(folder / 'data.json')
    trigger = 'data unavailable'
    if generated['status'] == 'done':
        default = storage.read_record(folder / 'default.json')
        routes, trigger = load_routes(folder, default)
    else:
        routes = dict.fromkeys(arms.ARMS, [])
    return generated, routes, trigger


def subject_scores(folder, loaded):
    generated, routes, trigger = loaded
    truth = None
    if generated['status'] == 'done':
        truth = line_scene.State.from_record(storage.read_record(folder / 'truth.json')['state'])
    scored = {}
    for name, receipts in routes.items():
        item = prior.score(receipts, truth)
        scored[name] = dict(item, disposition=disposition(receipts, item))
    if (scored['hybrid']['outcome'] != prior.ABSTENTION
            and scored['hybrid']['outcome'] != scored['material_fallback']['outcome']):
        raise RuntimeError(f'The fallback changed an existing return in {folder}.')
    if scored['hybrid']['outcome'] != scored['material_fallback']['outcome'] and trigger != 'triggered':
        raise RuntimeError(f'The fallback changed an untriggered outcome in {folder}.')
    return dict(data={key: generated[key] for key in ('status', 'work', 'cpu_seconds', 'cpu_is_lower_bound')},
                arms=scored, trigger=trigger)


def totals(rows):
    return dict(outcomes=dict(Counter(row['outcome'] for row in rows)),
                reasons=dict(Counter(row['disposition'] for row in rows)),
                cpu_seconds=sum(row['cpu_seconds'] for row in rows),
                incomplete_costs=sum(row['cpu_is_lower_bound'] for row in rows),
                work={key: sum(row['work'][key] for row in rows) for key in budget.WORK_KEYS})


def cohort_summary(rows):
    subjects = {name: [row['arms'][name] for row in rows] for name in arms.ARMS}
    triggers = Counter(row['trigger'] for row in rows)
    triggered = [row['arms']['material_fallback'] for row in rows if row['trigger'] == 'triggered']
    new = Counter(fallback['outcome'] for old, fallback in zip(subjects['hybrid'], subjects['material_fallback'])
                  if old['outcome'] == prior.ABSTENTION and fallback['outcome'] != prior.ABSTENTION)
    conditional = {label: {outcome: new[outcome] / count if count else None
                           for outcome in (prior.RECOVERED, prior.WRONG)}
                   for label, count in (('all subjects', len(rows)), ('triggered', len(triggered)),
                                        ('new returns', sum(new.values())))}
    data = [row['data'] for row in rows]
    return dict(
        subjects=len(rows), triggers=dict(triggers), triggered_dispositions=totals(triggered),
        data_statuses=dict(Counter(row['status'] for row in data)),
        data_cpu_seconds=sum(row['cpu_seconds'] for row in data),
        data_work={key: sum(row['work'][key] for row in data) for key in budget.WORK_KEYS},
        arms={name: totals(items) for name, items in subjects.items()},
        new_returns=dict(recovered=new[prior.RECOVERED], wrong=new[prior.WRONG], total=sum(new.values())),
        new_return_rates=conditional,
        comparisons={f'{second} vs {first}': prior.compare(subjects[first], subjects[second])
                     for first, second in combinations(arms.ARMS, 2)},
    )


def render(summary):
    lines = ['# One material fallback after a failed search', '']
    for cohort, result in summary.items():
        lines.extend([f'## {cohort.capitalize()} A', '',
                      '| Arm | Recovered | Wrong | Abstained | CPU s | Completed LU |',
                      '|---|---:|---:|---:|---:|---:|'])
        for name, item in result['arms'].items():
            counts = item['outcomes']
            lines.append(f"| {name} | {counts.get(prior.RECOVERED, 0)} | {counts.get(prior.WRONG, 0)} | "
                         f"{counts.get(prior.ABSTENTION, 0)} | {item['cpu_seconds']:.2f} | "
                         f"{item['work']['factorisation_done']} |")
        new = result['new_returns']
        triggered = result['triggers'].get('triggered', 0)
        lines.extend(['', f"Material fallback triggered on {triggered} of {result['subjects']} subjects.",
                      f"It added {new['recovered']} recoveries and {new['wrong']} wrong returns among "
                      f"{triggered} triggered subjects and {new['total']} new returns.", '',
                      '| Denominator | New recoveries | New wrong returns |',
                      '|---|---:|---:|'])
        for denominator, rates in result['new_return_rates'].items():
            entries = ['—' if rate is None else f'{rate:.1%}' for rate in rates.values()]
            lines.append(f"| {denominator} | {' | '.join(entries)} |")
        lines.extend(['', '| Paired comparison | Recovery difference and 98.75% interval | Wrong difference and 98.75% interval | Mean CPU difference s |',
                      '|---|---|---|---:|'])
        for name, pair in result['comparisons'].items():
            columns = []
            for key in ('recovery', 'wrong'):
                item = pair[key]
                lo, hi = item['interval']
                columns.append(f"{item['difference']:+.1%} [{lo:+.1%}, {hi:+.1%}] "
                               f"({item['gain']} gains, {item['loss']} losses)")
            cpu = pair['cpu_difference_seconds']['mean']
            cpu_text = 'unavailable' if cpu is None else f'{cpu:+.2f}'
            lines.append(f"| {name} | {' | '.join(columns)} | {cpu_text} |")
        primary = result['comparisons']['material_fallback vs hybrid']
        verdict = ('The fallback met the practical gain rule against the activity 05 hybrid.'
                   if primary['supports_gain'] else
                   'The fallback did not meet the practical gain rule against the activity 05 hybrid.')
        lines.extend(['', verdict, '', 'Triggered dispositions', ''])
        for reason, count in sorted(result['triggered_dispositions']['reasons'].items()):
            lines.append(f'- {count} {reason}')
        lines.append('')
    lines.append('[Scores](scores.json) contains each subject, all counts by reason and paired work differences.')
    return '\n'.join(lines) + '\n'


def report():
    with storage.exclusive(run.OUTPUT):
        run.check_manifest(run.OUTPUT)
        loaded = {}
        for cohort, ordinal in storage.slots():
            folder = storage.subject_folder(run.OUTPUT, cohort, ordinal)
            try:
                loaded[cohort, ordinal] = folder, load_subject(folder)
            except FileNotFoundError as exc:
                raise RuntimeError(f'Run incomplete at {cohort}/{ordinal:03d}.') from exc
        rows = {cohort: {} for cohort in prior_cases.COHORTS}
        for (cohort, ordinal), (folder, receipts) in loaded.items():
            rows[cohort][ordinal] = subject_scores(folder, receipts)
        summary = {cohort: cohort_summary(list(items.values())) for cohort, items in rows.items()}
        storage.write_record(run.OUTPUT / 'scores.json', dict(summary=summary, subjects=rows))
        (run.OUTPUT / 'report.md').write_text(render(summary))
