"""Checks of the parts' guards and helpers and of the launcher; no solve.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_parts.py -q
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import parts as Pa         # first: limits the threads
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.test_pools import circle, line, read

ROOT = Path(__file__).resolve().parents[2]
LAUNCH = ROOT/'experiments/quantify_shape_uncertainty/launch.sh'
STAND_IN = """#!/usr/bin/env bash
folder=$(dirname "$0")
echo "$3" >> "$folder/calls"
code=$(head -1 "$folder/codes")
sed -i 1d "$folder/codes"
[ -e "$folder/child" ] && sleep "$(cat "$folder/child")" &
exit ${code:-0}
"""
PARTS = ['label_refits', 'rule_refits', 'settle', 'family_c', 'family_d', 'settle_d', 'tables']


def e2_folder(folder, seed):
    folder.mkdir()
    (folder/'labels.json').write_text(json.dumps(dict(sizes=dict(starts=40), cases=[dict(seed=seed, layout='few', label='ambiguous', outcome='ambiguous')])))
    return folder


# --- the guards -------------------------------------------------------------------------------------------

def test_a_run_on_labelled_cases_needs_the_flag(tmp_path):
    e2 = e2_folder(tmp_path/'e2', 107)
    with pytest.raises(ValueError, match='test case'):
        Pa.Run(tmp_path, e2)
    assert Pa.Run(tmp_path, e2, test_seeds=True).cases == [(107, 'few')]
    given = str(tmp_path), str(e2), False, (107, 'few')
    for function, rest in ((Pa.refit_task, ('start_0000', 'A')), (Pa.settle_task, ('check', 'start_0000', 'cut', 'A')), (Pa.family_c_task, ('start_0000', 'cut'))):
        with pytest.raises(ValueError, match='test case'):
            function((*given, *rest))


def test_the_program_refuses_test_seeds_in_a_throwaway_folder(tmp_path):
    e2, out = e2_folder(tmp_path/'e2', 107), tmp_path/'throwaway'
    ended = subprocess.run([sys.executable, '-m', 'experiments.quantify_shape_uncertainty.parts', 'label_refits', '--out', str(out), '--e2', str(e2), '--test-seeds'],
                           cwd=ROOT, env=dict(os.environ, PYTHONPATH='solvers:.'), capture_output=True, text=True)
    assert ended.returncode == 2 and 'never go into a throwaway folder' in ended.stderr and not out.exists()


def test_uncommitted_code_is_refused_outside_a_throwaway_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(Pa.I, 'uncommitted', lambda: ' M refit.py')
    out = Path('/nonexistent/run')
    monkeypatch.setattr(sys, 'argv', ['parts', 'tables', '--out', str(out), '--e2', str(tmp_path)])
    with pytest.raises(SystemExit) as stopped:
        Pa.main()
    assert stopped.value.code == 2 and 'uncommitted code' in capsys.readouterr().err


def test_nothing_starts_when_an_input_is_wrong(tmp_path, monkeypatch, capsys):
    e2, out = e2_folder(tmp_path/'e2', 7), tmp_path/'throwaway'
    monkeypatch.setattr(Pa, 'run_part', lambda *a, **k: pytest.fail('a task was scheduled'))
    for part in (*Pa.FUNCTIONS, 'tables'):
        monkeypatch.setattr(sys, 'argv', ['parts', part, '--out', str(out), '--e2', str(e2)])
        with pytest.raises(SystemExit) as stopped:
            Pa.main()
        assert stopped.value.code == 2 and 'nothing is started' in capsys.readouterr().err


def test_a_list_with_named_cases_is_refused_with_test_seeds(tmp_path, monkeypatch):
    e2 = e2_folder(tmp_path/'e2', 107)
    (tmp_path/'d_list.json').write_text(json.dumps(dict(named=[[107, 'few']], cases=[])))
    run = Pa.Run(tmp_path, e2, test_seeds=True)
    monkeypatch.setattr(Pa.I, 'FROZEN_LIST', Pa.I.list_digest(run))
    with pytest.raises(ValueError, match='development runs only'):
        Pa.I.check_list(run)


# --- the helpers --------------------------------------------------------------------------------------------

def worked(factorisations, seconds=1.):
    none = dict(R.NO_WORK)
    return dict(work=dict(none, factorisations=factorisations, failed_solves=1), work_fine=dict(none, factorisations=5), seconds=seconds, fine_seconds=.5)


def stand_in(argument):
    return dict(outcome=argument, minimum=None, file=None) if argument else dict(outcome=None, minimum=True, file=None)


def test_a_part_runs_to_its_end_and_leaves_its_state(tmp_path, monkeypatch):
    run = Pa.Run(tmp_path, e2_folder(tmp_path/'e2', 7))
    monkeypatch.setitem(Pa.FUNCTIONS, 'family_d', stand_in)
    monkeypatch.setattr(Pa, 'tasks_of', lambda run, part: {((7, 'few'), 'start_0000'): R.EDGE, ((7, 'few'), 'start_0001'): None})
    assert Pa.run_tasks_of(run, 'family_d', 1)
    state = json.loads((tmp_path/'family_d.state.json').read_text())
    assert (state['ended'], state['tasks'], state['outcomes']) == ('all fits ended', 2, {R.EDGE: 1, 'minimum': 1})


def test_work_counts_second_starts_apart():
    once, twice = dict(worked(100), ends=dict(nearest=worked(100))), dict(worked(300, 4.), ends=dict(nearest=worked(100), cut=worked(200, 2.)))
    total = Pa.work_of([once, twice], attempts=True)
    assert (total['records'], total['attempts'], total['second_starts'], total['second_start_factorisations'], total['second_start_seconds']) == (2, 3, 1, 205, 2.5)
    assert total['fit']['factorisations'] == 400 and total['fine']['factorisations'] == 10 and total['fit']['failed_solves'] == 2 and total['slowest'] == 4.
    assert Pa.work_of([])['fit'] == R.NO_WORK


def test_a_rare_end_is_followed_to_its_group():
    lines = dict(start_0001=line(circle(0.030), 20.), start_0002=line(circle(0.030), 20.), start_0009=line(circle(0.036), 22.))
    found, = Pa.rare((1, 'few'), lines, read(lines))
    assert (found['name'], found['group'], found['outcome']) == ('start_0009', 'start_0009', [R.CANDIDATE, None])
    assert np.isclose(found['weights']['fit'][P.FLAT], 1/(1+np.exp(1)))
    lines['start_0009'] = dict(line(circle(0.036), outcome=R.EDGE))
    found, = Pa.rare((1, 'few'), lines, read(lines))
    assert (found['group'], found['weights'], found['pool'], found['outcome'][0]) == (None, None, P.PARTIAL, R.EDGE)


def test_packed_tables_round_H_alone():
    third = 1/3
    assert Pa.one_line(dict(a=[third, (2, None)], b={3: True}, H=[[third]], c=dict(H_fine=[third], w=third))) == dict(
        a=[third, [2, None]], b={'3': True}, H=[[0.3333333333]], c=dict(H_fine=[0.3333333333], w=third))


# --- the launcher ---------------------------------------------------------------------------------------------

@pytest.fixture
def launch(tmp_path):
    """Launch in a throwaway folder with a stand-in for Python: launch(codes) gives the ended process."""
    run = tmp_path/'throwaway'
    run.mkdir()
    (run/'python').write_text(STAND_IN)
    (run/'python').chmod(0o755)
    (run/'d_list.json').write_text('{}')

    def start(*codes, options=(), folder=run):
        (run/'codes').write_text(''.join(f'{c}\n' for c in codes))
        (run/'calls').write_text('')
        return subprocess.run(['bash', str(LAUNCH), 'x', '1', *options], capture_output=True, text=True,
                              env=dict(os.environ, RUN=str(folder), E2='e2', E2_PYTHON=str(run/'python'), RELAUNCH_WAIT='0'))
    start.run = run
    return start


def test_the_launcher_runs_the_parts_in_order_and_goes_on_after_a_killed_worker(launch):
    state, calls = lambda: (launch.run/'launch.state').read_text(), lambda: (launch.run/'calls').read_text().split()
    assert launch().returncode == 0 and state().startswith('done')
    assert len(calls()) == 7
    assert launch(0, 7, 7).returncode == 0 and len(calls()) == 9
    assert launch(7, 7, 7).returncode == 7 and state().startswith('failed at label_refits with exit 7')
    assert launch(0, 0, 8).returncode == 8 and len(calls()) == 3 and state().startswith('tasks are parked in settle')
    assert launch(0, 3).returncode == 3 and state().startswith('stopped in rule_refits')
    (launch.run/'stop').touch()
    assert launch().returncode == 3 and calls() == []
    log = (launch.run/'launch.log').read_text()
    assert [name for name in PARTS if f'=== {name} starts' in log] == PARTS


def test_the_launcher_refuses(launch):
    assert launch(options=('--anything',)).returncode == 5
    (launch.run/'d_list.json').unlink()
    missing = launch()
    assert missing.returncode == 6 and 'd_list.json is missing' in missing.stderr
    other = launch.run.parent/'run'                                     # not a throwaway folder: the list must be committed
    other.mkdir()
    (other/'d_list.json').write_text('{}')
    refused = launch(folder=other)
    assert refused.returncode == 6 and 'not committed' in refused.stderr and (launch.run/'calls').read_text() == ''


def test_one_launcher_a_folder(launch):
    (launch.run/'child').write_text('3')
    subprocess.run(['bash', '-c', f'RUN="{launch.run}" E2_PYTHON="{launch.run}/python" "{LAUNCH}" x 1 >/dev/null 2>&1'], stdin=subprocess.DEVNULL)
    refused = launch()
    assert refused.returncode == 2 and 'do not relaunch' in refused.stderr
