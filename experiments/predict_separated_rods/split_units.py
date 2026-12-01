"""Residual of each saved prediction in both unit choices, from a finished run. No solves.

Added after the 1 December 2026 run to separate the two ways the conventions differ:
the source angle (which changes the prediction) and where the calibration factor is
applied (which only reweights the rows). Reads predictions.npz, writes units_split.csv.
"""
import argparse
import csv
from pathlib import Path

import numpy as np


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    run = parser.parse_args().run
    fields = np.load(run/'predictions.npz')
    rows = []
    for convention in ('old_fit', 'current_reader'):
        for scene in ('fitted', 'nominal'):
            for ghz in range(1, 9):
                key = f'{convention}__{scene}__{ghz}ghz'
                kress, measured, factor = (fields[f'{key}__{name}'] for name in ('kress128', 'measured', 'factor'))
                rows.append(dict(convention=convention, scene=scene, frequency_ghz=ghz,
                                 residual_measured_units=relative(factor*kress, measured),
                                 residual_unit_source_units=relative(kress, measured/factor),
                                 factor_magnitude_max_over_min=float(abs(factor).max()/abs(factor).min())))
    with (run/'units_split.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    gap = max(abs(r['residual_measured_units']-r['residual_unit_source_units']) for r in rows)
    print(f'largest change of a residual from the unit choice: {gap:.2e}')
    print(f'largest |factor| max/min across sources: {max(r["factor_magnitude_max_over_min"] for r in rows):.4f}')
