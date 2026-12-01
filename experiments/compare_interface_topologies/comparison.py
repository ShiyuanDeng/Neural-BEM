"""Whole-view complex-field scores and predeclared topology comparisons."""
from collections import defaultdict
from collections.abc import Mapping
from itertools import combinations
from numbers import Real

import numpy as np


def _finite_real(value):
    return isinstance(value, Real) and not isinstance(value, (bool, np.bool_)) and np.isfinite(value)


def score_whole_views(observed, predictions_by_model, *, heldout_keys):
    """Score complete, predeclared held-out rows, with no fitting or row selection.

    observed and each model's prediction map (acquisition, frequency_hz, view,
    receiver) to a complex scalar. Each map must contain exactly the unique
    heldout_keys supplied by the acquisition's held-out manifest. Returns
    {model: {(acquisition, frequency_hz, view): {n_rows, residual_norm,
    observed_norm, relative_l2}}}. The denominator is the observed view norm.
    """
    keys = tuple(heldout_keys)
    if not keys or any(not isinstance(key, tuple) or len(key) != 4
                       or not _finite_real(key[1]) or key[1] <= 0 for key in keys):
        raise ValueError("Expected nonempty (acquisition, positive frequency, view, receiver) row keys.")
    wanted = set(keys)
    if len(wanted) != len(keys):
        raise ValueError("The held-out manifest contains duplicate rows.")
    if not isinstance(predictions_by_model, Mapping) or not predictions_by_model:
        raise ValueError("At least one model prediction is required.")

    def fields(rows):
        if not isinstance(rows, Mapping) or rows.keys() != wanted:
            raise ValueError("Every field table must contain exactly the held-out rows.")
        array = np.asarray([rows[key] for key in keys], dtype=complex)
        if array.shape != (len(keys),) or not np.isfinite(array).all():
            raise ValueError("Every held-out row must contain a finite complex scalar.")
        return array

    data = fields(observed)
    indices = defaultdict(list)
    for i, key in enumerate(keys):
        indices[key[:3]].append(i)
    denominators = {view: float(np.linalg.norm(data[rows])) for view, rows in indices.items()}
    if any(not np.isfinite(norm) or norm <= 0 for norm in denominators.values()):
        raise ValueError("Each observed view requires a positive finite norm.")
    scores = {}
    for model, predicted in predictions_by_model.items():
        residual = fields(predicted) - data
        scores[model] = {}
        for view, rows in indices.items():
            numerator = float(np.linalg.norm(residual[rows]))
            denominator = denominators[view]
            error = numerator / denominator
            if not np.isfinite(error):
                raise ValueError("The relative complex field error must be finite.")
            scores[model][view] = dict(n_rows=len(rows), residual_norm=numerator,
                                       observed_norm=denominator, relative_l2=error)
    return scores


def _simpler_families(models, ordered):
    """Transitive closure of the predeclared strict complexity order."""
    simpler = {m: set() for m in models}
    for left, right in ordered:
        simpler[right].add(left)
    for middle in models:
        for left in models:
            if middle in simpler[left]:
                simpler[left].update(simpler[middle])
    if any(model in simpler[model] for model in models):
        raise ValueError("The declared complexity order contains a cycle.")
    return simpler


def _compare(left, right, scores, margins, simple, checks):
    data_a, data_b = scores.get(left, {}), scores.get(right, {})
    result = dict(left=left, right=right, winner=None, status="unresolved", views=[])
    if not data_a or data_a.keys() != data_b.keys():
        return result, "Missing or nonmatching scored views."
    for view, a in data_a.items():
        b = data_b[view]
        if (a['n_rows'] != b['n_rows'] or a['observed_norm'] != b['observed_norm']
                or a['n_rows'] <= 0 or not _finite_real(a['observed_norm']) or a['observed_norm'] <= 0
                or any(not _finite_real(s['relative_l2']) or s['relative_l2'] < 0 for s in (a, b))):
            return result, "Incompatible whole-view scores."
        margin = (margins.get((left, right)) or {}).get(view) or {}
        gain, uncertainty = margin.get('min_gain'), margin.get('uncertainty')
        result['views'].append(dict(view=view, gain=a['relative_l2'] - b['relative_l2'],
                                    min_gain=gain, uncertainty=uncertainty))
    views = result['views']
    if any(not _finite_real(r[key]) or r[key] < 0 for r in views for key in ('min_gain', 'uncertainty')):
        return result, "Missing or invalid paired uncertainty or minimum gain."
    fa, fb = checks[left]['effective_family'], checks[right]['effective_family']
    if fa == fb:
        result['status'] = 'same_effective_family'
        return result, None
    if fa in simple[fb] or fb in simple[fa]:
        direction = 1 if fa in simple[fb] else -1
        small, large = (fa, fb) if direction == 1 else (fb, fa)
        if all(direction*r['gain'] - r['uncertainty'] > r['min_gain'] for r in views):
            result.update(winner=large, status='richer_supported')
        elif checks[small]['adequate'] and all(
            direction*r['gain'] + r['uncertainty'] < r['min_gain'] for r in views
        ):
            result.update(winner=small, status='simpler_supported')
    else:
        for direction, winner in ((1, fb), (-1, fa)):
            if all(direction*r['gain'] - r['uncertainty'] > r['min_gain'] for r in views):
                result.update(winner=winner, status='peer_supported')
    return result, None


def simplest_supported(scores, *, comparisons, margins, fit_checks, control):
    """Decide from paired scores on every reserved view, using a fixed protocol.

    comparisons = {'ordered': [(simpler, richer), ...], 'peers': [(a,b), ...]}.
    margins[(a,b)][view] = {'min_gain': g, 'uncertainty': u} in relative-error
    units. fit_checks[model] contains bool fit_ok, bounds_ok and adequate plus
    effective_family (its own model ID or an explicitly simpler model's ID).
    control is True for a passed control, False for failed, None for absent.

    Each reported gain is left error minus right error. For a richer model,
    the lower bound on its gain must strictly exceed g on every view. The
    simpler model qualifies when adequate and the upper bound is below g on
    every view. Either peer must clear the lower-bound rule to win. Collapsed
    candidates remain representatives of their simpler family. A winner must
    be adequate and prevail directly against every other effective family
    across all its compared representatives. No mean score breaks a tie.

    Returns status ('supported' or 'unresolved'), selected ID or None,
    survivors, pairs (with signed per-view gains and margins), and reasons.
    """
    ordered, peers = [tuple(p) for p in comparisons['ordered']], [tuple(p) for p in comparisons['peers']]
    edges = ordered + peers
    models = list(dict.fromkeys([*scores, *fit_checks, *(m for pair in edges for m in pair)]))
    if not models or any(len(pair) != 2 or pair[0] == pair[1] for pair in edges):
        raise ValueError("Declare distinct model IDs for each comparison.")
    if len({frozenset(pair) for pair in edges}) != len(edges):
        raise ValueError("Declare each pair only once.")
    simpler = _simpler_families(models, ordered)
    if any(a in simpler[b] or b in simpler[a] for a, b in peers):
        raise ValueError("Peers cannot also be simpler or richer in the declared order.")
    reasons = []
    results = dict(status='unresolved', selected=None, survivors=models.copy(), pairs=[], reasons=reasons)
    if not isinstance(control, (bool, np.bool_)) or not control:
        reasons.append("The required control is missing or failed.")
    if not edges:
        reasons.append("No model pairs were compared.")
    checks = {}
    for model in models:
        info = fit_checks.get(model) or {}
        family = info.get('effective_family')
        if (not all(isinstance(info.get(key), (bool, np.bool_)) for key in ('fit_ok', 'bounds_ok', 'adequate'))
                or family not in simpler[model] | {model}):
            reasons.append(f"{model}: missing or invalid fit checks or effective family.")
        if not info.get('fit_ok') or not info.get('bounds_ok') or not scores.get(model):
            reasons.append(f"{model}: failed or missing fit, bound check, or scores.")
        checks[model] = dict(effective_family=family if family in simpler[model] else model,
                             adequate=info.get('adequate', False))
    # Resolve chains such as offset-core -> centred-core -> one body.
    for model, info in checks.items():
        family = info['effective_family']
        while checks[family]['effective_family'] != family:
            family = checks[family]['effective_family']
        info['effective_family'] = family
    families = list(dict.fromkeys(v['effective_family'] for v in checks.values()))
    by_model_pair = {}
    for a, b in edges:
        pair, problem = _compare(a, b, scores, margins or {}, simpler, checks)
        results['pairs'].append(pair)
        by_model_pair[frozenset((a, b))] = pair['winner']
        if problem:
            reasons.append(f"{a} vs {b}: {problem}")
    results['survivors'] = families
    if reasons:
        return results
    beaten = {f: set() for f in families}
    for left, right in combinations(families, 2):
        wins = {by_model_pair.get(frozenset((a, b)))
                for a in models if checks[a]['effective_family'] == left
                for b in models if checks[b]['effective_family'] == right}
        if wins == {left}:
            beaten[left].add(right)
        if wins == {right}:
            beaten[right].add(left)
    eliminated = set().union(*beaten.values())
    results['survivors'] = [f for f in families if f not in eliminated] or families
    for family in families:
        if len(beaten[family]) == len(families) - 1 and checks[family]['adequate']:
            results.update(status='supported', selected=family, survivors=[family])
            return results
    reasons.append("No adequate family prevailed against every competing family on all reserved views.")
    return results
