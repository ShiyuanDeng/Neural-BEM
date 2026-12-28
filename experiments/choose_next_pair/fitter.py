"""Many fits in one batch: damped Gauss-Newton on the numbers q, from many starts, for many cases at once.

Owner: investigator-fits. Brief: docs/iterations/choose_measurements_actively/brief_next_sensor_pair.md.

    M(q) = sum |F(q) - y|^2 / eta^2      over the pairs of the job and the five frequencies, N real numbers

A job is (pairs, y, eta, starts): grid indices (n, 2) or scene.AnglePairs, data (F, n), noise per real number and the starts
(m, p). ``fit_many`` puts every start of every job in one batch, so one step of all fits is one batched solve
(``model.Model``, on the GPU when there is one). It reads the measured numbers of the job's own pairs and nothing else:
never the truth, never a pair that is not in the job.

The loop is ``quantify_shape_uncertainty.refit.minimise`` for a batch: a step solves (H + damping diag H) step = -g with
H = J^T J; the damping grows tenfold while the trial is not allowed, not solved or not lower in M, and falls to 0.3 of
itself after an accepted step. A fit ends when the predicted further drop g^T H^-1 g is at most 1e-8, when no damping
below 1e12 gives a lower M, or at the step limit. All frequencies enter at once, with no ladder and no warm-up, and the
outline moves only inside the family: this fitter favours bodies that the family holds, and has nothing for a body
that needs another topology. It is not the project's default method (``modal_muller`` + ``slider``).

Two things differ from ``refit``. The permittivity stays inside the fit's range: a trial beyond a limit is put on it, and
while the slope of M pushes outward the permittivity is held there (``at_limit``). And rows ``held`` (k, p) of a job hold
the step in their null space, H v = 0, for a refit with a quantity held.

An end state is checked once more at twice the nodes. It ``passes`` when ``scene.problem`` allows it and M is at most
the line at both resolutions; it is ``stationary`` when the predicted drop is at most 1e-6 at both.
"""
import os
from dataclasses import dataclass, replace
from time import perf_counter

import numpy as np
import torch
from scipy.stats import chi2

from . import model as M
from . import scene as S

STOP_DROP, MINIMUM_DROP = 1e-8, 1e-6              # predicted further drop of M: the loop stops; the end is stationary
FIRST_DAMPING, LEAST_DAMPING, MOST_DAMPING = 1e-3, 1e-12, 1e12
CONVERGED, STALLED, LONG, NO_START, FAILED = STOPS = (
    'predicted drop below 1e-8', 'no decreasing step', 'step limit', 'start not allowed', 'solve failed')
RUNNING = -1
LINES = {'p95': lambda count: float(chi2.ppf(.95, count)), 'p99': lambda count: float(chi2.ppf(.99, count)),
         'discrepancy': lambda count: 1.21*count}
INSIDE = 1e-9                                     # a permittivity on a limit sits this far inside it, in log
CUT = 1e-12                                       # eigenvalues of H with unit diagonal below this share of the largest count as blind


CIRCLE_FIRST = tuple(range(3, S.NUMBERS-1))        # the numbers beyond centre, radius and permittivity


@dataclass(frozen=True)
class Settings:
    nodes: int = M.NODES
    device: str = os.environ.get('NEXT_PAIR_DEVICE', 'cuda' if torch.cuda.is_available() else 'cpu')   # a CPU worker sets the variable
    most_steps: int = 120                         # accepted steps of one fit: of 102 converged fits the longest took 63
    most_trials: int = 300                        # trials of one fit, accepted or not
    chunk: object = None                          # states in one batched solve; None: 384 on the GPU (6 MB each at 48 nodes), 32 on the CPU
    line: str = 'p95'
    gpu_gb: float = 10.                           # this process takes no more GPU memory; beyond it the chunk is halved
    fine: bool = True                             # check every end at twice the nodes
    frequencies: object = None                    # indices of the frequencies that are fitted; None: all five
    stages: tuple = (CIRCLE_FIRST, ())            # numbers held in each stage; a stage ends as a fit does, the last one ends the fit


DEFAULT = Settings()
_MODELS = {}


def model_of(settings, fine=False):
    frequencies = None if settings.frequencies is None else tuple(settings.frequencies)
    key = (settings.nodes*(2 if fine else 1), settings.device, frequencies)
    if key not in _MODELS:
        if torch.device(settings.device).type == 'cuda':
            torch.cuda.set_per_process_memory_fraction(min(1., settings.gpu_gb*2**30/torch.cuda.get_device_properties(0).total_memory))
        _MODELS[key] = M.Model(key[0], device=key[1], frequencies=frequencies)
    return _MODELS[key]


class _Batch:
    """Every (job, start) as one item: its antennas, data, weights, noise size and held rows, on the device."""

    def __init__(self, jobs, model):
        device, put = model.device, lambda a, kind: torch.as_tensor(np.asarray(a), dtype=kind, device=model.device)
        ring = S.positions()@[1, 1j]

        def locations(pairs):
            return pairs.positions() if isinstance(pairs, S.AnglePairs) else ring[S.check_pairs(pairs)]

        jobs = [(locations(pairs), np.asarray(y, complex), float(eta), np.asarray(starts, float).reshape(-1, S.NUMBERS),
                 None if not rest or rest[0] is None else np.asarray(rest[0], float).reshape(-1, S.NUMBERS))
                for pairs, y, eta, starts, *rest in jobs]
        frequencies = len(model.frequencies)
        for pairs, y, eta, starts, held in jobs:
            if y.shape != (len(S.FREQUENCIES_HZ), len(pairs)) or not eta > 0:
                raise ValueError('Data have the axes (frequency, pair), all five frequencies, and eta is positive.')
        jobs = [(pairs, y[list(model.frequencies)], eta, starts, held) for pairs, y, eta, starts, held in jobs]   # the fitted ones
        most = max(len(job[0]) for job in jobs)
        rows = max((0 if job[4] is None else len(job[4])) for job in jobs)
        antennas, data, weight, eta, held, self.job, self.start = [], [], [], [], [], [], []
        for number, (pairs, y, size, starts, hold) in enumerate(jobs):
            padded = np.concatenate((pairs, np.repeat(pairs[:1], most-len(pairs), 0)))     # a pair of weight 0 repeats the first
            values = np.concatenate((y, np.zeros((frequencies, most-len(pairs)))), 1)
            rows_held = np.zeros((rows, S.NUMBERS))
            if hold is not None:
                rows_held[:len(hold)] = hold
            for start in range(len(starts)):
                antennas.append(padded.T.reshape(-1))
                data.append(values)
                weight.append(np.arange(most) < len(pairs))
                eta.append(size)
                held.append(rows_held)
                self.job.append(number)
                self.start.append(start)
        self.antennas, self.data = put(antennas, M.COMPLEX), put(data, M.COMPLEX)
        self.weight, self.eta, self.held = put(weight, M.REAL), put(eta, M.REAL), put(held, M.REAL)
        self.q = put(np.concatenate([job[3] for job in jobs]), M.REAL)
        self.count = [2*frequencies*len(jobs[number][0]) for number in self.job]
        self.pairs = most
        self.sources = torch.arange(most, device=device)

    def evaluate(self, model, q, items, chunk):
        """M (b,), H (b, p, p), g (b, p) and whether the solve can be trusted (b,), for the states q of the items.

        When the device runs out of memory the chunk is halved and the states are solved again: another process may
        share the GPU."""
        out, low = [], 0
        while low < len(q):
            try:
                out.append(self._evaluate(model, q[low:low+chunk], items[low:low+chunk]))
                low += chunk
            except torch.OutOfMemoryError:
                torch.cuda.empty_cache()
                if chunk <= 8:
                    raise
                chunk //= 2
        return tuple(torch.cat(parts) for parts in zip(*out))

    def _evaluate(self, model, q, own):
        s = model.solve(q, self.antennas[own], strict=False)
        field, J = model.rows(s, self.sources, self.sources+self.pairs, jacobian=True)
        scale = (self.weight[own]/self.eta[own, None])[:, None, :]
        residual, J = (field-self.data[own])*scale, J*scale[..., None]
        r = torch.cat((residual.real, residual.imag), 1).flatten(1)
        J = torch.cat((J.real, J.imag), 1).flatten(1, 2)
        misfit, H, g = (r**2).sum(1), J.transpose(1, 2)@J, (J.transpose(1, 2)@r[..., None])[..., 0]
        solved = (s.residual <= M.RESIDUAL) & torch.isfinite(misfit) & torch.isfinite(H).flatten(1).all(1)
        return torch.where(solved, misfit, torch.inf), H.nan_to_num(0., 0., 0.), g.nan_to_num(0., 0., 0.), solved


LOW, HIGH = (float(np.log(limit)) for limit in S.FIT_PERMITTIVITY)


def _local(q, H, g, held, frozen, ends=False):
    """The step problem with unit diagonal, inside the held rows, the stage's held numbers ``frozen`` (b, p) and the
    permittivity's limit.

    Returns the scale d (b, p), the projector on the free directions, the projected H and g, the predicted drop, the
    largest slope, the weakest singular value of the free directions and whether the permittivity is held at a limit.

    In the loop the drop is g^T (H + CUT)^-1 g by a solve and the weakest value is not computed (nan). For the ends
    (``ends``) both come from the eigenvalues, on the CPU: torch's batched ``eigh`` on the GPU took 6 MB a fit.
    """
    p = q.shape[1]
    at_limit = ((q[:, -1] >= HIGH-2*INSIDE) & (g[:, -1] < 0)) | ((q[:, -1] <= LOW+2*INSIDE) & (g[:, -1] > 0))
    d = torch.sqrt(torch.diagonal(H, dim1=1, dim2=2)).clamp_min(1e-300)
    fixed = frozen.clone()
    fixed[:, -1] |= at_limit
    free = torch.diag_embed((~fixed).to(M.REAL))
    blind = fixed.sum(1)
    if held.abs().sum() > 0:                                                     # rows of a job: the projector is not diagonal
        rows = torch.cat((held, torch.diag_embed(fixed.to(M.REAL))), 1)/d[:, None, :]
        rows = rows.cpu()
        free = (torch.eye(p, dtype=M.REAL)-torch.linalg.pinv(rows)@rows).to(q.device)
        blind = (p-torch.diagonal(free, dim1=1, dim2=2).sum(1).round().long()).clamp(0, p-1)
    Hs, gs = free@(H/(d[:, :, None]*d[:, None, :]))@free, (free@(g/d)[..., None])[..., 0]
    Hs = (Hs+Hs.transpose(1, 2))/2
    eye = torch.eye(p, dtype=M.REAL, device=q.device)
    if not ends:
        drop = (gs*torch.linalg.solve(Hs+CUT*eye, gs[..., None])[..., 0]).sum(1)
        weakest = torch.full_like(drop, torch.nan)
    else:
        values, vectors = np.linalg.eigh(Hs.cpu().numpy())
        along = np.einsum('bij,bi->bj', vectors, gs.cpu().numpy())
        kept = values > CUT*values[:, -1:]
        drop = torch.as_tensor(np.where(kept, along**2/np.maximum(values, 1e-300), 0.).sum(1), device=q.device)
        lowest = np.take_along_axis(values, blind.clamp(0, p-1).cpu().numpy()[:, None], 1)[:, 0]
        weakest = torch.as_tensor(np.sqrt(np.maximum(lowest, 0.)), device=q.device)
    return d, free, Hs, gs, drop, gs.abs().amax(1), weakest, at_limit


def fit_many(jobs, settings=DEFAULT):
    """Fit every start of every job. Returns one list a job with one outcome dict a start, in the starts' order."""
    started, model = perf_counter(), model_of(settings)
    if settings.chunk is None:                                                   # small batches stay in the CPU's cache
        settings = replace(settings, chunk=384 if model.device.type == 'cuda' else 32)
    with torch.no_grad():
        batch = _Batch(jobs, model)
        q, B, device = batch.q.clone(), len(batch.q), model.device
        p = q.shape[1]
        everything = torch.arange(B, device=device)
        q[:, -1] = q[:, -1].clamp(LOW+INSIDE, HIGH-INSIDE)
        status = torch.full((B,), RUNNING, device=device)
        status[~model.allowed(q)] = STOPS.index(NO_START)
        misfit = torch.full((B,), torch.inf, dtype=M.REAL, device=device)
        H, g = torch.zeros((B, p, p), dtype=M.REAL, device=device), torch.zeros((B, p), dtype=M.REAL, device=device)
        run = (status == RUNNING).nonzero()[:, 0]
        if len(run):
            misfit[run], H[run], g[run], solved = batch.evaluate(model, q[run], run, settings.chunk)
            status[run[~solved]] = STOPS.index(FAILED)
        start_misfit = misfit.clone()
        damping = torch.full((B,), FIRST_DAMPING, dtype=M.REAL, device=device)
        steps, trials = torch.zeros(B, dtype=torch.long, device=device), (status == RUNNING).long()
        last = torch.zeros((B, 3), dtype=torch.long, device=device)              # trials since the last accepted step:
        REFUSED, NOT_LOWER, UNSOLVED = 0, 1, 2                                   # not allowed, not lower in M, solve not trusted
        eye = torch.eye(p, dtype=M.REAL, device=device)
        holds = torch.zeros((len(settings.stages), p), dtype=torch.bool, device=device)
        for number, numbers_held in enumerate(settings.stages):
            holds[number, list(numbers_held)] = True
        stage, final = torch.zeros(B, dtype=torch.long, device=device), len(settings.stages)-1
        while True:
            run = (status == RUNNING).nonzero()[:, 0]
            if not len(run):
                break
            d, free, Hs, gs, drop, slope, weakest, at_limit = _local(q[run], H[run], g[run], batch.held[run], holds[stage[run]])
            ends = torch.full((len(run),), RUNNING, device=device)
            ends[damping[run] >= MOST_DAMPING] = STOPS.index(STALLED)
            ends[(steps[run] >= settings.most_steps) | (trials[run] >= settings.most_trials)] = STOPS.index(LONG)
            ends[drop <= STOP_DROP] = STOPS.index(CONVERGED)
            onward = (ends != RUNNING) & (stage[run] < final) & (ends != STOPS.index(LONG))   # a stage ends: release the next numbers
            stage[run[onward]] += 1
            damping[run[onward]] = FIRST_DAMPING
            last[run[onward]] = 0
            status[run[~onward]] = ends[~onward]
            go = (ends == RUNNING)
            run, d, free, Hs, gs = run[go], d[go], free[go], Hs[go], gs[go]
            if not len(run):
                continue
            step = torch.linalg.solve(Hs+damping[run, None, None]*eye, -gs[..., None])
            trial = q[run]+(free@step)[..., 0]/d
            trial[:, -1] = trial[:, -1].clamp(LOW+INSIDE, HIGH-INSIDE)
            allowed = model.allowed(trial)
            last[run[~allowed], REFUSED] += 1
            tried, better = run[allowed], torch.zeros(len(run), dtype=torch.bool, device=device)
            if len(tried):
                new_misfit, new_H, new_g, solved = batch.evaluate(model, trial[allowed], tried, settings.chunk)
                trials[tried] += 1
                lower = solved & (new_misfit < misfit[tried])
                last[tried[~solved], UNSOLVED] += 1
                last[tried[solved & ~lower], NOT_LOWER] += 1
                moved = tried[lower]
                q[moved], misfit[moved], H[moved], g[moved] = trial[allowed][lower], new_misfit[lower], new_H[lower], new_g[lower]
                steps[moved] += 1
                last[moved] = 0
                better[allowed.nonzero()[:, 0][lower]] = True
            damping[run] = torch.where(better, (0.3*damping[run]).clamp_min(LEAST_DAMPING), 10*damping[run])
        # --- the ends -------------------------------------------------------------------------------
        ended = (status != STOPS.index(NO_START)) & (status != STOPS.index(FAILED))
        drop, slope, weakest = (torch.full((B,), torch.nan, dtype=M.REAL, device=device) for _ in range(3))
        at_limit = torch.zeros(B, dtype=torch.bool, device=device)
        own = ended.nonzero()[:, 0]
        if len(own):
            _, _, _, _, drop[own], slope[own], weakest[own], at_limit[own] = _local(q[own], H[own], g[own], batch.held[own], holds[stage[own]], ends=True)
        misfit_fine, drop_fine = misfit.clone(), drop.clone()
        if settings.fine and len(own):
            fine = model_of(settings, fine=True)
            fine_misfit, fine_H, fine_g, solved = batch.evaluate(fine, q[own], own, max(1, settings.chunk//4))
            misfit_fine[own] = fine_misfit
            drop_fine[own] = torch.where(solved, _local(q[own], fine_H, fine_g, batch.held[own], holds[stage[own]], ends=True)[4], torch.nan)
        if device.type == 'cuda':
            torch.cuda.synchronize()
            torch.cuda.empty_cache()                                             # the GPU is shared: keep nothing between calls
        numbers = {name: value.cpu().numpy() for name, value in dict(
            q=q, misfit=misfit, misfit_fine=misfit_fine, drop=drop, drop_fine=drop_fine, slope=slope, weakest=weakest,
            at_limit=at_limit, steps=steps, trials=trials, status=status, start_misfit=start_misfit, last=last).items()}
    seconds, total = perf_counter()-started, max(int(numbers['trials'].sum()), 1)
    line, out = LINES[settings.line], [[] for _ in jobs]
    for item in range(B):
        end, count = numbers['q'][item], batch.count[item]
        stop = STOPS[numbers['status'][item]]
        record = dict(start=batch.start[item], stop=stop, q=end.tolist(), N=count, steps=int(numbers['steps'][item]),
                      solves=int(numbers['trials'][item]), seconds=seconds*int(numbers['trials'][item])/total)
        if stop in (NO_START, FAILED):
            out[batch.job[item]].append(dict(record, valid=False, problem=stop, passes=False, stationary=False, M=None))
            continue
        problem = S.problem(end)
        values = [float(numbers[name][item]) for name in ('misfit', 'misfit_fine', 'drop', 'drop_fine')]
        checked = np.isfinite(values).all()
        out[batch.job[item]].append(dict(
            record, state=S.state(end).record(), M=values[0], M_fine=values[1], start_M=float(numbers['start_misfit'][item]),
            valid=problem is None, problem=problem,
            passes=bool(problem is None and checked and max(values[:2]) <= line(count)),
            stationary=bool(checked and max(values[2:]) <= MINIMUM_DROP),
            predicted_drop=values[2], predicted_drop_fine=values[3], gradient_norm=float(numbers['slope'][item]),
            weakest=float(numbers['weakest'][item]), at_limit=bool(numbers['at_limit'][item]),
            last_trials=dict(zip(('refused', 'not_lower', 'failed'), map(int, numbers['last'][item])))))
    return out


def fit(pairs, y, eta, starts, settings=DEFAULT, held=None):
    """One job: the outcomes of its starts, in order."""
    return fit_many([(pairs, y, eta, starts, held)], settings)[0]


WARM = -1                                         # the start index of the fit from the last answer in ``fit_next_many``


def fit_next_many(jobs, last, settings=DEFAULT, quantile=0.5):
    """Refit after a new pair, cheaply: for each job ``(pairs, y, eta, starts)`` and its last answer (q, or None).

    One fit starts from the last answer with all numbers free. The job's own starts are fitted as well only when that
    fit does not pass or its M lies above the ``quantile`` of chi-square with N degrees (the median by default: a warm
    fit can pass and still sit above the best end of the starts; ``warm.py`` measured it). Returns one
    ``(records, searched)`` a job: the warm record first (its ``start`` is ``WARM``), then the records of the starts if
    they were fitted. No truth is read: the trigger is the fit's own M."""
    have = [k for k, q in enumerate(last) if q is not None]
    fits = fit_many([(*jobs[k][:3], np.asarray(last[k], float)[None]) for k in have], replace(settings, stages=((),))) if have else []
    warm = {k: dict(records[0], start=WARM) for k, records in zip(have, fits)}
    good = lambda r: r['passes'] and max(r['M'], r['M_fine']) <= chi2.ppf(quantile, r['N'])
    need = [k for k in range(len(jobs)) if k not in warm or not good(warm[k])]
    full = dict(zip(need, fit_many([jobs[k] for k in need], settings))) if need else {}
    return [(([warm[k]] if k in warm else [])+full.get(k, []), k in full) for k in range(len(jobs))]


def fit_next(pairs, y, eta, last, starts, settings=DEFAULT, quantile=0.5):
    """One job of ``fit_next_many``: its records, the warm one first. ``last`` is the last answer's q, or None."""
    return fit_next_many([(pairs, y, eta, starts)], [last], settings, quantile)[0][0]
