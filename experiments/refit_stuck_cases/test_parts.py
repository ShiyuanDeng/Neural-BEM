"""Checks of the program's guards and of the launcher; no solve.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/refit_stuck_cases/test_parts.py -q
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from experiments.refit_stuck_cases import parts as Pa                  # first: limits the threads
from experiments.quantify_shape_uncertainty.test_parts import STAND_IN
from experiments.refit_stuck_cases.test_chain import SIZES, plant

ROOT = Path(__file__).resolve().parents[2]
LAUNCH = ROOT/'experiments/refit_stuck_cases/launch.sh'
E2 = 'results/active_sensing/2026-12-23_tell_missed_from_ambiguous'


def refused(monkeypatch, capsys, *arguments):
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(Pa, 'run_part', lambda *a, **k: pytest.fail('a task was scheduled'))
    monkeypatch.setattr(sys, 'argv', ['parts', *map(str, arguments)])
    with pytest.raises(SystemExit) as stopped:
        Pa.main()
    assert stopped.value.code == 2
    return capsys.readouterr().err


def test_the_program_refuses_labelled_seeds(tmp_path, monkeypatch, capsys):
    for part in Pa.PARTS:
        assert 'never go into a throwaway folder' in refused(monkeypatch, capsys, part, '--out', tmp_path/'throwaway', '--e2', E2, '--test-seeds')
        assert 'test case' in refused(monkeypatch, capsys, part, '--out', tmp_path/'throwaway', '--e2', E2)
    assert not any(tmp_path.iterdir())


def test_uncommitted_code_is_refused_outside_a_throwaway_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(Pa.I, 'uncommitted', lambda: ' M tasks.py')
    assert 'uncommitted code' in refused(monkeypatch, capsys, 'tables', '--out', '/nonexistent/run', '--e2', E2, '--test-seeds')


def test_nothing_starts_when_an_input_is_wrong(tmp_path, monkeypatch, capsys):
    e2 = plant(tmp_path/'e2')
    (tmp_path/'d.json').write_text(json.dumps(dict(sizes=SIZES, reference=str(tmp_path/'reference.json.gz'))))
    path = e2/'cases'/'seed0004_many'/'start_0001.json'
    path.write_text(path.read_text()+' ')
    for part in Pa.PARTS:
        assert 'nothing is started: cases/seed0004_many is not as E2' in refused(monkeypatch, capsys, part, '--out', tmp_path/'throwaway', '--e2', e2, '--development', tmp_path/'d.json')


# --- the launcher -----------------------------------------------------------------------------------------------------

@pytest.fixture
def launch(tmp_path):
    """Launch in a throwaway folder with a stand-in for Python: launch(codes) gives the ended process."""
    run = tmp_path/'throwaway'
    run.mkdir()
    (run/'python').write_text(STAND_IN.replace('echo "$3"', 'echo "$*" >> "$folder/arguments"\necho "$3"'))
    (run/'python').chmod(0o755)

    def start(*codes, options=(), **more):
        (run/'codes').write_text(''.join(f'{c}\n' for c in codes))
        (run/'calls').write_text('')
        return subprocess.run(['bash', str(LAUNCH), 'x', '3', *options], capture_output=True, text=True,
                              env=dict(os.environ, RUN=str(run), E2='e2', E2_PYTHON=str(run/'python'), RELAUNCH_WAIT='0', **more))
    start.run = run
    return start


def test_the_launcher_runs_the_parts_in_order_and_goes_on_after_a_killed_worker(launch):
    state, calls = lambda: (launch.run/'launch.state').read_text(), lambda: (launch.run/'calls').read_text().split()
    assert launch().returncode == 0 and state().startswith('done') and calls() == list(Pa.PARTS)
    assert launch(0, 7, 7).returncode == 0 and len(calls()) == len(Pa.PARTS)+2
    assert launch(7, 7, 7).returncode == 7 and state().startswith('failed at first_refits with exit 7')
    assert launch(0, 0, 8).returncode == 8 and len(calls()) == 3 and state().startswith('tasks are parked in extension_refits')
    assert launch(0, 3).returncode == 3 and state().startswith('stopped in settle_first')
    assert launch(0, 2).returncode == 2 and state().startswith('failed at settle_first with exit 2')
    (launch.run/'stop').touch()
    assert launch().returncode == 3 and calls() == []


def test_the_launcher_hands_on_its_options(launch):
    assert launch(options=('--anything',)).returncode == 5
    launch(DEVELOPMENT='a file.json')
    last = (launch.run/'arguments').read_text().splitlines()[-1]
    assert last.endswith(f'tables --out {launch.run} --e2 e2 --workers 3 --development a file.json')
    launch(options=('--test-seeds',))
    assert (launch.run/'arguments').read_text().splitlines()[-1].endswith('--workers 3 --test-seeds')


def test_one_launcher_a_folder(launch):
    (launch.run/'child').write_text('3')
    subprocess.run(['bash', '-c', f'RUN="{launch.run}" E2_PYTHON="{launch.run}/python" "{LAUNCH}" x 1 >/dev/null 2>&1'], stdin=subprocess.DEVNULL)
    again = launch()
    assert again.returncode == 2 and 'do not relaunch' in again.stderr
