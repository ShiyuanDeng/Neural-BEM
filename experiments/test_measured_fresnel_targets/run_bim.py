"""Activity 37: the eispy2d Born iterative method on neutral Fresnel row files.

The method of experiments/single_view_development_baselines/classical.py, unchanged: eispy2d
BornIterativeMethod, LeastSquares with a relative spectral cutoff, a fixed number of updates, one real
contrast per pixel clipped to the row's range, incident field as the first total field. Only the layout
is new: the row's own grid, receivers, wavenumber and range, and a line source of any strength.

It reads the row file and nothing else: no truth, no scoring code. A row that fails is recorded and
gets no map. Each row runs in a fresh process, so its time and peak memory are its own.

eispy2d needs numba and statsmodels, so run it with the python that has them:
    PYTHONPATH=solvers:. OMP_NUM_THREADS=1 /home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python \
        experiments/test_measured_fresnel_targets/run_bim.py --inputs DIR --output DIR --updates 10 --cutoff 0.05
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import multiprocessing
import os
import resource
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

sys.dont_write_bytecode = True                  # nothing is written beside the borrowed libraries
for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[name] = "1"
os.environ.update(NUMBA_DISABLE_JIT="1", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")

import numpy as np  # noqa: E402
import scipy  # noqa: E402
from scipy.fft import fft2  # noqa: E402

from experiments.single_view_development_baselines.classical_geometry import NativeOperator, mom  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LIB = Path("/home/Haibing/projects/Gussian-scattering/baselines/eispy2d/lib")
sys.path.insert(0, str(LIB))
import bim  # noqa: E402
import configuration as cfg  # noqa: E402
import inputdata as ipt  # noqa: E402
import regularization as reg  # noqa: E402
import result as rst  # noqa: E402
import stopcriteria  # noqa: E402

METHOD = "bim"
SCHEMA = "fresnel-reconstruction/1"
GMRES = dict(rtol=1e-9, atol=0, restart=40, maxiter=10)      # fixed inside NativeOperator.predict
MODULES = ("experiments/test_measured_fresnel_targets/run_bim.py",
           "experiments/test_measured_fresnel_targets/fresnel_rows.py",
           "experiments/single_view_development_baselines/classical_geometry.py",
           "2D-MOM-ESI/src/mom_esi/solver.py")


class RowOperator(NativeOperator):
    """The SingleTX 64 x 64 volume operator for a row with a line source of any strength.

    The release kernels carry the SingleTX source factor i k eta0, and the release current scale is
    -i w eps0 h^2. Their product is k^2 h^2 up to the release's rounded constants. Here the factor is
    divided out of every kernel and the scale is k^2 h^2 with the row's wavenumber. So the incident field
    is incident_strength (i/4) H0(k r), the row's convention, and the data are used as stored.
    ``domain`` and ``predict`` are inherited unchanged. Vectors are the map raveled: row * n + column.
    """

    def __init__(self, row):
        grid_x, grid_y = np.asarray(row["grid_x_m"], float), np.asarray(row["grid_y_m"], float)
        step = (grid_x[-1]-grid_x[0])/(len(grid_x)-1)
        if (len(grid_x) != len(grid_y) or step <= 0 or not np.allclose(np.diff(grid_x), step, rtol=1e-9, atol=0)
                or not np.allclose(np.diff(grid_y), -step, rtol=1e-9, atol=0)):
            raise ValueError("Expected a square grid of equal steps: x ascending, y descending.")
        if float(row["background_relative_permittivity"]) != 1.0:
            raise ValueError("The operator is written for a background of relative permittivity 1.")
        self.x, self.y = np.meshgrid(grid_x, grid_y)            # [row, column]
        self.elements = self.x.shape
        self.n = len(self.x)
        k = float(row["wavenumber_per_m"])
        native = 1j*k*mom.ETA_0
        self.phi = mom._phi_kernel(self.n, k, step)/native       # (i/4) H0, disk average on the own cell
        self.scale = k**2*step**2
        # Top-left of a 2n-square period contains nonnegative offsets.
        padded = np.zeros((2*self.n, 2*self.n), dtype=complex)
        indices = np.arange(1-self.n, self.n) % (2*self.n)
        padded[np.ix_(indices, indices)] = self.phi*self.scale
        self.spectrum = fft2(padded)
        strength = complex(row["incident_strength"])
        self.uinc = (strength/native)*mom._green(row["sources_m"], self.x.ravel(), self.y.ravel(), k).T
        self.GS = (self.scale/native)*mom._green(row["receivers_m"], self.x.ravel(), self.y.ravel(), k)
        self.iterations = []


class BornAdapter(RowOperator):
    """eispy2d's operator interface on the row operator. As classical.py, with the bounds a parameter."""
    name = "Fresnel row 64x64 native MoM"

    def __init__(self, row, contrast_bounds):
        super().__init__(row)
        self.contrast_bounds = tuple(float(b) for b in contrast_bounds)

    def incident_field(self, resolution, configuration):
        return self.uinc.copy()

    def solve(self, *, scattered_field=None, total_field=None, linear_solver=None):
        # One real material parameter per pixel, jointly fitted to both quadratures.
        kernel = self.GS*total_field[:, 0]
        matrix = np.vstack((kernel.real, kernel.imag))
        data = scattered_field[:, 0]
        estimate = linear_solver.solve(matrix, np.r_[data.real, data.imag])
        return np.clip(estimate, *self.contrast_bounds)

    def contrast_image(self, coefficients, resolution):
        return np.reshape(coefficients, self.elements)

    def total_image(self, field, resolution):
        return field

    def scattered_field(self, contrast, total_field):
        return self.GS @ (contrast.reshape(-1, 1)*total_field)


class Forward:
    """eispy2d's forward-solver interface: the full forward solve of each update, and its row residual."""

    def __init__(self, adapter, measured):
        self.adapter, self.measured, self.residuals = adapter, measured, []

    def incident_field(self, resolution, configuration):
        return self.adapter.incident_field(resolution, configuration)

    def solve(self, inputdata, **kwargs):
        total, scattered = self.adapter.predict(inputdata.rel_permittivity-1)
        inputdata.total_field = total
        inputdata.scattered_field = scattered
        self.residuals.append(float(np.linalg.norm(scattered-self.measured)/np.linalg.norm(self.measured)))


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def settings(updates, cutoff, row):
    low, high = (float(v) for v in row["relative_permittivity_range"])
    background = float(row["background_relative_permittivity"])
    used = sorted(Path(m.__file__) for m in tuple(sys.modules.values())
                  if getattr(m, "__file__", None) and Path(m.__file__).parent == LIB)
    return dict(method="eispy2d BornIterativeMethod", updates=int(updates), regularizer="eispy2d LeastSquares",
                relative_spectral_cutoff=float(cutoff), contrast_bounds=[low-background, high-background],
                relative_permittivity_bounds=[low, high], real_material=True,
                initial_field="incident field, homogeneous background",
                source_convention="operator generalised to the row's line source; data used as stored",
                gmres=GMRES, cpu_threads=1, gpu=None,
                environment=dict(executable=sys.executable, python=sys.version.split()[0], numpy=np.__version__,
                                 scipy=scipy.__version__, numba_jit=False),
                libraries=dict(eispy2d=str(LIB), mom_esi=str(ROOT/"2D-MOM-ESI/src/mom_esi")),
                source_sha256={name: file_sha(ROOT/name) for name in MODULES},
                external_source_sha256={str(p): file_sha(p) for p in used})


def reconstruct(row, updates, cutoff):
    """The map of one row, the row residual after each update and the inner forward iterations."""
    case = str(row["case_id"])
    low, high = (float(v) for v in row["relative_permittivity_range"])
    background = float(row["background_relative_permittivity"])
    adapter = BornAdapter(row, (low-background, high-background))
    measured = row["scattered"].astype(complex)[:, None]
    forward = Forward(adapter, measured)
    side = np.ptp(np.asarray(row["sampling_box_m"], float), axis=0)
    # eispy2d keeps these as labels; the geometry that is used is the adapter's.
    config = cfg.Configuration(name=case, frequency=float(row["frequency_hz"]), wavelength_unit=False,
                               number_measurements=len(row["receivers_m"]), number_sources=1,
                               image_size=[float(side[1]), float(side[0])],
                               observation_radius=float(np.linalg.norm(row["receivers_m"], axis=1).mean()),
                               background_permittivity=background, background_conductivity=0.,
                               perfect_dielectric=True, good_conductor=False)
    data = ipt.InputData(name=case, configuration=config, resolution=adapter.elements,
                         scattered_field=measured, incident_field=adapter.uinc,
                         indicators=[rst.NUMBER_ITERATIONS, rst.NUMBER_EVALUATIONS])
    solver = bim.BornIterativeMethod(forward, reg.LeastSquares(cutoff=cutoff),
                                     stopcriteria.StopCriteria(max_iterations=updates))
    result = solver.solve(data, adapter, print_info=False)
    image = np.asarray(result.rel_permittivity, float)
    if (int(result.number_iterations) != updates or image.shape != adapter.elements
            or not np.all(np.isfinite(image) & (image >= low) & (image <= high))):
        raise ValueError("Invalid update count or permittivity.")
    return image, forward.residuals, adapter.iterations


def run(job):
    path, output, updates, cutoff = Path(job[0]), Path(job[1]), int(job[2]), float(job[3])
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    record = dict(method=METHOD, case_id=path.stem, utc=datetime.now(timezone.utc).isoformat())
    try:
        row = R.read_row(path)
        if str(row["case_id"]) != path.stem:
            raise ValueError("The row's case id differs from its file name.")
        record.update(input_sha256=row["sha256"], settings=settings(updates, cutoff, row))
        image, residuals, inner = reconstruct(row, updates, cutoff)
        np.savez_compressed(output/"map.npz", schema=SCHEMA, case_id=path.stem, method=METHOD,
                            relative_permittivity=image)
        record.update(status="ok", stop_reason=f"fixed_{updates}_updates",
                      work=dict(outer=updates, forward_gmres_inner=inner),
                      relative_row_residual_per_update=residuals, map_sha256=file_sha(output/"map.npz"))
    except Exception:
        record.update(status="failed", stop_reason="exception", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started,
                  peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,
                  notes="Time covers reading the row, building the operators and solving, not the imports. "
                        "Fresh CPU process, one thread.")
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["case_id"], record["status"], round(record["wall_seconds"], 2), round(record["peak_memory_gib"], 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--inputs", type=Path, required=True, help="folder of neutral row files")
    parser.add_argument("--output", type=Path, required=True, help="one folder per row is made here")
    parser.add_argument("--updates", type=int, required=True, help="fixed number of Born updates")
    parser.add_argument("--cutoff", type=float, required=True, help="relative spectral cutoff of the least squares")
    parser.add_argument("--only", nargs="*", help="case ids; default every row file")
    args = parser.parse_args()
    if args.updates < 1 or not 0 <= args.cutoff < 1:
        parser.error("Need at least one update and a cutoff in [0, 1).")
    paths = sorted(p for p in args.inputs.glob("*.npz") if not args.only or p.stem in args.only)
    if not paths:
        parser.error("No row file to run.")
    args.output.mkdir(parents=True, exist_ok=True)
    jobs = [(str(p), str(args.output/p.stem), args.updates, args.cutoff) for p in paths]
    with ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"),
                             max_tasks_per_child=1) as pool:
        for done in pool.map(run, jobs):
            print(*done, flush=True)


if __name__ == "__main__":
    main()
