"""Fabricated keyed fields and margins for the whole-view decision rule."""
import numpy as np
import pytest

from experiments.compare_interface_topologies.comparison import score_whole_views, simplest_supported


VIEWS = [('fabricated', 1., i) for i in (2, 8)]
MODELS = ('one', 'separate', 'nested')
ORDER = {'ordered': [('one', 'separate'), ('one', 'nested')], 'peers': [('separate', 'nested')]}


def example(errors):
    keys = [view + (0,) for view in VIEWS]
    observed = dict.fromkeys(keys, 1j)
    predictions = {model: {key: 1j + error for key, error in zip(keys, row)}
                   for model, row in zip(MODELS, errors)}
    scores = score_whole_views(observed, predictions, heldout_keys=keys)
    options = dict(comparisons=ORDER, control=True,
                   margins={pair: {view: dict(min_gain=.125, uncertainty=.0625) for view in VIEWS}
                            for pair in ORDER['ordered'] + ORDER['peers']},
                   fit_checks={m: dict(fit_ok=True, bounds_ok=True, adequate=True, effective_family=m)
                               for m in MODELS})
    return scores, options


def test_complex_fields_join_by_full_key_and_score_within_each_view():
    a, b, c = VIEWS[0] + (0,), VIEWS[0] + (1,), VIEWS[1] + (0,)
    observed = {a: 3j, b: 4., c: 2.}
    predicted = {c: 2., b: 4. + 4j, a: 3. + 3j}
    scores = score_whole_views(observed, {'model': predicted}, heldout_keys=[b, c, a])['model']
    assert scores[VIEWS[0]] == dict(n_rows=2, relative_l2=1., observed_norm=5., residual_norm=5.)
    assert scores[VIEWS[1]] == dict(n_rows=1, relative_l2=0., observed_norm=2., residual_norm=0.)
    for rows, truth, manifest in [({a: 2.}, observed, [a,b,c]), (predicted, observed, [a,b,b]),
                                  ({**predicted, a: np.nan}, observed, [a,b,c]),
                                  (predicted, {**observed, c: 0.}, [a,b,c])]:
        with pytest.raises(ValueError):
            score_whole_views(truth, {'model': rows}, heldout_keys=manifest)


@pytest.mark.parametrize(('errors', 'winner', 'survivors'), [
    ([(.5,.5), (.5,.5), (.5,.5)], 'one', {'one'}),
    ([(.9,.9), (.45,.45), (.12,.12)], 'nested', {'nested'}),
    ([(.9,.9), (.12,.12), (.45,.45)], 'separate', {'separate'}),
    ([(.9,.9), (.1,.4), (.4,.1)], None, {'separate','nested'}),
    ([(.9,.9), (.2,.2), (.2,.2)], None, {'separate','nested'}),
    # The possible gain reaches the threshold on one view exactly.
    ([(.5,.5), (.4375,.5), (.6,.6)], None, {'one','separate'}),
    # The guaranteed gain reaches the threshold exactly on both views.
    ([(.5,.5), (.3125,.3125), (.6,.6)], None, {'one','separate'}),
])
def test_strict_bounds_and_peer_ties(errors, winner, survivors):
    scores, options = example(errors)
    result = simplest_supported(scores, **options)
    assert result['status'] == ('supported' if winner else 'unresolved')
    assert result['selected'] == winner and set(result['survivors']) == survivors
    assert len(result['pairs']) == 3


@pytest.mark.parametrize('missing', ['control', 'margin', 'fit', 'bound', 'adequacy', 'rows'])
def test_no_affirmative_when_required_evidence_fails(missing):
    scores, options = example([(.4,.4), (.5,.5), (.5,.5)])
    if missing == 'control':
        options['control'] = None
    elif missing == 'margin':
        del options['margins'][('one','nested')][VIEWS[1]]
    elif missing == 'rows':
        del scores['nested'][VIEWS[1]]
    else:
        key = {'fit': 'fit_ok', 'bound': 'bounds_ok', 'adequacy': 'adequate'}[missing]
        options['fit_checks']['one' if missing == 'adequacy' else 'nested'][key] = False
    result = simplest_supported(scores, **options)
    assert result['status'] == 'unresolved' and result['selected'] is None and result['reasons']


def test_collapsed_candidates_cannot_win_as_a_distinct_topology():
    scores, options = example([(.5,.5), (.4,.4), (.35,.35)])
    for model in ('separate', 'nested'):
        options['fit_checks'][model]['effective_family'] = 'one'
    result = simplest_supported(scores, **options)
    assert result['selected'] == 'one'
    assert all(pair['status'] == 'same_effective_family' for pair in result['pairs'])

    # Nested beats the original one-body fit but loses to its collapsed representative.
    scores, options = example([(.9,.9), (.1,.1), (.37,.37)])
    options['fit_checks']['separate']['effective_family'] = 'one'
    result = simplest_supported(scores, **options)
    assert result['status'] == 'unresolved' and set(result['survivors']) == {'one','nested'}
