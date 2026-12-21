"""The project solver in the slot of the toy's ``frame_forward`` (plan of activity 01, "The port").

For one stored curve x = [Re c ; Im c] and one frame's antennas it gives the predicted traces and
their change per unit change of each of the 34 real coefficients:

- A1-A4: ``modal_muller`` forward solves, the project default, one per switched-on wavenumber;
- B7: ``ModalMuller.derivative`` along the 34 coefficient steps, named explicitly, so the solver's
  own slider is never involved. The toy multiplies node sensitivities by the normal part of each
  coefficient step; B7 takes the coefficient steps and uses their normal part itself.

Refusals. A curve that leaves the scene (the toy's test), a curve the project's sampled check
rejects, and an evaluation the solver refuses all raise ``methods.Refused``, with the reason counted
in ``refused``. Anything else is a code error and is not caught by the methods.

Saved work, same numbers: every evaluation also returns its sensitivity and is kept, so an accepted
trial is not solved again; frames with the same antennas share an evaluation; the frames of a static
group are solved in one solve of their one curve.
"""
from collections import Counter, OrderedDict
from contextlib import contextmanager

import numpy as np

from bem_inverse import FourierCurve, PointSourceAcquisition

from . import methods as M
from . import scene as S
from .frame_forward import ProjectForward
from .toy_slider import evalc, x2c

STAGES, SWEEP_STAGES = (2, 3), (2, 3, 3)          # the toy's (2, 4) and (2, 4, 4), for three wavenumbers
WIDTH = 2*M.K + 1
DIRECTIONS = np.hstack((np.eye(WIDTH), 1j*np.eye(WIDTH)))     # one unit step of each real coefficient
SOLVER_REFUSALS = (ValueError, ArithmeticError, np.linalg.LinAlgError)


class ProjectModel(M.Model):
    wavenumbers, stages, sweep_stages = S.WAVENUMBERS, STAGES, SWEEP_STAGES
    refusals = (M.Refused,)

    def __init__(self, solver='modal_muller', device='cpu', kept=1024):
        self.physics = ProjectForward(solver, device, curve_modes=M.K, update_modes=M.M)
        self.kept, self._evaluations, self._valid, self._group = kept, OrderedDict(), OrderedDict(), ()
        self.reset_counts()

    def reset_counts(self):
        self.solves, self.frame_evaluations, self.reused, self.refused = 0, 0, 0, Counter()

    def clear(self):
        """Forget kept evaluations and counts, so that a task's time and counts are its own."""
        self._evaluations.clear()
        self._valid.clear()
        self.reset_counts()

    def counts(self):
        return dict(solves=self.solves, frame_evaluations=self.frame_evaluations, reused=self.reused,
                    refused=dict(self.refused))

    def _refuse(self, reason):
        self.refused[reason] += 1
        raise M.Refused(reason)

    def check(self, x):
        key = x.tobytes()
        if key in self._valid:
            return x
        z, _ = evalc(x, M.K, M.SG)
        if not np.all(np.isfinite(z)) or np.abs(z).max() > 20:
            self._refuse('curve left the scene')
        try:
            FourierCurve(x2c(x)).validate()
        except ValueError as exc:
            self._refuse(f'curve check: {exc}')
        self._valid[key] = True
        while len(self._valid) > 4*self.kept:
            self._valid.popitem(last=False)
        return x

    @contextmanager
    def group(self, frames):
        previous, self._group = self._group, tuple(frames)
        try:
            yield
        finally:
            self._group = previous

    def _evaluate(self, x, fr, count):
        """Data and coefficient sensitivity of one frame with the lowest ``count`` wavenumbers switched on."""
        key = (x.tobytes(), fr.signature, count)
        kept = self._evaluations.get(key)
        if kept is not None:
            self._evaluations.move_to_end(key)
            self.reused += 1
            return kept
        together = [fr]
        if fr.paired and any(other is fr for other in self._group) and all(other.paired for other in self._group):
            together = list(self._group)
        acquisitions = [other.acquisition() for other in together]
        acquisition = PointSourceAcquisition(np.vstack([a.sources for a in acquisitions]),
                                             np.vstack([a.receivers for a in acquisitions]), paired=fr.paired)
        try:
            line = self.physics.linearize(FourierCurve(x2c(x)), acquisition, DIRECTIONS, count)
        except SOLVER_REFUSALS as exc:
            self._refuse(f'solver: {type(exc).__name__}: {str(exc)[:160]}')
        self.solves += 1
        start = 0
        for other in together:
            rows = slice(start, start+other.traces)
            start += other.traces
            field = np.zeros((len(self.wavenumbers), other.traces), complex)
            change = np.zeros((len(self.wavenumbers), other.traces, DIRECTIONS.shape[1]), complex)
            field[:count], change[:count] = line.prediction[:, rows], line.jacobian[:, rows]
            field, change = field.reshape(-1), change.reshape(-1, DIRECTIONS.shape[1])
            self._evaluations[(x.tobytes(), other.signature, count)] = (
                np.concatenate((field.real, field.imag)), np.vstack((change.real, change.imag)))
            self.frame_evaluations += 1
        while len(self._evaluations) > self.kept:
            self._evaluations.popitem(last=False)
        return self._evaluations[key]

    @staticmethod
    def _switched_on(fr, wt):
        return int(round(wt[:wt.size//2].sum()/fr.traces))

    def forward(self, x, fr, wt):
        return self._evaluate(x, fr, self._switched_on(fr, wt))[0]

    def linearize(self, x, fr, wt):
        return self._evaluate(x, fr, self._switched_on(fr, wt))

    def reduce(self, handle, scale, sl):
        return handle*scale[:, None]
