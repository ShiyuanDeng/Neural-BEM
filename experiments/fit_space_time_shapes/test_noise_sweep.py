"""Rules 7 to 12 of activity 03's plan, on hand-written level verdicts: no solve, no file."""
from experiments.fit_space_time_shapes import noise_sweep as N


def verdict(fixed='no mean gain', tuned='no mean gain', alone_fails=False, outcome='decided'):
    return dict(outcome=fixed if outcome == 'decided' else outcome, withheld='draw 0: no record of static',
                against_fixed=dict(outcome=fixed), against_tuned=dict(outcome=tuned), alone_fails=alone_fails)


def sweep(**by_level):
    levels = {noise: verdict() for noise in N.LEVELS}
    for name, value in by_level.items():
        levels[float(name[1:].replace('_', '.'))] = value
    return N.sweep_statement(levels)


def test_no_statement_without_the_five_levels_each_with_an_outcome():
    four = N.sweep_statement({noise: verdict() for noise in N.LEVELS[:4]})
    assert not four['complete'] and four['statement'].startswith('withheld: the levels are not') and four['on_fixed_settings'] is None
    withheld = sweep(n0_6=verdict(outcome=None))
    assert withheld['statement'] == 'withheld: noise 0.6: withheld (draw 0: no record of static)'
    assert sweep(n1_0=None)['statement'] == 'withheld: noise 1: no summary'


def test_with_no_gain_anywhere_part_b_is_not_tested_and_the_whole_is_not_called_confirmed():
    out = sweep(n1_0=verdict(alone_fails=True))
    fixed = out['on_fixed_settings']
    assert fixed['part_a']['outcome'] == 'holds' and fixed['part_b']['outcome'] == 'not tested'
    assert out['statement'] == 'not confirmed as a whole: part (a) holds and part (b) is not tested'
    assert out['first_level_where_alone_fails'] == 1.0 and fixed['first_level_with_a_mean_gain'] is None


def test_a_gain_only_where_each_frame_alone_fails_holds():
    out = sweep(n0_6=verdict('mean gain', alone_fails=True), n1_0=verdict('mean gain', alone_fails=True))
    assert out['statement'] == 'holds' and out['on_fixed_settings']['first_level_with_a_mean_gain'] == 0.6
    assert out['first_level_where_alone_fails'] == 0.6


def test_a_gain_where_each_frame_alone_succeeds_contradicts_part_b_and_a_gain_at_low_noise_part_a():
    late = sweep(n0_6=verdict('mean gain', alone_fails=False), n1_0=verdict('mean gain', alone_fails=True))
    assert late['on_fixed_settings']['part_a']['outcome'] == 'holds'
    assert late['on_fixed_settings']['part_b'] == dict(outcome='contradicted', gain_where_alone_succeeds=[0.6], unclear_at=[],
                                                       levels_with_a_gain=[0.6, 1.0])
    assert late['statement'] == 'contradicted'
    early = sweep(n0_1=verdict('mean gain', alone_fails=False))
    assert early['on_fixed_settings']['part_a'] == dict(outcome='contradicted', gain_at=[0.1], unclear_at=[])
    assert early['on_fixed_settings']['part_b']['outcome'] == 'contradicted' and early['statement'] == 'contradicted'


def test_an_unclear_level_leaves_its_part_open_and_a_contradiction_elsewhere_stays():
    open_low = sweep(n0_05=verdict('unclear'))
    assert open_low['on_fixed_settings']['part_a']['outcome'] == 'open' and open_low['on_fixed_settings']['part_b']['outcome'] == 'open'
    assert open_low['statement'] == 'open'
    open_high = sweep(n1_0=verdict('unclear'))
    assert open_high['on_fixed_settings']['part_a']['outcome'] == 'holds' and open_high['statement'] == 'open'
    both = sweep(n0_05=verdict('unclear'), n0_1=verdict('mean gain', alone_fails=False))
    assert both['statement'] == 'contradicted' and both['on_fixed_settings']['part_a']['unclear_at'] == [0.05]
    unsure_failure = sweep(n1_0=verdict('mean gain', alone_fails=None))
    assert unsure_failure['on_fixed_settings']['part_b']['outcome'] == 'open'


def test_the_tuned_comparison_is_read_beside_and_says_whether_it_changes_a_conclusion():
    out = sweep(n1_0=verdict('mean gain', tuned='no mean gain', alone_fails=True))
    assert out['statement'] == 'holds' and out['on_tuned_settings']['part_b']['outcome'] == 'not tested'
    assert out['tuned_comparison_changes'] == dict(part_a=False, part_b=True)
