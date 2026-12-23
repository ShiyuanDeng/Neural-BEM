"""One fit of one case with the project's default method, from a given start.

Default method: ``modal_muller`` + ``slider``, real data only, recovered contrast, band-1 warm-up on
the lowest frequency, localization none (``runner.fit`` with a real-only policy). In the terms of
docs/reference/inverse_information_chain.md the whole A1-C12 chain is the project's; this module
only sets it up for the line array and reads the end state back in metres.

What differs from the TG-002 schedule, and why:

- Frequencies. The TG-002 ladder is 0.5, +0.75, +1.0, +1.25 GHz after a 0.25 GHz warm-up; the scene has
  0.4 to 1.2 GHz. Here: warm-up on 0.4; ladder 0.6, +0.8, +1.0, +1.2; then the whole catalog.
- Shape bands. TG-002 uses M = floor(3 k) in the ladder and then releases M = 11 to 37. The bodies here are
  band-2 curves, so M stays at one small value after the warm-up (``update_modes``; None gives the
  project's ladder rule) and there is one whole-catalog stage, with no later release and no frontier.
- Storage is the project's ladder rule, 2M+2. The slider needs it: a normal move of harmonic M that
  keeps the speed even uses modes 1-M and 1+M. Stored at band 2 it can hardly bend a circle, and
  one fit then took about 4000 factorisations. So an end curve has 2M+2 modes, not 2.
- Resolution. K_trace 24 and workspace 48 instead of 64 and 128: same fields to about 1e-14 here,
  about six times faster. ``fine`` doubles both, for the misfit check at twice the resolution.

Damping, step limits, iteration caps, work quotas and stops are the project's defaults. eta is declared,
so the loss is M(q) up to a constant factor, and the default discrepancy stop (``noise_factor`` 1.1)
ends a stage at M <= 1.21 N on its own data. ``noise_factor=0`` runs on towards the minimum of M.

Two options, off by default: ``wall_limit=False`` removes the time limit on one fit, so an end state does
not depend on the machine's load; ``stages='full_only'`` runs the whole-catalog stage alone. With
``noise_factor=0`` and a held permittivity the second one is the refit behind a permittivity gap (Part C).

The bound on one fit of plan 02 is ``series_budget``: the terms of the log series of all outlines of a fit, added up. An
outline that nearly touches itself needs a very long series; a fit that walks along such outlines would hardly ever end.
The bound counts work, not time, so an end does not depend on the machine. ``SeriesBudget`` counts and enforces it.
"""
from dataclasses import asdict, dataclass, replace
from time import perf_counter

import numpy as np

from bem_inverse import Execution, FourierCurve, Observation, PointSourceAcquisition, Problem, fit
from bem_inverse.forward_solvers import modal_muller
from bem_inverse.material import MaterialUnknown
from bem_inverse.real_only_policy import RealOnlyPolicy

from . import line_scene as S
from .failures import numerical_traceback, raise_unless_numerical

LENGTH, ORIGIN = 0.05, 0.12j                     # package length unit (m) and origin, as TG-002's 0.05 m
BOUNDS = ((-0.40, S.MINIMUM_DEPTH), (0.40, 0.50))  # the fit's box in metres: y >= 0.02 and generous elsewhere
SERIES_BUDGET = 4_000_000                        # terms of one fit in Parts A, B and C (the coordinator's rule, plan 02)
EXECUTION = Execution(device='cpu', frequency_threads=1)


@dataclass(frozen=True)
class FitSettings:
    update_modes: object = 3            # M after the warm-up; None: the project's ladder rule floor(3 k)
    noise_factor: float = 1.1           # discrepancy stop at M <= noise_factor^2 N; 0 turns it off
    step_control: str = 'coefficient'   # how a proposal is limited (BackendConfig.step_control)
    ladder: bool = True
    final_iterations: int = 22
    trace_cutoff: int = 24              # K_trace
    workspace: int = 48
    log_degree_cap: object = None       # a fit whose trial outline needs a longer log series stops there
    wall_limit: bool = True             # False: the project's 1800 s limit on one fit is off; the work limit stays
    stages: str = 'default'             # 'full_only': one whole-catalog stage, no warm-up and no ladder
    full_only_iterations: int = 44      # iteration cap of that single stage
    series_budget: object = None        # log-series terms of all outlines of the fit; the outline that needs more ends it

    def __post_init__(self):
        if self.stages not in ('default', 'full_only'):
            raise ValueError("stages must be 'default' or 'full_only'.")

    def described(self):
        """The settings as a record. Options added after the first searches appear only when they are used,
        so a folder written before them still continues."""
        later = ('wall_limit', 'stages', 'full_only_iterations', 'series_budget')
        return {k: v for k, v in asdict(self).items() if k not in later or v != getattr(DEFAULT, k)}


DEFAULT = FitSettings()


@dataclass(frozen=True)
class LinePolicy(RealOnlyPolicy):
    """Warm-up, frequency ladder and one whole-catalog stage at a fixed small band."""
    name: str = 'line_array_real_only'
    line: FitSettings = DEFAULT

    def operations(self, problem, physics):
        if problem.damped is not None:
            raise ValueError('Real data only.')
        line, real, operations = self.line, problem.real, []

        def stage(label, observations, band, quota, iterations, purpose):
            operation = self._fit(problem, physics, label, observations, band, 2*band+2, quota, iterations, purpose)
            operations.append(replace(operation, optimizer=replace(operation.optimizer, step_control=line.step_control)))

        def band(observations):
            return line.update_modes or self._ladder_band(observations)

        if line.stages == 'full_only':
            stage('full_real', real, band(real), 1500, line.full_only_iterations, 'Whole catalog only')
            return tuple(operations)
        stage('warmup_real', real[:1], 1, 600, 44, 'Warm up the prescribed circle on the lowest frequency')
        if line.ladder:
            for number, quota in zip(range(1, len(real)), self.prefix_quotas):
                prefix = real[1:number+1]
                stage(f'ladder_{number}_real', prefix, band(prefix), quota, 22, 'Real frequency prefix')
        stage('full_real', real, band(real), 1500, line.final_iterations, 'Whole catalog')
        return tuple(operations)


def policy(settings):
    # The project's cap of 13412 work units on one whole fit is always kept, its 1800 s limit unless switched off.
    limit = {} if settings.wall_limit else dict(fit_seconds=float('inf'))
    return LinePolicy(line=settings, noise_factor=settings.noise_factor, **limit)


def package_curve(state):
    c = state.coefficients.copy()
    c[len(c)//2] -= ORIGIN
    return FourierCurve(c/LENGTH)


def state_from(curve, permittivity):
    c = curve.coefficients*LENGTH
    c[curve.band] += ORIGIN
    return S.State(c, permittivity)


def package_wavenumber(frequency_hz):
    return S.wavenumber(frequency_hz)*LENGTH


def acquisition(traces):
    shift = np.array([ORIGIN.real, ORIGIN.imag])
    sources, receivers = S.antennas(traces)
    return PointSourceAcquisition((sources-shift)/LENGTH, (receivers-shift)/LENGTH)


def physics(settings=DEFAULT, *, fine=False, capped=False):
    """The solver context. Only a fit applies the log-series cap; predictions and misfits never do."""
    factor = 2 if fine else 1
    return modal_muller.ModalMuller(EXECUTION, modal_muller.ModalSettings(
        trace_cutoff=factor*settings.trace_cutoff, coefficient_workspace=factor*settings.workspace,
        max_log_degree=settings.log_degree_cap if capped else None))


class SeriesBudget:
    """The solver's ``forward_solve`` for one fit. It adds up the log-series terms and ends the fit when they pass the budget.

    Each outline counts once, when its geometry is built. During a solve the context allows a series no more terms than
    are left, so the solver refuses the outline by its own cap error and the fit ends with its last accepted state.
    The refused series is not in ``terms``; ``refused`` counts the refusals, which cost no factorisation. Without a
    budget it only counts.
    """

    def __init__(self, context, budget):
        self.context, self.budget, self.terms, self.refused = context, budget, 0, 0

    def __call__(self, *arguments):
        context, settings = self.context, self.context.settings
        own, left = settings.max_log_degree, None if self.budget is None else self.budget-self.terms
        tight = left is not None and (own is None or left < own)
        known = context.counters.counts['geometry_cache_hits']
        if tight:
            context.settings = replace(settings, max_log_degree=left)
        try:
            result = modal_muller.forward_solve(*arguments, context=context)
        except ValueError as exc:
            self.refused += int(tight and 'Chebyshev terms' in str(exc))
            raise
        finally:
            context.settings = settings
        if context.counters.counts['geometry_cache_hits'] == known:              # a new outline
            self.terms += result.diagnostics['log_degree']
        return result


def predict(state, traces, settings=DEFAULT, *, fine=False, solved=None):
    """F(q) for any traces, axes (frequency, trace), at the fit's settings or at twice the resolution.

    ``solved`` is a list that receives each frequency once its solve has ended, for the work counts.
    """
    context, curve, antennas = physics(settings, fine=fine), package_curve(state), acquisition(traces)
    token = context.resolution_profile(curve.band)['production']
    blank = np.ones(antennas.data_shape)          # the solver reads the antennas and the wavenumber only
    rows = []
    for f in S.FREQUENCIES_HZ:
        rows.append(modal_muller.forward_solve(curve, Observation(package_wavenumber(f), antennas, blank, f),
                                               state.permittivity/S.BACKGROUND_PERMITTIVITY, token, context=context).prediction)
        if solved is not None:
            solved.append(f)
    return np.array(rows)


def misfit(state, traces, data, eta, settings=DEFAULT, *, fine=False, solved=None):
    """M(q) = ||(F(q) - y)/eta||^2 over the real and imaginary parts."""
    return float(np.sum(np.abs(predict(state, traces, settings, fine=fine, solved=solved)-data)**2)/eta**2)


@dataclass(frozen=True, eq=False)
class FitResult:
    state: S.State
    misfit: float                # M at the fit's resolution (nan if the end state cannot be solved)
    count: int                   # N, the number of real data
    problem: object              # None, or why the end state is not valid
    outcome: str                 # the runner's outcome; COMPLETED_SCHEDULE is the normal one
    stop: object                 # why the last stage stopped
    stages: tuple
    seconds: float               # wall time of the fit and its final misfit
    cap_hits: int                # trial outlines refused by the log-series cap or the budget; the first one ends the fit
    series_terms: int            # log-series terms of all outlines of the fit; the final misfit is not in them
    met_budget: bool             # the fit ended at ``series_budget``
    work: dict                   # factorisations, right-hand sides, reciprocal solves; only calls that ended. The failed
                                 # ones are counted apart, without the refusals by the budget; the stages hold
                                 # ``charged_attempts``, which are charged before a solve and hold the failed ones too
    final_traceback: object = None   # why the final misfit could not be computed; the call that failed is not in ``work``

    def record(self):
        failed = {} if self.final_traceback is None else dict(final_traceback=self.final_traceback)
        return dict(failed, state=self.state.record(), misfit=self.misfit, count=self.count, valid=self.problem is None,
                    problem=self.problem, area=self.state.area, outcome=self.outcome, stop=self.stop,
                    stages=list(self.stages), seconds=self.seconds, cap_hits=self.cap_hits,
                    series_terms=self.series_terms, met_budget=self.met_budget,
                    work=self.work)


def fit_line(traces, data, eta, start, *, permittivity=None, settings=DEFAULT, output=None):
    """Fit q to ``data`` (frequency, trace) from ``start``. ``permittivity`` holds it at that value, shape free.

    ``output`` is a folder for the runner's own step-by-step records, for debugging only.
    """
    started = perf_counter()
    antennas, data = acquisition(traces), np.asarray(data, complex)
    if data.shape != (len(S.FREQUENCIES_HZ), len(traces)):
        raise ValueError('Data axes are (frequency, trace).')
    held = permittivity is not None
    contrast = (permittivity if held else start.permittivity)/S.BACKGROUND_PERMITTIVITY
    real = tuple(Observation(package_wavenumber(f), antennas, row, f, sigma_real_imag=eta)
                 for f, row in zip(S.FREQUENCIES_HZ, data))
    context = physics(settings, capped=True)
    solve = SeriesBudget(context, settings.series_budget)
    result = fit(Problem(package_curve(start), real, None, contrast, length_unit_m=LENGTH, origin_m=ORIGIN,
                         bounds_m=BOUNDS),
                 solver='modal_muller', execution=EXECUTION, physics=context,
                 forward_solve=solve,
                 geometry_update='slider', policy=policy(settings), material=None if held else MaterialUnknown(),
                 output=output)
    raise_unless_numerical(result)
    coefficients = np.array(result['final_curve']['real'])+1j*np.array(result['final_curve']['imag'])
    state = state_from(FourierCurve(coefficients), S.BACKGROUND_PERMITTIVITY*(contrast if held else
                                                                              result['final_contrast']))
    counts = result['physics']['counts']
    evaluations, derivatives = counts['evaluations'], counts['derivatives']
    solved, failed = [], None
    try:
        final = misfit(state, traces, data, eta, settings, solved=solved)
    except Exception:
        final, failed = float('nan'), numerical_traceback()
    solves = result['fit_work']['solves']
    stages = tuple(dict(stage=s['stage'], M=s['M'], stop=s['stop'] or s['outcome'], accepted=s['accepted_steps'],
                        rejected=s['geometry_proposals']-s['accepted_steps'],
                        charged_attempts=sum(n for key, n in solves.items() if key.startswith(s['stage']+':')),
                        loss=s['final_loss'], seconds=s['seconds']) for s in result['stages'])
    cap_hits = sum('Chebyshev terms' in f['message'] for s in result['stages'] for f in s['physics_failures'])
    final_solves = len(solved)
    return FitResult(state, final, 2*data.size, S.state_problem(state), result['outcome'],
                     stages[-1]['stop'] if stages else result['detail'], stages, perf_counter()-started, cap_hits, solve.terms, solve.refused > 0,
                     dict(factorisations=evaluations+final_solves, forward_right_hand_sides=(evaluations+final_solves)*len(traces),
                          reciprocal_solves=derivatives, reciprocal_right_hand_sides=derivatives*len(traces),
                          final_misfit_solves=final_solves,
                          failed_solves=counts['failed_evaluations']-solve.refused, failed_reciprocal_solves=counts['failed_derivatives'],
                          stage_seconds=result['physics']['stage_seconds'],
                          geometry_seconds={k: v for k, v in result['geometry_work'].items() if k.endswith('_seconds')}), failed)
