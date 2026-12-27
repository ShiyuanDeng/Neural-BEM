"""Truth joins a completed fit here only. No inverse solves or derivative evaluations."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import chi2, norm

from experiments.quantify_shape_uncertainty import family as F, local, pools, spread
from experiments.tell_missed_from_ambiguous import line_scene as scene
from . import design as D

LEVELS = (50, 80, 90, 95, 99)
SCALAR = {level: (1.96 if level == 95 else float(norm.ppf(.5+level/200))) for level in LEVELS}
JOINT = {level: float(chi2.ppf(level/100, F.size(F.A))) for level in LEVELS}
N = 4096
TAU = 2*np.pi


def project(truth, fitted, deviations):
    """Sampled normal graph over the fitted outline, invariant to the truth's starting phase.

    The nearest of 4096 fitted samples initializes Newton refinement of orthogonality.
    Reject non-minimal projections, poor solves, folds, or missing/double windings.
    A successful sampled projection is not proof between nodes.
    """
    target = truth.points(N)
    xyz = lambda z: np.column_stack((z.real, z.imag))
    distance, index = cKDTree(xyz(fitted.points(N))).query(xyz(target))
    angle = index*TAU/N
    k = F.STORED
    c = fitted.coefficients
    for step in range(7):
        basis = np.exp(1j*np.outer(angle, k))
        difference = basis@c-target
        tangent = basis@(1j*k*c)
        curvature = basis@(-k*k*c)
        grad = (difference.conj()*tangent).real
        hess = np.abs(tangent)**2+(difference.conj()*curvature).real
        if step < 6:
            if not np.all(hess > 0):
                return {"problem": "nonpositive projection curvature"}
            angle -= grad/hess
    if (not np.all(hess > 0) or not np.all(np.abs(grad) <= 1e-10*np.abs(tangent))
            or not np.all(np.abs(difference) <= distance+1e-10)):
        return {"problem": "unresolved projection"}
    increments = np.angle(np.exp(1j*(np.roll(angle, -1)-angle)))
    if increments.min() < -1e-7 or abs(increments.sum()-TAU) > 1e-6:
        return {"problem": "not a single ordered circuit"}
    width = np.interp(angle, np.arange(len(deviations))*TAU/len(deviations), deviations, period=TAU)
    if not np.all(width > 0):
        return {"problem": "zero width"}
    ratio = np.abs(difference)/width
    return dict(problem=None, maximum=float(ratio.max()), coarse=float(ratio[::N//F.NODES].max()))


def score(cell, row):
    """Continuous scores let the report show every predeclared level and denominator."""
    result = {k: row[k] for k in ("cell", "arm", "draw", "minimum", "candidate", "trusted", "status")}
    if not row["minimum"]:
        return result
    check = row["local"]
    q = np.array(check["q"])
    H = np.array(check["H"])
    fitted, truth = F.state(q, F.A), scene.State.from_record(cell["truth"])
    C = local.covariance(H)
    g = F.log_area_gradient(q, F.A)
    for name, estimate, target, sd in (
            ("area", fitted.area, truth.area, np.sqrt(g@C@g)),
            ("permittivity", fitted.permittivity, truth.permittivity, np.sqrt(C[-1, -1]))):
        error = np.log(estimate/target)
        result[name] = dict(error=error, sd=sd, z=error/sd)
    deviation, rows = spread.standard_rows(q, H, F.A)
    result["band"] = dict(project(truth, fitted, deviation), multiplier=spread.multiplier(rows),
                          mean_sd=deviation.mean(), max_sd=deviation.max())
    if cell["model"] == "exact":
        case = D.noisy_case(cell, row["draw"])
        delta = q-F.numbers(truth, F.A)
        for res, suffix in (("fit", ""), ("fine", "_fine")):
            at_truth = np.sum(np.abs(D.unpack(cell["predictions"][res])-case.data)**2)/case.eta**2
            rise = at_truth-check["S"+suffix]
            result[res] = dict(ellipsoid=delta@check["H"+suffix]@delta,
                               S_truth=at_truth, rise=rise, valid=rise >= -1e-6)
    return result


def pair(local_row, search_row):
    if (local_row["cell"], local_row["draw"], local_row["arm"], search_row["arm"]) != (
            search_row["cell"], search_row["draw"], "local", "search"):
        raise ValueError("Wrong pair")
    if not (local_row["minimum"] and search_row["minimum"]):
        return None
    a, b = local_row["local"], search_row["local"]
    delta = np.array(b["q"])-a["q"]
    d = float(np.sqrt(max(delta@a["H"]@delta, 0.)))
    return dict(distance=d, same=d <= pools.SAME, gap=b["S"]-a["S"], gap_fine=b["S_fine"]-a["S_fine"])
