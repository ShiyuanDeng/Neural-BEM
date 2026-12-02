"""Activity 37: forward check of the BIM operator on one known synthetic disk. No inversion.

The disk is rasterised on the row's pixel centres, the row is predicted with run_bim's operator, and
the prediction is compared with the stored scattered values (the exact series plus noise). Two wrong
conventions are scored beside it, and the unchanged SingleTX operator is fed the same row in its own
source convention as a cross-check. For synthetic rows only; the disk is given on the command line.

    PYTHONPATH=solvers:. OMP_NUM_THREADS=1 /home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python \
        experiments/test_measured_fresnel_targets/check_bim_forward.py --row ROW.npz --disk X_M Y_M RADIUS_M EPS
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from experiments.test_measured_fresnel_targets import run_bim as B  # noqa: E402  sets one thread before numpy loads

import numpy as np  # noqa: E402


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def disk_map(grid_x, grid_y, disk, background=1.0):
    """relative_permittivity[row, column] at (grid_x[column], grid_y[row]): pixel centres inside the disk."""
    x, y = np.meshgrid(grid_x, grid_y)
    cx, cy, radius, eps = disk
    return np.where((x-cx)**2+(y-cy)**2 < radius**2, eps, background)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--row", type=Path, required=True)
    parser.add_argument("--disk", type=float, nargs=4, required=True, metavar=("X_M", "Y_M", "RADIUS_M", "EPS"))
    parser.add_argument("--output", type=Path, help="optional JSON file")
    args = parser.parse_args()
    row = B.R.read_row(args.row)
    measured = row["scattered"]
    image = disk_map(row["grid_x_m"], row["grid_y_m"], args.disk)
    operator = B.RowOperator(row)
    _, predicted = operator.predict(image-1)
    predicted = predicted[:, 0]

    # The unchanged SingleTX operator: source strength i k eta0, so the stored data times that strength.
    k = float(row["wavenumber_per_m"])
    native = 1j*k*B.mom.ETA_0
    old = B.NativeOperator({**row, "incident_strength": native})
    _, old_predicted = old.predict(image-1)
    old_predicted = old_predicted[:, 0]

    _, flipped = operator.predict(image[::-1]-1)
    _, swapped = operator.predict(image.T-1)
    out = dict(
        row=str(args.row), input_sha256=row["sha256"], disk=args.disk,
        pixels_inside=int((image != 1).sum()),
        raster_area_over_disk_area=float((image != 1).sum()*(row["grid_x_m"][1]-row["grid_x_m"][0])**2
                                         / (np.pi*args.disk[2]**2)),
        relative_misfit=relative(predicted, measured),
        wrong_conventions=dict(map_rows_reversed=relative(flipped[:, 0], measured),
                               map_transposed=relative(swapped[:, 0], measured),
                               prediction_conjugated=relative(predicted.conj(), measured),
                               data_times_single_tx_strength=relative(predicted, measured*native)),
        unchanged_single_tx_operator=dict(
            relative_misfit_to_rescaled_data=relative(old_predicted, measured*native),
            relative_difference_from_row_operator=relative(old_predicted/native, predicted),
            rounded_constants_k_squared_ratio=float(
                B.mom.ETA_0*B.mom.EPSILON_0*2*np.pi*float(row["frequency_hz"])/k)),
        forward_gmres_inner=operator.iterations[0])
    text = json.dumps(out, indent=2, allow_nan=False)
    print(text)
    if args.output:
        args.output.write_text(text+"\n")


if __name__ == "__main__":
    main()
