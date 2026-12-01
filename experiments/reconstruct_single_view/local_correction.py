"""Activity 10. Choose one native-grid contrast footprint using the 24 TX0 fit rows."""
from collections import Counter
from time import perf_counter

import numpy as np
from scipy.signal import fftconvolve
from scipy.sparse.linalg import LinearOperator, gmres

from . import prior_correction as prior


ARMS = ("local_projected", "local_raw", "april_local", "april_gain_local")
SETTINGS = dict(
    radius_m=.12, interval=[1., 1.5], fractions=[1., .5, .25], max_local_updates=1,
    ranking="bounded_linear_squared_residual_reduction", centres="all_native_pixels",
    direction_order="positive_then_negative_row_major", shape="radial_tent_times_signed_headroom",
    nuisance="real_stacked_training_J_bem_minus_clipped_april", column_floor=1e-9,
    gain_score_floor=1e-12, gain_bounds=[.5, 1.5], gain_start=1., gain_rounds=3, gain_tangents=3,
    gain_damping=1e-3, gain_step_tol=1e-6, gain_kink="feasible_shrink_first_then_growth",
    fit_rows=list(prior.SETTINGS["fit_rows"]), confirmation_rows=prior.SETTINGS["confirmation_rows"],
    decrease_tolerance=prior.SETTINGS["decrease_tolerance"], norm_floor=prior.SETTINGS["norm_floor"],
    gmres_rtol=1e-9, gmres_atol=0., gmres_restart=40, gmres_maxiter=10,
)
_COUNTS = (*prior._COUNTS, "adjoint_solves", "adjoint_gmres_iterations",
           "local_trial_replays", "gain_trial_replays")
_FAILURES = (RuntimeError, FloatingPointError, np.linalg.LinAlgError)


def adjoint_rows(native, base):
    """Complex field derivative rows with respect to real [y,x] pixel contrast."""
    op = native.operator
    chi = base.image.ravel() - 1.
    # Incremental current solves (I - diag(chi) D) dq = total * dchi.
    # D is complex symmetric; its Hermitian transpose conjugates input and output.
    system = LinearOperator((chi.size, chi.size), dtype=complex,
                            matvec=lambda v: v - np.conj(op.domain(np.conj(chi * v))))
    rows = np.empty((len(native.fit), chi.size), dtype=complex)

    def count(_):
        native.work["adjoint_gmres_iterations"] += 1

    for i, receiver in enumerate(native.fit):
        native.work["adjoint_solves"] += 1
        adjoint, info = gmres(system, op.GS[receiver].conj(), rtol=SETTINGS["gmres_rtol"],
                              atol=SETTINGS["gmres_atol"], restart=SETTINGS["gmres_restart"],
                              maxiter=SETTINGS["gmres_maxiter"], callback=count, callback_type="pr_norm")
        if info or not np.isfinite(adjoint).all():
            raise RuntimeError(f"Native TX0 receiver {receiver} adjoint failed with info={info}.")
        rows[i] = adjoint.conj() * base.total
    return rows


def _tent(distance):
    return np.maximum(0., 1. - distance / SETTINGS["radius_m"])


def _headroom(image, sign):
    limit = SETTINGS["interval"][1 if sign == 1 else 0]
    return limit - image


def _footprint(op, image, row, column, sign):
    distances = np.hypot(op.x - op.x[row, column], op.y - op.y[row, column])
    return _tent(distances) * _headroom(image, sign)


def _convolved_columns(rows, image, spacing):
    """Columns for all centres; zero padding crops edge footprints at the image boundary."""
    width = min(image.shape[0] - 1, int(np.ceil(SETTINGS["radius_m"] / spacing)))
    offsets = np.arange(-width, width+1) * spacing
    kernel = _tent(np.hypot(offsets[:, None], offsets[None, :]))
    sources = rows.reshape(-1, *image.shape)
    columns = []
    for sign in (1, -1):
        values = fftconvolve(sources * _headroom(image, sign), kernel[None], mode="same", axes=(-2, -1))
        columns.append(values.reshape(len(rows), -1))
    return np.concatenate(columns, axis=1)


def _stack(a, scale):
    return np.concatenate((a.real, a.imag), axis=0) / scale


def _bounded_scores(residual, columns):
    norm2 = np.einsum("ij,ij->j", columns, columns)
    dot = residual @ columns
    amplitude = np.divide(dot, norm2, out=np.zeros_like(dot), where=norm2 > SETTINGS["column_floor"]**2)
    np.clip(amplitude, 0., 1., out=amplitude)
    return amplitude, amplitude * (2 * dot - amplitude * norm2)


def _rank(residual, columns, nuisance=None):
    """The nuisance direction and all model amplitudes are real coordinates."""
    if nuisance is not None and np.linalg.norm(nuisance) > SETTINGS["column_floor"]:
        unit = nuisance / np.linalg.norm(nuisance)
        residual = residual - unit * (unit @ residual)
        columns = columns - unit[:, None] * (unit @ columns)
    amplitudes, gains = _bounded_scores(residual, columns)
    if not np.isfinite(gains).all():
        raise FloatingPointError("Nonfinite local opportunity map.")
    threshold = SETTINGS["gain_score_floor"] * max(1., residual @ residual)
    idx = int(np.argmax(gains))
    return idx, float(amplitudes[idx]), float(gains[idx]), int(np.count_nonzero(gains > threshold))


def _fractions(image, base, april, bem):
    result = dict(physical_off_chord_fraction=None, outside_pixel_interval_fraction=None)
    delta = (image - base).ravel()
    length = np.linalg.norm(delta)
    if bem is None or length == 0:
        return result
    chord = (bem - april).ravel()
    chord_length = np.linalg.norm(chord)
    normal = delta
    if chord_length > 0:
        unit = chord / chord_length
        normal = delta - unit * (unit @ delta)
    result["physical_off_chord_fraction"] = float(np.linalg.norm(normal) / length)
    outside = image - np.clip(image, np.minimum(april, bem), np.maximum(april, bem))
    result["outside_pixel_interval_fraction"] = float(np.linalg.norm(outside) / length)
    return result


def _opportunities(native, base, april, bem):
    op = native.operator
    rows = adjoint_rows(native, base)
    columns = _stack(_convolved_columns(rows, base.image, op.x[0, 1]-op.x[0, 0]), native.norms[0])
    residual = native.training_vector(native.measured - base.field)
    nuisance = None if bem is None else _stack(rows @ (bem-april).ravel(), native.norms[0])
    result = dict(centres=base.image.size, signed_directions=columns.shape[1],
                  nuisance_norm=None if nuisance is None else float(np.linalg.norm(nuisance)),
                  projection_active=bool(nuisance is not None and np.linalg.norm(nuisance) > SETTINGS["column_floor"]))
    methods = [("raw", None)] if bem is None else [("raw", None), ("projected", nuisance)]
    choices = []
    for name, project in methods:
        idx, amplitude, score, eligible = _rank(residual, columns, project)
        pixel = idx % base.image.size
        row, col = map(int, np.unravel_index(pixel, base.image.shape))
        sign = 1 if idx < base.image.size else -1
        full, gain = _bounded_scores(residual, columns[:, idx:idx+1])
        direction = _footprint(op, base.image, row, col, sign)
        proposed = np.clip(base.image + full[0]*direction, *SETTINGS["interval"])
        result[name] = dict(row=row, column=col, centre_m=[float(op.x[row, col]), float(op.y[row, col])],
                            sign=sign, eligible_directions=eligible, ranking_amplitude=amplitude,
                            ranking_gain=score, full_amplitude=float(full[0]), full_gain=float(gain[0]),
                            **_fractions(proposed, base.image, april, bem))
        choices.append((idx, bool(eligible)))
    result["same_choice"] = (choices[0][0] == choices[1][0]
                             if len(choices) == 2 and all(valid for _, valid in choices) else None)
    return result


def _attempts(native, base, make_image, start_param, increment, param_name, counter, trials):
    """Use training backtracking, then check confirmation once at the first training decrease."""
    for fraction in SETTINGS["fractions"]:
        value = float(start_param + fraction * increment)
        trial = dict(fraction=fraction, accepted=False, **{param_name: value})
        trials.append(trial)
        native.work[counter] += 1
        try:
            candidate = native.replay(make_image(value))
        except _FAILURES as exc:
            trial["error"] = str(exc)
            return base, start_param, "numerical_failure"
        trial["errors"] = candidate.errors
        if not prior._decreases(candidate.errors["fit"], base.errors["fit"]):
            trial["reason"] = "no_training_decrease"
            continue
        confirmed = all(prior._decreases(new, old) for new, old in
                        zip(candidate.errors["confirmation"], base.errors["confirmation"]))
        if not confirmed:
            trial["reason"] = "failed_confirmation"
            return base, start_param, "failed_confirmation"
        trial.update(accepted=True, reason="confirmed")
        return candidate, value, "accepted"
    return base, start_param, "no_training_decrease"


def _gain_image(contrast, gain):
    return 1. + np.minimum(.5, gain * contrast)


def _gain_sides(contrast, gain):
    lo, hi = SETTINGS["gain_bounds"]
    scaled = gain * contrast
    left = np.where(scaled <= .5, contrast, 0.)
    if not np.any(scaled == .5):
        return [("both", left, lo-gain, hi-gain)]
    sides = []
    if lo < gain:
        sides.append(("shrink", left, lo-gain, 0.))
    if gain < hi:
        sides.append(("grow", np.where(scaled < .5, contrast, 0.), 0., hi-gain))
    return sides


def _gain_step(native, state, contrast, gain, remaining, log):
    residual = native.training_vector(native.measured - state.field)
    reason = "insufficient_rank"
    for side, direction, low, high in _gain_sides(contrast, gain):
        if len(log) >= remaining:
            return 0., "tangent_limit"
        item = dict(side=side)
        log.append(item)
        column = native.training_vector(native.derivative(state, direction))
        norm = float(np.linalg.norm(column))
        item["column_norm"] = norm
        if norm > SETTINGS["column_floor"]:
            step = float(np.clip((column @ residual) / ((1.+SETTINGS["gain_damping"])*norm**2), low, high))
            item["step"] = step
            if abs(step) > SETTINGS["gain_step_tol"]:
                return step, None
            reason = "small_step"
    return 0., reason


def _global_gain(native, initial):
    gain = SETTINGS["gain_start"]
    state = initial
    contrast = initial.image - 1.
    info = dict(start_gain=gain, initial_errors=initial.errors, iterations=[])
    remaining = SETTINGS["gain_tangents"]
    stop = "step_limit"
    for _ in range(SETTINGS["gain_rounds"]):
        if not remaining:
            stop = "tangent_limit"
            break
        iteration = dict(base_gain=gain, tangents=[], trials=[])
        info["iterations"].append(iteration)
        try:
            step, reason = _gain_step(native, state, contrast, gain, remaining, iteration["tangents"])
        except _FAILURES as exc:
            iteration["error"] = str(exc)
            stop = "numerical_failure"
            break
        remaining -= len(iteration["tangents"])
        if reason:
            stop = reason
            break
        state, gain, reason = _attempts(native, state, lambda g: _gain_image(contrast, g), gain, step,
                                        "gain", "gain_trial_replays", iteration["trials"])
        if reason != "accepted":
            stop = reason
            break
    info.update(gain=gain, stop_reason=stop, row_errors=state.errors)
    return state, info


def _local(native, base, original, error, opportunities, method, april, bem):
    selected = None if opportunities is None else opportunities.get(method)
    trials = []
    state = base
    accepted = 0.
    if error:
        stop = "numerical_failure"
    elif selected["eligible_directions"] == 0:
        stop = "no_predicted_gain"
        selected = None
    elif selected["full_amplitude"] == 0.:
        stop = "zero_full_amplitude"
    else:
        direction = _footprint(native.operator, original, selected["row"], selected["column"], selected["sign"])
        state, accepted, stop = _attempts(
            native, base, lambda a: np.clip(original + a*direction, *SETTINGS["interval"]),
            0., selected["full_amplitude"], "amplitude", "local_trial_replays", trials)
    image = original if state is None else state.image
    errors = state.errors if state is not None else None
    verification = dict(initial_errors=base.errors if base is not None else None, row_errors=errors,
                        accepted_amplitude=accepted, **_fractions(image, original, april, bem))
    return image, dict(stop_reason=stop, accepted=stop == "accepted", error=error, trials=trials,
                       row_errors=errors, verification=verification, opportunities=opportunities, selected=selected)


def _run(obs, april, bem, scalar, arms, scalar_receipt):
    start = perf_counter()
    native = prior.NativeTX0(obs)
    shape = native.operator.elements
    april = prior._map(april, shape, SETTINGS["interval"], "clipped April")
    times = dict(geometry_and_april=perf_counter()-start)
    costs = dict(geometry_and_april=Counter())
    output = {}

    def timed(name, fn, *args):
        before = native.work.copy()
        start = perf_counter()
        try:
            return fn(*args)
        finally:
            times[name] = perf_counter()-start
            costs[name] = native.work-before

    def replay(name, image):
        try:
            return timed(name, native.replay, image), None
        except _FAILURES as exc:
            return None, str(exc)

    def group(image, base, error, endpoints_bem, group_arms, phases, gain=None):
        name = "scalar_ranking" if endpoints_bem is not None else group_arms[0] + "_ranking"
        opportunities = None
        if base is not None:
            phases = [*phases, name]
            try:
                opportunities = timed(name, _opportunities, native, base, april, endpoints_bem)
            except _FAILURES as exc:
                error = str(exc)
        for arm in group_arms:
            rank = "projected" if arm == "local_projected" else "raw"
            final, receipt = timed(arm, _local, native, base, image, error, opportunities, rank, april, endpoints_bem)
            charged = [*phases, arm]
            work = {k: sum(costs[p][k] for p in charged) for k in _COUNTS}
            wall = sum(times[p] for p in charged)
            inherited = scalar_receipt if endpoints_bem is not None else None
            total_work = dict(work) if inherited is not None or endpoints_bem is None else None
            if inherited is not None:
                for k, count in inherited["work"].items():
                    total_work[k] = total_work.get(k, 0) + count
            start_image = "scalar" if endpoints_bem is not None else "april_clipped"
            if gain is not None:
                gain_work = {k: costs["april_base"][k] + costs.get("global_gain", Counter())[k] for k in _COUNTS}
                gain = dict(gain, work=gain_work)
                start_image = "april_gain"
            receipt.update(arm=arm, gain=gain, work=work, wall_seconds=wall,
                           local_base=start_image, fallback=None if receipt["accepted"] else start_image,
                           local_base_replay_reused=bool(gain is not None and base is not None),
                           local_work={k: work[k] - (gain["work"][k] if gain else 0) for k in _COUNTS},
                           phase_seconds={p: times[p] for p in charged},
                           phase_work={p: {k: costs[p][k] for k in _COUNTS} for p in charged},
                           inherited_scalar_correction=None if inherited is None else
                               dict(work=inherited["work"], wall_seconds=inherited["wall_seconds"]),
                           total_correction_work=total_work, total_correction_wall_seconds=None if total_work is None
                               else wall + (inherited["wall_seconds"] if inherited is not None else 0.))
            output[arm] = final, receipt

    scalar_arms = [a for a in arms if a in ("local_raw", "local_projected")]
    if scalar_arms:
        bem = timed("bem_input", prior._map, bem, shape, SETTINGS["interval"], "BEM")
        scalar = timed("scalar_input", prior._map, scalar, shape, SETTINGS["interval"], "scalar")
        state, error = replay("scalar_base", scalar)
        group(scalar, state, error, bem, scalar_arms, ["geometry_and_april", "bem_input", "scalar_input", "scalar_base"])
    if "april_local" in arms or "april_gain_local" in arms:
        state, error = replay("april_base", april)
        phases = ["geometry_and_april", "april_base"]
        if "april_local" in arms:
            group(april, state, error, None, ["april_local"], phases)
        if "april_gain_local" in arms:
            gain = dict(start_gain=1., gain=1., iterations=[], stop_reason="initial_replay_failure")
            if state is not None:
                state, gain = timed("global_gain", _global_gain, native, state)
                phases = [*phases, "global_gain"]
            group(april if state is None else state.image, state, error, None, ["april_gain_local"], phases, gain)
    return output


def correct_local(obs, april, bem, scalar, arm, *, scalar_receipt=None):
    """One arm. Work and time are incremental; the wrapper adds the frozen predictor totals."""
    if arm not in ARMS:
        raise ValueError(f"Unknown local correction arm {arm!r}.")
    return _run(obs, april, bem, scalar, [arm], scalar_receipt)[arm]


def correct_local_suite(obs, april, bem, scalar, *, scalar_receipt=None):
    """Reuse the scalar ranking map and the April replay, charging equivalent direct-arm work."""
    return _run(obs, april, bem, scalar, ARMS, scalar_receipt)
