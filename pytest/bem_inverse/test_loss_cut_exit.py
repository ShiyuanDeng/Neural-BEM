"""Opt-in tracking controls: the loss-cut stage exit (C12) and RealOnlyPolicy's ``last_full_stage``.

Both are off by default; with them off, every stage and record is the established one.
"""
from dataclasses import asdict, replace

import numpy as np
import pytest

from bem_inverse.continuation.geometry import FourierCurve
from bem_inverse.fit_stage import fit_stage
from bem_inverse.forward_solvers.modal_muller import ModalMuller
from bem_inverse.physics import Execution
from bem_inverse.real_only_policy import RealOnlyPolicy
from bem_inverse.stage_types import BackendConfig
from refactor_reference import stage_record
from test_real_only import real_only
from test_resolution_resume import ScalarUpdate, scalar_stage, scalar_trial


def run(**options):
    """The scalar fixture's stage: a step bound of 0.3 gives seven accepted steps whose loss cuts shrink."""
    physics, stage, config, ledger = scalar_stage(iterations=12)
    config = replace(config, step_bounds_m=(.3,)*3, **options)
    return fit_stage(FourierCurve.circle(2), stage, .5, ScalarUpdate(), config, ledger, physics=physics,
                     forward_solve=physics.forward_solve, geometry_update=scalar_trial)


def expected_cut(history, ratio, first):
    loss = [row['loss'] for row in history]
    return next(k for k in range(max(first, 2), len(loss)) if loss[k-1]-loss[k] < ratio*(loss[k-2]-loss[k-1]))


def test_off_by_default_and_off_leaves_the_trace_unchanged():
    assert not BackendConfig().loss_cut_exit and not RealOnlyPolicy().loss_cut_exit
    assert RealOnlyPolicy().last_full_stage is None
    default = run()
    assert default.accepted_steps == 7 and default.stop_reason == 'no_decreasing_step'
    assert stage_record(run(loss_cut_exit=False, loss_cut_ratio=.9, loss_cut_first_step=2)) == stage_record(default)


@pytest.mark.parametrize('ratio, step', ((.1, 7), (.5, 6), (.9, 4)))
def test_on_stops_at_the_first_step_that_meets_the_rule_and_keeps_its_state(ratio, step):
    full = run()
    assert expected_cut(full.history, ratio, 4) == step
    short = run(loss_cut_exit=True, loss_cut_ratio=ratio)
    assert short.accepted_steps == step and short.stop_reason == 'small_loss_cut'
    assert short.outcome == 'NORMAL_OPTIMIZER_RETURN' and not short.converged
    assert stage_record(short)['history'] == stage_record(full)['history'][:step+1]
    kept = full.history[step]['coefficients']
    assert np.array_equal(short.curve.coefficients, np.array(kept['real'])+1j*np.array(kept['imag']))
    assert short.final_loss == full.history[step]['loss']


@pytest.mark.parametrize('first, step', ((2, 2), (3, 3), (4, 4), (6, 6)))
def test_never_acts_before_its_first_step(first, step):
    # At ratio 0.9 every step from 2 on meets the rule, so the first step allowed is where it stops.
    short = run(loss_cut_exit=True, loss_cut_ratio=.9, loss_cut_first_step=first)
    assert short.accepted_steps == step and short.stop_reason == 'small_loss_cut'


def test_the_loss_tolerance_still_wins():
    # A step bound of 0.8 reaches the loss tolerance at step 4, where the cut is also tiny.
    physics, stage, config, ledger = scalar_stage(iterations=12)
    config = replace(config, step_bounds_m=(.8,)*3, loss_cut_exit=True)
    result = fit_stage(FourierCurve.circle(2), stage, .5, ScalarUpdate(), config, ledger, physics=physics,
                       forward_solve=physics.forward_solve, geometry_update=scalar_trial)
    assert result.accepted_steps == 4 and result.stop_reason == 'loss_tolerance' and result.converged


@pytest.mark.parametrize('options', (dict(loss_cut_ratio=0.), dict(loss_cut_ratio=1.), dict(loss_cut_ratio=np.nan),
                                     dict(loss_cut_first_step=1), dict(loss_cut_first_step=True)))
def test_invalid_loss_cut_settings_are_refused(options):
    with pytest.raises((ValueError, TypeError)):
        BackendConfig(**options)


def fits(policy, problem):
    return [o for o in policy.operations(problem, ModalMuller(Execution(device='cpu'))) if o.kind == 'fit']


@pytest.mark.parametrize('sigma', (0., .01))
def test_last_full_stage_keeps_the_first_stages_unchanged_and_drops_the_rest(sigma):
    problem, physics = real_only(sigma=sigma), ModalMuller(Execution(device='cpu'))
    for schedule in ('simultaneous', 'continuation'):
        full = RealOnlyPolicy(frequency_schedule=schedule).operations(problem, physics)
        short = RealOnlyPolicy(frequency_schedule=schedule, last_full_stage=3).operations(problem, physics)
        assert [o.record() for o in RealOnlyPolicy(frequency_schedule=schedule, last_full_stage=None)
                .operations(problem, physics)] == [o.record() for o in full]
        cut = next(i for i, o in enumerate(full) if o.label == 'full_4_M25' or o.label == 'full_4_M25_cleanup')
        assert [o.record() for o in short] == [o.record() for o in full[:cut]]
        assert not any(o.kind == 'frontier' for o in short)
        labels = [o.label for o in short if o.kind == 'fit' and o.label.startswith('full_')]
        assert labels == ['full_1_M11', 'full_2_M15', 'full_3_M19']
        assert sum(o.kind == 'cleanup' for o in short) == (3 if sigma else 0)


def test_loss_cut_reaches_every_stage_and_the_plan_names_both_options():
    problem, physics = real_only(), ModalMuller(Execution(device='cpu'))
    policy = RealOnlyPolicy(frequency_schedule='simultaneous', last_full_stage=3, loss_cut_exit=True,
                            loss_cut_ratio=.1, loss_cut_first_step=4)
    for op in fits(policy, problem):
        assert (op.optimizer.loss_cut_exit, op.optimizer.loss_cut_ratio, op.optimizer.loss_cut_first_step) == (True, .1, 4)
        assert not op.optimizer.plain_progress_exit
    changes = policy.plan(problem, physics)['changes_from_DF']
    assert any('whole-catalog stage 3' in c for c in changes) and any('loss-cut' in c for c in changes)
    default = RealOnlyPolicy(frequency_schedule='simultaneous')
    assert default.plan(problem, physics)['changes_from_DF'] == \
        replace(default, last_full_stage=None).plan(problem, physics)['changes_from_DF']
    assert not any(op.optimizer.loss_cut_exit for op in fits(default, problem))
    assert asdict(default)['loss_cut_exit'] is False


@pytest.mark.parametrize('options', (dict(last_full_stage=0), dict(last_full_stage=7), dict(last_full_stage=True),
                                     dict(last_full_stage=2.), dict(last_full_stage=2, frequency_schedule='single')))
def test_invalid_last_full_stage_is_refused(options):
    with pytest.raises(ValueError):
        RealOnlyPolicy(**options)
