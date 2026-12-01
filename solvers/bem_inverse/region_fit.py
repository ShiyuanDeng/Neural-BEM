"""Opt-in real-frequency fit of a supplied RegionScene using one joint LM step."""
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import lsq_linear

from . import b5_residual, b8_gauss_newton, c9_lm, c12_iteration, checks
from .continuation.geometry import integer
from .data_blocks import FrequencyBlocks
from .errors import NumericalFailure, Stop
from .geometry_selection import make_update
from .io import portable, read, write
from .material import MaterialUnknown
from .physics import Execution, make_backend
from .problem import Observation
from .region_scene import RegionScene
from .region_update import (build_trial, normalize_material_bounds, normalize_selection,
                            prepare_storage, prepare_update, validate_scene)
from .stage_types import BackendConfig
from .work import Ledger


@dataclass
class RegionFitResult:
    scene: RegionScene
    accepted: list
    trials: list
    stages: list
    work: dict
    stop_reason: str
    checkpoint: object
    detail: str = ''


def _signature(settings, observations):
    """Bind a restart to its prescribed start, objective, coordinates and limits."""
    digest = sha256(json.dumps(portable(settings), sort_keys=True, allow_nan=False).encode())
    for obs in observations:
        acquisition = obs.acquisition
        digest.update(type(acquisition).__name__.encode())
        if getattr(acquisition, 'allow_coincident_scattered', False):
            digest.update(b'allow_coincident_scattered')
        for value in (obs.frequency_hz, obs.wavenumber, obs.sigma_real_imag, obs.scattered,
                      getattr(acquisition, 'sources', None), getattr(acquisition, 'directions', None),
                      acquisition.receivers, getattr(acquisition, 'strength', None),
                      getattr(acquisition, 'paired', None), acquisition.mask):
            if value is None:
                digest.update(b'None')
            else:
                array = np.asarray(value)
                digest.update(repr((array.shape, array.dtype.str)).encode())
                digest.update(array.tobytes())
    return digest.hexdigest()


def _checkpoint_digest(payload):
    encoded = json.dumps(payload, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return sha256(encoded.encode()).hexdigest()


def _domain_box(bounds_m, origin_m, unit):
    if not np.isscalar(origin_m) or not np.isfinite(origin_m):
        raise ValueError('origin_m must be a finite physical coordinate.')
    if bounds_m is None:
        return None
    box = np.asarray(bounds_m, float)
    if box.shape != (2, 2) or not np.isfinite(box).all() or np.any(box[1] <= box[0]):
        raise ValueError('Expected ordered (xmin,ymin), (xmax,ymax) physical bounds.')
    origin = complex(origin_m)
    return (box - [origin.real, origin.imag]) / unit


def _layout(observations, floor):
    # Use the same measured-data norm and noise weighting as the real-only policy.
    if all(o.sigma_real_imag > 0 for o in observations):
        weights = np.array([(np.linalg.norm(o.scattered) / o.sigma_real_imag)**2 for o in observations])
    else:
        weights = np.ones(len(observations))
    return FrequencyBlocks.from_observations(observations, weights / weights.sum(), floor)


def _solve_proposal(gradient, curvature, metric, damping, bounds):
    step = c9_lm.solve_proposal(gradient, curvature, metric, damping)
    if bounds is None or (np.all(bounds[0] <= step) and np.all(step <= bounds[1])):
        return step
    # The Cholesky factor gives a least-squares problem with the same damped
    # quadratic. BVLS re-solves for the other coordinates when a material hits a limit.
    factor = np.linalg.cholesky(curvature + damping * metric)
    target = solve_triangular(factor, -gradient, lower=True)
    result = lsq_linear(factor.T, target, bounds=bounds, method='bvls')
    if not result.success:
        raise np.linalg.LinAlgError(result.message)
    return result.x


class _RegionFit:
    def __init__(self, scene, observations, free_interfaces, free_materials, material_bounds, bands,
                 resolution, slider, context, forward, config, ledger, signature, output):
        self.scene = scene
        self.observations = observations
        self.free_interfaces = free_interfaces
        self.free_materials = free_materials
        self.material_bounds = material_bounds
        self.resolution = resolution
        self.slider = slider
        self.context = context
        self.forward = forward
        self.config = config
        self.ledger = ledger
        self.signature = signature
        self.output = None if output is None else Path(output)
        warmup = {key: min(1, band) for key, band in bands.items()}
        self.schedule = []
        if len(observations) > 1 or warmup != bands:
            lowest = min(observations, key=lambda obs: obs.frequency_hz)
            self.schedule.append(('warmup_real', (lowest,), warmup))
        self.schedule.append(('full_real', observations, bands))
        self.accepted = []
        self.trials = []
        self.stages = []
        self.moves = 0
        self.checkpoint = None

    def save(self, name, record):
        if self.output is not None:
            write(self.output / name, record)

    def capture(self, stage_index, iteration, damping, labels=(), curvature=None, gradient=None):
        # A tangent checkpoint can take the next LM step without replaying physics.
        # At a stage boundary the next objective will be evaluated afresh.
        record = dict(version=1, signature=self.signature, scene=self.scene.to_record(),
                      stage_index=stage_index, iteration=iteration, damping=damping,
                      labels=list(labels), curvature=curvature, gradient=gradient,
                      moves=self.moves, work=self.ledger.snapshot(), accepted=list(self.accepted),
                      trials=list(self.trials), stages=list(self.stages))
        self.checkpoint = portable(record)
        self.checkpoint['digest'] = _checkpoint_digest(self.checkpoint)
        self.save('checkpoint.json', self.checkpoint)

    def restore(self, checkpoint, max_seconds):
        if isinstance(checkpoint, (str, Path)):
            checkpoint = read(checkpoint)
        if (not isinstance(checkpoint, dict) or checkpoint.get('version') != 1
                or checkpoint.get('signature') != self.signature):
            raise ValueError('Region fit checkpoint does not match the inputs, objective or limits.')
        payload = {key: value for key, value in checkpoint.items() if key != 'digest'}
        if checkpoint.get('digest') != _checkpoint_digest(payload):
            raise ValueError('Incomplete or changed region fit checkpoint.')
        self.checkpoint = deepcopy(checkpoint)
        self.scene = RegionScene.from_record(checkpoint['scene'])
        if self.material_bounds is not None:
            self.material_bounds.check_start(self.scene, self.free_materials)
        self.accepted = deepcopy(checkpoint['accepted'])
        self.trials = deepcopy(checkpoint['trials'])
        self.stages = deepcopy(checkpoint['stages'])
        self.moves = checkpoint['moves']
        self.ledger = Ledger.restore(checkpoint['work'], seconds=max_seconds, endpoint_reserve=0,
                                     strict_dispatch=True)
        return self.checkpoint

    def evaluate(self, scene, observations, layout, category):
        try:
            with self.ledger.calls(lambda o: self.forward(scene, o, contrast=None, resolution=self.resolution),
                                   observations, 'solve', category,
                                   threads=self.context.execution.frequency_threads) as calls:
                forwards = tuple(call() for call in calls)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as exc:
            raise NumericalFailure(f'{category} forward solve failed: {exc}') from exc
        fields = tuple(f.prediction.reshape(-1) for f in forwards)
        evaluation = b5_residual.evaluate_blocks(scene, fields, forwards, layout)
        checks.require_finite_trial(evaluation)
        residuals = [float(np.linalg.norm(d) / np.linalg.norm(o))
                     for d, o in zip(layout.differences(fields), layout.observed)]
        return evaluation, residuals

    def derivative_block(self, prediction, observation, prepared, charge):
        if self.material_bounds is None or not prepared.free_materials:
            return self.context.region_jacobian(prediction, prepared.directions,
                                                prepared.free_materials, on_work=charge)
        shape = self.context.region_jacobian(prediction, prepared.directions, (), on_work=charge)
        columns = [shape]
        for key in prepared.free_materials:
            value, step = self.material_bounds.derivative_trial(
                self.scene.materials[key], MaterialUnknown().derivative_step)
            shifted = replace(self.scene, materials={**self.scene.materials, key: value})
            charge('material', key)
            fields = self.forward(shifted, observation, contrast=None, resolution=self.resolution)
            columns.append(((fields.prediction - prediction.prediction) / step)[..., None])
        return np.concatenate(columns, axis=-1)

    def linearize(self, evaluation, prepared, layout, observations):
        # Retain one joined B7/B8 block per frequency. All shape columns share its LU.
        per_frequency = bool(prepared.directions) + len(prepared.free_materials)
        self.ledger.reserve(len(evaluation.forwards) * per_frequency)

        category = 'linearization'

        def charge(kind, material=None):
            nonlocal category
            self.ledger.reserve(1)
            if kind == 'reciprocal':
                category = 'shape_derivative'
                self.ledger.charge('reciprocal', category)
            else:
                category = 'material_derivative/' + material
                self.ledger.charge('solve', category)

        blocks = []
        for prediction, observation in zip(evaluation.forwards, observations):
            category = 'linearization'
            try:
                block = self.derivative_block(prediction, observation, prepared, charge)
            except (ValueError, FloatingPointError, np.linalg.LinAlgError) as exc:
                self.ledger.fail(category)
                raise NumericalFailure(f'Region linearization failed: {exc}') from exc
            blocks.append(block.reshape(-1, block.shape[-1]))
        jacobian = b8_gauss_newton.block_jacobian(blocks, layout)
        gradient = b8_gauss_newton.gradient(jacobian, evaluation.residual)
        checks.require_gradient(gradient, len(prepared.labels))
        curvature = b8_gauss_newton.curvature(jacobian)
        if not np.isfinite(curvature).all():
            raise NumericalFailure('Nonfinite region Gauss–Newton matrix.')
        return curvature, gradient

    def propose(self, prepared, curvature, gradient, base, observations, layout, iteration, damping, bounds):
        config = self.config
        metric = c9_lm.damping_matrix(curvature, prepared, self.slider, config, None)
        for retry in range(config.max_damping_trials):
            try:
                step = _solve_proposal(gradient, curvature, metric, damping, bounds)
            except np.linalg.LinAlgError:
                damping *= config.damping_increase
                continue
            if not np.isfinite(step).all():
                raise NumericalFailure('Nonfinite region LM proposal.')
            bounded = prepared.bound(step, config)
            for backtrack in range(config.max_backtracks + 1):
                self.ledger.reserve(0)
                length = 0.5**backtrack
                record, candidate, refusal = build_trial(
                    prepared, length * bounded, resolution=self.resolution,
                    observations=self.observations, domain_box=config.domain_box)
                row = dict(scene=record, stage=self.ledger.stage, iteration=iteration,
                           damping=damping, damping_retry=retry, backtrack=backtrack, step_length=length,
                           frequencies_hz=base['frequencies_hz'], relative_residuals=None, loss=None,
                           work=self.ledger.snapshot(), status='rejected', reason=refusal,
                           residual_status='not_evaluated')
                self.trials.append(row)
                if candidate is None:
                    continue
                try:
                    evaluation, residuals = self.evaluate(candidate, observations, layout, 'trial')
                except Stop as exc:
                    row.update(status='interrupted', residual_status='incomplete',
                               reason=str(exc), work=self.ledger.snapshot())
                    raise
                row.update(relative_residuals=residuals, loss=evaluation.loss,
                           residual_status='evaluated', work=self.ledger.snapshot())
                if checks.production_nondecreasing(evaluation.loss, base['loss']):
                    row['reason'] = 'nondecreasing_loss'
                    continue
                row.update(status='accepted', reason='lower_loss')
                self.scene = candidate
                self.moves += 1
                self.accepted.append(row)
                self.save('accepted.json', self.accepted)
                return evaluation, c12_iteration.scheduled_damping(damping, config.damping_decrease)
            damping *= config.damping_increase
        return None, damping

    def run_stage(self, index, max_iterations, pause_after, restart):
        label, observations, bands = self.schedule[index]
        layout = _layout(observations, self.config.residual_floor)
        evaluation = None
        if restart is None:
            self.ledger.begin_stage(label, None)
            evaluation, residuals = self.evaluate(self.scene, observations, layout, 'initial')
            iteration, damping = 0, self.config.initial_damping
            self.accepted.append(dict(scene=self.scene.to_record(), stage=label, iteration=0,
                damping=damping, step_length=0., status='initial', reason='stage_entry',
                residual_status='evaluated', relative_residuals=residuals, loss=evaluation.loss,
                frequencies_hz=[o.frequency_hz for o in observations], work=self.ledger.snapshot()))
            self.save('accepted.json', self.accepted)
        else:
            iteration, damping = restart['iteration'], restart['damping']

        while True:
            base = self.accepted[-1]
            if checks.loss_converged(base['loss'], self.config.loss_tolerance):
                return 'loss_tolerance'
            if iteration >= max_iterations:
                return 'maximum_iterations'
            prepared = prepare_update(self.scene, self.free_interfaces, self.free_materials, bands,
                                      self.slider, self.material_bounds)
            if not prepared.labels:
                return 'no_active_coordinates'
            if restart is None:
                curvature, gradient = self.linearize(evaluation, prepared, layout, observations)
                self.capture(index, iteration, damping, prepared.labels, curvature, gradient)
            else:
                if restart['labels'] != portable(prepared.labels):
                    raise ValueError('Checkpoint coordinate order does not match the accepted scene.')
                curvature = np.asarray(restart['curvature'], float)
                gradient = np.asarray(restart['gradient'], float)
                restart = None
            if pause_after is not None and self.moves >= pause_after:
                return 'paused'
            bounds = prepared.proposal_bounds()
            projected = gradient
            if bounds is not None:
                lower, upper = bounds
                blocked = ((lower == 0) & (gradient > 0)) | ((upper == 0) & (gradient < 0))
                projected = np.where(blocked, 0., gradient)
            if checks.gradient_converged(projected, self.config.gradient_tolerance):
                return 'gradient_tolerance'
            iteration += 1
            evaluation, damping = self.propose(prepared, curvature, gradient, base, observations,
                                               layout, iteration, damping, bounds)
            if evaluation is None:
                return 'no_decreasing_step'

    def run(self, max_iterations, pause_after, resume, max_seconds, settings):
        checkpoint = None if resume is None else self.restore(resume, max_seconds)
        self.save('configuration.json', settings)
        self.save('checkpoint.json', checkpoint)
        self.save('accepted.json', self.accepted)
        first_stage = 0 if checkpoint is None else checkpoint['stage_index']
        stop_reason, detail = 'completed', ''
        try:
            for index in range(first_stage, len(self.schedule)):
                restart = checkpoint if checkpoint is not None and checkpoint['curvature'] is not None else None
                checkpoint = None
                reason = self.run_stage(index, max_iterations, pause_after, restart)
                if reason == 'paused':
                    stop_reason = reason
                    break
                label, observations, bands = self.schedule[index]
                self.stages.append(dict(stage=label, frequencies_hz=[o.frequency_hz for o in observations],
                    update_modes=bands, reason=reason, loss=self.accepted[-1]['loss'],
                    work=self.ledger.snapshot()))
                self.capture(index + 1, 0, self.config.initial_damping)
                if pause_after is not None and self.moves >= pause_after:
                    stop_reason = 'paused'
                    break
        except Stop as exc:
            stop_reason, detail = exc.code, str(exc)
        except (FloatingPointError, np.linalg.LinAlgError) as exc:
            stop_reason, detail = NumericalFailure.code, str(exc)
        result = RegionFitResult(self.scene, self.accepted, self.trials, self.stages,
                                 self.ledger.snapshot(), stop_reason, self.checkpoint, detail)
        self.save('result.json', dict(scene=self.scene.to_record(), accepted=result.accepted,
                  trials=result.trials, stages=result.stages, work=result.work,
                  stop_reason=stop_reason, detail=detail))
        return result


def fit_regions(*, initial, observations, free_interfaces=None, free_materials=(), material_bounds=None,
                update_modes=1, resolution=128, length_unit_m=1., origin_m=0j, bounds_m=None, execution=None,
                output=None, max_iterations=22, max_work=13412, max_seconds=None,
                pause_after=None, resume=None):
    """Fit the supplied topology to exterior measurements using nodal Kress and sliders.

    Free interfaces use metre-valued slider coordinates. The material tuple selects
    shared log-relative-permittivity coordinates. Optional material_bounds=(low, high)
    gives inclusive relative-permittivity limits for every free material, including
    its starting value. Both endpoints must be finite with 0 < low < high.
    The physical interval constrains the joint LM solve. The usual log-step cap
    applies to its proposal before backtracking.
    Band 1 on the lowest real frequency precedes the full catalog and requested
    per-interface bands. Each stage permits max_iterations accepted moves.
    max_work covers the entire fit. max_seconds optionally imposes a wall-time limit.

    pause_after counts accepted moves across stages. Resume from result.checkpoint
    or its checkpoint.json path with the same input problem, settings and limits.
    """
    if not isinstance(initial, RegionScene):
        raise TypeError('fit_regions requires an initial RegionScene.')
    observations = tuple(observations)
    if not observations or any(not isinstance(o, Observation) or complex(o.wavenumber).imag for o in observations):
        raise ValueError('fit_regions requires a nonempty catalog of real-frequency observations.')
    if any(o.sigma_real_imag > 0 for o in observations) and any(o.sigma_real_imag == 0 for o in observations):
        raise ValueError('Noise metadata must cover the whole catalog or none of it.')
    execution = execution or Execution(device='cpu')
    if execution.device == 'cuda':
        raise ValueError('fit_regions requires CPU nodal physics.')
    resolution = integer(resolution, 'resolution', minimum=8)
    if resolution % 2:
        raise ValueError('Kress resolution must be even.')
    max_iterations = integer(max_iterations, 'max_iterations', minimum=0)
    max_work = integer(max_work, 'max_work')
    if max_seconds is not None and (not np.isfinite(max_seconds) or max_seconds <= 0):
        raise ValueError('max_seconds must be None or positive and finite.')
    wall_limit = np.inf if max_seconds is None else max_seconds
    if pause_after is not None:
        pause_after = integer(pause_after, 'pause_after', minimum=0)
    slider, _ = make_update('slider', length_unit_m, replace(execution, device='cpu'))
    domain = _domain_box(bounds_m, origin_m, slider.length_unit_m)
    config = BackendConfig(domain_box=domain)
    interfaces, materials, bands = normalize_selection(initial, free_interfaces, free_materials, update_modes)
    material_bounds = normalize_material_bounds(material_bounds, initial, materials)
    scene = prepare_storage(initial, interfaces, bands)
    validate_scene(scene, resolution=resolution, observations=observations, domain_box=domain)
    settings = dict(initial=initial.to_record(), free_interfaces=interfaces, free_materials=materials,
                    update_modes=bands, resolution=resolution, execution=asdict(execution),
                    length_unit_m=length_unit_m, origin_m=origin_m, bounds_m=bounds_m,
                    max_iterations=max_iterations, max_work=max_work, max_seconds=max_seconds)
    if material_bounds is not None:  # Keep the version-1 signature for original checkpoints.
        settings['material_bounds'] = material_bounds
    signature = _signature(settings, observations)
    context, forward = make_backend('nodal_kress', execution)
    ledger = Ledger(cap=max_work, seconds=wall_limit, endpoint_reserve=0, strict_dispatch=True)
    run = _RegionFit(scene, observations, interfaces, materials, material_bounds, bands, resolution,
                     slider, context, forward, config, ledger, signature, output)
    return run.run(max_iterations, pause_after, resume, wall_limit, settings)
