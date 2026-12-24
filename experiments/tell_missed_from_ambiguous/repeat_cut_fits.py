"""Repeat the fits of Part A that met the budget on their log series, with a larger budget (the coordinator's decision, 24 December).

A fit cut at 4,000,000 terms could have passed the check. This module fits each of them again from the same start, on the
same data, with the same code and settings but for the budget, and says what its case's label would be with the repeat in
place of the cut fit. **It changes no label, no pass-line case and no price**: its results stand under "label doubts".

- The list is read from the records of the source run at each start: every record with ``met_budget``. None is chosen by hand.
- It writes into its own folder alone: ``fits/`` one record a repeat, ``steps/`` the solver's step-by-step files, which
  stay local. A repeat with a record is not run again.
- ``through``, in each record, checks that the repeat is the first fit gone further. The first record holds its last
  accepted state, and the stage, the number of accepted steps and the loss there. The repeat must hold, at the same stage
  and step, the same outline and permittivity and the same loss, and its earlier stages must have ended alike (stop reason,
  accepted steps, loss). All are compared bit for bit. If the state is not there, the nearest accepted one is described.
- A repeat is judged by its end like any other fit, whatever its stop. One that met the larger budget too is ``cut again``:
  it stays unknown and is named, since a longer fit could end elsewhere. Its end still stands in the label with the repeats,
  as the plan has it for every end, so one that passes counts there. ``rests_on_a_fit_cut_again`` says, for a case whose
  label differs, whether it would be another one if the fits cut again kept their first records.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.repeat_cut_fits --source <run> --out <folder> --workers 20 --test-seeds

``--collect`` only writes the summary again: ``summary.json`` and ``summary.md``. The pool is that of ``pool.py``: memory guard,
state file, exit codes, and ``<out>/stop`` to stop; there is no limit on time. The budget does not cover the check at twice
the resolution, which is slow on an end that nearly touches itself (12 minutes on a development fit). Seeds from 100 on need ``--test-seeds``,
committed code and a folder that is not a throwaway.
"""
import argparse
import fcntl
import json
import resource
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse import FourierCurve  # noqa: E402

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402
from .failures import numerical_traceback  # noqa: E402
from .pool import finish, run_part, write_json  # noqa: E402

BUDGET = 16_000_000
CUT_AGAIN = 'cut again'


def read(path):
    return json.loads(Path(path).read_text())


def name_of(fit):
    return f'seed{fit[0]:04d}_{fit[1]}_{fit[2]:04d}'


def first_record(source, fit):
    return L.case_folder(source, fit[:2])/f'start_{fit[2]:04d}.json'


def cut_fits(source):
    """[(seed, layout, start)] of every record of the run that met its budget."""
    found = []
    for path in sorted((source/'cases').glob('seed*/start_*.json')):
        text = path.read_text()
        if '"met_budget": true' in text:
            seed, layout = path.parent.name.removeprefix('seed').split('_')
            found.append((int(seed), layout, json.loads(text)['index']))
    return found


# --- the check that a repeat goes through the cut ----------------------------------------------------------

def walk(steps):
    """Every accepted state of a fit, in order, from the solver's own files: (stage, step, loss, state).

    The permittivity is None if the solver did not keep it, which can happen when a fit raised.
    """
    kept, states = {}, []
    for s in read(steps/'accepted.json')['states'] if (steps/'accepted.json').exists() else []:
        stage = s['stage']
        if stage not in kept:
            row = read(steps/f'{stage}.json') if (steps/f'{stage}.json').exists() else dict(history=[])
            kept[stage] = {h['iteration']: h['contrast'] for h in row['history']}
            if 'accepted_steps' in row:
                kept[stage].setdefault(row['accepted_steps'], row['contrast'])
        contrast, curve = kept[stage].get(s['iteration']), s['curve']
        permittivity = None if contrast is None else S.BACKGROUND_PERMITTIVITY*contrast
        state = X.state_from(FourierCurve(np.array(curve['real'])+1j*np.array(curve['imag'])), permittivity or 0.)
        states.append((stage, s['iteration'], s['loss'], dict(state.record(), permittivity=permittivity)))
    return states


def through(first, stages, states):
    """Whether a repeat with these stages and accepted states passes through the last accepted state of the first fit."""
    cut, ended = first['stages'][-1], lambda s: [s[k] for k in ('stage', 'M', 'stop', 'accepted', 'loss')]
    earlier = [ended(s) for s in first['stages'][:-1]] == [ended(s) for s in stages[:len(first['stages'])-1]]
    outline = lambda state: np.array(state['real'])+1j*np.array(state['imag'])
    here = next((i for i, s in enumerate(states) if s[:2] == (cut['stage'], cut['accepted'])), None)
    result = dict(stage=cut['stage'], step=cut['accepted'], earlier_stages_same=earlier, state_same=False, loss_same=False)
    if here is not None:
        _, _, loss, state = states[here]
        result.update(state_same=state == first['state'], loss_same=loss == cut['loss'], accepted_after=len(states)-1-here)
    result['holds'] = earlier and result['state_same'] and result['loss_same']
    if not result['state_same'] and states:
        # The coefficients' largest difference stands for the distance of two outlines; bands are equal in one fit.
        distance = [float(np.max(np.abs(outline(s[3])-outline(first['state'])))) if len(s[3]['real']) == len(first['state']['real'])
                    else float('inf') for s in states]
        i = int(np.argmin(distance))
        result['nearest'] = dict(stage=states[i][0], step=states[i][1], loss=states[i][2], first_loss=cut['loss'], coefficient_difference_mm=1e3*distance[i],
                                 permittivity=states[i][3]['permittivity'], first_permittivity=first['state']['permittivity'])
    return result


# --- the repeats -------------------------------------------------------------------------------------------

def repeat(task):
    """Fit once more and write the record. As ``many_starts.fit_start``, with the solver's files kept for the check."""
    out, source, fit, budget = Path(task[0]), Path(task[1]), task[2], task[3]
    first, kept = read(first_record(source, fit)), L.load_case(str(L.case_folder(source, fit[:2])/'case.json'))
    settings, steps = replace(X.FitSettings(**kept['settings']), series_budget=budget), out/'steps'/name_of(fit)
    shutil.rmtree(steps, ignore_errors=True)                 # of a repeat that was killed
    steps.mkdir(parents=True)
    record = dict(seed=fit[0], layout=fit[1], index=fit[2], count=first['count'], start=first['start'], series_budget=budget,
                  first_budget=kept['settings']['series_budget'])
    try:
        result = X.fit_line(kept['traces'], kept['data'], kept['eta'], S.State.from_record(first['start']), settings=settings, output=steps)
        record.update(result.record())
    except Exception:
        record.update(valid=False, problem='exception', traceback=numerical_traceback())
    else:
        if result.problem is None:
            clock = perf_counter()
            try:
                record.update(misfit_fine=X.misfit(result.state, kept['traces'], kept['data'], kept['eta'], settings, fine=True))
            except Exception:
                record.update(fine_problem='exception', fine_traceback=numerical_traceback())
            record.update(fine_seconds=perf_counter()-clock)
    record.update(through=through(first, record.get('stages', []), walk(steps)),
                  peak_memory_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
    write_json(out/'fits'/f'{name_of(fit)}.json', record)
    return record


def run(out, source, budget, workers):
    if 'running' in read(source/'part_a.state.json'):
        raise ValueError(f'{source} still runs, or was killed: its list of cut fits is not final.')
    (out/'fits').mkdir(parents=True, exist_ok=True)
    (out/'.gitignore').write_text('steps/\n*.partial\n*.state.json\nlock\n.gitignore\n')
    lock = (out/'lock').open('a')                                 # the workers hold it too
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    tasks = {}
    for fit in cut_fits(source):
        path = out/'fits'/f'{name_of(fit)}.json'
        if not path.exists():
            tasks[fit] = (str(out), str(source), fit, budget)
        elif read(path)['series_budget'] != budget:
            raise ValueError(f'{path} was made with another budget.')
    print(f'{len(tasks)} fits to repeat with {budget:,} terms', flush=True)
    return run_part(repeat, lambda name, record: tasks if name is None else {}, workers, out, 'repeats', name_of)


# --- the summary -------------------------------------------------------------------------------------------

def end_of(record):
    """The kind of the end, and whether the fit was cut again."""
    return C.end_kind(record), bool(record.get('met_budget'))


def case_labels(case, records, repeats, starts):
    """The label of a case as it stands, with the repeats in place of the cut fits, and with those repeats alone that were
    not cut again; None if the case was not searched."""
    if len(records) != starts:
        return None
    ended = {i: r for i, r in repeats.items() if not r.get('met_budget')}
    keep = ('label', 'right_answer', 'default_kind', 'passing', 'area_range')
    return tuple({k: C.label(case[1], [some.get(r['index'], r) for r in records], starts=starts)[k] for k in keep} for some in ({}, repeats, ended))


def rests_on_a_fit_cut_again(part_a, with_repeats, without_cut_again):
    """For a case whose label differs: whether the new label needs a fit that was cut again. None if the label is the same."""
    return None if part_a['label'] == with_repeats['label'] else with_repeats['label'] != without_cut_again['label']


def collect(out, source):
    labels, fits = read(source/'labels.json'), cut_fits(source)
    entries = {(c['seed'], c['layout']): c for c in labels['cases']}
    line = {tuple(c): group for group, some in labels['pass_line'].items() for c in some}
    done = {fit: read(path) for fit in fits for path in [out/'fits'/f'{name_of(fit)}.json'] if path.exists()}
    rows, cases = [], []
    for fit, r in done.items():
        first, (kind, again) = read(first_record(source, fit)), end_of(r)
        side = lambda x: dict({k: x.get(k) for k in ('misfit', 'misfit_fine', 'series_terms', 'seconds', 'fine_seconds', 'outcome', 'stop')}, kind=C.end_kind(x),
                              area_cm2=1e4*x['area'] if 'area' in x else None, permittivity=x['state']['permittivity'] if 'state' in x else None)
        rows.append(dict(fit=name_of(fit), kind=kind, cut_again=again, limit=C.LIMITS['p95'](r['count']), **{'first': side(first), 'repeat': side(r)},
                         through=r['through'], peak_memory_mb=r['peak_memory_mb']))
    for case in sorted({fit[:2] for fit in done}):
        repeats = {fit[2]: r for fit, r in done.items() if fit[:2] == case}
        both = case_labels(case, L.read_records(L.case_folder(source, case), labels['sizes']['starts']), repeats, labels['sizes']['starts'])
        if both and both[0]['label'] != entries[case].get('label', both[0]['label']):
            raise ValueError(f'{case}: the records give another label than labels.json.')
        cases.append(dict(seed=case[0], layout=case[1], group=entries[case].get('group'), pass_line=line.get(case), repeats=len(repeats),
                          still_unknown=[name_of((*case, i)) for i, r in repeats.items() if end_of(r)[1]],
                          part_a=both and both[0], with_repeats=both and both[1], without_the_cut_again=both and both[2],
                          rests_on_a_fit_cut_again=both and rests_on_a_fit_cut_again(*both), label_differs=both and both[0]['label'] != both[1]['label'],
                          right_answer_differs=both and both[0]['right_answer'] != both[1]['right_answer']))
    result = dict(
        source=str(source), cut_fits=len(fits), repeated=len(done), missing=[name_of(f) for f in fits if f not in done],
        ends={kind: n for kind in C.KINDS for n in [sum(r['kind'] == kind for r in rows)] if n}, passing=[r['fit'] for r in rows if r['kind'] == C.PASSES],
        cut_again=[r['fit'] for r in rows if r['cut_again']], not_through_the_cut=[r['fit'] for r in rows if not r['through']['holds']],
        labels_that_differ=[[c['seed'], c['layout']] for c in cases if c['label_differs']],
        right_answers_that_differ=[[c['seed'], c['layout']] for c in cases if c['right_answer_differs']], fits=rows, cases=cases)
    write_json(out/'summary.json', result, indent=1)
    (out/'summary.md').write_text(markdown(result))
    return result


def markdown(result):
    number = lambda v, form: '' if v is None else format(v, form)
    names = lambda some: ', '.join(map(str, some)) or 'none'
    lines = ['# The fits that met the series budget, repeated with a larger one', '', 'Written by `repeat_cut_fits.py`. It changes no label, no pass-line case and no price.', '',
             f"- Cut fits {result['cut_fits']}, repeated {result['repeated']}, without a repeat: {names(result['missing'])}.",
             f"- Ends of the repeats: {', '.join(f'{n} {kind}' for kind, n in result['ends'].items()) or 'none'}. Passing: {names(result['passing'])}.",
             f"- Cut again, still unknown: {names(result['cut_again'])}.", f"- Not through the state of the first cut: {names(result['not_through_the_cut'])}.",
             f"- Cases whose label differs: {names(f'{s} {l}' for s, l in result['labels_that_differ'])}; whose right answer differs: "
             f"{names(f'{s} {l}' for s, l in result['right_answers_that_differ'])}.", '',
             '| Fit | End | M | M, twice the resolution | Limit | M at the first cut | Area cm2 | Permittivity | Terms | Seconds | Seconds of the check at twice the resolution | Through the cut |', '|'+'---|'*12]
    for r in result['fits']:
        x = r['repeat']
        lines.append('| '+' | '.join([r['fit'], r['kind']+(f', {CUT_AGAIN}' if r['cut_again'] else ''), number(x['misfit'], '.6g'), number(x['misfit_fine'], '.6g'),
                                      f"{r['limit']:.2f}", number(r['first']['misfit'], '.6g'), number(x['area_cm2'], '.2f'), number(x['permittivity'], '.2f'),
                                      number(x['series_terms'], ',d'), number(x['seconds'], '.0f'), number(x['fine_seconds'], '.0f'), 'yes' if r['through']['holds'] else 'NO, see summary.json'])+' |')
    lines += ['', '| Case | Group | On the pass line | Repeats | Label in Part A | Passing | Label with the repeats | Passing | Right answer | Still unknown | The difference rests on a fit cut again |', '|'+'---|'*11]
    for c in result['cases']:
        a, b = c['part_a'] or {}, c['with_repeats'] or {}
        answers = [x.get('right_answer', '') for x in (a, b)]
        lines.append('| '+' | '.join(map(str, [f"{c['seed']} {c['layout']}", c['group'] or 'not searched', c['pass_line'] or 'no', c['repeats'], a.get('label', ''), a.get('passing', ''),
                                               b.get('label', ''), b.get('passing', ''), answers[0] if answers[0] == answers[1] else ' -> '.join(answers), names(c['still_unknown']),
                                               {None: '', True: 'yes', False: 'no'}[c['rests_on_a_fit_cut_again']]]))+' |')
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True, help='the run folder of Part A')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--budget', type=int, default=BUDGET)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--test-seeds', action='store_true')
    parser.add_argument('--collect', action='store_true', help='only write the summary again')
    a = parser.parse_args()
    if a.out.resolve() == a.source.resolve():
        parser.error('the repeats go into a folder of their own')
    if not a.collect:
        if any(fit[0] >= L.FIRST_TEST_SEED for fit in cut_fits(a.source)):
            here = Path(__file__).resolve().parent
            if not a.test_seeds or 'throwaway' in str(a.out.resolve()):
                parser.error('test seeds need --test-seeds, and never go into a throwaway folder')
            if subprocess.run(['git', 'status', '--porcelain', '--', '.', '../../solvers/bem_inverse'], cwd=here, capture_output=True, text=True, check=True).stdout:
                parser.error('uncommitted changes in the package or in solvers/bem_inverse: commit and push them first')
            print('commit', subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=here, capture_output=True, text=True, check=True).stdout.strip(), flush=True)

        def all_of_it():
            ended = run(a.out, a.source, a.budget, a.workers)
            collect(a.out, a.source)
            print((a.out/'summary.md').read_text(), flush=True)
            return ended
        finish(all_of_it)
    collect(a.out, a.source)
    print((a.out/'summary.md').read_text())


if __name__ == '__main__':
    main()
