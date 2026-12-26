"""One round: every arm adds pairs one at a time to the same start layout, on the same shapes, starts and data.

Owner: investigator-pairs. Plan: docs/iterations/choose_measurements_actively/03_find_a_rule_for_the_next_pair_on_a_circle/plan.md.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.run_round <name> --seeds 0-31 --steps 4 \
        --arms fixed:even random farthest echo information outline_information profiled held raw oracle

An arm is a rule name, or ``rule/fallback`` for a gap rule (``profiled``, ``held``, ``raw``): the fallback picks when the
pool has no rival. ``fixed:<name>`` follows a sequence of ``SEQUENCES``; ``layout:<name>`` measures the whole layout of
``LAYOUTS[name][n]`` for each number of pairs n, with no pair kept from one n to the next. ``oracle`` reads the truth
(the linear model's predicted area error at the truth): a reference, not a rule.

Every step of every arm is fitted by ``fitter.fit_many`` from the same starts: the first ``--starts`` of the shape's start
bank, and the arm's answer of the step before (start index ``--starts``). The answer of a pool is its valid state of
lowest misfit (``rules.judge``); ``answer_bank`` is the same without the warm start. A fit from the truth is added to every
job for the diagnosis of stuck searches only: it is taken out before the pool is judged, and no arm sees it.

One line a (seed, arm, step) goes to ``<out>/<name>/rows.jsonl``. Work: ``fit_seconds`` and ``fit_solves`` of the step's
pool, ``choose_seconds`` of the pick. A relaunch with the same name goes on after the last finished step.
"""
import argparse
import json
import subprocess
from dataclasses import replace
from pathlib import Path
from time import perf_counter

import numpy as np

from experiments.quantify_shape_uncertainty import family as F

from . import fitter as X
from . import rules as R
from . import scene as S
from . import score as E
from . import table as T

OUT = Path('results/active_sensing/2026-12-26_next_pair_on_a_circle')
# Evenly spaced, untuned: transmitters at 0, 180, 90, 270, 45, 225, 135, 315 degrees, the receiver 90 degrees on.
# 'even' starts with two pairs that share a mirror line (i+j = 18 mod 72): every shape has an exact mirror twin there.
# Close pairs, untuned: 10 degrees wide, transmitters at 0, 120, 240, then 60, 180, 300 degrees. No shared mirror line.
SEQUENCES = {'even': ((0, 18), (36, 54), (18, 36), (0, 54), (9, 27), (45, 63), (27, 45), (9, 63)),
             'close': ((0, 2), (24, 26), (48, 50), (12, 14), (36, 38), (60, 62)),
             # the same six, then the six directions between them: 10-degree pairs every 30 degrees round the ring
             'close12': ((0, 2), (24, 26), (48, 50), (12, 14), (36, 38), (60, 62), (6, 8), (30, 32), (54, 56), (18, 20), (42, 44), (66, 68)),
             # layout-helper's kept order (its first six, chosen by fits on seeds 100 to 163), then six more by a greedy
             # search with the truth's linear model on the same seeds (04:12 UTC): for the runs that go beyond six pairs
             'kept12': ((0, 2), (24, 26), (48, 50), (16, 18), (30, 32), (8, 10), (36, 38), (42, 44), (20, 22), (54, 56), (64, 66), (60, 62)),
             # for 1.2 GHz alone: the kept six, then six more by the same greedy search at that frequency (04:37 UTC). It adds
             # two wide pairs first, as investigator-fits' ceiling by fits says a fixed order must there.
             'mixed12': ((0, 2), (24, 26), (48, 50), (16, 18), (30, 32), (8, 10), (0, 26), (6, 56), (36, 38), (58, 60), (42, 44), (64, 66))}
LAYOUTS = {}
GIVEN = {}                                                # arm ``given:<name>``: a whole pair sequence for each seed, from a file
CHUNK = 24                                                # states in one batch of whole tables with Jacobians (4 MB each)
NEAR = 0.10                                                                      # image distance within which two ends are one basin (diagnosis)
FITS = 4096                                               # fits in one call of the fitter (it chunks its own solves)
STUCK = 1.0                                               # the truth start ends this much lower in M: the search missed it


def key(pairs):
    return tuple(map(tuple, np.asarray(pairs, int).reshape(-1, 2).tolist()))


def parse_seeds(text):
    seeds = []
    for part in text.split(','):
        low, _, high = part.partition('-')
        seeds += range(int(low), int(high or low)+1)
    return seeds


def read_layouts(path):
    """Sequences and layouts of a JSON file: {"sequences": {name: [[i, j], ...]}, "layouts": {name: {"3": [[i, j], ...]}}}."""
    kept = json.loads(Path(path).read_text())
    SEQUENCES.update({name: key(pairs) for name, pairs in kept.get('sequences', {}).items()})
    LAYOUTS.update({name: {int(n): key(pairs) for n, pairs in by.items()} for name, by in kept.get('layouts', {}).items()})


# The numbers held in each stage of a fit (investigator-fits): circle first is the fitter's default; ``ellipse`` frees the
# ellipse's two numbers between the circle and the whole outline.
SEARCHES = {'default': X.DEFAULT.stages, 'ellipse': ((3, 4, 5, 6, 7, 8), (5, 6, 7, 8), ())}


class Round:
    def __init__(self, seeds, starts, settings, truth_start=True, cases=None):
        self.cases = cases or {seed: T.make_case(seed) for seed in seeds}
        self.bank = {seed: S.draw_starts(seed, starts) for seed in seeds}
        self.count, self.settings, self.truth_start = starts, settings, truth_start
        self.many = False                                                        # whether the rules for several rivals are scored
        self.first_bank = None                                                   # a dense bank for the fits without a warm start
        self.carry = 1                                                           # separate fitted states that start the next fit
        self.retry_bank = None                                                   # a second bank for a pool with no passing state
        self.retry = 'none'                                                      # none, grid, around or both (around, then the grid)
        self.later = None                                                        # bank starts of a fit that has a carried answer (None: all)
        self.pools, self.scores = {}, {}

    # --- fits ---------------------------------------------------------------------------------------

    def fit(self, wanted):
        """Fit the (seed, pairs, warm) that have no pool yet, all in one batch."""
        wanted = [w for w in dict.fromkeys(wanted) if w not in self.pools]
        if not wanted:
            return
        jobs = []
        banks = []
        for seed, pairs, warm in wanted:
            case, extra = self.cases[seed], ([np.atleast_2d(np.array(warm))] if warm is not None else [])
            if self.truth_start:
                extra.append(S.numbers(case.truth))
            bank = self.first_bank if warm is None and self.first_bank is not None else self.bank[seed]
            if warm is not None and self.later is not None:                      # fewer bank starts once an answer is carried over
                bank = bank[:self.later]
            banks.append(len(bank))
            jobs.append((np.array(pairs), case.measure(pairs), case.eta, np.vstack((bank, *extra)), None))
        started, each = perf_counter(), max(1, FITS//max(len(job[3]) for job in jobs))
        for at in range(0, len(jobs), each):
            for one, bank, records in zip(wanted[at:at+each], banks[at:at+each], X.fit_many(jobs[at:at+each], self.settings)):
                truth = records.pop() if self.truth_start else None             # never in the pool
                self.pools[one] = dict(pool=records, truth=truth, bank=bank)
        print(f'  {len(jobs)} jobs fitted in {perf_counter()-started:.0f} s', flush=True)
        if self.retry in ('around', 'both'):                                     # investigator-fits' remedy: 32 starts round the best end, all numbers free
            self._again(wanted, self._around, replace(self.settings, stages=((),)), 'around the best end')
        if self.retry in ('grid', 'both') and self.retry_bank is not None:
            self._again(wanted, lambda one: self.retry_bank, self.settings, 'the grid')

    def _around(self, one):
        """32 starts round the pool's valid end of lowest misfit (spread 0.004 on the nine outline numbers, 0.2 on the log
        permittivity), or None if no end is valid. It reads the seed, the number of pairs and the pool only."""
        seed, pairs, _ = one
        first = R.judge(self.pools[one]['pool'])['first']
        if first is None:
            return None
        spread = np.r_[np.full(S.NUMBERS-1, 0.004), 0.2]
        generator = np.random.default_rng([20261226, 6, seed, len(pairs)])
        return np.array(self.pools[one]['pool'][first]['q'])+spread*generator.standard_normal((32, S.NUMBERS))

    def _again(self, wanted, bank_of, settings, label):
        """Fit the pools without a passing state again from ``bank_of(pool key)``; the new ends join the pool. Truth-free:
        it reads the pool's own misfits only. The same for every arm."""
        again = [(one, bank_of(one)) for one in wanted if not any(r['passes'] for r in self.pools[one]['pool'])]
        again = [(one, bank) for one, bank in again if bank is not None]
        if not again:
            return
        started, each = perf_counter(), max(1, FITS//max(len(bank) for _, bank in again))
        jobs = [(np.array(one[1]), self.cases[one[0]].measure(one[1]), self.cases[one[0]].eta, bank, None) for one, bank in again]
        for at in range(0, len(jobs), each):
            for (one, _), records in zip(again[at:at+each], X.fit_many(jobs[at:at+each], settings)):
                pool = self.pools[one]['pool']
                first = 1+max(r['start'] for r in pool)+(1 if self.truth_start else 0)
                for r in records:
                    r['start'] += first
                pool.extend(records)
                self.pools[one]['retried'] = (self.pools[one].get('retried') or [])+[label]
        freed = sum(any(r['passes'] for r in self.pools[one]['pool']) for one, _ in again)
        print(f'  {len(jobs)} jobs without a passing state fitted again from {label}: {freed} now pass, {perf_counter()-started:.0f} s', flush=True)

    # --- scores of the state rules ----------------------------------------------------------------------

    def score(self, wanted, candidates, oracle=False):
        """The state rules' scores of every candidate for each (seed, pairs, warm), kept in ``self.scores``.

        The gap rules are scored twice: against the rival by area, and under the names ``<rule>@image`` against the rival
        by image distance. The states' tables come from the fit's own model, a batch at a time.
        """
        need = []
        for one in dict.fromkeys(wanted):
            if one in self.scores:
                continue
            pool = self.pools[one]['pool']
            said = {by: R.judge(pool, by) for by in ('area', 'image')}
            states = {} if said['area']['first'] is None else {'first': pool[said['area']['first']]['q']}
            states.update({by: pool[said[by]['rival']]['q'] for by in said if said[by]['triggered']})
            if self.many:                                                        # every separate answer besides state 1
                apart = R.separate(pool)
                if len(apart) > 1 and apart[0] == said['area']['first']:
                    states.update({f'apart{number}': pool[k]['q'] for number, k in enumerate(apart[1:], 1)})
            if oracle:
                states['truth'] = S.numbers(self.cases[one[0]].truth).tolist()
            need.append((one, states))
            if not states:
                self.scores[one] = dict(seconds=0., states=0)
        self._ends = {}
        self._tables(need, lambda one, tables: self._score(one, tables, candidates))
        ends = [(one, dict(minus=minus, plus=plus)) for one, (minus, plus, _) in self._ends.items()]
        self._tables(ends, lambda one, tables: self._valley(one, tables, candidates))

    def _tables(self, need, use):
        """Whole tables with Jacobians of the named states of each job, a batch at a time; ``use(job, tables)`` as soon as a job is whole."""
        model = X.model_of(self.settings)
        flat = [(one, name, np.array(q)) for one, states in need for name, q in states.items()]
        tables, sizes = {}, {one: len(states) for one, states in need}
        for at in range(0, len(flat), CHUNK):
            part = flat[at:at+CHUNK]
            started = perf_counter()
            table, jacobian = model.jacobian_table(np.array([q for _, _, q in part]))
            share = (perf_counter()-started)/len(part)
            for (one, name, q), a, b in zip(part, table, jacobian):
                tables.setdefault(one, {})[name] = (q, a, b, share)
            for one in [one for one in tables if len(tables[one]) == sizes[one]]:
                use(one, tables.pop(one))

    def _valley(self, one, tables, candidates):
        """The gap rules on the two ends of the valley around state 1, under the names ``<rule>@valley``."""
        seed, pairs, _ = one
        case, started = self.cases[seed], perf_counter()
        minus, plus = tables['minus'][:3], tables['plus'][:3]
        scores = R.state_scores(np.array(pairs), candidates, case.eta, minus, plus, R.GAP_RULES, hold='line')
        own = self.scores[one]
        own.update({f'{rule}@valley': values for rule, values in scores.items()})
        # information gain as the mean over the answer and the valley's two ends, in place of the answer alone
        ends = [R.state_scores(np.array(pairs), candidates, case.eta, end, None, R.MEAN_RULES) for end in (minus, plus)]
        own.update({f'{rule}@valley': (own[rule]+ends[0][rule]+ends[1][rule])/3 for rule in R.MEAN_RULES if rule in own})
        own.update(valley_seconds=perf_counter()-started+tables['minus'][3]+tables['plus'][3],
                   valley=dict(halved=self._ends[one][2], image_distance=E.image_distance(S.state(minus[0]), S.state(plus[0])),
                               area_ratio=S.state(plus[0]).area/S.state(minus[0]).area))

    def _score(self, one, tables, candidates):
        seed, pairs, _ = one
        case, started, out = self.cases[seed], perf_counter(), {}
        fitted = {name: t for name, t in tables.items() if name != 'truth'}
        if 'first' in fitted:
            first = fitted['first'][:3]
            out = R.state_scores(np.array(pairs), candidates, case.eta, first, fitted['area'][:3] if 'area' in fitted else None)
            if 'image' in fitted:
                other = R.state_scores(np.array(pairs), candidates, case.eta, first, fitted['image'][:3], R.GAP_RULES, hold='line')
                out.update({f'{rule}@image': values for rule, values in other.items()})
            apart = [fitted[name][:3] for name in sorted(fitted) if name.startswith('apart')]
            if apart:
                out.update(R.committee_scores(np.array(pairs), candidates, case.eta, [first]+apart), separate=1+len(apart))
            for by in ('area', 'image'):
                if by in fitted:
                    out[f'existing_gap_{by}'] = float(np.sum(R.stacked(fitted[by][1]-first[1], np.array(pairs), case.eta)**2))
            pool = self.pools[one]['pool']
            answer = pool[R.judge(pool)['first']]
            self._ends[one] = R.valley_ends(first[0], R.stacked(first[2], np.array(pairs), case.eta), answer['M'], answer['N'])
        seconds = perf_counter()-started+sum(t[3] for t in fitted.values())
        if 'truth' in tables:                                                    # reads the truth: a reference only
            q, _, jacobian, _ = tables['truth']
            A, J = R.stacked(jacobian, np.array(pairs), case.eta), R.pair_rows(jacobian, candidates, case.eta)
            out['oracle'] = R.outline_information(A, J, q)
        self.scores[one] = dict(out, seconds=seconds, states=len(fitted))

    # --- one line a pool --------------------------------------------------------------------------------

    def carried(self, one):
        """What starts the next fit of this arm: the answer, and with ``carry`` above 1 the other separate valid states of
        the pool in the order of their misfit (each ``NEAR`` or more from those before it). No truth."""
        pool = self.pools[one]['pool']
        answer = R.judge(pool)['first']
        if answer is None:
            return None
        if self.carry <= 1:
            return tuple(pool[answer]['q'])
        valid = sorted((k for k, r in enumerate(pool) if r['valid'] and r['M'] is not None and np.isfinite(r['M'])),
                       key=lambda k: (pool[k]['M'], pool[k]['start']))
        kept, states = [], []
        for k in valid:
            state = S.state(pool[k]['q'])
            if all(E.image_distance(state, other) >= NEAR for other in states):
                kept.append(tuple(pool[k]['q']))
                states.append(state)
                if len(kept) == self.carry:
                    break
        return tuple(kept)

    def row(self, one):
        seed, pairs, _ = one
        case, pool, truth = self.cases[seed], self.pools[one]['pool'], self.pools[one]['truth']
        said, by_image = R.judge(pool), R.judge(pool, 'image')
        out = dict(seed=seed, n=len(pairs), pairs=[list(p) for p in pairs], **{k: v for k, v in said.items() if k not in ('first', 'rival')},
                   two_answers_image=by_image['triggered'],
                   stops={stop: sum(r['stop'] == stop for r in pool) for stop in X.STOPS}, stationary=sum(r['stationary'] for r in pool),
                   fit_seconds=float(sum(r['seconds'] for r in pool)), fit_solves=int(sum(r['solves'] for r in pool)),
                   relative_noise=case.eta/T.echo(case.clean), retried=bool(self.pools[one].get('retried')), retries=self.pools[one].get('retried') or [])
        if said['first'] is not None:
            answer = pool[said['first']]
            out.update(answer=dict(q=answer['q'], M=answer['M'], start=answer['start'], passes=answer['passes'], stationary=answer['stationary'],
                                   **E.errors(S.state(answer['q']), case.truth)))
            bank = R.judge([r for r in pool if r['start'] < self.pools[one]['bank']])['first']
            if bank is not None:
                out['answer_bank'] = dict(M=pool[bank]['M'], **E.errors(S.state(pool[bank]['q']), case.truth))
            if said['rival'] is not None:
                rival = pool[said['rival']]
                out['rival'] = dict(q=rival['q'], M=rival['M'], **E.errors(S.state(rival['q']), case.truth),
                                    image_distance=E.image_distance(S.state(answer['q']), S.state(rival['q'])))
            if by_image['rival'] is not None or (answer['passes'] and by_image['passing'] > 1):
                others = [S.state(r['q']) for r in pool if r['passes']]
                out['widest_image_distance'] = float(max(E.image_distance(S.state(answer['q']), other) for other in others))
            if by_image['rival'] is not None:
                rival = pool[by_image['rival']]
                out['rival_image'] = dict(q=rival['q'], M=rival['M'], **E.errors(S.state(rival['q']), case.truth))
        if truth is not None and truth['valid'] and truth['M'] is not None:
            out['truth_start'] = dict(M=truth['M'], passes=truth['passes'], **E.errors(S.state(truth['q']), case.truth))
            out['stuck'] = bool(said['first'] is None or truth['M'] < pool[said['first']]['M']-STUCK)
            end = S.state(truth['q'])                                            # diagnosis only: does the pool hold the basin of the fit from the truth?
            near = [E.image_distance(S.state(r['q']), end) for r in pool if r['valid'] and r['M'] is not None]
            out['pool_holds_truth_basin'] = bool(near and min(near) < NEAR)
            if said['first'] is not None:
                out['answer_in_truth_basin'] = bool(E.image_distance(S.state(pool[said['first']]['q']), end) < NEAR)
        return out


def next_pair(arm, one, step, round_, candidates, generator):
    """(pair, what picked it, whether a gap rule was triggered) for a sequential arm."""
    seed, pairs, _ = one
    rule, _, fallback = arm.partition('/')
    case = round_.cases[seed]
    gap_rule = rule.partition('@')[0] in R.GAP_RULES+R.MANY_RULES

    def simple(name):
        if name.startswith('fixed:'):
            return next(p for p in SEQUENCES[name[6:]] if p not in pairs)
        if name.startswith('given:'):                                            # e.g. the pairs a rule picked for another shape
            return next(p for p in GIVEN[name[6:]][seed] if p not in pairs)
        scores = R.simple_scores(name, np.array(pairs), case.measure(pairs), candidates, generator)
        return tuple(candidates[R.pick(scores, candidates, pairs)].tolist())

    if rule.startswith(('fixed:', 'given:')) or rule in R.SIMPLE_RULES:
        return simple(rule), rule, None
    if rule in R.CHEAP_RULES:                                                    # the answer's centre, no table
        pool = round_.pools[one]['pool']
        first = R.judge(pool)['first']
        if first is None:
            return simple('farthest'), 'farthest (no score)', None
        return tuple(candidates[R.pick(R.aimed_scores(pool[first]['q'], np.array(pairs), candidates), candidates, pairs)].tolist()), rule, None
    scores = round_.scores[one]
    if rule in scores:
        return tuple(candidates[R.pick(scores[rule], candidates, pairs)].tolist()), rule, gap_rule or None
    if not fallback:                                                             # no valid state at all, or a gap rule without a fallback
        return simple('farthest'), 'farthest (no score)', False if gap_rule else None
    if fallback in scores:
        return tuple(candidates[R.pick(scores[fallback], candidates, pairs)].tolist()), fallback, False
    return simple(fallback), fallback, False


def first_state(seeds, arms, start, first):
    return {(seed, arm): dict(pairs=SEQUENCES[start][:first], warm=None) for seed in seeds for arm in arms}


def advance(round_, state, step, last, first, candidates, oracle=False):
    """Fit every arm's pairs, then let each arm pick its next pair. Returns {(seed, arm): (pool key, the pick's record)}.

    Nothing here reads the truth, except the ``oracle`` arm's score and the fit from the truth that ``Round`` adds for the
    diagnosis; ``check_blind`` runs it with both off on cases whose hidden values are scrambled.
    """
    for (seed, arm), now in state.items():
        if arm.startswith('layout:'):
            now['pairs'] = LAYOUTS[arm[7:]][first+step]
        now['one'] = (seed, now['pairs'], now['warm'])
    round_.fit([now['one'] for now in state.values()])
    reads_states = lambda arm: not arm.startswith(('fixed:', 'layout:', 'given:')) and arm.partition('/')[0] not in R.SIMPLE_RULES+R.CHEAP_RULES
    if not last:
        round_.score([now['one'] for (seed, arm), now in state.items() if reads_states(arm)], candidates, oracle)
    picks = {}
    for (seed, arm), now in state.items():
        one, pick = now['one'], {}
        if not last and not arm.startswith('layout:'):
            chosen = perf_counter()
            pair, by, triggered = next_pair(arm, one, step, round_, candidates, np.random.default_rng([20261226, 4, seed, step]))
            scores = round_.scores.get(one, {}) if reads_states(arm) else {}
            valley = '@valley' in arm and 'valley' in scores                    # the valley's two states are paid by the arms that name it
            pick = dict(next=list(pair), picked_by=by, gap_triggered=triggered,
                        choose_seconds=perf_counter()-chosen+scores.get('seconds', 0.)+(scores['valley_seconds'] if valley else 0.),
                        choose_states=scores.get('states', 0)+2*valley,
                        **{name: scores[name] for name in ('existing_gap_area', 'existing_gap_image', 'valley', 'separate') if name in scores})
            now['pairs'] = now['pairs']+(pair,)
        now['warm'] = round_.carried(one)
        if round_.carry > 1 and now['warm'] is not None:
            pick['carried'] = [list(q) for q in now['warm']]
        picks[seed, arm] = (one, pick)
    round_.scores.clear()
    return picks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('--seeds', default='0-15')
    parser.add_argument('--arms', nargs='+', required=True)
    parser.add_argument('--start', default='even', help='the sequence whose first pairs every sequential arm starts with')
    parser.add_argument('--first', type=int, default=2, help='the number of start pairs')
    parser.add_argument('--steps', type=int, default=4, help='pairs added after the start')
    parser.add_argument('--starts', type=int, default=32)
    parser.add_argument('--grid', type=int, default=2, help='candidates: all pairs of every grid-th angle')
    parser.add_argument('--layouts', help='a JSON file with more sequences and layouts')
    parser.add_argument('--given', nargs='*', default=[], help='name=file: a JSON {seed: [[i, j], ...]} of whole sequences for the arm given:<name>')
    parser.add_argument('--device', default=X.DEFAULT.device)
    parser.add_argument('--gpu-gb', type=float, default=4., help='the most GPU memory of this process')
    parser.add_argument('--frequencies', type=int, nargs='*', help='indices of the frequencies that are fitted and scored (default: all five)')
    parser.add_argument('--search', choices=tuple(SEARCHES), default='default', help='the stages of every fit, the same in every arm')
    parser.add_argument('--first-bank', choices=('random', 'grid'), default='random', help='grid: the first fit of a shape starts from scene.grid_starts')
    parser.add_argument('--carry', type=int, default=1, help='separate fitted states of a pool that start the next fit (1: the answer only)')
    parser.add_argument('--grid-spacing', type=float, default=0.015, help='metres between the centres of the grid starts')
    parser.add_argument('--later-starts', type=int, help='bank starts of every fit after the first of a shape (default: all of --starts)')
    parser.add_argument('--retry', choices=('none', 'grid', 'around', 'both'), default='none',
                        help='a pool with no passing state is fitted again: from 32 starts round its best end with all numbers free, from the grid starts, or both in that order; the same for every arm')
    parser.add_argument('--resume', action='store_true', help='go on after the last whole step of a run that stopped')
    parser.add_argument('--allow-confirmation', action='store_true', help='seeds from 1000 on: only after the coordinator said go')
    args = parser.parse_args()
    seeds = parse_seeds(args.seeds)
    if max(seeds) >= S.CONFIRMATION_1[0] and not args.allow_confirmation:
        raise SystemExit('Seeds from 1000 on are confirmation blocks.')
    if args.layouts:
        read_layouts(args.layouts)
    for item in args.given:
        name, _, path = item.partition('=')
        GIVEN[name] = {int(seed): key(pairs) for seed, pairs in json.loads(Path(path).read_text()).items()}
    out = OUT/args.name
    out.mkdir(parents=True, exist_ok=True)
    settings = X.Settings(device=args.device, gpu_gb=args.gpu_gb, frequencies=tuple(args.frequencies) if args.frequencies else None,
                          stages=SEARCHES[args.search])
    candidates = S.all_pairs(args.grid)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', 'experiments/choose_next_pair'], capture_output=True, text=True).stdout
    manifest = dict(seeds=args.seeds, arms=args.arms, start=args.start, first=args.first, steps=args.steps, starts=args.starts, grid=args.grid,
                    sequences={k: list(v) for k, v in SEQUENCES.items()}, layouts={k: {str(n): list(p) for n, p in v.items()} for k, v in LAYOUTS.items()},
                    eta=T.ETA, settings=dict(nodes=settings.nodes, line=settings.line, most_steps=settings.most_steps, frequencies=args.frequencies, search=args.search, first_bank=args.first_bank, carry=args.carry, grid_spacing=args.grid_spacing, retry=args.retry, later_starts=args.later_starts, given=args.given,
                                                   stages=[list(stage) for stage in settings.stages]))
    if S.SETTING != 'as now' and S.SETTING_TAG not in args.name:
        raise SystemExit(f'The setting is {S.SETTING!r}: put {S.SETTING_TAG!r} in the run name, it is a separate case.')
    if (out/'run.json').exists() and json.loads((out/'run.json').read_text()).get('setting', 'as now') != S.SETTING:
        raise SystemExit(f'{args.name} was run in another setting.')
    manifest_file = out/('run_resumed.json' if args.resume and (out/'run.json').exists() else 'run.json')
    manifest_file.write_text(json.dumps(dict(manifest, setting=S.SETTING, commit=commit, uncommitted=dirty.split('\n')[:-1]), indent=1))

    round_ = Round(seeds, args.starts, settings)
    round_.many = any(arm.partition('/')[0] in R.MANY_RULES for arm in args.arms)
    round_.carry = args.carry
    round_.retry = args.retry
    round_.later = args.later_starts
    if args.retry in ('grid', 'both'):
        round_.retry_bank = S.grid_starts(args.grid_spacing)
    if args.first_bank == 'grid':
        round_.first_bank = S.grid_starts(args.grid_spacing)
    state = first_state(seeds, args.arms, args.start, args.first)
    lines, first_step = out/'rows.jsonl', 0
    if lines.exists():                                                           # go on after the last whole step
        if not args.resume:
            raise SystemExit(f'{lines} exists: a name is used once, or give --resume.')
        kept = [json.loads(line) for line in lines.read_text().splitlines()]
        whole = [s for s in sorted({r['step'] for r in kept}) if sum(r['step'] == s for r in kept) == len(state)]
        first_step = len(whole)
        if whole != list(range(first_step)):
            raise SystemExit(f'{lines} has steps out of order.')
        kept = [r for r in kept if r['step'] < first_step]
        lines.write_text(''.join(json.dumps(r)+'\n' for r in kept))
        for r in kept:
            if r['step'] == first_step-1:
                warm = tuple(map(tuple, r['carried'])) if 'carried' in r else tuple(r['answer']['q']) if 'answer' in r else None
                state[r['seed'], r['arm']] = dict(pairs=key(r['pairs'])+((tuple(r['next']),) if 'next' in r else ()), warm=warm)
        print(f'resumed after step {first_step-1}', flush=True)
    for step in range(first_step, args.steps+1):
        started = perf_counter()
        picks = advance(round_, state, step, step == args.steps, args.first, candidates, 'oracle' in args.arms)
        with lines.open('a') as file:
            for (seed, arm), (one, pick) in picks.items():
                file.write(json.dumps(dict(round_.row(one), arm=arm, step=step, **pick))+'\n')
        print(f'step {step}: {len(state)} lines, {perf_counter()-started:.0f} s', flush=True)


if __name__ == '__main__':
    main()
