"""One frame on the project solver: predicted traces and their sensitivity to a change of the stored curve.

This is the only physics the five methods need (the toy's ``frame_forward``). In the terms of
docs/reference/inverse_information_chain.md, for one stored curve c (band K = 8) and one frame's antennas:

- A1-A4, ``forward_solve``: scattered field at the frame's measured pairs, one solve per frequency;
- B6: the directions of change are named by the caller, as coefficient changes. The ported methods
  ask for the 34 real coefficient steps and apply the toy's slider themselves; ``slider_directions``
  gives the solver's own slider matrix A (17 complex coefficients by 13 normal-move amplitudes);
- B7, ``physics.derivative``: the data change per unit of each direction, from the forward factors
  (one reciprocal solve per frequency serves every direction).

Nothing here reads the truth or the data. Lengths are in units of a, so the amplitudes are too
(``SliderUpdate(length_unit_m=1)``). The default physics is ``modal_muller``, the project default;
``nodal_kress`` is the control and the generator of the truth data.
"""
from dataclasses import dataclass
from functools import partial
from time import perf_counter

import numpy as np

from bem_inverse import Execution, FourierCurve, Observation, make_backend
from bem_inverse.forward_solvers import modal_muller
from bem_inverse.geometry_update_methods.slider import SliderUpdate

from . import scene as S

CURVE_MODES, UPDATE_MODES = 8, 6          # K: 17 complex coefficients; M: 13 normal-move amplitudes
NODAL_INVERSION_NODES = 128


@dataclass(frozen=True)
class FrameLinearization:
    curve: FourierCurve
    prediction: np.ndarray        # (frequency, trace) complex scattered field
    jacobian: np.ndarray          # (frequency, trace, n) complex: field change per unit of each direction
    directions: np.ndarray        # (2K+1, n) complex: the coefficient directions that were asked for
    seconds: dict


@dataclass(frozen=True)
class Directions:
    """What B7 reads of an update space: the curve and one coefficient change per column."""
    curve: FourierCurve
    derivatives: np.ndarray


class ProjectForward:
    """The project's forward solve and reciprocal sensitivity for one frame, on one device."""

    def __init__(self, solver='modal_muller', device='cpu', *, wavenumbers=S.WAVENUMBERS, contrast=S.CONTRAST,
                 curve_modes=CURVE_MODES, update_modes=UPDATE_MODES, nodes=NODAL_INVERSION_NODES):
        self.wavenumbers, self.contrast = tuple(wavenumbers), float(contrast)
        self.curve_modes, self.update_modes = curve_modes, update_modes
        execution = Execution(device=device, frequency_threads=1)
        if solver == 'modal_muller':
            # Table mode only matters for unpaired frames (setting A); paired frames keep the default arithmetic.
            self.physics = modal_muller.ModalMuller(execution, modal_muller.ModalSettings(table_mode=True))
            self.forward_solve = partial(modal_muller.forward_solve, context=self.physics)
            self.resolution = self.physics.resolution_profile(curve_modes)['production']
        elif solver == 'nodal_kress':
            self.physics, self.forward_solve = make_backend('nodal_kress', execution)
            self.resolution = int(nodes)
        else:
            raise ValueError(f'Unknown solver {solver!r}')
        self.solver = solver
        self.update = SliderUpdate(1.0, device='cpu' if device == 'cpu' else 'cuda')

    def observation(self, acquisition, wavenumber):
        # The solver reads only the antennas and the wavenumber here; the placeholder data are never used.
        return Observation(wavenumber, acquisition, np.ones(acquisition.data_shape), S.frequency_hz(wavenumber))

    def predict(self, curve, acquisition):
        """Scattered field at the measured pairs, axes (frequency, trace)."""
        return np.stack([self.forward_solve(curve, self.observation(acquisition, k), self.contrast,
                                            self.resolution).prediction.reshape(-1) for k in self.wavenumbers])

    def slider_directions(self, curve):
        """The solver's own slider matrix A at ``curve``: 2M+1 normal-move amplitudes as coefficient directions."""
        return self.update.prepare(curve, self.update_modes, self.curve_modes).derivatives

    def linearize(self, curve, acquisition, directions, count=None):
        """Prediction and its sensitivity along coefficient directions at ``curve``.

        ``directions`` holds one coefficient change per column, axes (2K+1, n). The caller always
        names them: the 34 real coefficient steps for the ported methods, or ``slider_directions``
        for the solver's own slider. ``count`` solves only the lowest ``count`` wavenumbers.
        """
        if curve.band != self.curve_modes:
            raise ValueError('The curve must use the stored band.')
        space = Directions(curve, np.asarray(directions, complex))
        if space.derivatives.ndim != 2 or space.derivatives.shape[0] != 2*self.curve_modes+1:
            raise ValueError('Directions need one row per stored coefficient.')
        seconds = dict(forward=0., derivative=0.)
        predictions, jacobians = [], []
        for k in self.wavenumbers[:count]:
            clock = perf_counter()
            solved = self.forward_solve(curve, self.observation(acquisition, k), self.contrast, self.resolution)
            seconds['forward'] += perf_counter()-clock
            clock = perf_counter()
            jacobian = self.physics.derivative(solved, self.update, space)
            seconds['derivative'] += perf_counter()-clock
            predictions.append(solved.prediction.reshape(-1))
            jacobians.append(jacobian.reshape(-1, jacobian.shape[-1]))
        return FrameLinearization(curve, np.stack(predictions), np.stack(jacobians), space.derivatives, seconds)
