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
def written(tmp_path, draw, name, mean_error=0.02, misfit=1.0, status='ok', seconds=10.0, **more):
    method, options = R.parse(name)
    fields = dict(status=status, reason=None if status == 'ok' else 'why', method=method, options=options,
                  seconds=seconds, cpu_seconds=seconds, counts=dict(solves=5, refused={}))
    if status == 'ok':
        fields.update(error=[mean_error]*4, error_without_floor=[mean_error/2]*4, mean_error=mean_error,
                      misfit=misfit, numbers_stored=17,
                      facing=[0.01]*4, far=[0.03]*4, facing_one_way=[0.01]*4, far_one_way=[0.02]*4,
                      empty_sides=[[], [], [], []], compressed_error=[mean_error]*4)
    fields.update(more)
    target = R.record_path(dict(setting='B', noise=0.05, draw=draw, run_date='test', name=name))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(fields))


def full_draw(tmp_path, draw, static_error=0.03125, table_error=0.015625, **changes):
    names, _ = R.task_names('B')
    for name in names:
        options = dict(mean_error=static_error if name == 'static' else table_error if name.startswith('table_leg') else 0.02)
        options.update(changes.get(name, {}))
        written(tmp_path, draw, name, **options)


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


# ---------- the two-sided side error ----------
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
