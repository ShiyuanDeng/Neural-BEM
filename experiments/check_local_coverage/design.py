"""Activity 03. Fixed synthetic cases, no E2 file access, and a truth-free search input."""
from dataclasses import asdict
from pathlib import Path

import numpy as np

from experiments.quantify_shape_uncertainty import family as F, refit as R
from experiments.tell_missed_from_ambiguous import label, line_data, line_fit, line_scene as scene

OUT = Path("results/shape_uncertainty/2026-12-27_check_local_coverage")
DOC = Path("docs/iterations/quantify_shape_uncertainty/03_check_local_coverage")
LAYOUTS = ("few", "middle", "many")
MODELS = ("exact", "omitted")
ARMS = ("local", "search")
DRAWS, CPU_SECONDS = 100, 120
SEED = (20261227, 3)
# Centre in m, radius, permittivity, c_-1/r, c_-2/r, extra c_2/r.
OBJECTS = (
    (0.120j, .030, 6.5, .05+.025j, -.03+.02j, .10),
    (.045+.100j, .027, 10., .18-.12j, .05+.06j, .06+.08j),
    (-.075+.146j, .037, 14., -.23+.15j, -.08-.06j, -.08+.06j),
)


def shapes(index, model):
    """Full truth and the starting coordinates shared by the two oracle arms."""
    if model not in MODELS:
        raise ValueError(model)
    centre, radius, eps, a, b, extra = OBJECTS[index]
    q = np.array([centre.real, centre.imag, radius, *(radius*v for v in
                  (a.real, a.imag, b.real, b.imag)), np.log(eps)])
    truth = F.state(q, F.A) if model == "exact" else F.state(
        np.r_[q[:-1], radius*extra.real, radius*extra.imag, q[-1]], F.C)
    if scene.state_problem(truth) or F.problem(q, F.A):
        raise ValueError(f"Invalid fixed object {index} {model}")
    return truth, q


def pack(z):
    return dict(real=z.real.tolist(), imag=z.imag.tolist())


def unpack(z):
    return np.array(z["real"]) + 1j*np.array(z["imag"])


def name(index, layout, model):
    return f"{index}_{layout}_{model}"


def work(count, ntraces, failed=0):
    return dict(R.NO_WORK, factorisations=count, forward_right_hand_sides=count*ntraces,
                failed_solves=failed)


def prepare(index, layout, model):
    """No fit. Save independent clean data and both modal predictions to score S at truth."""
    truth, q = shapes(index, model)
    traces = scene.LAYOUTS[layout]
    clean, doubling = line_data.clean_fields(truth, traces)
    eta = float(line_data.NOISE_FRACTION*np.sqrt(np.mean(np.abs(clean)**2)/2))
    if not eta > 0:
        raise ValueError("Degenerate noise scale")
    predictions, mismatch, costs = {}, {}, {}
    costs["nodal"] = work(len(line_data.NODES)*len(scene.FREQUENCIES_HZ), len(traces))
    for resolution in ("fit", "fine"):
        solved = []
        field = line_fit.predict(truth, traces, label.SETTINGS, fine=resolution == "fine", solved=solved)
        predictions[resolution] = pack(field)
        mismatch[resolution] = float(np.linalg.norm(field-clean)/eta)
        costs[resolution] = work(len(solved), len(traces))
    return dict(index=index, layout=layout, model=model, traces=traces, truth=truth.record(),
                start=q.tolist(), clean=pack(clean), eta=eta, nodal_difference=doubling,
                predictions=predictions, mismatch=mismatch, costs=costs)


def noisy_case(cell, draw):
    """The only object passed into a search. 'seed' identifies a replicate, never a file."""
    if not 0 <= draw < DRAWS:
        raise ValueError(draw)
    layout = cell["layout"]
    clean = unpack(cell["clean"])
    rng = np.random.default_rng([*SEED, cell["index"], LAYOUTS.index(layout), draw])
    noise = rng.standard_normal((*clean.shape, 2))
    data = clean + cell["eta"]*(noise[..., 0]+1j*noise[..., 1])
    return R.Case(draw, layout, scene.LAYOUTS[layout], data, cell["eta"])


def definition():
    return dict(seed=SEED, draws=DRAWS, cpu_seconds=CPU_SECONDS, layouts=LAYOUTS,
                models=MODELS, arms=ARMS, settings=asdict(label.SETTINGS),
                objects=[{m: shapes(i, m)[0].record() for m in MODELS} for i in range(len(OBJECTS))])
