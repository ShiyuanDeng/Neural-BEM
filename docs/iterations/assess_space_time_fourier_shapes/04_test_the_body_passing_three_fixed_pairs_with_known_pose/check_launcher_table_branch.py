"""The coordinator's check before E3 starts: the launcher's copied table branch against a record the driver saved.

It runs ``run_judged.table_record`` for one saved table task of setting A (30% noise, draw 0, Legendre,
3 terms), on one worker and without writing a record, and prints the differences from the saved record.
It also prints the judged task lists and the size of the two-cycle time functions of setting C (no solve).

Run from the repository root:
    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/\
04_test_the_body_passing_three_fixed_pairs_with_known_pose/check_launcher_table_branch.py
"""
import json

from experiments.fit_space_time_shapes import run_judged as J
from experiments.fit_space_time_shapes import run_setting as R

import numpy as np

RUN_DATE = '2026-12-21'
SPEC = dict(setting='A', noise=0.3, draw=0, name='table_leg_nt3', run_date=RUN_DATE, solver='modal_muller', retry_errors=False)


def main():
    print(f"launcher sha256 {J.LAUNCHER['sha256']}")
    for setting, noise in (('A', 1.0), ('A', 0.6), ('A', 0.05), ('A', 0.1), ('C_turns0', 0.05), ('C_turns1', 0.05)):
        names, after = J.judged_names(setting, noise)
        print(f'judged tasks, setting {setting} at noise {noise:g}: {names}; the tables wait for {sorted(set(after.values()))}')
    R.model(SPEC['solver'])                           # the problem reads the model's wavenumbers
    for setting in ('C_turns0', 'C_turns1'):
        P, _, groups = R.problem(dict(setting=setting, noise=0.05, draw=0, run_date=RUN_DATE))
        shapes = [J.TIME_FUNCTIONS['four'](P.tt, count).shape for count in J.TWO_CYCLE_TERMS]
        print(f'setting {setting}: {P.W} frames, {len(groups)} group; two-cycle time functions {shapes}')

    saved = json.loads(R.record_path(SPEC).read_text())
    again = J.table_record(SPEC)
    print(f"\nthe copied table branch against the saved record of {SPEC['name']} (setting A, noise 0.3, draw 0)")
    print(f"status: saved {saved['status']}, again {again['status']}" + (f"; reason {again['reason']}" if again['reason'] else ''))
    for key in ('X', 'error', 'error_without_floor', 'start_error', 'compressed_error'):
        a, b = np.array(saved[key], float), np.array(again[key], float)
        print(f'{key}: shape {a.shape}, largest absolute difference {np.abs(a-b).max():.3e}')
    for key in ('misfit', 'reported_misfit', 'mean_error', 'time_terms', 'numbers_stored'):
        print(f'{key}: saved {saved[key]!r}, again {again[key]!r}, difference {again[key]-saved[key]:.3e}')
    print(f"counts: saved {saved['counts']}, again {again['counts']}")
    print(f"method and options: saved {saved['method']} {saved['options']}, again {again['method']} {again['options']}")
    keys = set(saved) ^ set(again)
    print(f"keys in one record only: {sorted(keys)}")
    print(f"module hashes equal: {saved['code']['sha256'] == again['code']['sha256']}; "
          f"seconds: saved {saved['seconds']:.0f}, again {again['seconds']:.0f}")


if __name__ == '__main__':
    main()
