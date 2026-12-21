"""Clean scattered fields of one sensing setting, on the exact truth curves, with a doubling check.

Generator: the nodal Kress solver on the CPU (``bem_inverse.continuation.forward.solve``, reference
kernels), frame by frame, on the exact Fourier curve of that frame and its antennas. As in the
benchmark, the fields are computed at two node counts and must agree; the finer one is kept. The
fits use another discretisation (modal Muller). Only this module and the scoring read the truth.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.truth_data --setting B --run-date 2026-12-21 --workers 16
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from time import perf_counter

from .parallel import guarded_map, one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse.continuation import forward as F  # noqa: E402

from . import scene as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'results/bem/space_time_shapes'
NODES, TOLERANCE = (512, 1024), 1e-8
MODULES = ('experiments/fit_space_time_shapes/scene.py', 'experiments/fit_space_time_shapes/truth_data.py')


def frame_fields(task):
    """Scattered field of one frame at one node count, axes (frequency, trace)."""
    setting_name, index, nodes = task
    setting = S.SETTINGS[setting_name]()
    frame = setting.frames[index]
    truth, acquisition = setting.truth(frame), frame.acquisition()
    return np.stack([F.solve(truth, k, S.CONTRAST, acquisition, nodes, execution_backend='cpu').prediction.reshape(-1)
                     for k in S.WAVENUMBERS])


def generate(setting_name, workers=1, nodes=NODES, tolerance=TOLERANCE):
    """Record with the clean fields (finer node count) and the doubling check."""
    setting = S.SETTINGS[setting_name]()
    started = perf_counter()
    tasks = [(setting_name, frame.index, n) for n in nodes for frame in setting.frames]
    fields = np.array(guarded_map(frame_fields, tasks, workers)).reshape(len(nodes), len(setting.frames),
                                                                         len(S.WAVENUMBERS), -1)
    coarse, clean = fields
    by_frame = np.linalg.norm(coarse-clean, axis=2)/np.linalg.norm(clean, axis=2)           # (frame, frequency)
    by_frequency = np.linalg.norm(coarse-clean, axis=(0, 2))/np.linalg.norm(clean, axis=(0, 2))
    passed = bool(np.isfinite(by_frame).all() and by_frame.max() <= tolerance)
    return dict(
        setting=setting.name, frames=len(setting.frames), traces_per_frame=setting.frames[0].traces,
        length_unit_m=S.A_METRES, wavenumbers=list(S.WAVENUMBERS), contrast=S.CONTRAST,
        frequencies_hz=[S.frequency_hz(k) for k in S.WAVENUMBERS],
        times=[frame.time for frame in setting.frames],
        sources=[frame.sources.tolist() for frame in setting.frames],
        receivers=[frame.receivers.tolist() for frame in setting.frames],
        pose=[dict(offset=[frame.offset.real, frame.offset.imag], angle=frame.angle) for frame in setting.frames],
        truth_real=[setting.truth(frame).coefficients.real.tolist() for frame in setting.frames],
        truth_imag=[setting.truth(frame).coefficients.imag.tolist() for frame in setting.frames],
        clean_real=clean.real.tolist(), clean_imag=clean.imag.tolist(),
        rms_field=np.sqrt(np.mean(np.abs(clean)**2, axis=(0, 2))).tolist(),
        doubling=dict(passed=passed, nodes=list(nodes), tolerance=tolerance, kept=nodes[-1],
                      largest_by_frame_and_frequency=float(by_frame.max()),
                      by_frequency=by_frequency.tolist(), by_frame_and_frequency=by_frame.tolist()),
        generator='nodal_kress, CPU reference kernels, bem_inverse.continuation.forward.solve on the exact curve',
        code=code_state(), seconds=perf_counter()-started, workers=workers)


def code_state():
    def git(*arguments):
        return subprocess.run(('git', *arguments), cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return dict(head=git('rev-parse', 'HEAD'), solvers_changed=bool(git('status', '--porcelain', '--', 'solvers')),
                sha256={name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in MODULES})


def path(setting_name, run_date):
    return OUT/run_date/f'setting_{setting_name}'/'truth_data.json'


def load(setting_name, run_date):
    """Clean fields with axes (frame, frequency, trace), and the record. Refuses unqualified data."""
    record = json.loads(path(setting_name, run_date).read_text())
    if not record['doubling']['passed']:
        raise ValueError('The truth data did not pass the doubling check.')
    return np.array(record['clean_real'])+1j*np.array(record['clean_imag']), record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', required=True, choices=sorted(S.SETTINGS))
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--workers', type=int, default=1)
    arguments = parser.parse_args()
    target = path(arguments.setting, arguments.run_date)
    if target.exists():
        raise SystemExit(f'{target} exists; truth data are generated once.')
    record = generate(arguments.setting, arguments.workers)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, indent=1))
    check = record['doubling']
    print(f"setting {record['setting']}: {record['frames']} frames, N{check['nodes'][0]} vs N{check['nodes'][1]} "
          f"largest relative difference {check['largest_by_frame_and_frequency']:.2e} "
          f"(tolerance {check['tolerance']:.0e}): {'passed' if check['passed'] else 'FAILED'}; "
          f"{record['seconds']:.0f} s on {record['workers']} workers; wrote {target.relative_to(ROOT)}")
    return 0 if check['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
