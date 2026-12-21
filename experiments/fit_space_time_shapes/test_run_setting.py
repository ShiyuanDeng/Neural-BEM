"""The driver's rules without the project solver: records by kind of failure, choices, verdict, time projection.

The stand-in model is linear in the stored coefficients, so every method runs in milliseconds.
"""
import json
from types import SimpleNamespace

import numpy as np
import pytest

from experiments.fit_space_time_shapes import methods as M
from experiments.fit_space_time_shapes import run_setting as R
from experiments.fit_space_time_shapes import scoring
from experiments.fit_space_time_shapes import truth_data as T
from experiments.fit_space_time_shapes.toy_slider import evalc, tnodes

FRAMES, TRACES = 8, 3


class LinearModel(M.Model):
    """Data = a fixed matrix per frame times the coefficients. Refuses curves beyond the toy's scene limit."""
    wavenumbers, stages, sweep_stages, refusals = (1., 2.), (1, 2), (1, 2, 2), (M.Refused,)

    def __init__(self, broken=False):
        rng = np.random.default_rng(3)
        self.maps = rng.standard_normal((FRAMES, 2*len(self.wavenumbers)*TRACES, M.NX))
        self.broken, self.calls = broken, 0

    def clear(self):
        self.calls = 0

    def counts(self):
        return dict(solves=self.calls, frame_evaluations=self.calls, reused=0, refused={})

    def check(self, x):
        if not np.all(np.isfinite(x)) or np.abs(evalc(x, M.K, M.SG)[0]).max() > 20:
            raise M.Refused('curve left the scene')
        return x

    def forward(self, x, fr, wt):
        if self.broken:
            raise RuntimeError('a fault in the code, not a refusal')
        self.calls += 1
        return self.maps[fr.index]@x

    def linearize(self, x, fr, wt):
        return self.forward(x, fr, wt), self.maps[fr.index]

    def reduce(self, handle, scale, sl):
        return handle*scale[:, None]


def truth_x(t):
    x = M.circle_x(1.0 + 0.2*t)
    x[M.K + 3] += 0.05*t                    # a growing ellipse
    return x


@pytest.fixture
def stand_in(tmp_path, monkeypatch):
    model = LinearModel()
    frames = [SimpleNamespace(index=f, t=(f + 0.5)/FRAMES, traces=TRACES) for f in range(FRAMES)]

    def problem(spec):
        M.use(R._MODEL[spec['solver']])
        clean = [model.maps[fr.index]@truth_x(fr.t) for fr in frames]
        P = M.Problem(frames, clean, spec['noise'], spec['draw'], lambda fr: evalc(truth_x(fr.t), M.K, tnodes(2048))[0])
        return P, M.circle_x(0.9), [list(range(4)), list(range(4, 8))]

    monkeypatch.setattr(T, 'OUT', tmp_path)
    monkeypatch.setattr(R, 'problem', problem)
    monkeypatch.setitem(R._MODEL, 'linear', model)
    monkeypatch.setitem(R._MODEL, 'broken', LinearModel(broken=True))
    return dict(setting='B', noise=0.05, draw=0, run_date='test', solver='linear')


def record(spec, name):
    return json.loads(R.record_path(dict(spec, name=name)).read_text())


def test_a_method_is_recorded_with_its_scores(stand_in):
    result = R.run_task(dict(stand_in, name='static'))
    saved = record(stand_in, 'static')
    assert result['status'] == saved['status'] == 'ok' and not result['skipped']
    assert len(saved['error']) == len(saved['facing']) == len(saved['far_one_way']) == FRAMES
    assert all(a <= b for a, b in zip(saved['error_without_floor'], saved['error']))
    assert saved['numbers_stored'] == 2*17 and np.isfinite(saved['misfit'])
    assert R.run_task(dict(stand_in, name='static'))['skipped']          # a record is never overwritten


def test_table_waits_for_the_fixed_penalty_start_and_never_borrows_another(stand_in):
    R.run_task(dict(stand_in, name='penalty_mu100000'))                   # a tuned weight is there, the fixed one is not
    assert R.run_task(dict(stand_in, name='table_leg_nt3'))['status'] == 'no_start'
    assert 'missing' in record(stand_in, 'table_leg_nt3')['reason']


def test_table_runs_from_the_projected_fixed_start(stand_in):
    R.run_task(dict(stand_in, name='penalty_mu10000'))
    assert R.run_task(dict(stand_in, name='table_leg_nt2'))['status'] == 'ok'
    saved = record(stand_in, 'table_leg_nt2')
    assert saved['numbers_stored'] == 2*17 and len(saved['compressed_error']) == len(saved['start_error']) == FRAMES
    assert saved['misfit'] == pytest.approx(saved['reported_misfit'])    # data-only, on every wavenumber


def test_a_projected_start_that_cannot_be_evaluated_is_recorded_not_iterated(stand_in):
    R.run_task(dict(stand_in, name='penalty_mu10000'))
    target = R.record_path(dict(stand_in, name='penalty_mu10000'))
    fixed = json.loads(target.read_text())
    wild = np.array(fixed['X']); wild[3] *= 4000.0                         # still a curve; its projection is not in the scene
    target.write_text(json.dumps(dict(fixed, X=wild.tolist())))
    assert R.run_task(dict(stand_in, name='table_leg_nt2'))['status'] == 'start_refused'
    saved = record(stand_in, 'table_leg_nt2')
    faults = json.loads(saved['reason'])
    assert faults and all(f['reason'] == 'curve left the scene' for f in faults) and 'X' not in saved


def test_a_code_error_is_not_a_refusal_and_can_be_rerun_with_its_record_kept(stand_in):
    broken = dict(stand_in, solver='broken', name='static')
    assert R.run_task(broken)['status'] == 'error'
    assert 'RuntimeError' in record(stand_in, 'static')['reason']
    assert R.run_task(dict(stand_in, name='static'))['skipped']
    assert R.run_task(dict(stand_in, name='static', retry_errors=True))['status'] == 'ok'
    assert R.record_path(dict(stand_in, name='static')).with_name('static.error_1.json').exists()


def test_a_table_left_without_a_start_by_a_code_error_is_rerun_once_the_start_is_repaired(stand_in):
    fixed, table = dict(stand_in, name='penalty_mu10000'), dict(stand_in, name='table_leg_nt2')
    assert R.run_task(dict(fixed, solver='broken'))['status'] == 'error'
    assert R.run_task(table)['status'] == 'no_start'                       # its start is a code error, so it never ran
    assert R.run_task(dict(table, retry_errors=True))['skipped']           # nothing to repair it with yet
    assert R.run_task(dict(fixed, retry_errors=True))['status'] == 'ok'
    assert R.summarise_draw('test', 'B', 0.05, 0)['stale_no_start'] == ['table_leg_nt2']
    assert R.run_task(table)['skipped']                                    # an ordinary run never touches a record
    repaired = R.run_task(dict(table, retry_errors=True))
    assert repaired['status'] == 'ok' and not repaired['skipped']
    kept = json.loads(R.record_path(table).with_name('table_leg_nt2.no_start_1.json').read_text())
    assert kept['status'] == 'no_start' and R.record_path(fixed).with_name('penalty_mu10000.error_1.json').exists()
    assert R.summarise_draw('test', 'B', 0.05, 0)['stale_no_start'] == []
    assert R.run_task(dict(table, retry_errors=True))['skipped']           # only the affected tasks, only once


def test_a_start_the_solver_refused_stays_a_recorded_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    written(tmp_path, 0, 'penalty_mu10000', status='start_refused')
    written(tmp_path, 0, 'table_leg_nt2', status='no_start')
    spec = dict(setting='B', noise=0.05, draw=0, run_date='test', solver='linear', name='table_leg_nt2', retry_errors=True)
    assert R.run_task(spec)['skipped'] and R.summarise_draw('test', 'B', 0.05, 0)['stale_no_start'] == []


def test_joint_solves_refuse_a_start_that_cannot_be_evaluated(stand_in):
    P, x0, _ = R.problem(dict(stand_in))
    bad = np.tile(x0, (P.W, 1)); bad[2] *= 100.0
    with pytest.raises(M.StartRefused):
        M.run_table(P, x0, M.leg_time(P.tt, 2), X0=bad)
    with pytest.raises(M.StartRefused):
        M.run_penalty(P, x0, 1e4, X0=bad)
    assert [f['frame'] for f in R.start_faults(P, bad)] == [2]


def test_the_driver_runs_a_whole_draw_in_worker_processes(stand_in, tmp_path, capsys):
    arguments = SimpleNamespace(setting='B', noise=0.05, run_date='test', draws=[0], workers=3, solver='linear',
                                retry_errors=False)
    R.launch(arguments)
    names, after = R.task_names('B')
    records = R.read_draw('test', 'B', 0.05, 0)
    assert len(names) == 30 and all(records[name]['status'] == 'ok' for name in names)
    start = records['penalty_mu10000']['finished']
    assert all(records[name]['finished'] >= start for name in after)
    summary = R.summarise('test', 'B', 0.05, [0])
    assert summary['verdict']['passed'] is None and summary['verdict']['withheld'] == 'fewer than six draws'
    assert summary['draws'][0]['table_leg']['chosen'] in R.LEGENDRE_TERMS and not summary['draws'][0]['missing']
    assert R.project_seconds('test', 'B', 0.05, 0, 5, 16)['elapsed_seconds'] > 0
    assert not (R.folder('test', 'B', 0.05)/'run.lock').exists()
    assert 'tasks in' in capsys.readouterr().out


# ---------- choices and verdict, on hand-written records ----------
def written(tmp_path, draw, name, mean_error=0.02, misfit=1.0, status='ok', seconds=10.0, setting='B', noise=0.05, **more):
    method, options = R.parse(name)
    fields = dict(status=status, reason=None if status == 'ok' else 'why', method=method, options=options,
                  seconds=seconds, cpu_seconds=seconds, counts=dict(solves=5, refused={}))
    if status == 'ok':
        fields.update(error=[mean_error]*4, error_without_floor=[mean_error/2]*4, mean_error=mean_error,
                      misfit=misfit, numbers_stored=17,
                      facing=[0.01]*4, far=[0.03]*4, facing_one_way=[0.01]*4, far_one_way=[0.02]*4,
                      empty_sides=[[], [], [], []], compressed_error=[mean_error]*4, start_error=[0.04]*4)
    fields.update(more)
    target = R.record_path(dict(setting=setting, noise=noise, draw=draw, run_date='test', name=name))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(fields))


def full_draw(tmp_path, draw, static_error=0.03125, table_error=0.015625, other_error=0.02, setting='B', noise=0.05, **changes):
    names, _ = R.task_names(setting)
    for name in names:
        options = dict(mean_error=static_error if name == 'static' else table_error if name.startswith('table_leg') else other_error)
        options.update(changes.get(name, {}))
        written(tmp_path, draw, name, setting=setting, noise=noise, **options)


def test_the_term_count_is_the_first_usable_fit_at_the_noise_level(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    full_draw(tmp_path, 0, table_leg_nt2=dict(status='start_refused'), table_leg_nt3=dict(misfit=1.4),
              table_leg_nt4=dict(misfit=1.05), table_leg_nt5=dict(misfit=0.9))
    choice = R.summarise_draw('test', 'B', 0.05, 0)['table_leg']
    assert choice['chosen'] == 4 and not choice['fallback']
    assert [t['status'] for t in choice['tried']] == ['start_refused', 'ok', 'ok', 'ok']        # every count is kept
    assert choice['seconds'] == dict(fixed_penalty_start=10.0, all_term_counts=40.0, selected_fit=10.0)


def test_no_fit_at_the_noise_level_falls_back_to_the_smallest_misfit_and_says_so(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    full_draw(tmp_path, 0, table_leg_nt2=dict(misfit=3.0), table_leg_nt3=dict(misfit=1.5),
              table_leg_nt4=dict(misfit=1.3), table_leg_nt5=dict(misfit=float('inf')))
    choice = R.summarise_draw('test', 'B', 0.05, 0)['table_leg']
    assert choice['chosen'] == 4 and choice['fallback'] and choice['flag']


def test_tuned_settings_are_the_lowest_mean_error_of_the_draw(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    full_draw(tmp_path, 0, sweep_lam1_nit2=dict(mean_error=0.004), penalty_mu1000=dict(mean_error=0.003),
              alone_lam10_nit4=dict(status='error'))
    summary = R.summarise_draw('test', 'B', 0.05, 0)
    assert summary['sweep']['tuned']['lam'] == 1.0 and summary['sweep']['tuned']['nit'] == 2
    assert summary['sweep']['fixed']['lam'] == 0.1 and summary['penalty']['tuned']['mu'] == 1000.0
    assert summary['errors'] == ['alone_lam10_nit4'] and summary['alone']['grid']['alone_lam10_nit4'] is None


def test_the_pass_rule_uses_six_draw_means_with_inclusive_limits(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    for draw in range(6):
        full_draw(tmp_path, draw)                    # table exactly half of static, and below 0.025
    verdict = R.summarise('test', 'B', 0.05, range(6))['verdict']
    assert verdict['passed'] is True and verdict['ratio'] == 0.5 and not verdict['flags']
    monkeypatch.setattr(T, 'OUT', tmp_path / 'worse')
    for draw in range(6):
        full_draw(tmp_path, draw, table_error=0.015625 if draw else 0.0157)      # the mean is just above half
    assert R.summarise('test', 'B', 0.05, range(6))['verdict']['passed'] is False


def test_a_draw_without_a_comparison_is_flagged_and_the_verdict_withheld(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    for draw in range(6):
        refused = {f'table_leg_nt{n}': dict(status='start_refused') for n in R.LEGENDRE_TERMS} if draw == 2 else {}
        static = dict(static=dict(status='start_refused')) if draw == 4 else {}
        full_draw(tmp_path, draw, **refused, **static)
    summary = R.summarise('test', 'B', 0.05, range(6))
    assert summary['verdict']['passed'] is None and len(summary['draws']) == 6     # no draw is dropped
    assert summary['verdict']['flags'] == ['draw 2: no usable Legendre table', 'draw 4: no static comparator']


def test_a_stale_no_start_withholds_the_pass_rule_and_a_summary_can_be_replayed_without_writing(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    for draw in range(6):
        full_draw(tmp_path, draw, **(dict(table_cos_nt6=dict(status='no_start')) if draw == 3 else {}))
    summary = R.summarise('test', 'B', 0.05, range(6), write=False)
    assert not (R.folder('test', 'B', 0.05)/'summary.json').exists()
    assert summary['verdict']['passed'] is None and 'never ran' in summary['verdict']['withheld']
    assert summary['verdict']['flags'] == ['draw 3: table_cos_nt6 never ran after its start was repaired']
    assert summary['draws'][0]['table_leg']['result']['start_error'] == 0.04   # read after the term count is chosen


def test_the_time_projection_makes_tables_wait_for_their_start(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    names, after = R.task_names('B')
    for name in names:
        written(tmp_path, 0, name, seconds=100.0 if name == 'penalty_mu10000' else 60.0 if name in after else 1.0)
    one = R.project_seconds('test', 'B', 0.05, 0, 1, 64)
    assert one['elapsed_seconds'] == 160.0 and one['cpu_seconds'] == 100.0 + 9*60.0 + 20.0
    assert R.project_seconds('test', 'B', 0.05, 0, 5, 1)['elapsed_seconds'] == pytest.approx(5*one['cpu_seconds'])
    order = R.submission_order('B', [1, 2])
    assert order[:2] == [(1, 'penalty_mu10000'), (2, 'penalty_mu10000')] and len(order) == 60


# ---------- setting D, the control (plan of activity 02): fixed settings and verdict of its own ----------
def control(tmp_path, monkeypatch, per_draw=lambda draw: {}, draws=range(6), **every_draw):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    for draw in set(draws):
        full_draw(tmp_path, draw, static_error=0.19, table_error=0.5, other_error=0.15, setting='D',
                  **{**every_draw, **per_draw(draw)})
    return R.summarise('test', 'D', 0.05, draws)


def test_the_control_holds_when_all_five_rows_are_complete_with_means_above_the_line(tmp_path, monkeypatch):
    summary = control(tmp_path, monkeypatch, lambda draw: {'sweep_lam0.1_nit4': dict(mean_error=0.09 if draw == 3 else 0.14)},
                      **{'alone_lam0.1_nit4': dict(mean_error=0.14)})
    verdict = summary['verdict']
    assert verdict['outcome'] == 'control holds' and not verdict['faults'] and not verdict['flags']
    assert verdict['rows'] == ['sweep'] and verdict['judged']['sweep']['draws_below_line'] == [3]   # a single crossing is reported
    assert summary['fixed_settings'] == dict(alone=[0.1, 4.0], sweep=[0.1, 4.0], penalty=[10000.0])
    assert summary['draws'][0]['alone']['fixed']['mean_error'] == 0.14             # setting D's own fixed setting
    table = verdict['judged']['table_leg']
    assert table['mean'] == 0.5 and table['complete'] and table['mean_minus_line'] == pytest.approx(0.4)
    assert (table['lowest'], table['highest']) == (0.5, 0.5)
    assert verdict['table_ended_worse_than_its_start'] == dict(draws=list(range(6)), of=6)   # 0.5 against a start of 0.04


def test_a_finding_needs_six_scores_of_one_row_strictly_below_the_line(tmp_path, monkeypatch):
    verdict = control(tmp_path, monkeypatch, penalty_mu10000=dict(mean_error=0.0999))['verdict']
    assert verdict['outcome'] == 'finding' and verdict['rows'] == ['penalty']
    on_the_line = control(tmp_path/'line', monkeypatch, penalty_mu10000=dict(mean_error=0.1))['verdict']
    assert on_the_line['outcome'] == 'unclear' and on_the_line['rows'] == ['penalty']       # equality is not below


def test_a_finding_is_not_erased_by_another_rows_refusal(tmp_path, monkeypatch):
    refused = {f'table_leg_nt{n}': dict(status='start_refused') for n in R.LEGENDRE_TERMS}
    verdict = control(tmp_path, monkeypatch, lambda draw: refused if draw == 1 else {},
                      penalty_mu10000=dict(mean_error=0.08))['verdict']
    assert verdict['outcome'] == 'finding' and verdict['rows'] == ['penalty']
    assert verdict['flags'] == ['draw 1: table_leg has no usable result']


def test_a_mean_below_the_line_with_one_draw_above_it_is_unclear(tmp_path, monkeypatch):
    verdict = control(tmp_path, monkeypatch, lambda draw: {'sweep_lam0.1_nit4': dict(mean_error=0.19 if draw == 3 else 0.08)})['verdict']
    sweep = verdict['judged']['sweep']
    assert sweep['mean'] == pytest.approx(0.59/6) and not sweep['all_below_line'] and sweep['draws_below_line'] == [0, 1, 2, 4, 5]
    assert verdict['outcome'] == 'unclear' and verdict['rows'] == ['sweep']


def test_an_incomplete_judged_row_makes_no_finding_and_no_confirmed_control(tmp_path, monkeypatch):
    refused = {f'table_leg_nt{n}': dict(status='start_refused') for n in R.LEGENDRE_TERMS}
    all_low = {f'table_leg_nt{n}': dict(mean_error=0.05) for n in R.LEGENDRE_TERMS}
    verdict = control(tmp_path, monkeypatch, lambda draw: refused if draw == 1 else all_low)['verdict']
    table = verdict['judged']['table_leg']
    assert table['usable_draws'] == 5 and table['by_draw'][1] is None and table['mean'] == pytest.approx(0.05)   # a partial mean
    assert not table['complete'] and not table['all_below_line'] and verdict['outcome'] == 'unclear'
    high = control(tmp_path/'high', monkeypatch, lambda draw: dict(static=dict(status='start_refused')) if draw == 0 else {})['verdict']
    assert high['outcome'] == 'unclear' and high['rows'] == ['static']       # every score is above the line, one is absent


def test_tuning_with_the_truth_or_the_comparison_basis_is_shown_and_never_judged(tmp_path, monkeypatch):
    verdict = control(tmp_path, monkeypatch, penalty_mu100=dict(mean_error=0.05),
                      **{f'table_cos_nt{n}': dict(mean_error=0.06) for n in R.COSINE_TERMS})['verdict']
    assert verdict['outcome'] == 'control holds'
    assert verdict['beside_below_line'] == ['penalty_tuned', 'table_cos', 'table_cos_toy_terms']
    assert verdict['beside']['penalty_tuned']['all_below_line'] and verdict['judged']['penalty']['mean'] == 0.15


def test_the_control_verdict_is_withheld_while_the_evidence_is_incomplete(tmp_path, monkeypatch):
    error = control(tmp_path/'error', monkeypatch, lambda draw: dict(sweep_lam10_nit2=dict(status='error')) if draw == 5 else {},
                    penalty_mu10000=dict(mean_error=0.05))['verdict']
    assert error['outcome'] is None and error['faults'] == ['draw 5: code error in sweep_lam10_nit2']   # not a judged task
    stale = control(tmp_path/'stale', monkeypatch, lambda draw: dict(table_cos_nt2=dict(status='no_start')) if draw == 2 else {})['verdict']
    assert stale['outcome'] is None and stale['faults'] == ['draw 2: table_cos_nt2 never ran after its start was repaired']
    smoke = control(tmp_path/'smoke', monkeypatch, draws=[0])['verdict']
    assert smoke['outcome'] is None and smoke['withheld'] == 'the draws are not 0 to 5, each once'
    twice = control(tmp_path/'twice', monkeypatch, draws=[0, 0, 1, 2, 3, 4])['verdict']
    assert twice['outcome'] is None
    control(tmp_path/'missing', monkeypatch)
    R.record_path(dict(setting='D', noise=0.05, draw=4, run_date='test', name='alone_lam1_nit2')).unlink()
    missing = R.summarise('test', 'D', 0.05, range(6))['verdict']
    assert missing['outcome'] is None and missing['faults'] == ['draw 4: no record of alone_lam1_nit2']


def test_a_refused_fixed_start_is_a_failure_of_its_rows_not_a_stale_record(tmp_path, monkeypatch):
    lost = dict(penalty_mu10000=dict(status='start_refused'),
                **{name: dict(status='no_start') for name in R.task_names('D')[1]})
    verdict = control(tmp_path, monkeypatch, lambda draw: lost if draw == 2 else {})['verdict']
    assert not verdict['faults'] and verdict['outcome'] == 'unclear' and verdict['rows'] == ['penalty', 'table_leg']
    assert verdict['judged']['penalty']['usable_draws'] == 5


def test_the_cosine_choice_is_also_given_within_the_counts_the_toy_ran(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    for setting in ('D', 'B'):
        full_draw(tmp_path, 0, setting=setting, table_cos_nt2=dict(misfit=2.0), table_cos_nt3=dict(misfit=1.5),
                  table_cos_nt4=dict(misfit=1.4), table_cos_nt5=dict(misfit=1.0), table_cos_nt6=dict(misfit=0.9))
    row = R.summarise_draw('test', 'D', 0.05, 0)
    assert row['table_cos']['chosen'] == 5 and not row['table_cos']['fallback']
    assert row['table_cos_toy_terms']['chosen'] == 4 and row['table_cos_toy_terms']['fallback']
    assert [t['time_terms'] for t in row['table_cos_toy_terms']['tried']] == [2, 3, 4]
    assert 'table_cos_toy_terms' not in R.summarise_draw('test', 'B', 0.05, 0)


# ---------- the two-sided side error ----------
# ---------- setting A, the noise sweep (plan of activity 03): fixed settings per level, two readings ----------
def level(tmp_path, monkeypatch, noise=0.3, per_draw=lambda draw: {}, draws=range(6), table_error=0.02, **every_draw):
    monkeypatch.setattr(T, 'OUT', tmp_path)
    for draw in set(draws):
        full_draw(tmp_path, draw, static_error=0.12, table_error=table_error, other_error=0.03, setting='A', noise=noise,
                  **{**every_draw, **per_draw(draw)})
    return R.summarise('test', 'A', noise, draws)


def test_each_noise_level_reads_its_own_fixed_settings_and_an_unplanned_level_is_refused(tmp_path, monkeypatch):
    low = level(tmp_path, monkeypatch, noise=0.05, **{'alone_lam0.1_nit4': dict(mean_error=0.011), 'sweep_lam0.1_nit2': dict(mean_error=0.012)})
    assert low['fixed_settings'] == dict(alone=[0.1, 4.0], sweep=[0.1, 2.0], penalty=[10000.0])
    assert low['draws'][0]['alone']['fixed']['mean_error'] == 0.011 and low['draws'][0]['sweep']['fixed']['mean_error'] == 0.012
    high = level(tmp_path, monkeypatch, noise=1.0, **{'alone_lam1_nit4': dict(mean_error=0.2)})
    assert high['fixed_settings'] == dict(alone=[1.0, 4.0], sweep=[1.0, 2.0], penalty=[10000.0])
    assert high['draws'][0]['alone']['fixed']['mean_error'] == 0.2 and high['verdict']['alone_fails'] is True
    assert low['verdict']['alone_fails'] is False
    with pytest.raises(ValueError, match='no fixed settings at noise 0.2'):
        level(tmp_path, monkeypatch, noise=0.2)
    assert R.fixed_settings('B', 0.05) is R.FIXED['B'] and R.fixed_settings('D', 0.3) is R.FIXED['D']


def test_a_mean_below_the_best_fixed_row_is_a_mean_gain_and_the_best_row_is_one_row_for_the_level(tmp_path, monkeypatch):
    # sweep is the best fixed row on average (0.025); in draw 2 alone is lower than the table and sweep is not
    verdict = level(tmp_path, monkeypatch, per_draw=lambda draw: {'alone_lam1_nit4': dict(mean_error=0.015 if draw == 2 else 0.04)},
                    **{'sweep_lam1_nit2': dict(mean_error=0.025)})['verdict']
    fixed = verdict['against_fixed']
    assert verdict['outcome'] == fixed['outcome'] == 'mean gain' and fixed['best_row'] == 'sweep'
    assert fixed['best_row_mean'] == pytest.approx(0.025) and fixed['table_mean'] == pytest.approx(0.02)
    assert fixed['difference'] == pytest.approx(-0.005) and fixed['ratio'] == pytest.approx(0.8)
    assert fixed['table_lower_in'] == dict(alone=5, sweep=6, penalty=6)
    assert fixed['without_floor']['difference'] == pytest.approx(-0.0025)        # the hand-written records halve the error
    assert verdict['ahead_in_every_draw'] is False                              # one draw lost to a fixed row: the flag only


def test_equal_means_give_no_mean_gain_and_a_tie_in_one_draw_only_defeats_the_flag(tmp_path, monkeypatch):
    equal = level(tmp_path, monkeypatch, table_error=0.03)['verdict']
    assert equal['outcome'] == 'no mean gain' and equal['against_fixed']['best_row'] == 'alone'    # the first of equal means
    assert equal['against_fixed']['difference'] == 0 and equal['ahead_in_every_draw'] is False
    ahead = level(tmp_path / 'ahead', monkeypatch)['verdict']
    assert ahead['outcome'] == 'mean gain' and ahead['ahead_in_every_draw'] is True
    tie = level(tmp_path / 'tie', monkeypatch,
                per_draw=lambda draw: {'penalty_mu10000': dict(mean_error=0.02)} if draw == 4 else {})['verdict']
    assert tie['outcome'] == 'mean gain' and tie['ahead_in_every_draw'] is False
    assert tie['against_fixed']['table_lower_in']['penalty'] == 5


def test_a_table_ahead_of_the_fixed_rows_and_behind_a_tuned_row_keeps_its_mean_gain_with_the_loss_shown(tmp_path, monkeypatch):
    verdict = level(tmp_path, monkeypatch, **{'sweep_lam0.01_nit2': dict(mean_error=0.01)})['verdict']
    assert verdict['outcome'] == 'mean gain' and verdict['against_fixed']['best_row'] == 'alone'
    tuned = verdict['against_tuned']
    assert tuned['outcome'] == 'no mean gain' and tuned['best_row'] == 'sweep' and tuned['table_lower_in']['sweep'] == 0
    assert tuned['ratio'] == pytest.approx(2.0) and verdict['ahead_in_every_draw'] is False


def test_a_refused_row_makes_its_comparison_unclear_with_its_count_and_no_ratio(tmp_path, monkeypatch):
    refused = lambda draw: {'sweep_lam1_nit2': dict(status='start_refused')} if draw == 1 else {}
    summary = level(tmp_path, monkeypatch, per_draw=refused)
    verdict = summary['verdict']
    assert verdict['outcome'] == 'unclear' and not verdict['faults']            # a recorded refusal is a result, not a fault
    assert verdict['against_fixed'] == dict(outcome='unclear', usable_draws_of_incomplete_rows=dict(sweep=5), of=6)
    assert verdict['fixed']['sweep']['mean'] is None and verdict['fixed']['sweep']['partial_mean'] == pytest.approx(0.03)
    assert verdict['against_tuned']['outcome'] == 'mean gain'                   # the tuned rows are complete: 0.02 against 0.03
    assert summary['draws'][1]['sweep']['tuned'] is not None                    # another candidate of the grid still serves
    assert verdict['ahead_in_every_draw'] is None and 'draw 1: sweep has no usable result' in verdict['flags']
    no_table = level(tmp_path / 'no_table', monkeypatch, per_draw=lambda draw: (
        {name: dict(status='start_refused') for name in R.task_names('A')[0] if name.startswith('table_leg')} if draw == 0 else {}))
    assert no_table['verdict']['against_fixed'] == dict(outcome='unclear', usable_draws_of_incomplete_rows=dict(table_leg=5), of=6)
    assert no_table['verdict']['against_tuned']['outcome'] == 'unclear'


def test_the_level_is_withheld_while_its_evidence_is_incomplete(tmp_path, monkeypatch):
    def nothing_stated(verdict, reason):
        assert verdict['outcome'] is None and reason in verdict['withheld']
        assert all(verdict[key] is None for key in ('against_fixed', 'against_tuned', 'ahead_in_every_draw', 'alone_fails'))
    nothing_stated(level(tmp_path / 'smoke', monkeypatch, draws=[0])['verdict'], 'not 0 to 5')
    nothing_stated(level(tmp_path / 'twice', monkeypatch, draws=[0, 1, 2, 3, 4, 5, 5])['verdict'], 'not 0 to 5')
    nothing_stated(level(tmp_path / 'error', monkeypatch, **{'alone_lam10_nit2': dict(status='error')})['verdict'],
                   'code error in alone_lam10_nit2')
    summary = level(tmp_path / 'missing', monkeypatch)
    R.record_path(dict(setting='A', noise=0.3, draw=3, run_date='test', name='table_cos_nt6')).unlink()
    nothing_stated(R.summarise('test', 'A', 0.3, range(6))['verdict'], 'no record of table_cos_nt6')
    stale = {name: dict(status='no_start') for name in R.task_names('A')[0] if name.startswith('table')}
    nothing_stated(level(tmp_path / 'stale', monkeypatch, per_draw=lambda draw: stale if draw == 2 else {})['verdict'],
                   'never ran after its start was repaired')


def test_a_tuned_winner_needs_a_finite_misfit_for_setting_a_and_settings_b_and_d_choose_as_before(tmp_path, monkeypatch):
    unfit = {'alone_lam0.01_nit4': dict(mean_error=0.001, misfit=float('inf'))}
    strict = level(tmp_path, monkeypatch, **unfit)
    assert strict['draws'][0]['alone']['tuned']['mean_error'] == 0.03 and strict['draws'][0]['alone']['grid']['alone_lam0.01_nit4'] is None
    assert strict['verdict']['against_tuned']['best_row_mean'] == pytest.approx(0.03)
    monkeypatch.setattr(T, 'OUT', tmp_path / 'D')
    for draw in range(6):
        full_draw(tmp_path / 'D', draw, static_error=0.19, table_error=0.5, other_error=0.15, setting='D', **unfit)
    assert R.summarise('test', 'D', 0.05, range(6))['draws'][0]['alone']['tuned']['mean_error'] == 0.001     # E4's choice is kept


def test_two_sided_side_error_sees_a_lobe_that_the_one_way_split_misses():
    dense = evalc(M.circle_x(1.0), M.K, tnodes(2048))[0]
    theta = tnodes(512)
    radius = 1.0 + 1.0*np.exp(-((theta - 1.5*np.pi)/0.2)**2)              # a lobe of the stored curve on the far side
    c = np.fft.fft(radius*np.exp(1j*theta))/512
    lobed = np.concatenate([c[np.arange(-M.K, M.K + 1) % 512].real, c[np.arange(-M.K, M.K + 1) % 512].imag])
    facing, far, empty = scoring.two_sided_sides(lobed, dense)
    one_way_far = M.side_err(lobed, dense)[1]
    assert not empty and far > 1.5*one_way_far and far > 3*facing        # 0.205 two-sided against 0.122 one-way


def test_an_empty_side_is_flagged_not_scored():
    dense = evalc(M.circle_x(1.0), M.K, tnodes(2048))[0]
    small_above = M.circle_x(0.05, centre=1.5j)                           # every stored point is nearest the facing side
    facing, far, empty = scoring.two_sided_sides(small_above, dense)
    assert empty == ['far'] and np.isnan(far) and np.isfinite(facing)


def test_the_toy_measure_has_a_sampling_floor_that_the_polygon_distance_removes():
    dense = evalc(M.circle_x(1.0), M.K, tnodes(2048))[0]
    assert M.bdry_err(M.circle_x(1.0), dense) == pytest.approx(0.006136, abs=1e-5)     # a perfect fit does not score zero
    assert max(scoring.two_sided_sides(M.circle_x(1.0), dense)[:2]) < 0.0062
    assert scoring.curve_error(M.circle_x(1.0), dense) < 1e-5
    assert scoring.curve_error(M.circle_x(1.1), dense) == pytest.approx(0.1, abs=1e-4)
