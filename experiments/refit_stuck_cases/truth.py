"""THE ONLY CODE OF THE RUN THAT READS THE TRUTH. ``numbers.py`` alone imports it, after the tables are committed.

- ``beside``: the two errors of a state and its ratios to the simulated object. Area error: missing plus excess area over the
  true area. Image error: the norm of the material map minus the true map over the norm of the true map minus the
  background, the map being the permittivity over the background's, exact from the two outlines as polygons of 2048 points.
- ``facts``: the gap from the true outline to each family, and whether the simulated object passes E2's data check.
  Its two misfits are a cost of the report alone (``cost_of_facts``).
- ``reference_task``: one refit from the family outline nearest to the simulated object, with its local check. Its work is
  charged apart. The gap is the result of a numerical projection, not a proven least distance.
"""
from pathlib import Path
from time import perf_counter

from . import tasks as T                          # first: limits the threads

import numpy as np
import shapely

from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.local import local_check
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S

from . import cases as K
from . import outcomes as O

POINTS = 2048
FACTS = 'facts'
REFERENCES = {K.MAIN: F.A, K.SMALLER: K.SMALL}    # the family of each method's own reference


def truth_of(seed):
    return S.draw_truth(seed)[0]


# --- a state beside the truth ---------------------------------------------------------------------------------------

def polygon(state):
    z = state.points(POINTS)
    return shapely.Polygon(np.column_stack((z.real, z.imag)))


def beside(state, truth):
    found, true = polygon(state), polygon(truth)
    both = found.intersection(true).area
    missing, excess = (true.area-both)/true.area, (found.area-both)/true.area
    c, c_true = state.permittivity/S.BACKGROUND_PERMITTIVITY, truth.permittivity/S.BACKGROUND_PERMITTIVITY
    squares = (c-c_true)**2*both+(c-1)**2*(found.area-both)+(c_true-1)**2*(true.area-both)
    image = np.sqrt(max(squares, 0.)/((c_true-1)**2*true.area))          # a state equal to the truth leaves rounding of either sign
    return dict(area_ratio=state.area/truth.area, missing=missing, excess=excess, area_error=missing+excess, image_error=float(image),
                permittivity_ratio=state.permittivity/truth.permittivity)


def errors_of(seed, q=None, family=F.A, state=None):
    """The errors of a state of a family, or of a stored state record of the default method."""
    return beside(F.state(q, family) if state is None else S.State.from_record(state), truth_of(seed))


# --- the solves: the simulated object and the references --------------------------------------------------------------

def facts(case):
    truth = truth_of(case.seed)
    radius, c2 = abs(truth.coefficients[S.BAND+1]), abs(truth.coefficients[S.BAND+2])
    misfits, started = [], perf_counter()
    for fine in (False, True):
        misfits.append(X.misfit(truth, case.traces, case.data, case.eta, X.DEFAULT, fine=fine))
    return dict(seed=case.seed, layout=case.layout, area=truth.area, permittivity=truth.permittivity, radius=radius, c2_over_radius=c2/radius,
                gaps={method: F.nearest(truth, family)[1]/radius for method, family in REFERENCES.items()}, S=misfits[0], S_fine=misfits[1], limit=C.LIMITS['p95'](case.count),
                passes=max(misfits) <= C.LIMITS['p95'](case.count), factorisations=2*len(S.FREQUENCIES_HZ), seconds=perf_counter()-started)


def reference(case, family):
    """The refit in a family from its outline nearest to the simulated object, and the local check if it is a candidate."""
    q = F.nearest(truth_of(case.seed), family)[0]
    line = dict(seed=case.seed, layout=case.layout, family=list(family), start=q.tolist(), start_problem=F.problem(q, family), end=None, check=None)
    if line['start_problem']:
        return line
    end = R.refit(q, family, case)
    return dict(line, end=end, check=local_check(end['q'], family, case) if end['outcome'] == R.CANDIDATE else None)


def reference_task(task):
    (out, e2, test_seeds), case, name = task
    data = R.open_case(e2, case, test_seeds)
    line = facts(data) if name == FACTS else reference(data, REFERENCES[name])
    return T.write(Path(out), 'references', case, name, line, 'ended')


def references_wanted(run):
    """{name: argument} of the solves of ``numbers.py``, without those that have their file."""
    return {(case, name): (run.given, case, name) for name in (FACTS, *REFERENCES) for case in run.stuck if not (run.folder('references', case)/f'{name}.json').exists()}


def is_candidate(line):
    return bool(line['check'] and line['check']['minimum'])


def costs_of(line):
    """The work of a reference: its refit and its local check."""
    end = line['end']
    refit = [O.cost(dict(end, seconds=end['seconds']+end['fine_seconds']))] if end else []
    return refit+([O.cost(line['check'])] if line['check'] else [])


def cost_of_facts(line):
    """The work of the data check of the simulated object, at both resolutions. In no method's cost, and not the references'."""
    return dict(O.NO_COST, factorisations=line['factorisations'], forward_right_hand_sides=line['factorisations']*len(S.LAYOUTS[line['layout']]), seconds=line['seconds'])


def reached(groups, line):
    """Whether a settled candidate group lies within 0.1 standard deviations of a checked reference, in its H."""
    q, H = np.array(line['check']['q']), np.array(line['check']['H'])
    distances = [float(np.sqrt(max((np.array(g['q'])-q)@H@(np.array(g['q'])-q), 0.))) for g in groups]
    return min(distances, default=np.inf) <= P.SAME
