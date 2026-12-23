"""Part C: single-start against many-start permittivity gaps on the Ambiguous cases of the pass line (plan 02).

The question: with the permittivity held at the rival's value and everything else free, how well can the old
traces and one more still be fitted? The area moves freely; its change is reported, not tested.

Object 1 is the passing label end with the lowest M. The rival is the passing end with the lowest M whose
contrast (permittivity minus 4) differs from object 1's by a factor of 1.3 or more; without one the case has no
gap. A candidate a is one more trace: the eight of MANY, and the first FEW trace again. Its data are object 1's
prediction, without noise, at the case's eta.

- Permittivity gap G(a): the lowest M on the old traces plus a over the retained ends and the unchanged rival. A
  refit minimises M in one stage on all frequencies, discrepancy stop off. A retained end is a valid end.
- Six different starts that ended per candidate: a refit that raised is replaced by the next start of the list.
  Then two more from the best ends of the other candidates. Every retained end is scored on every candidate.
- The single-start gap uses the refit from the rival alone, and the unchanged rival.
- G0 is the lowest M on the old traces among the retained ends and the rival; the excess is G(a) - G0, with the
  same G0 for both searches. R(a) is the raw gap ||(F_a(rival) - F_a(object 1))/eta||^2.
- A candidate is complete when six own refits ended and the one from the rival is among them. Only complete
  candidates are counted. A refit that raised has not ended, also when the runner caught the exception and
  returned its last state. That state is still a feasible point if it is valid, so it is kept.
- Beside G(a), descriptive only: the lowest known M(a) over the label's passing ends whose contrast differs from
  object 1's by 1.3 or more on the rival's side. Those ends have other permittivities.

Every gap is an upper bound. Each state carries its scores at the fit's resolution and at twice it, and every
gap is computed from both, the choice of the lowest state included.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.gaps run --out <run> --workers 14
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.gaps collect --out <run>
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse.errors import STAGE_QUOTA  # noqa: E402

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402
from .finite_changes import SMALLEST_MOVE, polygon  # noqa: E402
from .failures import numerical_traceback  # noqa: E402
from .pool import finish, run_part, write_json  # noqa: E402

SETTINGS = X.FitSettings(noise_factor=0., stages='full_only', wall_limit=False, series_budget=X.SERIES_BUDGET)
SHIFT = S.LIGHT_SPEED/(max(S.FREQUENCIES_HZ)*np.sqrt(S.BACKGROUND_PERMITTIVITY))/10   # a tenth of the shortest wavelength
STARTS, SHARED = 6, 2
OVERSTATED, SMALLEST_DIFFERENCE = 3., 1.     # single over many; the least difference that counts for the excess
RESOLUTIONS = ('fit', 'fine')
CAPS = ('maximum_iterations', STAGE_QUOTA)     # a refit that ends so had not finished


# --- the pair and the starts -------------------------------------------------------------------------

def contrast(record):
    return record['state']['permittivity']-S.BACKGROUND_PERMITTIVITY


def choose_pair(records):
    """(object 1, rival) from the label records, the rival None if no passing end's contrast differs from object 1's."""
    good = sorted((r for r in records if C.passes(r)), key=lambda r: r['misfit'])
    if not good:
        raise ValueError('No state passes the data check.')
    return good[0], next((r for r in good if C.differs(contrast(r), contrast(good[0]))), None)


def on_rivals_side(value, first, rival):
    """Whether a contrast differs from object 1's and is larger or smaller than it as the rival's is."""
    return C.differs(value, first) and (value > first) == (rival > first)


def same_state(a, b):
    """Two starts are the same when their outlines differ by less than 1% of the area and the permittivities agree."""
    first, second = polygon(a), polygon(b)
    return a.permittivity == b.permittivity and first.symmetric_difference(second).area < SMALLEST_MOVE*min(first.area, second.area)


def moved(state, by):
    c = state.coefficients.copy()
    c[len(c)//2] += by
    return S.State(c, state.permittivity)


def make_starts(rival):
    """Every valid and different start in the plan's order, [(name, state)], and why the others are not used."""
    centre, radius = polygon(rival).centroid, np.sqrt(rival.area/np.pi)
    circle = lambda factor: S.State.circle(complex(centre.x, centre.y), factor*radius, rival.permittivity)
    listed = [('rival', rival), ('circle', circle(1.)), ('circle_0.80', circle(.8)), ('circle_1.25', circle(1.25)),
              ('left', moved(rival, -SHIFT)), ('right', moved(rival, SHIFT)), ('deeper', moved(rival, 1j*SHIFT)),
              ('nearer', moved(rival, -1j*SHIFT)), ('circle_0.64', circle(.64)), ('circle_1.56', circle(1.56))]
    used, left_out = [], {}
    for name, state in listed:
        twin = None if S.state_problem(state) else next((n for n, other in used if same_state(state, other)), None)
        reason = S.state_problem(state) or (f'same as {twin}' if twin else None)
        if reason:
            left_out[name] = reason
        else:
            used.append((name, state))
    return used, left_out


def own_starts(names, ended):
    """The starts of one candidate: the first six that did not raise. ``ended`` maps a finished refit to True or False."""
    chosen, standing = [], 0
    for name in names:
        if standing == STARTS:
            break
        chosen.append(name)
        standing += ended.get(name) is not False
    return chosen


# --- one case: its scores ----------------------------------------------------------------------------

def candidate_traces():
    return S.LAYOUTS['many']+S.LAYOUTS['few'][:1]


def scores(state, case, predictions):
    """M on the old traces and what each candidate adds to it, at both resolutions, from one prediction each."""
    old, result = len(case['traces']), {}
    for name in RESOLUTIONS:
        predicted = X.predict(state, case['traces']+candidate_traces(), SETTINGS, fine=name == 'fine')
        square = lambda difference: np.sum(np.abs(difference)**2, axis=0)/case['eta']**2
        result[name] = dict(old=float(square(predicted[:, :old]-case['data']).sum()),
                            added=square(predicted[:, old:]-predictions[name]).tolist())
    return result


def gap_folder(out, case):
    return Path(out)/'gaps'/L.case_folder(out, case).name


def load_pair(out, case):
    """The case, its pair and the candidates' data, for a task."""
    pair = json.loads((gap_folder(out, case)/'pair.json').read_text())
    return (L.prepare(L.case_folder(out, case), case), pair,
            {k: np.array(p['real'])+1j*np.array(p['imag']) for k, p in pair['predictions'].items()})


def prepare(task):
    """The pair, the candidates' data, the starts and the rival's own scores of one case."""
    out, case, starts = task
    kept = L.prepare(L.case_folder(out, case), case)
    first, rival = choose_pair(L.read_records(L.case_folder(out, case), starts))
    record = dict(seed=case[0], layout=case[1], object_1=first['index'], area_1=first['area'], permittivity_1=first['state']['permittivity'],
                  rival=None if rival is None else rival['index'], problem=None)
    if rival is not None:
        one, two = S.State.from_record(first['state']), S.State.from_record(rival['state'])
        used, left_out = make_starts(two)
        record.update(area_rival=rival['area'], permittivity=two.permittivity, starts=[[n, s.record()] for n, s in used],
                      left_out=left_out, rival_state=two.record())
        try:
            predictions = {name: X.predict(one, candidate_traces(), SETTINGS, fine=name == 'fine') for name in RESOLUTIONS}
            record.update(rival_scores=scores(two, kept, predictions),
                          predictions={k: dict(real=p.real.tolist(), imag=p.imag.tolist()) for k, p in predictions.items()})
        except Exception:
            record.update(problem='object 1 or the rival could not be scored', traceback=numerical_traceback())
    folder = gap_folder(out, case)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder/'pair.json', record)
    return record


def refit(task):
    """One refit for one candidate, with its scores on every candidate. ``ended``: neither the fit nor its runner raised."""
    out, case, candidate, name, begin = task
    kept, pair, predictions = load_pair(out, case)
    record = dict(candidate=candidate, start=name, ended=False, left_out='raised', scores=None)
    try:
        result = X.fit_line(kept['traces']+(candidate_traces()[candidate],),
                            np.column_stack((kept['data'], predictions['fit'][:, candidate])), kept['eta'],
                            S.State.from_record(begin), permittivity=pair['permittivity'], settings=SETTINGS)
        record.update(result.record(), ended=result.outcome != 'EXCEPTION', left_out=result.problem, steps=sum(s['accepted'] for s in result.stages),
                      ended_at_cap=any(s['stop'] in CAPS for s in result.stages),
                      area_over_rival=result.state.area/pair['area_rival'], area_over_object_1=result.state.area/pair['area_1'])
        if result.problem is None:
            record.update(left_out='scoring raised')
            record.update(scores=scores(result.state, kept, predictions), left_out=None)
    except Exception:
        record.update(traceback=numerical_traceback())
    write_json(gap_folder(out, case)/f'a{candidate}_{name}.json', record)
    return record


def score_known(task):
    """Scores of the label's passing ends whose contrast lies on the rival's side: forward solves only."""
    out, case, starts = task
    kept, pair, predictions = load_pair(out, case)
    one, two = (pair[k]-S.BACKGROUND_PERMITTIVITY for k in ('permittivity_1', 'permittivity'))
    record = []
    for r in L.read_records(L.case_folder(out, case), starts):
        if C.passes(r) and on_rivals_side(contrast(r), one, two):
            line = dict(index=r['index'], permittivity=r['state']['permittivity'], area=r['area'], scores=None)
            try:
                line.update(scores=scores(S.State.from_record(r['state']), kept, predictions))
            except Exception:
                line.update(traceback=numerical_traceback())
            record.append(line)
    write_json(gap_folder(out, case)/'known.json', record)
    return record


def total(score, candidate, resolution='fit'):
    """M on the old traces plus a."""
    return score[resolution]['old']+score[resolution]['added'][candidate]


def best_of_others(refits, candidate):
    """The two best different retained ends of the other candidates' own starts, scored on this one."""
    ends, chosen = [r for r in refits if r['candidate'] != candidate and r['left_out'] is None], []
    for r in sorted(ends, key=lambda r: total(r['scores'], candidate)):
        if all(r['state'] != other['state'] for other in chosen):
            chosen.append(r)
        if len(chosen) == SHARED:
            break
    return chosen


class Gaps:
    """The pair of each case, then its six refits a candidate, then the two shared ones."""

    def __init__(self, out, cases, starts):
        self.out, self.starts, self.issued = Path(out), starts, set()
        self.pairs, self.refits, self.known = dict.fromkeys(cases), {case: {} for case in cases}, {}
        for case in cases:
            folder = gap_folder(out, case)
            if (folder/'pair.json').exists():
                self.pairs[case] = json.loads((folder/'pair.json').read_text())
                self.refits[case] = {p.stem: json.loads(p.read_text()) for p in sorted(folder.glob('a*.json'))}
            if (folder/'known.json').exists():
                self.known[case] = json.loads((folder/'known.json').read_text())

    def own_names(self, case, candidate):
        ended = {r['start']: r['ended'] for r in self.refits[case].values() if r['candidate'] == candidate}
        return own_starts([name for name, _ in self.pairs[case]['starts']], ended)

    def own(self, case):
        """The candidates' own refits, or None while one is missing."""
        found = [self.refits[case].get(f'a{a}_{name}') for a in range(len(candidate_traces())) for name in self.own_names(case, a)]
        return None if None in found else found

    def wanted(self, case):
        pair, out, every = self.pairs[case], str(self.out), range(len(candidate_traces()))
        if pair is None:
            return {'pair': ('prepare', (out, case, self.starts))}
        if pair['rival'] is None or pair['problem']:
            return {}
        states, own = dict(pair['starts']), self.own(case)
        tasks = {f'a{a}_{name}': ('refit', (out, case, a, name, states[name])) for a in every for name in self.own_names(case, a)}
        tasks['known'] = ('score_known', (out, case, self.starts))
        if own is not None:
            tasks.update({f'a{a}_shared_{i}': ('refit', (out, case, a, f'shared_{i}', r['state']))
                          for a in every for i, r in enumerate(best_of_others(own, a), 1)})
        return tasks

    def react(self, name, record):
        if name is None:
            self.issued = {(case, key) for case in self.pairs for key in self.refits[case]} | {(case, 'known') for case in self.known}
        elif name[1] == 'pair':
            self.pairs[name[0]] = record
        elif name[1] == 'known':
            self.known[name[0]] = record
        else:
            self.refits[name[0]][name[1]] = record
        new = {(case, key): task for case in (self.pairs if name is None else [name[0]])
               for key, task in self.wanted(case).items() if (case, key) not in self.issued}
        self.issued.update(new)
        return new


def work(task):
    return dict(prepare=prepare, refit=refit, score_known=score_known)[task[0]](task[1])


def line_cases(out):
    labels = json.loads((out/'labels.json').read_text())
    return [tuple(c) for c in labels['pass_line']['ambiguous']], labels['sizes']['starts']


def run(out, workers):
    return run_part(work, Gaps(out, *line_cases(out)).react, workers, out, 'part_c', lambda name: f'seed {name[0][0]} {name[1]}')


# --- the gaps: pure functions of the scores ------------------------------------------------------------

def overstated(single, many, floor):
    """Whether the single-start gap is 3 times the many-start gap or more: for G, and for the excess over G0."""
    return dict(gap=single >= OVERSTATED*many,
                excess=single-floor >= OVERSTATED*(many-floor) and single-many >= SMALLEST_DIFFERENCE)


def why_incomplete(refits, candidate):
    """None for a complete candidate: six own refits ended, the one from the rival among them."""
    own = [r for r in refits if r['candidate'] == candidate and not r['start'].startswith('shared')]
    if not any(r['ended'] for r in own if r['start'] == 'rival'):
        return 'the refit from the rival raised'
    return None if sum(r['ended'] for r in own) >= STARTS else 'fewer than six starts ended'


def candidate_gaps(pair, refits, candidate, resolution):
    """G and the area behind it, the single-start gap, G0, both excesses and R(a) of one candidate at one resolution."""
    rival = dict(name='unchanged rival', scores=pair['rival_scores'], area=pair['area_rival'])
    kept = [rival]+[dict(name=f"a{r['candidate']}_{r['start']}", scores=r['scores'], area=r['area']) for r in refits if r['left_out'] is None]
    lowest = lambda states: min(states, key=lambda k: total(k['scores'], candidate, resolution))
    best, alone = lowest(kept), lowest([k for k in kept if k['name'] in ('unchanged rival', f'a{candidate}_rival')])
    many, single = (total(k['scores'], candidate, resolution) for k in (best, alone))
    floor = min(k['scores'][resolution]['old'] for k in kept)
    return dict(gap=many, from_state=best['name'], area_over_rival=best['area']/pair['area_rival'], area_over_object_1=best['area']/pair['area_1'],
                single_start_gap=single, single_from_state=alone['name'], floor=floor, excess=many-floor, single_start_excess=single-floor,
                raw_gap=pair['rival_scores'][resolution]['added'][candidate], overstated=overstated(single, many, floor))


def lowest_known(known, candidate, resolution):
    """The label end with the lowest M(a) on the rival's side of the contrast. Descriptive: it has its own permittivity."""
    scored = [k for k in known if k['scores']]
    if not scored:
        return None
    best = min(scored, key=lambda k: total(k['scores'], candidate, resolution))
    return dict(misfit=total(best['scores'], candidate, resolution), end=best['index'], permittivity=best['permittivity'], area=best['area'])


def shared_attempts(refits, candidate):
    """What became of the two shared starts of a candidate: ended, raised, or missing for want of an end to share."""
    found = {r['start']: r for r in refits if r['candidate'] == candidate}
    return ['missing' if r is None else 'ended' if r['ended'] else 'raised' for r in (found.get(f'shared_{i}') for i in range(1, SHARED+1))]


def scoring_cost(pair, refits, known, old):
    """Forward solves that score states, apart from the refits: 10 factorisations a state, one right-hand side a trace.

    Object 1 is predicted on the candidates only. A state whose scoring raised is counted as unknown work.
    """
    each, new = len(RESOLUTIONS)*len(S.FREQUENCIES_HZ), len(candidate_traces())
    states = [r['scores'] for r in refits if r['left_out'] in (None, 'scoring raised')]+[k['scores'] for k in known]
    scored = 1+sum(s is not None for s in states)                                # the unchanged rival first
    return dict(states=scored+1, factorisations=each*(scored+1), forward_right_hand_sides=each*(new+scored*(old+new)),
                states_with_unknown_work=sum(s is None for s in states))


def spread(values):
    """Smallest, median and largest; None without a value."""
    return [float(f(values)) for f in (np.min, np.median, np.max)] if values else None


def count_all(rows):
    """The counts of Part C over its cases. The denominator of the threefold counts is the complete candidates."""
    every = [f for r in rows for f in r.get('refits', [])]
    candidates = [c for r in rows for c in r.get('candidates', [])]
    complete = [c for c in candidates if c['incomplete'] is None]
    tally = lambda values: {str(v): n for v, n in sorted(Counter(values).items(), key=lambda item: str(item[0]))}
    areas = lambda name: spread([c['fit'][name] for c in complete])
    return dict(
        cases=len(rows), eligible_cases=sum('candidates' in r for r in rows), without_rival=sum(r['rival'] is None for r in rows),
        pairs_that_could_not_be_scored=sum(bool(r['problem']) for r in rows), candidates=len(candidates), complete_candidates=len(complete),
        incomplete=tally(c['incomplete'] for c in candidates if c['incomplete']),
        overstated={name: {kind: sum(c[name]['overstated'][kind] for c in complete) for kind in ('gap', 'excess')} for name in RESOLUTIONS},
        area_behind_the_gap=dict(over_rival=areas('area_over_rival'), over_object_1=areas('area_over_object_1')),
        refits=len(every), refits_raised=sum(not f['ended'] for f in every), left_out=tally(f['left_out'] for f in every if f['left_out']),
        outcomes=tally(f['outcome'] for f in every),
        without_a_step=sum(f['steps'] == 0 for f in every), ended_at_cap=sum(bool(f['ended_at_cap']) for f in every),
        met_budget=sum(bool(f.get('met_budget')) for f in every), stops=tally(f['stop'] for f in every),
        shared=tally(s for c in candidates for s in c['shared']),
        largest_change_at_twice_the_resolution=max((abs(c['fine'][k]-c['fit'][k]) for c in complete for k in ('gap', 'single_start_gap')), default=None))


def collect(out):
    cases, starts = line_cases(out)
    gaps, rows = Gaps(out, cases, starts), []
    if gaps.react(None, None):
        raise ValueError('The refits are not complete.')
    for case in cases:
        pair, refits, known = gaps.pairs[case], list(gaps.refits[case].values()), gaps.known.get(case, [])
        row = {k: pair.get(k) for k in ('seed', 'layout', 'object_1', 'area_1', 'permittivity_1', 'rival', 'area_rival', 'permittivity', 'left_out', 'problem')}
        if pair['rival'] is not None and not pair['problem']:
            row.update(
                starts=[name for name, _ in pair['starts']], cost=L.cost(refits), scoring=scoring_cost(pair, refits, known, len(S.LAYOUTS[case[1]])),
                known_ends=len(known), known_ends_not_scored=sum(k['scores'] is None for k in known),
                candidates=[dict(trace=list(trace), incomplete=why_incomplete(refits, a), shared=shared_attempts(refits, a),
                                 **{name: dict(candidate_gaps(pair, refits, a, name), lowest_known=lowest_known(known, a, name)) for name in RESOLUTIONS})
                            for a, trace in enumerate(candidate_traces())],
                refits=[dict(candidate=r['candidate'], start=r['start'], ended=r['ended'], left_out=r['left_out'], outcome=r.get('outcome'), stop=r.get('stop'), steps=r.get('steps'),
                             ended_at_cap=r.get('ended_at_cap'), met_budget=r.get('met_budget'), series_terms=r.get('series_terms'), misfit=r.get('misfit'), area_over_rival=r.get('area_over_rival'),
                             area_over_object_1=r.get('area_over_object_1'), old=r['scores']['fit']['old'] if r['scores'] else None,
                             factorisations=r['work']['factorisations'] if 'work' in r else None) for r in refits])
        rows.append(row)
    result = dict(name='permittivity gap', settings=SETTINGS.described(), summary=count_all(rows), cases=rows)
    write_json(out/'gaps.json', result, indent=1)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'collect'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1)
    a = parser.parse_args()
    if a.action == 'run':
        finish(lambda: run(a.out, a.workers))
    print(json.dumps(collect(a.out)['summary'], indent=1))


if __name__ == '__main__':
    main()
