"""Activity 09. Native TX0 field correction of frozen April and bounded BEM rasters."""
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, replace
from time import perf_counter

import numpy as np
from scipy.optimize import lsq_linear
from scipy.sparse.linalg import LinearOperator, gmres

from bem_inverse.inclusion_geometry import rasterize_scene
from bem_inverse.region_scene import RegionScene
from experiments.single_view_development_baselines.classical_geometry import NativeOperator


ARMS = ("april", "april_clipped", "bem", "fixed", "selector", "scalar", "regional", "regional_april")
SETTINGS = dict(
    interval=[1., 1.5], released_april_interval=[1., 1.6], fixed_weight=.5,
    native_tx=0, receivers=32, fit_rows=[i for i in range(32) if i % 4 != 3],
    confirmation_rows=[[3, 11, 19, 27], [7, 15, 23, 31]], norm_floor=1e-12,
    max_regions=4, max_steps=3, fractions=[1., .5, .25], rank_absolute=1e-9,
    rank_relative=1e-6, damping_relative=1e-3, bvls_tol=1e-12, bvls_maxiter=50,
    step_tolerance=1e-6, decrease_tolerance=1e-8, gmres_rtol=1e-9, gmres_atol=0.,
    gmres_restart=40, gmres_maxiter=10, selector_tie="april_clipped",
    bem_masks="exterior_then_enclosed_regions_in_record_order_at_pixel_centres",
    april_masks="same_bin_count_first_inclusive_empirical_quantile_clipped_april",
    fallback="last_confirmed_then_stage_start", confirmation="both_groups_after_first_fit_decrease",
)

_FIXED_PHASES = ("april", "april_clipped", "bem", "fixed")
_SCALAR_PHASES = (*_FIXED_PHASES, "operator", "scalar")
_PHASES = {
    "april": ("april",), "april_clipped": ("april", "april_clipped"), "bem": ("bem",),
    "fixed": _FIXED_PHASES, "selector": ("april", "april_clipped", "bem", "operator", "selector"),
    "scalar": _SCALAR_PHASES, "regional": (*_SCALAR_PHASES, "regional"),
    "regional_april": (*_SCALAR_PHASES, "regional_april"),
}
_COUNTS = ("forward_solves", "tangent_solves", "forward_gmres_iterations", "tangent_gmres_iterations")
_SOLVE_ERRORS = (RuntimeError, FloatingPointError, np.linalg.LinAlgError)


@dataclass
class Replay:
    image: np.ndarray
    total: np.ndarray
    field: np.ndarray
    errors: dict


class NativeTX0:
    """One native transmitter, with the original complex field and FFT scaling."""

    def __init__(self, obs):
        self.measured = np.asarray(obs["scattered"])
        if (obs["transmitter_index"] != SETTINGS["native_tx"] or np.shape(obs["sources_m"]) != (1, 2)
                or np.shape(obs["receivers_m"]) != (32, 2) or self.measured.shape != (32,)
                or not np.iscomplexobj(self.measured) or not np.isfinite(self.measured).all()):
            raise ValueError("Expected the 32 finite complex scattered receiver rows of native TX0.")
        x, y = np.asarray(obs["grid_x_m"], float), np.asarray(obs["grid_y_m"], float)
        if (x.ndim != 1 or len(x) < 2 or y.shape != x.shape or x[1] <= x[0]
                or not np.allclose(np.diff(x), x[1]-x[0]) or not np.allclose(-np.diff(y), x[1]-x[0])):
            raise ValueError("Native convolution requires a square uniform grid with descending y.")
        self.operator = NativeOperator(obs)
        self.fit = np.array(SETTINGS["fit_rows"])
        self.groups = [self.fit, *map(np.array, SETTINGS["confirmation_rows"]), np.arange(32)]
        floor = SETTINGS["norm_floor"] * max(1., np.linalg.norm(self.measured))
        self.norms = [max(floor, np.linalg.norm(self.measured[rows])) for rows in self.groups]
        self.work = Counter(dict.fromkeys(_COUNTS, 0))

    def replay(self, image):
        op = self.operator
        before = len(op.iterations)
        self.work["forward_solves"] += 1
        try:
            total, field = op.predict(image - 1.)
        finally:
            self.work["forward_gmres_iterations"] += sum(op.iterations[before:])
        residual = field[:, 0] - self.measured
        errors = [float(np.linalg.norm(residual[rows]) / scale) for rows, scale in zip(self.groups, self.norms)]
        if not np.isfinite(errors).all():
            raise FloatingPointError("Nonfinite native replay.")
        return Replay(image, total[:, 0], field[:, 0],
                      dict(fit=errors[0], confirmation=errors[1:3], all=errors[3]))

    def derivative(self, base, direction):
        """Differentiate the full field solve, including scattering of the incremental field."""
        op = self.operator
        chi = base.image.ravel() - 1.
        direction = np.asarray(direction)
        if direction.shape != base.image.shape or np.iscomplexobj(direction) or not np.isfinite(direction).all():
            raise ValueError("Expected a finite real image direction on the replay grid.")
        source = direction.ravel() * base.total
        system = LinearOperator((chi.size, chi.size), dtype=complex,
                                matvec=lambda v: v - op.domain(chi * v))
        self.work["tangent_solves"] += 1

        def count(_):
            self.work["tangent_gmres_iterations"] += 1

        du, info = gmres(system, op.domain(source), rtol=SETTINGS["gmres_rtol"],
                         atol=SETTINGS["gmres_atol"], restart=SETTINGS["gmres_restart"],
                         maxiter=SETTINGS["gmres_maxiter"], callback=count, callback_type="pr_norm")
        if info or not np.isfinite(du).all():
            raise RuntimeError(f"Native TX0 tangent GMRES failed with info={info}.")
        column = op.GS @ (source + chi * du)
        if not np.isfinite(column).all():
            raise FloatingPointError("Nonfinite native TX0 tangent.")
        return column

    def training_vector(self, v):
        v = v[self.fit] / self.norms[0]
        return np.concatenate((v.real, v.imag), axis=0)


def _map(value, shape, limits, name):
    a = np.asarray(value)
    # The April release writes float32, including its float32 representation of 1.6.
    if a.shape != shape or a.dtype.kind not in "fiu" or not np.isfinite(a).all():
        raise ValueError(f"Expected a finite real {name} image on the native grid.")
    low, high = limits
    if a.min() < low or a.max() > np.asarray(high, dtype=np.result_type(a, np.float32)):
        raise ValueError(f"{name} image lies outside its declared interval.")
    return np.asarray(a, dtype=float)


def _partition(arm, april, bem, scene_record, op):
    count = 1 if scene_record is None else 1 + len(scene_record["interfaces"])
    if not 1 <= count <= SETTINGS["max_regions"]:
        raise ValueError("Expected at most three BEM interfaces.")
    if scene_record is None and np.any(bem != 1.):
        raise ValueError("A nonbackground regional BEM image requires its scene record.")
    if arm == "regional_april":
        n = april.size
        cut_indices = (np.arange(1, count) * n + count - 1) // count - 1
        cuts = np.sort(april, axis=None)[cut_indices]
        labels = np.searchsorted(cuts, april, side="left")
        return labels, [f"april_bin_{i}" for i in range(count)], cuts.tolist()
    if scene_record is None:
        return np.zeros(bem.shape, dtype=int), ["exterior"], []
    scene = RegionScene.from_record(scene_record)
    names = [scene.exterior, *(i.inside for i in scene.interfaces)]
    # Encode distinct regions, including nested or equal-permittivity neighbours.
    tags = replace(scene, regions={name: name for name in names},
                   materials={name: i + 1. for i, name in enumerate(names)})
    labels = rasterize_scene(tags, op.x, op.y, 1.).astype(int) - 1
    values = np.array([scene.materials[scene.regions[name]] for name in names])
    if not np.array_equal(values[labels], bem):
        raise ValueError("BEM scene materials and native raster disagree.")
    return labels, names, []


def _decreases(new, old):
    return old - new > SETTINGS["decrease_tolerance"] * max(1., old)


def _weight_step(native, state, difference, labels, weights, row):
    columns = [native.derivative(state, np.where(labels == i, difference, 0.)) for i in range(len(weights))]
    jac = native.training_vector(np.column_stack(columns))
    residual = native.training_vector(state.field - native.measured)
    s = np.linalg.svd(jac, compute_uv=False)
    row["singular_values"] = s.tolist()
    if s[-1] <= max(SETTINGS["rank_absolute"], SETTINGS["rank_relative"] * s[0]):
        return None, "insufficient_rank"
    damping = SETTINGS["damping_relative"] * s[0]**2
    augmented = np.vstack((jac, np.sqrt(damping) * np.eye(len(weights))))
    rhs = np.r_[-residual, np.zeros(len(weights))]
    solution = lsq_linear(augmented, rhs, bounds=(-weights, 1. - weights), method="bvls",
                          tol=SETTINGS["bvls_tol"], max_iter=SETTINGS["bvls_maxiter"])
    if not solution.success or not np.isfinite(solution.x).all():
        raise RuntimeError("Bounded weight solve failed.")
    if np.max(np.abs(solution.x)) <= SETTINGS["step_tolerance"]:
        return None, "small_step"
    return solution.x, None


def _fit(native, start, april, bem, labels, weights, history):
    """Separate training backtracking from one conditional confirmation per proposed move."""
    state = start
    difference = bem - april
    try:
        for _ in range(SETTINGS["max_steps"]):
            row = dict(trials=[])
            history.append(row)
            step, reason = _weight_step(native, state, difference, labels, weights, row)
            if reason:
                return state, weights, reason
            for length in SETTINGS["fractions"]:
                proposed = np.clip(weights + length * step, 0., 1.)
                trial = dict(length=length, weights=proposed.tolist(), accepted=False)
                row["trials"].append(trial)
                candidate = native.replay(april + proposed[labels] * difference)
                trial["errors"] = candidate.errors
                if not _decreases(candidate.errors["fit"], state.errors["fit"]):
                    continue
                if not all(_decreases(a, b) for a, b in zip(candidate.errors["confirmation"],
                                                            state.errors["confirmation"])):
                    return state, weights, "failed_confirmation"
                trial["accepted"] = True
                state, weights = candidate, proposed
                break
            else:
                return state, weights, "no_training_decrease"
    except _SOLVE_ERRORS as exc:
        row["error"] = str(exc)
        return state, weights, "numerical_failure"
    return state, weights, "step_limit"


def _select(native, april, bem):
    replays, details = {}, {}
    for name, image in (("april_clipped", april), ("bem", bem)):
        try:
            replays[name] = native.replay(image)
            details[name] = dict(errors=replays[name].errors)
        except _SOLVE_ERRORS as exc:
            details[name] = dict(error=str(exc))
    chosen = min(replays, key=lambda key: replays[key].errors["all"], default="april_clipped")
    state = replays.get(chosen)
    return (bem if chosen == "bem" else april), dict(
        chosen=chosen, weights=[float(chosen == "bem")], row_errors=state.errors if state else None,
        endpoints=details, stop_reason="lower_replay_or_tie" if len(replays) == 2 else "replay_failure",
        fallback=chosen if len(replays) < 2 else None)


def _fallback(stage, predecessor, at_start, stop):
    if at_start:
        return predecessor
    if stop in ("insufficient_rank", "failed_confirmation", "no_training_decrease", "numerical_failure"):
        return stage + "_last_accepted"
    return None


def _correct(obs, april, bem, arms, scene_record):
    needed = {phase for arm in arms for phase in _PHASES[arm]}
    shape = (len(obs["grid_y_m"]), len(obs["grid_x_m"]))
    native = None
    times, work, images, details = {}, {}, {}, {}

    @contextmanager
    def phase(name):
        before = native.work.copy() if native else Counter()
        started = perf_counter()
        yield
        times[name] = perf_counter() - started
        work[name] = native.work - before if native else Counter()

    if "april" in needed:
        with phase("april"):
            images["april"] = _map(april, shape, SETTINGS["released_april_interval"], "April")
    if "april_clipped" in needed:
        with phase("april_clipped"):
            april = np.clip(images["april"], *SETTINGS["interval"])
            images["april_clipped"] = april
    if "bem" in needed:
        with phase("bem"):
            bem = _map(bem, shape, SETTINGS["interval"], "BEM")
            images["bem"] = bem
    if "fixed" in needed:
        with phase("fixed"):
            images["fixed"] = april + SETTINGS["fixed_weight"] * (bem - april)
            details["fixed"] = dict(weights=[SETTINGS["fixed_weight"]])
    if "operator" in needed:
        with phase("operator"):
            native = NativeTX0(obs)
    if "selector" in needed:
        with phase("selector"):
            images["selector"], details["selector"] = _select(native, april, bem)
    if "scalar" in needed:
        with phase("scalar"):
            trace = []
            weights = np.array([SETTINGS["fixed_weight"]])
            scalar = None
            try:
                half = native.replay(images["fixed"])
                scalar, weights, stop = _fit(native, half, april, bem, np.zeros(shape, int), weights, trace)
            except _SOLVE_ERRORS as exc:
                stop = "initial_replay_failure"
                trace.append(dict(error=str(exc)))
            images["scalar"] = images["fixed"] if scalar is None else scalar.image
            details["scalar"] = dict(
                weights=weights.tolist(), stop_reason=stop, iterations=trace,
                initial_errors=half.errors if scalar is not None else None,
                row_errors=scalar.errors if scalar is not None else None,
                fallback=_fallback("scalar", "fixed", scalar is None or scalar is half, stop))
    for arm in ("regional", "regional_april"):
        if arm not in needed:
            continue
        with phase(arm):
            labels, names, cuts = _partition(arm, april, bem, scene_record, native.operator)
            regional_weights = np.full(len(names), weights[0])
            trace = []
            state = scalar
            if scalar is None:
                stop = "initial_replay_failure"
            elif len(names) == 1:
                stop = "one_region"
            else:
                state, regional_weights, stop = _fit(native, scalar, april, bem, labels, regional_weights, trace)
            images[arm] = images["scalar"] if state is None else state.image
            details[arm] = dict(weights=regional_weights.tolist(), regions=names, april_thresholds=cuts,
                               region_pixels=np.bincount(labels.ravel(), minlength=len(names)).tolist(),
                               scalar=details["scalar"], iterations=trace, stop_reason=stop,
                               row_errors=state.errors if state is not None else None,
                               fallback=_fallback(arm, "scalar", state is scalar, stop))
    output = {}
    for arm in arms:
        phases = _PHASES[arm]
        counts = {key: sum(work[name][key] for name in phases) for key in _COUNTS}
        receipt = dict(arm=arm, work=counts, wall_seconds=sum(times[name] for name in phases),
                       phase_seconds={name: times[name] for name in phases},
                       stop_reason="direct_image", fallback=None, weights=[], row_errors=None)
        receipt.update(details.get(arm, {}))
        output[arm] = images[arm], receipt
    return output


def correct_prior(obs, april, bem, arm, *, scene_record=None):
    """Compute just this arm and its dependencies. An unused constituent may be None."""
    if arm not in ARMS:
        raise ValueError(f"Unknown correction arm {arm!r}.")
    return _correct(obs, april, bem, (arm,), scene_record)[arm]


def correct_suite(obs, april, bem, *, scene_record=None):
    """Compute all arms, sharing the operator and scalar fit. Each receipt charges its dependencies."""
    return _correct(obs, april, bem, ARMS, scene_record)
