"""Stable stage inputs, numerical state and restart/result records.

M, K_geometry and physics-resolution tokens retain their public field names.
"""
from dataclasses import dataclass, field, asdict
from typing import Optional
import hashlib
import pickle
import numpy as np
from .continuation.geometry import FourierCurve, integer

@dataclass(frozen=True)
class FitStage:
    """One policy decision: the objective, the shape space and the work allowed."""
    label: str
    observations: tuple  # inverse.Observation, one per active frequency (F)
    weights: tuple  # objective weight per active frequency
    update_modes: int  # M
    curve_modes: int  # K
    nodes: int  # resolution token for the objective and Jacobian (N, or 8*K_trace)
    iterations: int  # LM iteration cap
    quota: Optional[int] = None  # work units for this stage
    resolution_kind: str = 'nodal'
    ragged_data: bool = False  # explicit per-frequency measurement blocks

    def __post_init__(self):
        if not isinstance(self.ragged_data, bool):
            raise ValueError('ragged_data must be a bool.')
        count = len(self.observations)
        if not count or len(self.weights) != count:
            raise ValueError("One weight is required per active observation.")
        if any(not np.isfinite(w) or w < 0 for w in self.weights) or not any(self.weights):
            raise ValueError("Weights must be finite, nonnegative and not all zero.")
        for name in ("curve_modes", "nodes"):
            integer(getattr(self, name), name)
        integer(self.update_modes, "update_modes", minimum=0)
        integer(self.iterations, "iterations", minimum=0)
        if self.resolution_kind not in ('nodal', 'modal'):
            raise ValueError('resolution_kind must be nodal or modal.')
        if self.resolution_kind == 'modal' and self.nodes % 8:
            raise ValueError('Modal resolution tokens must be positive multiples of eight.')
        if self.resolution_kind == 'nodal' and self.nodes <= 2 * self.curve_modes:
            raise ValueError("Nodes must resolve the curve band.")
        if self.quota is not None:
            integer(self.quota, "quota")



@dataclass(frozen=True)
class BackendConfig:
    """SPD continuation LM settings; bounds apply by harmonic order 0, 1, >=2."""
    initial_damping: float = 1e-3
    damping_increase: float = 10.0
    damping_decrease: float = 0.3
    max_damping_trials: int = 5
    max_backtracks: int = 7
    gradient_tolerance: float = 1e-7
    loss_tolerance: float = 1e-14
    relative_step_tolerance: float = 1e-7
    scaling_floor: float = 1.0
    step_bounds_m: tuple = (0.012, 0.018, 0.006)
    residual_floor: float = 1e-12
    domain_box: Optional[tuple] = None  # ((xmin, ymin), (xmax, ymax)) in package units
    # "coefficient" clips each coordinate to `step_bounds_m` (SPD's rule, the
    # default). "physical" instead scales the whole proposal so its maximum
    # normal move is at most `physical_step_bound_m`, keeping its direction and
    # a bound that does not grow with the band M. A shared-backend option,
    # added after the 2026-09-24 review; runs before it used "coefficient".
    step_control: str = "coefficient"
    physical_step_bound_m: float = 0.006
    # SC-031 opt-in regularizing LM (defaults reproduce V2 bitwise).
    # damping_rule "schedule": first damping of an iteration carries over
    # (initial_damping, then x damping_decrease after success). "hanke": it
    # solves ||r + J d(lam)|| = hanke_ratio ||r|| each iteration (Hanke 1997),
    # falling back to a Gauss-Newton floor when unattainable. metric
    # "marquardt": max(diag G, scaling_floor); "mass"/"curvature": the
    # update's physical step metric, with smoothing length
    # 1 / (detectability_factor * exterior wavenumber of the stage's highest
    # frequency). log_model adds pred = -g.d - d.G.d/2 to every trial record.
    damping_rule: str = "schedule"
    hanke_ratio: float = 0.7
    metric: str = "marquardt"
    detectability_factor: float = 2.5
    log_model: bool = False
    # ON-001 opt-in; sampled reach is a proxy, never an admissibility certificate.
    reach_fraction: float = 0.0
    # CI-SPD feedback is opt-in until recovery retention is measured.
    damping_floor_relative: float = 1e-6
    geometry_proposal_cap: int = 2000
    progress_window: int = 5
    minimum_relative_progress: float = .01
    avoid_terminal_linearization: bool = False
    plain_progress_exit: bool = False
    # Opt-in loss-cut exit (C12): from accepted step ``loss_cut_first_step`` on, end the stage when the step just
    # accepted cut the loss by less than ``loss_cut_ratio`` times the previous accepted step's cut. The stage keeps
    # that step's state and returns normally, so the next stage starts as usual. Off by default.
    loss_cut_exit: bool = False
    loss_cut_ratio: float = .1
    loss_cut_first_step: int = 4
    record_diagnostics: bool = False

    def __post_init__(self):
        if not 0 <= self.reach_fraction <= 1:
            raise ValueError("reach_fraction must lie in [0, 1]")
        if self.damping_rule not in ("schedule", "hanke", "agreement"):
            raise ValueError(f"Unknown damping rule {self.damping_rule!r}.")
        if self.metric not in ("marquardt", "mass", "curvature"):
            raise ValueError(f"Unknown step metric {self.metric!r}.")
        if not 0 < self.hanke_ratio < 1 or not self.detectability_factor > 0:
            raise ValueError("hanke_ratio must lie in (0, 1) and detectability_factor must be positive.")
        if not np.isfinite(self.damping_floor_relative) or not 0 < self.damping_floor_relative < 1:
            raise ValueError('Damping floor must be a finite relative curvature in (0,1).')
        integer(self.geometry_proposal_cap, 'geometry_proposal_cap')
        integer(self.progress_window, 'progress_window')
        if not np.isfinite(self.minimum_relative_progress) or not 0 <= self.minimum_relative_progress < 1:
            raise ValueError('Minimum progress must lie in [0,1).')
        if not np.isfinite(self.loss_cut_ratio) or not 0 < self.loss_cut_ratio < 1:
            raise ValueError('loss_cut_ratio must lie in (0, 1).')
        integer(self.loss_cut_first_step, 'loss_cut_first_step', minimum=2)

    def bounds(self, orders):
        order = np.asarray(orders)
        return np.where(order == 0, self.step_bounds_m[0],
                        np.where(order == 1, self.step_bounds_m[1], self.step_bounds_m[2]))



@dataclass(frozen=True)
class Evaluation:
    curve: FourierCurve
    loss: float
    relative_l2: float
    residual: np.ndarray = field(repr=False)
    prediction: np.ndarray = field(repr=False)  # (pairs, frequencies)
    forwards: tuple = field(repr=False, default=())



@dataclass
class StageResult:
    stage_label: str
    curve: FourierCurve
    outcome: str
    stop_reason: Optional[str]
    converged: bool
    accepted_steps: int
    initial_loss: float
    final_loss: float
    history: list
    trials: list
    detail: Optional[str] = None
    work: dict = field(default_factory=dict)
    seconds: float = 0.0
    checkpoint: object = field(default=None, repr=False)
    physics_failures: list = field(default_factory=list)
    geometry_proposals: int = 0
    final_entry: object = field(default=None, repr=False)
    entry_reused: bool = False
    diagnostics: dict = field(default_factory=dict)
    contrast: Optional[float] = None  # final contrast under material recovery only



@dataclass(frozen=True, eq=False)
class StageEntry:
    """An evaluated stage endpoint offered to the next stage for exact reuse.

    The prediction keeps its factorized forward states, so the next stage builds
    its own Jacobian without new solves. Reuse requires the same curve bytes,
    active catalog (identical objects), contrast, physics service and resolution;
    the ledger is charged exactly as the replaced solves.
    """
    curve_bytes: bytes = field(repr=False)
    band: int
    nodes: int
    observations: tuple = field(repr=False)
    contrast: float
    physics: object = field(repr=False)
    prediction: np.ndarray = field(repr=False)
    forwards: tuple = field(repr=False)
    ragged_data: bool = False

    def matches(self, curve, stage, contrast, physics):
        return bool(curve.band == self.band and curve.coefficients.tobytes() == self.curve_bytes and
                    stage.nodes == self.nodes and stage.ragged_data == self.ragged_data and
                    len(stage.observations) == len(self.observations) and
                    all(a is b for a, b in zip(stage.observations, self.observations)) and
                    float(contrast) == self.contrast and physics is self.physics and
                    len(self.forwards) == len(self.observations))



@dataclass
class StageCheckpoint:
    """Accepted-state restart, retaining the exact linearization and next damping.

    No LU factors are needed until the next accepted trial curve. The caller
    must restore the matching ledger before resuming.
    """
    signature: str
    stage: FitStage
    current: Evaluation
    matrix: np.ndarray
    gradient: np.ndarray
    iteration: int
    damping: float
    initial_loss: float
    scale: float
    work: dict
    history: list
    trials: list



def checkpoint_signature(stage, contrast, config, update):
    # Hashing pickle bytes does not deserialize or execute any external input.
    return hashlib.sha256(pickle.dumps((stage, float(contrast), config, update.settings()),
                                      protocol=5)).hexdigest()



def stage_record(stage):
    """Portable description of a stage without observation arrays."""
    record = {k: v for k, v in asdict(stage).items() if k != "observations"}
    if not stage.ragged_data:
        record.pop('ragged_data')  # preserve legacy receipts
    else:
        record['data_offsets'] = np.cumsum([0]+[o.scattered.size for o in stage.observations]).tolist()
    record["wavenumbers"] = [o.wavenumber for o in stage.observations]
    return record

