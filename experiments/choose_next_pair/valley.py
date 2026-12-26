"""Which states still fit the measured pairs: separate minima, mirror twins, and the valley around the best fit.

Owner: investigator-fits. Nothing here reads the truth or a pair that is not measured.

The mirror twin. A pair's data do not change when the body is mirrored in the line through the ring's centre and the
middle of the pair: the mirror swaps transmitter and receiver, and the field is reciprocal. The line of pair (i, j)
has the angle pi (i + j) / ANGLES, so pairs with one value of (i + j) mod ANGLES share it, and their data leave an exact
twin of every state.

The valley. From a state q with H = J^T J, a direction u one standard deviation long (u^T H u = 1) is followed in
steps t: a refit starts at q + t u with the step held in the null space of a row G, chosen so that the linear model's
answer is q + t u itself. The states of the valley are those refits that pass. A direction ends at the last step up to
which every refit passed; ``STEPS`` ends at 16, so an end at 16 is a valley longer than the trace. A step is cut to
``MOST_METRES`` in an outline number and ``MOST_LOG`` in log permittivity, so a direction the data do not see at all is
still followed in finite steps; ``sd_a_step`` says what one step is in standard deviations.

Directions: the ``WEAKEST`` eigenvectors of H with unit diagonal with the smallest eigenvalues (G = the eigenvector in
those units), and the direction of the largest change of log area (G = the gradient of log area).
"""
from dataclasses import replace

import numpy as np

from experiments.quantify_shape_uncertainty import family as F

from . import fitter as X
from . import scene as S
from . import score as E

SAME = 0.05                                       # image distance below which two ends are one state
STEPS = (1, 2, 3, 4, 5, 6, 8, 10, 12, 16)
WEAKEST = 3
MOST_METRES, MOST_LOG = 0.004, 0.3


def level(record):
    return max(record['M'], record['M_fine'])


def mirror_angle(pairs):
    """The angle of the mirror line that all the pairs share, or None."""
    sums = {(int(i)+int(j)) % S.ANGLES for i, j in np.asarray(pairs).reshape(-1, 2)}
    return np.pi*sums.pop()/S.ANGLES if len(sums) == 1 else None


def mirrored(state, angle):
    """The state mirrored in the line of that angle through the ring's centre, anticlockwise again."""
    return S.State(np.exp(2j*angle)*np.conj(state.coefficients), state.permittivity)


def minima(records):
    """The separate minima among the ends that pass and are stationary, best first: dicts with the record, the state and
    the number of ends there. Two ends are one minimum when their maps are less than ``SAME`` apart."""
    out = []
    for record in sorted((r for r in records if r['passes'] and r['stationary']), key=level):
        state = S.state(np.array(record['q']))
        for entry in out:
            if E.image_distance(state, entry['state']) < SAME:
                entry['ends'] += 1
                break
        else:
            out.append(dict(record=record, state=state, ends=1))
    return out


def rivals(records, pairs):
    """What the pool holds besides its best minimum: (number of minima, whether the mirror twin of the best one is among
    them, the number of further minima that are no twin of the best, the largest image distance and area ratio among the
    minima)."""
    found, angle = minima(records), mirror_angle(pairs)
    if not found:
        return dict(minima=0, twin=False, others=0, image=None, area_ratio=None)
    best = found[0]['state']
    twin = None if angle is None else mirrored(best, angle)
    is_twin = [twin is not None and E.image_distance(entry['state'], twin) < SAME for entry in found[1:]]
    areas = [entry['state'].area for entry in found]
    apart = [E.image_distance(a['state'], b['state']) for k, a in enumerate(found) for b in found[k+1:]]
    return dict(minima=len(found), twin=any(is_twin), others=len(found)-1-sum(is_twin), image=max(apart, default=0.),
                area_ratio=max(areas)/min(areas))


def directions(model, q, pairs, eta):
    """The traced directions at q: [(name, u (p,), G (p,), sd_a_step)], u already cut to the longest allowed step."""
    _, J = model.pair_rows(model.tensor(q), pairs, jacobian=True)
    J = (J[0]/eta).cpu().numpy()
    J = np.concatenate((J.real.reshape(-1, J.shape[-1]), J.imag.reshape(-1, J.shape[-1])))
    H = J.T@J
    d = np.sqrt(np.diag(H))
    values, vectors = np.linalg.eigh(H/np.outer(d, d))
    floor = 1e-12*values[-1]
    out = [(f'weakest {k+1}', vectors[:, k]/d/np.sqrt(max(values[k], floor)), d*vectors[:, k]) for k in range(WEAKEST)]
    slope = F.log_area_gradient(np.asarray(q, float), S.FAMILY)
    cover = (vectors/np.maximum(values, floor))@vectors.T                         # the covariance in those units
    along = (cover@(slope/d))/d
    out.append(('log area', along/np.sqrt(max(slope@along, 1e-300)), slope))
    cut = []
    for name, u, G in out:
        scale = min(1., MOST_METRES/max(np.abs(u[:-1]).max(), 1e-300), MOST_LOG/max(abs(u[-1]), 1e-300))
        cut.append((name, scale*u, G, float(scale)))
    return cut


def trace_many(items, settings=X.DEFAULT):
    """The valley of each item (pairs, y, eta, q): one dict an item.

    ``directions``: for each, the last passing step on either side, its length in standard deviations, and the image
    distance and area ratio between its two ends. ``image`` and ``area_ratio``: the largest among all end states and q.
    ``ends``: the two end states (q lists) of the direction whose ends lie farthest apart in the image.
    ``inside``: for each direction and side, the passing state half-way to the end and the end itself (dicts with q).
    """
    settings = replace(settings, stages=((),))
    model, jobs, keys = X.model_of(settings), [], []
    for number, (pairs, y, eta, q) in enumerate(items):
        q = np.asarray(q, float)
        for name, u, G, scale in directions(model, q, pairs, eta):
            for sign in (1, -1):
                for t in STEPS:
                    jobs.append((pairs, y, eta, (q+sign*t*u)[None], G[None]))
                    keys.append((number, name, sign, t, scale))
    fits = X.fit_many(jobs, settings) if jobs else []
    out = []
    for number, (pairs, y, eta, q) in enumerate(items):
        base, traced, states = S.state(np.asarray(q, float)), [], []
        mine = [(key, fit[0]) for key, fit in zip(keys, fits) if key[0] == number]
        inside = []                                                         # passing states of the trace: half-way to each end, and each end
        for name in dict.fromkeys(key[1] for key, _ in mine):
            ends, scale = {}, next(key[4] for key, _ in mine if key[1] == name)
            for sign in (1, -1):
                last, passed = None, []
                for key, record in mine:
                    if key[1] == name and key[2] == sign:
                        if not record['passes']:
                            break
                        last = (key[3], record)
                        passed.append(last)
                ends[sign] = last
                if passed:
                    half = min(passed, key=lambda item: abs(item[0]-last[0]/2))
                    inside += [dict(name=name, sign=sign, part=part, step=item[0], q=item[1]['q'], M=item[1]['M'])
                               for part, item in (('half', half), ('end', last)) if part == 'end' or half is not last]
            reached = {sign: (S.state(np.array(last[1]['q'])) if last else base) for sign, last in ends.items()}
            states += [(reached[1], None if ends[1] is None else ends[1][1]['q']), (reached[-1], None if ends[-1] is None else ends[-1][1]['q'])]
            traced.append(dict(name=name, sd_a_step=scale, steps=[0 if ends[s] is None else ends[s][0] for s in (1, -1)],
                               sd=[0. if ends[s] is None else ends[s][0]*scale for s in (1, -1)],
                               image=E.image_distance(reached[1], reached[-1]), area_ratio=max(reached[1].area, reached[-1].area)/min(reached[1].area, reached[-1].area),
                               ends=[q.tolist() if ends[s] is None else ends[s][1]['q'] for s in (1, -1)]))
        everything = [base]+[state for state, _ in states]
        areas = [state.area for state in everything]
        widest = max(traced, key=lambda entry: entry['image'])
        out.append(dict(directions=[{k: v for k, v in entry.items() if k != 'ends'} for entry in traced],
                        image=max(E.image_distance(a, b) for k, a in enumerate(everything) for b in everything[k+1:]),
                        area_ratio=max(areas)/min(areas), widest=widest['name'], ends=widest['ends'], inside=inside,
                        solves=sum(record['solves'] for _, record in mine), seconds=sum(record['seconds'] for _, record in mine)))
    return out


def ends_many(items, settings=X.DEFAULT):
    """(q_minus, q_plus) of each item (pairs, y, eta, q): the two ends of the valley in the traced direction that
    changes the image most. An end is q itself where not even the first step passes."""
    return [(np.array(valley['ends'][1]), np.array(valley['ends'][0])) for valley in trace_many(items, settings)]


def ends(q, pairs, y, eta, settings=X.DEFAULT):
    return ends_many([(pairs, y, eta, q)], settings)[0]


PATH_POINTS = 5                                   # refits between two minima
SCALES = np.r_[np.full(S.NUMBERS-1, 0.01), 0.3]   # one unit of each number for the plane between two minima: 1 cm, 0.3 in log


def connected_many(items, settings=X.DEFAULT):
    """Whether two minima lie in one valley, for each item (pairs, y, eta, q_a, q_b): (bool, largest M on the way).

    ``PATH_POINTS`` refits start on the straight line from q_a to q_b and are held on the plane across it through
    their start. The two are connected when every refit passes. A refit can miss a passing state of its plane, so False
    means 'not shown to be connected'."""
    settings, jobs = replace(settings, stages=((),)), []
    for pairs, y, eta, a, b in items:
        a, b = np.asarray(a, float), np.asarray(b, float)
        for k in range(1, PATH_POINTS+1):
            jobs.append((pairs, y, eta, (a+k/(PATH_POINTS+1)*(b-a))[None], ((b-a)/SCALES**2)[None]))
    fits = X.fit_many(jobs, settings) if jobs else []
    out = []
    for number in range(len(items)):
        records = [fit[0] for fit in fits[number*PATH_POINTS:(number+1)*PATH_POINTS]]
        levels = [np.inf if r['M'] is None else level(r) for r in records]
        out.append((all(r['passes'] for r in records), float(max(levels))))
    return out
