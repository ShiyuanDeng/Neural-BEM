"""Frozen development-only eispy2d Born iterative baseline."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter
import traceback

sys.dont_write_bytecode = True
for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[key] = "1"
os.environ.update(NUMBA_DISABLE_JIT="1", MPLBACKEND="Agg", MPLCONFIGDIR="/tmp/singletx07_classical_mpl")

import numpy as np
import scipy
from classical_geometry import NativeOperator, verify_and_export
from classical_io import CASES, CLASSICAL, CONDITIONS, OLD, ROOT, file_sha, observation, write_json

LIB = Path("/home/Haibing/projects/Gussian-scattering/baselines/eispy2d/lib")
sys.path.insert(0, str(LIB))
import bim
import configuration as cfg
import inputdata as ipt
import regularization as reg
import result as rst
import stopcriteria

FREEZE = CLASSICAL / "settings.json"
UPDATES = 10
CUTOFF = 0.05


class BornAdapter(NativeOperator):
    """Translate eispy2d's operator interface to native line-source measurements."""
    name = "SingleTX 64x64 native MoM"

    def incident_field(self, resolution, configuration):
        return self.uinc.copy()

    def solve(self, *, scattered_field=None, total_field=None, linear_solver=None):
        # One real material parameter per native pixel, jointly fitted to both quadratures.
        kernel = self.GS * total_field[:, 0]
        matrix = np.vstack((kernel.real, kernel.imag))
        data = scattered_field[:, 0]
        estimate = linear_solver.solve(matrix, np.r_[data.real, data.imag])
        return np.clip(estimate, 0.0, 0.5)

    def contrast_image(self, coefficients, resolution):
        return np.reshape(coefficients, self.elements)

    def total_image(self, field, resolution):
        return field

    def scattered_field(self, contrast, total_field):
        return self.GS @ (contrast.reshape(-1, 1) * total_field)


class Forward:
    def __init__(self, adapter):
        self.adapter = adapter
        self.residuals = []

    def incident_field(self, resolution, configuration):
        return self.adapter.incident_field(resolution, configuration)

    def solve(self, inputdata, **kwargs):
        total, scattered = self.adapter.predict(inputdata.rel_permittivity - 1)
        inputdata.total_field = total
        inputdata.scattered_field = scattered
        self.residuals.append(float(np.linalg.norm(scattered-self.measured)/np.linalg.norm(self.measured)))


def settings():
    local = list(Path(__file__).parent.glob("classical*.py")) + [ROOT/"2D-MOM-ESI/src/mom_esi/solver.py"]
    modules = [Path(m.__file__) for m in tuple(sys.modules.values()) if getattr(m, "__file__", None)
               and Path(m.__file__).parent == LIB]
    return dict(method="eispy2d BornIterativeMethod", updates=UPDATES, regularizer="eispy2d LeastSquares",
                relative_spectral_cutoff=CUTOFF, contrast_bounds=[0,0.5], real_material=True,
                initial_field="native incident, homogeneous background", cpu_threads=1, gpu=None,
                environment=dict(executable=sys.executable, python=sys.version.split()[0],
                                 numpy=np.__version__, scipy=scipy.__version__, numba_jit=False),
                gmres=dict(rtol=1e-9, atol=0, restart=40, maxiter=10),
                source_sha256={str(p.relative_to(ROOT)):file_sha(p) for p in sorted(local)},
                external_source_sha256={str(p):file_sha(p) for p in sorted(modules)},
                input_manifests={c:file_sha(OLD/"inputs"/f"{c}_manifest.json") for c in CONDITIONS})


def run(condition, case):
    freeze = json.loads(FREEZE.read_bytes())
    if freeze["settings"] != settings():
        raise ValueError("Current code, environment or settings differ from the freeze")
    output = CLASSICAL / condition / case
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    receipt = dict(case_id=case, condition=condition, method="eispy2d_bim",
                   source_commit=freeze["source_commit"], settings_sha256=file_sha(FREEZE),
                   utc=datetime.now(timezone.utc).isoformat(), cpu_threads=1, gpu=None)
    try:
        obs, receipt["input_sha256"] = observation(condition, case)
        disc = BornAdapter(obs)
        forward = Forward(disc)
        forward.measured = obs["scattered"].astype(complex)[:, None]
        config = cfg.Configuration(name=case, frequency=float(obs["frequency_hz"]), wavelength_unit=False,
                                   number_measurements=32, number_sources=1, image_size=[2.,2.],
                                   observation_radius=3., background_permittivity=1., background_conductivity=0.,
                                   perfect_dielectric=True, good_conductor=False)
        data = ipt.InputData(name=case, configuration=config, resolution=disc.elements,
                             scattered_field=forward.measured, incident_field=disc.uinc,
                             indicators=[rst.NUMBER_ITERATIONS, rst.NUMBER_EVALUATIONS])
        solver = bim.BornIterativeMethod(forward, reg.LeastSquares(cutoff=CUTOFF),
                                         stopcriteria.StopCriteria(max_iterations=UPDATES))
        result = solver.solve(data, disc, print_info=False)
        image = np.asarray(result.rel_permittivity, float)
        if (int(result.number_iterations) != UPDATES or image.shape != (64,64)
                or not np.all(np.isfinite(image) & (image>=1.) & (image<=1.5))):
            raise ValueError("Invalid iteration count or permittivity")
        receipt.update(status="ok", stop_reason="fixed_10_updates",
                       work=dict(outer=int(result.number_iterations), forward_gmres_inner=disc.iterations),
                       relative_row_residual_per_update=forward.residuals,
                       wall_seconds=perf_counter()-started,
                       peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,
                       notes="Time includes reading/checking observation, building operators and solving. Fresh CPU process.")
        pred = output/"prediction.npz"
        np.savez_compressed(pred, schema="singletx-reconstruction/1", case_id=case, method=receipt["method"],
                            method_commit=receipt["source_commit"], relative_permittivity=image,
                            wall_seconds=receipt["wall_seconds"], receipts_json=json.dumps(receipt, allow_nan=False))
        receipt["prediction_sha256"] = file_sha(pred)
    except Exception:
        receipt.update(status="failed", stop_reason="exception", error=traceback.format_exc(),
                       wall_seconds=perf_counter()-started,
                       peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
    write_json(output/"result.json", receipt)
    if receipt["status"] == "failed":
        sys.exit(receipt["error"])
    print(case, condition, receipt["wall_seconds"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("freeze")
    sub.add_parser("operators")
    one = sub.add_parser("run")
    one.add_argument("condition", choices=CONDITIONS)
    one.add_argument("case", choices=CASES)
    args = parser.parse_args()
    CLASSICAL.mkdir(parents=True, exist_ok=True)
    if args.action == "freeze":
        source = subprocess.check_output(["git","log","-1","--format=%H","--",*settings()["source_sha256"]],cwd=ROOT,text=True).strip()
        for p,h in settings()["source_sha256"].items():
            from classical_io import sha
            if sha(subprocess.check_output(["git","show",f"{source}:{p}"],cwd=ROOT)) != h:
                raise ValueError(f"Unpublished reconstruction source: {p}")
        write_json(FREEZE, dict(source_commit=source, settings=settings()))
    elif args.action == "operators":
        obs, digest = observation("development","c0002")
        asset = CLASSICAL/"scene_free_geometry.npz"
        record = verify_and_export(obs, asset)
        write_json(CLASSICAL/"operator_check.json", dict(input_sha256=digest, asset_sha256=file_sha(asset), **record))
    else:
        run(args.condition, args.case)


if __name__ == "__main__":
    main()
