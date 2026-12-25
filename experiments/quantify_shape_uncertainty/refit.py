"""S, its derivative J, and the refit of one stored end to a minimum of S in a family (plan 01, "Definitions").

S(q) = ||(F(q) - y)/eta||^2 over the real and imaginary parts: E2's M, by E2's own solver settings (``line_fit``).
J is the derivative of the residual in noise units: the solver's reciprocal derivative for the outline numbers, a
central difference for log permittivity.

``minimise`` is a plain damped Gauss-Newton loop on S. ``refit_end`` starts it from the family outline nearest to a stored
end, or from the stored outline cut to the family, and names the outcome, one of ``OUTCOMES``.

Work is what the solver's own counters say. A solve that raised a known numerical failure is counted apart; any other
error is raised (E2's ``failures``).

Seeds from 100 on are E2's test cases. ``Case`` refuses them unless it is told ``test_seeds=True``.
"""
import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from experiments.tell_missed_from_ambiguous import label as L     # first: limits the threads

import numpy as np

from bem_inverse import Observation
from bem_inverse.forward_solvers import modal_muller

from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous.failures import numerical_traceback

from . import family as F

LOG_STEP = 1e-6                                   # central difference in log permittivity
MOST_STEPS = 200
STOP_DROP, MINIMUM_DROP = 1e-8, 1e-6              # predicted further drop of S: the loop stops; the end is a minimum
WEAKEST = 1e-4                                    # weakest singular value of J with unit columns, at a minimum
CUSP = 0.05                                       # slowest point over mean speed
FIRST_DAMPING, LEAST_DAMPING, MOST_DAMPING = 1e-3, 1e-12, 1e12

CANDIDATE, FAILS_CHECK, EDGE, NO_MINIMUM, NO_START = OUTCOMES = (
    'candidate', 'minimum that fails the check', 'edge', 'no minimum', 'no allowed start')

ABOVE_LIMIT, FINE_MISSING = 'S above the limit', 'fine check not available'


# --- the cases ------------------------------------------------------------------------------------

@dataclass(frozen=True, eq=False)
class Case:
    """What a refit may read of a case. No truth."""
    seed: int
    layout: str
    traces: tuple
    data: np.ndarray                              # (frequency, trace), complex
    eta: float
    test_seeds: bool = False

    def __post_init__(self):
        refuse_test_seed(self.seed, self.test_seeds)

    @property
    def count(self):
        """N, the number of real data."""
        return 2*self.data.size


def refuse_test_seed(seed, test_seeds=False):
    if seed >= L.FIRST_TEST_SEED and not test_seeds:
        raise ValueError(f'Seed {seed} is a test case. This run is allowed development seeds only (below {L.FIRST_TEST_SEED}).')


def open_case(run, key, test_seeds=False):
    """The case ``key`` = (seed, layout) of a run of E2. Nothing is read of a refused seed, and nothing is written.

    The checks are those of ``label.prepare``, which is not called: it makes a case that is missing.
    """
    refuse_test_seed(key[0], test_seeds)
    path = L.case_folder(run, key)/'case.json'
    if not path.exists():
        raise FileNotFoundError(f'{path.parent} holds no case.')
    kept = L.load_case(str(path))
    if (kept['seed'], kept['traces'], kept['settings']) != (key[0], S.LAYOUTS[key[1]], json.loads(json.dumps(L.SETTINGS.described()))):
        raise ValueError(f'{path.parent} holds a case with other settings.')
    return Case(key[0], key[1], kept['traces'], kept['data'], kept['eta'], test_seeds)


def passing_ends(run, key, test_seeds=False):
    """The case's stored fits that pass E2's data check."""
    refuse_test_seed(key[0], test_seeds)
    return [r for r in L.read_records(L.case_folder(Path(run), key), C.STARTS) if C.passes(r)]


# --- work -----------------------------------------------------------------------------------------

COUNTED = dict(factorisations='evaluations', reciprocal_solves='derivatives', failed_solves='failed_evaluations',
               failed_reciprocal_solves='failed_derivatives')
WORK = ('factorisations', 'forward_right_hand_sides', 'reciprocal_solves', 'reciprocal_right_hand_sides',
        'failed_solves', 'failed_reciprocal_solves')


def work_since(context, before, traces):
    """The solver's counts since ``before``, in the terms of ``line_fit``."""
    work = {name: context.counters.counts[key]-before[key] for name, key in COUNTED.items()}
    work.update(forward_right_hand_sides=work['factorisations']*len(traces),
                reciprocal_right_hand_sides=work['reciprocal_solves']*len(traces))
    return {name: work[name] for name in WORK}


def add(*works):
    return {name: sum(w[name] for w in works) for name in WORK}


NO_WORK = dict.fromkeys(WORK, 0)


# --- S and J --------------------------------------------------------------------------------------

@dataclass(frozen=True, eq=False)
class Point:
    """S, the residual r and J at one q. ``problem`` says why the state is not allowed; then nothing was solved.
    ``traceback`` is that of a known numerical failure; then S, r and J are None."""
    state: S.State
    problem: object = None
    S: object = None
    r: object = None                              # (N,), noise units: real parts, then imaginary parts
    J: object = None                              # (N, p)
    work: dict = field(default_factory=lambda: dict(NO_WORK))
    traceback: object = None

    @property
    def solved(self):
        return self.S is not None


def evaluate(q, family, case, fine=False, jacobian=True, context=None):
    """The ``Point`` at q, at the fit's resolution or at twice it. ``context`` keeps prepared outlines between calls."""
    now, problem = F.state(q, family), F.problem(q, family)
    if problem is not None:
        return Point(now, problem)
    context = context or X.physics(X.DEFAULT, fine=fine)
    before = dict(context.counters.counts)
    try:
        r, J = _residual(now, family, case, context, jacobian)
    except Exception:
        return Point(now, traceback=numerical_traceback(), work=work_since(context, before, case.traces))
    return Point(now, None, float(r@r), r, J, work_since(context, before, case.traces))


def _residual(now, family, case, context, jacobian):
    curve, antennas = X.package_curve(now), X.acquisition(case.traces)
    token, contrast = context.resolution_profile(curve.band)['production'], now.permittivity/S.BACKGROUND_PERMITTIVITY
    space = SimpleNamespace(curve=curve, derivatives=F.directions(family)/X.LENGTH)
    rows, blocks = [], []
    for f, data in zip(S.FREQUENCIES_HZ, case.data):
        observation = Observation(X.package_wavenumber(f), antennas, data, f, sigma_real_imag=case.eta)

        def solve(factor=1.):
            return modal_muller.forward_solve(curve, observation, contrast*factor, token, context=context)

        forward = solve()
        rows.append(forward.prediction-data)
        if jacobian:
            outline = context.derivative(forward, None, space)
            up, down = solve(np.exp(LOG_STEP)).prediction, solve(np.exp(-LOG_STEP)).prediction
            blocks.append(np.column_stack((outline.reshape(len(data), -1), (up-down)/(2*LOG_STEP))))
    split = lambda parts: np.concatenate((np.concatenate(parts).real, np.concatenate(parts).imag))/case.eta
    return split(rows), split(blocks) if jacobian else None


def predicted_drop(J, r):
    """g^T H^-1 g: how much S would still fall in the linear model. By least squares on J itself, not through H."""
    fitted = J@np.linalg.lstsq(J, r, rcond=None)[0]
    return float(fitted@fitted)


def weakest(J):
    """The smallest singular value of J with unit columns; 0 when a column is 0."""
    lengths = np.linalg.norm(J, axis=0)
    return float(np.linalg.svd(J/lengths, compute_uv=False)[-1]) if lengths.all() else 0.


# --- the loop -------------------------------------------------------------------------------------

CONVERGED, STALLED, LONG, FAILED = STOPS = ('predicted drop below 1e-8', 'no decreasing step', 'step limit', 'solve failed')


def minimise(q, family, case, most_steps=MOST_STEPS):
    """Damped Gauss-Newton on S from an allowed q. Returns a JSON record of the end and the path.

    A step is tried with more and more damping until its state is allowed and S falls. A trial whose solve fails has no
    S, so it is not accepted either. ``last_trials`` counts what became of the trials of the last step: refused as not
    allowed, not lower in S, failed. ``path`` has one entry an accepted step.
    """
    started, context, damping = perf_counter(), X.physics(X.DEFAULT), FIRST_DAMPING
    q = np.asarray(q, float)
    now = evaluate(q, family, case, context=context)
    if now.problem is not None:
        raise ValueError(f'The start is not allowed: {now.problem}.')
    works, stop, trials = [now.work], LONG, Counter()
    start_S, path = now.S, dict(S=[], damping=[], length=[], refused=[], not_lower=[], failed=[])
    while now.solved:
        if predicted_drop(now.J, now.r) <= STOP_DROP:
            stop = CONVERGED
            break
        if len(path['S']) >= most_steps:
            break
        g, H, trials, moved = now.J.T@now.r, now.J.T@now.J, Counter(), None
        while damping < MOST_DAMPING:
            try:
                step = np.linalg.solve(H+damping*np.diag(np.diag(H)), -g)
            except np.linalg.LinAlgError:                              # J is blind in some direction: more damping
                trials['failed'] += 1
                damping *= 10
                continue
            trial = evaluate(q+step, family, case, jacobian=False, context=context)
            works.append(trial.work)
            if trial.solved and trial.S < now.S:
                moved = step
                break
            trials['refused' if trial.problem else 'not_lower' if trial.solved else 'failed'] += 1
            damping *= 10
        if moved is None:
            stop = STALLED
            break
        for name, value in dict(S=trial.S, damping=damping, length=float(np.sqrt(moved@H@moved))).items():
            path[name].append(float('%.8g' % value))
        for name in ('refused', 'not_lower', 'failed'):
            path[name].append(trials[name])
        damping, after = max(0.3*damping, LEAST_DAMPING), evaluate(q+moved, family, case, context=context)
        works.append(after.work)
        q, now = q+moved, after if after.solved else trial             # the trial's S stands when only J failed
        if not after.solved:
            stop = FAILED
            failure = after.traceback
            break
    else:
        stop, failure = FAILED, now.traceback
    end = dict(stop=stop, steps=len(path['S']), start_S=start_S, S=now.S, q=q.tolist(), area=now.state.area,
               permittivity=now.state.permittivity, slowest=F.slowest(q, family),
               predicted_drop=None if now.J is None else predicted_drop(now.J, now.r),
               weakest=None if now.J is None else weakest(now.J), H=None if now.J is None else (now.J.T@now.J).tolist(),
               last_trials={name: trials[name] for name in ('refused', 'not_lower', 'failed')}, path=path,
               work=add(*works), seconds=perf_counter()-started)
    return dict(end, traceback=failure) if stop == FAILED else end


def outcome(end):
    """One of ``OUTCOMES`` from the record of a refit; ``None`` stands for a start that is not allowed.

    ``end['check']`` is E2's word for the end state at both resolutions. The refit alone cannot rule out a saddle: the
    drop at twice the resolution and the small steps are in ``local.py``, and a candidate needs them too.
    """
    if end is None:
        return NO_START
    if end['predicted_drop'] is not None and end['predicted_drop'] <= MINIMUM_DROP and end['weakest'] > WEAKEST:
        return CANDIDATE if end['check'] == C.PASSES else FAILS_CHECK
    return EDGE if end['last_trials']['refused'] or end['slowest'] < CUSP else NO_MINIMUM


def failed_check_reason(end):
    """Why a minimum fails the check: two reasons that are kept apart. None for every other end."""
    if outcome(end) != FAILS_CHECK:
        return None
    return FINE_MISSING if end['check'] == C.UNCHECKED else ABOVE_LIMIT


# --- one stored end -------------------------------------------------------------------------------

def refit(q, family, case):
    """``minimise``, then E2's data check at its end: S at twice the resolution, and the outcome. A candidate keeps its H."""
    end = minimise(q, family, case)
    started = perf_counter()
    fine = evaluate(end['q'], family, case, fine=True, jacobian=False)
    end.update(S_fine=fine.S, work_fine=fine.work, fine_seconds=perf_counter()-started)
    number = lambda value: float('nan') if value is None else value
    end['check'] = C.end_kind(dict(valid=True, problem=None, count=case.count, misfit=number(end['S']),
                                   misfit_fine=number(end['S_fine'])))
    H = end.pop('H')
    end.update(outcome=outcome(end), check_reason=failed_check_reason(end))
    return dict(end, H=H) if end['outcome'] == CANDIDATE else end


def refit_end(case, record, family):
    """Refit one stored end. Returns one JSON line.

    The first allowed start of ``nearest`` and ``cut`` is refitted. If that does not end in a candidate, the other start is
    refitted too, and both are kept and charged. ``work`` is at the fit's resolution, ``work_fine`` at twice it. ``counts`` names the start whose outcome counts: a candidate first, else the first start's.
    """
    started, stored = perf_counter(), S.State.from_record(record['state'])
    near, gap = F.nearest(stored, family)
    starts = dict(nearest=near, cut=F.cut(stored, family))
    problems = {name: F.problem(q, family) for name, q in starts.items()}
    ends = {}
    for name, q in starts.items():
        if problems[name] is None:
            ends[name] = refit(q, family, case)
            if ends[name]['outcome'] == CANDIDATE:
                break
    counts = next((name for name, end in ends.items() if end['outcome'] == CANDIDATE), next(iter(ends), None))
    return dict(seed=case.seed, layout=case.layout, index=record['index'], family=list(family), count=case.count,
                stored_S=record['misfit'], stored_S_fine=record.get('misfit_fine'), stored_area=record['area'], stored_permittivity=stored.permittivity,
                gap=gap, start_problems=problems, counts=counts, outcome=outcome(ends.get(counts)), ends=ends,
                work=add(NO_WORK, *(end['work'] for end in ends.values())), work_fine=add(NO_WORK, *(end['work_fine'] for end in ends.values())),
                seconds=perf_counter()-started)


def retry_end(case, record, family, start):
    """The refit of a stored end from the allowed start that ``refit_end`` left out, asked for by a failed local check.

    One JSON record, kept apart from the first refit's line, which is never written again.
    """
    started, stored = perf_counter(), S.State.from_record(record['state'])
    q = F.nearest(stored, family)[0] if start == 'nearest' else F.cut(stored, family)
    end = refit(q, family, case)
    return dict(seed=case.seed, layout=case.layout, index=record['index'], family=list(family), count=case.count, start=start,
                outcome=end['outcome'], end=end, work=end['work'], work_fine=end['work_fine'], seconds=perf_counter()-started)
