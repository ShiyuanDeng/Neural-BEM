"""Truth is opened here, after the run, for paired scoring."""
from collections import Counter
from itertools import combinations
from statistics import mean, median

from scipy.stats import beta

from experiments.refit_stuck_cases import readings, truth
from experiments.tell_missed_from_ambiguous import checks, line_scene

from . import arms, budget, cases, run

RECOVERED, WRONG, ABSTENTION = 'recovered', 'wrong return', 'abstention'
CONFIDENCE = 0.9875
MIN_DISCORDANT = 10
MIN_GAIN = 0.05
MAX_WRONG_GAIN = 0.05


def bounds(count, total, tail):
    lower = 0.0 if count == 0 else float(beta.ppf(tail, count, total - count + 1))
    upper = 1.0 if count == total else float(beta.isf(tail, count + 1, total - count))
    return lower, upper


def paired(old, new, event):
    total = len(old)
    if not total or total != len(new):
        raise ValueError('Paired scores require the same nonempty subject list.')
    gain = sum(before != event and after == event for before, after in zip(old, new))
    loss = sum(before == event and after != event for before, after in zip(old, new))
    gain_lo, gain_hi = bounds(gain, total, (1 - CONFIDENCE) / 4)
    loss_lo, loss_hi = bounds(loss, total, (1 - CONFIDENCE) / 4)
    one_gain_lo, one_gain_hi = bounds(gain, total, (1 - CONFIDENCE) / 2)
    one_loss_lo, one_loss_hi = bounds(loss, total, (1 - CONFIDENCE) / 2)
    return dict(gain=gain, loss=loss, difference=(gain - loss) / total,
                interval=[gain_lo - loss_hi, gain_hi - loss_lo],
                decision_lower=one_gain_lo - one_loss_hi, decision_upper=one_gain_hi - one_loss_lo)


def gain_supported(recovery, wrong):
    return (recovery['gain'] + recovery['loss'] >= MIN_DISCORDANT
            and recovery['difference'] >= MIN_GAIN and recovery['decision_lower'] > 0
            and wrong['decision_upper'] <= MAX_WRONG_GAIN)


def score(receipts, state):
    work = {key: sum(r['work'][key] for r in receipts) for key in budget.WORK_KEYS}
    seconds = sum(r['cpu_seconds'] for r in receipts)
    lower_bound = any(r['cpu_is_lower_bound'] for r in receipts)
    result = dict(outcome=ABSTENTION, work=work, cpu_seconds=seconds, cpu_is_lower_bound=lower_bound)
    if not receipts:
        return dict(result, reason='data unavailable')
    last = receipts[-1]
    if last['status'] != 'done':
        return dict(result, reason=last['status'])
    if seconds >= arms.CAP:
        return dict(result, reason='timeout')
    end = last['value']
    if end['decision'] != checks.PASSES:
        return dict(result, reason=end['decision'], problem=end.get('problem'))
    errors = truth.beside(line_scene.State.from_record(end['end']['state']), state)
    return dict(result, outcome=RECOVERED if readings.recovered(errors) else WRONG,
                reason='returned', errors=errors)


def subject_scores(folder):
    generated = run.read_record(folder / 'data.json')
    if generated['status'] != 'done':
        return dict(data_status=generated['status'], data_cost=generated['cpu_seconds'],
                    data_cost_lower_bound=generated['cpu_is_lower_bound'], data_work=generated['work'],
                    arms={name: score([], None) for name in arms.ARMS})
    default = run.read_record(folder / 'default.json')
    cold = run.read_record(folder / 'cold.json')
    hybrid = [default]
    if arms.rescue_allowed(default):
        hybrid.append(run.read_record(folder / 'rescue.json'))
    state = line_scene.State.from_record(run.read_record(folder / 'truth.json')['state'])
    return dict(data_status='done', data_cost=generated['cpu_seconds'],
                data_cost_lower_bound=generated['cpu_is_lower_bound'], data_work=generated['work'],
                arms=dict(default=score([default], state), cold=score([cold], state), hybrid=score(hybrid, state)))


def compare(old, new):
    first, second = ([row['outcome'] for row in arm] for arm in (old, new))
    recovery, wrong = paired(first, second, RECOVERED), paired(first, second, WRONG)
    costs = [after['cpu_seconds'] - before['cpu_seconds'] for before, after in zip(old, new)
             if not (before['cpu_is_lower_bound'] or after['cpu_is_lower_bound'])]
    return dict(recovery=recovery, wrong=wrong, supports_gain=gain_supported(recovery, wrong),
                transitions=dict(Counter(f'{before} → {after}' for before, after in zip(first, second))),
                cpu_difference_seconds=dict(exact_pairs=len(costs), mean=mean(costs) if costs else None,
                                            median=median(costs) if costs else None),
                work_difference_observed={key: sum(b['work'][key] - a['work'][key]
                                                   for a, b in zip(old, new))
                                          for key in budget.WORK_KEYS})


def cohort_summary(rows):
    subjects = {name: [row['arms'][name] for row in rows] for name in arms.ARMS}
    totals = {}
    for name, arm in subjects.items():
        totals[name] = dict(outcomes=dict(Counter(row['outcome'] for row in arm)),
                            reasons=dict(Counter(row['reason'] for row in arm)),
                            invalid_start_problems=dict(Counter(row['problem'] for row in arm
                                                               if row['reason'] == 'invalid A start')),
                            observed_cpu_seconds=sum(row['cpu_seconds'] for row in arm),
                            incomplete_costs=sum(row['cpu_is_lower_bound'] for row in arm),
                            work={key: sum(row['work'][key] for row in arm) for key in budget.WORK_KEYS})
    comparisons = {f'{second} vs {first}': compare(subjects[first], subjects[second])
                   for first, second in combinations(arms.ARMS, 2)}
    return dict(arms=totals, comparisons=comparisons,
                generation=dict(statuses=dict(Counter(row['data_status'] for row in rows)),
                                observed_cpu_seconds=sum(row['data_cost'] for row in rows),
                                incomplete_costs=sum(row['data_cost_lower_bound'] for row in rows),
                                work={key: sum(row['data_work'][key] for row in rows) for key in budget.WORK_KEYS}),
                hybrid_gain_over_both=all(comparisons[f'hybrid vs {name}']['supports_gain']
                                          for name in ('default', 'cold')))


def render(summary):
    lines = ['# One refit after a failed search', '']
    for cohort, result in summary.items():
        lines.extend([f'## {cohort.capitalize()} A', '',
                      f"Data statuses — {result['generation']['statuses']}", '',
                      '| Arm | Recovered | Wrong | Abstained | Timeouts | Out-of-range A start permittivity | Observed CPU s |',
                      '|---|---:|---:|---:|---:|---:|---:|'])
        for name, entry in result['arms'].items():
            outcomes = entry['outcomes']
            lines.append(f"| {name} | {outcomes.get(RECOVERED, 0)} | {outcomes.get(WRONG, 0)} | "
                         f"{outcomes.get(ABSTENTION, 0)} | {entry['reasons'].get('timeout', 0)} | "
                         f"{entry['invalid_start_problems'].get('permittivity out of range', 0)} | "
                         f"{entry['observed_cpu_seconds']:.2f} |")
        lines.extend(['', '| Pair | Recovery gain and interval | Wrong-return increase and interval | Mean CPU difference s |',
                      '|---|---|---|---:|'])
        for name, pair in result['comparisons'].items():
            differences = []
            for key in ('recovery', 'wrong'):
                reading = pair[key]
                lo, hi = reading['interval']
                differences.append(f"{reading['difference']:+.1%} [{lo:+.1%}, {hi:+.1%}] "
                                   f"({reading['gain']} gains, {reading['loss']} losses)")
            cpu = pair['cpu_difference_seconds']
            seconds = 'unavailable' if cpu['mean'] is None else f"{cpu['mean']:+.2f} ({cpu['exact_pairs']} pairs)"
            lines.append(f"| {name} | {' | '.join(differences)} | {seconds} |")
        verdict = ('Hybrid met the gain rule against both comparators.' if result['hybrid_gain_over_both']
                   else 'The comparison supports no claim of hybrid gain over both comparators.')
        lines.extend(['', verdict, ''])
    lines.extend(['The paired intervals are 98.75%. Interrupted work is counted up to the last logged call.',
                  'Full transition and work counts are in scores.json.'])
    return '\n'.join(lines) + '\n'


def report():
    with run.exclusive(run.OUTPUT):
        run.check_manifest(run.OUTPUT)
        rows = {cohort: {} for cohort in cases.COHORTS}
        for cohort, ordinal in run.slots():
            folder = run.subject_folder(run.OUTPUT, cohort, ordinal)
            try:
                rows[cohort][ordinal] = subject_scores(folder)
            except FileNotFoundError as exc:
                raise RuntimeError(f'Run incomplete at {cohort}/{ordinal:03d}.') from exc
        summary = {cohort: cohort_summary(list(items.values())) for cohort, items in rows.items()}
        run.write_record(run.OUTPUT / 'scores.json', dict(summary=summary, subjects=rows))
        (run.OUTPUT / 'report.md').write_text(render(summary))
