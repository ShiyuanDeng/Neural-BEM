"""Paired fixed truths, common starts and noisy observations for A and C."""
from pathlib import Path

import numpy as np

from experiments.check_local_coverage import design as prior
from experiments.quantify_shape_uncertainty import family as F, refit
from experiments.tell_missed_from_ambiguous import label, line_data, line_fit, line_scene as scene

OUT = Path("results/shape_uncertainty/2026-12-27_check_a_wider_shape_family")
DOC = Path("docs/iterations/quantify_shape_uncertainty/08_check_a_wider_shape_family")
REUSED = ("1_many_exact", "1_many_omitted", "2_middle_omitted", "2_many_omitted")
FRESH = ("base", "plus2", "minus4")
DRAWS = 100
CPU_LIMIT = 120.
SEED = (20261227, 8)


def fixed_shape(name):
    """The oracle start omits any extra coefficient in the simulated outline."""
    if name not in FRESH:
        raise ValueError(name)
    radius = .032
    q = np.array([-.028, .128, radius, -.12*radius, -.18*radius, .04*radius, -.06*radius,
                  np.log(11.5)])
    coeffs = np.pad(F.state(q, F.A).coefficients, 1)
    if name == "plus2":
        coeffs[6] = radius*(-.06+.08j)
    if name == "minus4":
        coeffs[0] = radius*(.048+.064j)
    truth = scene.State(coeffs, np.exp(q[-1]))
    if scene.state_problem(truth) or F.problem(q, F.A):
        raise ValueError(f"Invalid fixed geometry {name}")
    return truth, q


def initial(start, family):
    """In C free the additional coefficient at zero, keeping the same start."""
    q = np.asarray(start, float)
    if q.shape != (8,) or family not in (F.A, F.C):
        raise ValueError("Expected A starting coordinates and either A or C")
    return q.copy() if family == F.A else np.insert(q, 7, [0., 0.])


def generate(name):
    truth, q = fixed_shape(name)
    traces = scene.LAYOUTS["many"]
    clean, difference = line_data.clean_fields(truth, traces)
    eta = float(line_data.NOISE_FRACTION*np.sqrt(np.mean(np.abs(clean)**2)/2))
    if not eta > 0:
        raise ValueError("Degenerate field")
    predictions, mismatch = {}, {}
    work = {"nodal": prior.work(len(line_data.NODES)*len(scene.FREQUENCIES_HZ), len(traces))}
    for res in ("fit", "fine"):
        solved = []
        values = line_fit.predict(truth, traces, label.SETTINGS, fine=res == "fine", solved=solved)
        predictions[res] = prior.pack(values)
        mismatch[res] = float(np.linalg.norm(values-clean)/eta)
        work[res] = prior.work(len(solved), len(traces))
    return dict(layout="many", model=name, truth=truth.record(), start=q.tolist(),
                traces=traces, eta=eta, clean=prior.pack(clean), predictions=predictions,
                nodal_difference=difference, mismatch=mismatch, costs=work)


def observations(name, cell, draw):
    """Only an observation record crosses into the search."""
    if not 0 <= draw < DRAWS:
        raise ValueError(draw)
    if name in REUSED:
        return prior.noisy_case(cell, draw)
    if name not in FRESH or cell["model"] != name:
        raise ValueError(name)
    clean = prior.unpack(cell["clean"])
    z = np.random.default_rng([*SEED, draw]).standard_normal((*clean.shape, 2))
    data = clean+cell["eta"]*(z[..., 0]+1j*z[..., 1])
    return refit.Case(draw, "many", scene.LAYOUTS["many"], data, cell["eta"])


def settings():
    """All keys, including paired search, in a reproducible round-robin order."""
    for draw in range(DRAWS):
        for name in (*REUSED, *FRESH):
            yield name, "local", draw
        yield "plus2", "search", draw


def phases(name, arm):
    if name in REUSED and arm == "local":
        return ("C",)
    if name in FRESH and arm == "local":
        return ("A", "C")
    if name == "plus2" and arm == "search":
        return ("default", "A", "C")
    raise ValueError((name, arm))
