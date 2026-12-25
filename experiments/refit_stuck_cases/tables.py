"""The committed tables of a finished run (plan 02, "Code, commands and outputs"). No truth is read, and nothing is solved.

- ``attempts.csv.gz``: one line an attempt of each method, and one a start without an attempt. For the default method ``final_failure``
  and ``fine_failure`` are its failed final misfit and fine check; they are empty where the fit's counts are lost.
- ``pools.json.gz``: every pool of every method as ``outcomes.py`` reads it, with its two costs; the readings of the policy; and
  E2's own work a case.
- ``goes_on.json`` (written by ``settle_first``), ``control.json``, ``wider.json``, ``checks.json.gz``.
- ``work.json``: the work done, each task once, by part and layout. ``summary.json``: the counts that need no truth.
- ``local_records.sha256``: one line a local folder.
"""
import json
from collections import Counter

from . import parts as Pa                         # first: limits the threads

import numpy as np

from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.parts import describe_check, number, write_packed
from experiments.quantify_shape_uncertainty.inputs import folder_digest
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous.pool import write_json

from . import cases as K
from . import inputs as I
from . import outcomes as O
from . import readings as Rd
from . import tasks as T

TABLES = ('attempts.csv.gz', 'pools.json.gz', 'goes_on.json', 'control.json', 'wider.json', 'checks.json.gz', 'work.json', 'summary.json', 'local_records.sha256', 'run.json',
          'times.json')
LOCAL = (K.MAIN, 'main_retries', 'main_checks', K.COLD, 'cold_checks', K.DEFAULT, K.SMALLER, 'small_retries', 'small_checks', K.CONTROL, 'control_retries', 'control_checks', K.WIDER)
LAYOUTS = ('many', 'middle')
FIELDS = ('method', 'seed', 'layout', 'name', 'attempt', 'start', 'stored_kind', 'outcome', 'check', 'first_member', 'rejected', 'pools', 'problem', 'gap_mm', 'stored_S', 'S', 'S_fine', 'area_cm2',
          'permittivity', 'predicted_drop', 'weakest', 'slowest', 'steps', 'stop', *R.WORK, *(f'fine_{name}' for name in R.WORK), 'final_failure', 'fine_failure', 'seconds')


# --- everything that was read --------------------------------------------------------------------------------

class Everything:
    """Every pool of a finished run, read once. ``read[method][case][pool]`` is a reading with its work from scratch."""

    def __init__(self, run):
        self.run, self.pools = run, {part: Pa.Pools(run, Pa.pools_of(run, part)) for part in Pa.SETTLES}
        self.read = {method: {} for method in (*K.METHODS, K.CONTROL)}
        for pools in self.pools.values():
            for (method, case), readings in pools.read_all().items():
                self.read[method].setdefault(case, {}).update({pool: self._priced(method, case, pool, one) for pool, one in readings.items()})
        self.default = {case: {name: run.read(K.DEFAULT, case, name) for name in Pa.names_to(run.sizes.first)} for case in run.stuck}
        for case, records in self.default.items():
            self.read[K.DEFAULT][case] = {k: self._priced(K.DEFAULT, case, k, O.read_default({n: records[n] for n in Pa.names_to(k)})) for k in run.sizes.budgets}
        self.wider = {key: dict(run.read(K.WIDER, key[0], T.start_file(*key[1:])), named_by=budgets) for key, budgets in Pa.wider_wanted(run).items()}

    def _priced(self, method, case, pool, reading):
        return reading if method == K.CONTROL else O.with_scratch(reading, self.run.records(case)[:pool], stands_on_fits=method != K.COLD)

    @property
    def policy(self):
        """{case: {budget above the first step: reading}}: a stopped case carries its first step on."""
        first = self.run.sizes.first
        return {case: O.carried(of[first], {k: of.get(k) for k in self.run.sizes.after}) for case, of in self.read[K.MAIN].items()}

    def records(self, what, method, cases=None):
        """{(method, case, key): (record, the pools that use it)} of the ``lines``, ``checks`` or ``retries`` of a method, each once."""
        found = {}
        for pools in self.pools.values():
            for (of, case), names in pools.names.items():
                if of == method:
                    for pool in names:
                        used = names[pool] if what == 'lines' else self.read[method][case][pool][what]
                        for key in used:
                            found.setdefault((method, case, key), (getattr(pools, what)[of, case][key], []))[1].append(pool)
        return found


# --- the attempts ----------------------------------------------------------------------------------------------

def end_row(end):
    return dict({k: number(end[k]) for k in ('S', 'S_fine', 'permittivity', 'predicted_drop', 'weakest', 'slowest')}, area_cm2=number(1e4*end['area']), steps=end['steps'],
                stop=end['stop'], check=end['check'], outcome=O.attempt_outcome(end), **end['work'], **{f'fine_{k}': v for k, v in end['work_fine'].items()},
                seconds=f"{end['seconds']+end['fine_seconds']:.2f}")


def attempt_rows(every):
    """One row an attempt. ``first_member`` and ``rejected`` are those of the last pool in its ``pools``: for a retry, the last
    pool that asked for it."""
    for method in (*K.FAMILY_METHODS, K.CONTROL):
        retries = every.records('retries', method)
        for (_, case, name), (line, pools) in every.records('lines', method).items():
            stored = every.run.records(case)[K.index_of(name)]
            given = dict(method=method, seed=case[0], layout=case[1], name=name, stored_kind=C.end_kind(stored), stored_S=number(stored.get('misfit')),
                         gap_mm=number(1e3*line['gap']) if 'gap' in line else '')
            tried = [('first' if i == 0 else 'second', start, end, pools) for i, (start, end) in enumerate(line['ends'].items())]
            retry, asked = retries.get((method, case, name), (None, None))
            if retry:
                tried.append(('retry', retry['start'], retry['end'], asked))
            for attempt, start, end, held in tried:
                last = every.read[method][case][held[-1]]
                member = next((g['name'] for g in last['groups'] if name in g['members'] and counts_from(last, name, start, line)), '')
                yield dict(given, attempt=attempt, start=start, pools=' '.join(map(str, held)), first_member=member,
                           rejected=next((why for at, begun, why in last['failed_checks'] if (at, begun) == (name, start)), ''), **end_row(end))
            if not tried:
                yield dict(given, attempt='none', outcome=O.NO_STATE if line.get('no_state') else R.NO_START, pools=' '.join(map(str, pools)),
                           problem='; '.join(f'{start}: {why}' for start, why in line['start_problems'].items()))
    for case, records in every.default.items():
        for name, r in records.items():
            stored = every.run.records(case)[K.index_of(name)]
            work, failures = ({}, None) if r.get('no_state') else (L.work_of(r), O.failures_of_fit(r))
            row = dict(method=K.DEFAULT, seed=case[0], layout=case[1], name=name, attempt='none' if r.get('no_state') else 'first', start='stored end', stored_kind=C.end_kind(stored),
                       stored_S=number(stored.get('misfit')), outcome=O.NO_STATE if r.get('no_state') else C.end_kind(r), problem=r.get('problem') or r.get('fine_problem') or '',
                       pools=' '.join(str(k) for k in every.run.sizes.budgets if K.index_of(name) < k), factorisations=work.get('factorisations'),
                       forward_right_hand_sides=work.get('forward_right_hand_sides'), reciprocal_right_hand_sides=work.get('reciprocal_right_hand_sides'),
                       fine_factorisations=work.get('fine_factorisations'), fine_forward_right_hand_sides=work.get('fine_right_hand_sides'), seconds=f"{r.get('task_seconds', 0.):.2f}")
            if failures:
                row.update(final_failure=failures['final'], fine_failure=failures['fine'])
            if 'state' in r:
                row.update(S=number(r['misfit']), S_fine=number(r.get('misfit_fine')), area_cm2=number(1e4*r['area']), permittivity=number(r['state']['permittivity']), stop=r['stop'],
                           steps=sum(s['accepted'] for s in r['stages']), failed_solves=r['work'].get('failed_solves'), failed_reciprocal_solves=r['work'].get('failed_reciprocal_solves'))
            yield row


def counts_from(reading, name, start, line):
    """Whether a member of a group stands there by its end from this start: by its retry where the pool used one."""
    return start not in line['ends'] if name in reading['retries'] else start == line['counts']


# --- the control, the wider family, the work ------------------------------------------------------------------------

def control_rows(every):
    """Each control case: its candidates from ends that do not pass, beside activity 01's one group of its passing ends."""
    rows, references = [], I.reference_groups(every.run)
    for case in every.run.control:
        reading, one = every.read[K.CONTROL][case][Pa.ALL], references[case]
        q, H = np.array(one['q']), np.array(one['H'])
        beside = lambda state: dict(state, area_ratio_to_reference=state['area']/one['area'], differs=C.differs(state['area'], one['area']))
        far = lambda state: float(np.sqrt(max((np.array(state['q'])-q)@H@(np.array(state['q'])-q), 0.)))
        candidates = [dict(beside(g), distance=far(g)) for g in reading['groups']]
        rows.append(dict(seed=case[0], layout=case[1], ends=reading['starts'], outcome=reading['outcome'], flags=reading['flags'], attempts=reading['attempts'],
                         no_allowed_start=reading['no_allowed_start'], without_state=reading['without_state'], candidates=candidates, passing=[beside(p) for p in reading['passing']],
                         differing=[g['name'] for g in candidates if g['differs']], reference={k: one[k] for k in ('first', 'S', 'S_fine', 'area', 'permittivity', 'q')}, added=reading['added']))
    return rows


def wider_rows(every):
    rows = []
    for (case, name, start), one in every.wider.items():
        point, end, check = one['point'], one['end'], one['check']
        parts = [point, dict(end, seconds=end['seconds']+end['fine_seconds']), *([check] if check else [])]
        rows.append(dict(seed=case[0], layout=case[1], name=name, start=start, named_by=one['named_by'],
                         point=dict({k: point.get(k) for k in (*O.STATE, 'minimum', 'reason')}, q=point['q']),
                         outcome=O.attempt_outcome(end), end={k: end[k] for k in (*O.STATE, 'check', 'stop', 'predicted_drop', 'weakest')},
                         checked=None if check is None else dict(minimum=check['minimum'], reason=check['reason']), candidate=bool(check and check['minimum']), added=O.total(map(O.cost, parts))))
    return rows


def work_table(every):
    """The work done by part and layout: each task once, whoever asked for it first. The first step and the extension stand apart."""
    run, first, table = every.run, every.run.sizes.first, {}

    def add(part, layout, costs):
        costs = list(costs)
        table.setdefault(part, {})[layout] = dict(records=len(costs), slowest=max((c['seconds'] for c in costs), default=0.), **O.total(costs))

    for layout in LAYOUTS:
        for method in (*K.FAMILY_METHODS, K.CONTROL):
            for what in ('lines', 'retries', 'checks'):
                records = [(O.cost(record), pools[0]) for (_, case, _), (record, pools) in every.records(what, method).items() if case[1] == layout]
                if method == K.MAIN:
                    add(f'main, first step: {what}', layout, (c for c, pool in records if pool <= first))
                    add(f'main, extension: {what}', layout, (c for c, pool in records if pool > first))
                else:
                    add(f'{method}: {what}', layout, (c for c, _ in records))
        add('default: fits', layout, (O.cost_of_fit(r) for case, records in every.default.items() if case[1] == layout for r in records.values()))
        add('wider: point, refit and checks', layout, (row['added'] for row in wider_rows(every) if row['layout'] == layout))
        for title, count in ((f"E2's own fits of starts 0 to {first-1}", first), (f"E2's own fits of starts 0 to {run.starts-1}", run.starts)):
            add(title, layout, (O.cost_of_fit(r) for case in run.stuck if case[1] == layout for r in run.records(case)[:count]))
    return table


# --- writing them ------------------------------------------------------------------------------------------------------

def checksums(out):
    lines = []
    for kind in LOCAL:
        for folder in sorted(p for p in (out/kind).glob('seed*') if p.is_dir()):
            digest, files = folder_digest(folder)
            lines.append(f'{digest}  {kind}/{folder.name}  {files} files')
    return '\n'.join(lines)+'\n'


def pools_table(every):
    of = lambda case: dict(seed=case[0], layout=case[1])
    return dict(
        cases=[dict(of(case), e2_work=O.total(map(O.cost_of_fit, every.run.records(case))), e2_kinds=dict(Counter(C.end_kind(r) for r in every.run.records(case)))) for case in every.run.stuck],
        methods={method: [dict(of(case), budget=k, **reading) for case, readings in every.read[method].items() for k, reading in readings.items()] for method in K.METHODS},
        policy=[dict(of(case), budget=k, **reading) for case, readings in every.policy.items() for k, reading in readings.items()])


def write_tables(run):
    every = Everything(run)
    pools, control, wider = pools_table(every), control_rows(every), wider_rows(every)
    L.write_table(run.out/'attempts.csv.gz', FIELDS, list(attempt_rows(every)))
    write_packed(run.out/'pools.json.gz', pools)
    write_packed(run.out/'checks.json.gz', [dict(describe_check(record), method=method, pools=used) for method in (*K.FAMILY_METHODS, K.CONTROL)
                                            for (_, _, _), (record, used) in every.records('checks', method).items()])
    write_json(run.out/'control.json', control, indent=1)
    write_json(run.out/'wider.json', wider, indent=1)
    write_json(run.out/'work.json', work_table(every), indent=1)
    write_json(run.out/'summary.json', json.loads(json.dumps(Rd.without_truth(run.sizes, pools, control, wider))), indent=1)
    (run.out/'local_records.sha256').write_text(checksums(run.out))
    return True
