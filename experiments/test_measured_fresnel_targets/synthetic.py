"""Activity 37: the six synthetic rows of the test run, made with the exact series.

Three scenes of circles that are not the published targets, in the eight-transmitter layout at 5 GHz.
Each is written as a table in the measured format with a known factor, then read back through the
same reader as the measured tables. The series share no code with the solver.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models import measured_rows as M
from experiments.predict_separated_rods import cylinder_series as rods
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.verify_nested_forward import nested_cylinder_series as nested

VIEWS, TRANSMITTERS = 8, (1, 4)
NOISE, SEED = .05, 20261202
GAIN = .37*np.exp(1.1j)                          # the known factor both stored columns carry
# (centre x, centre y, radius, relative permittivity), metres; "rule" is the layout the table is made in
SCENES = {
    "one_disk": dict(rule="labels", bodies=((.018, -.012, .022, 2.2),)),
    "nested": dict(rule="cc_csi", bodies=((-.008, .006, .034, 1.6), (.002, .012, .011, 2.7))),
    "two_apart": dict(rule="labels", bodies=((-.032, .014, .013, 2.8), (.022, -.010, .024, 1.5))),
}


def clean_field(name, k, sources, receivers):
    """Scattered field of a scene for unit line sources, shape (sources, receivers)."""
    bodies = SCENES[name]["bodies"]
    if name == "nested":
        (hx, hy, hr, he), (cx, cy, cr, ce) = bodies
        return nested.scattered_field((hx, hy), hr, he, (cx, cy), cr, ce, k, sources, receivers)
    return rods.scattered_field([b[:2] for b in bodies], [b[2] for b in bodies], [b[3] for b in bodies],
                                k, sources, receivers)


def write_table(path, name):
    """One synthetic table in the measured row order: transmitter, then receiver label ascending."""
    rule = SCENES[name]["rule"]
    sources, receivers = R.positions_m(VIEWS, rule)
    k = M.wavenumber(R.GHZ)
    clean = clean_field(name, k, sources, receivers)
    scan = M.unit_field(k, np.linalg.norm(receivers-sources[0], axis=1))   # one empty-scene scan, copied
    lines, record = [], dict(rule=rule, gain=M.pair(GAIN), noise=NOISE, noise_rms={})
    for s in range(VIEWS):
        slots = np.array(sorted((R.RING//VIEWS*s+angle) % R.RING for angle in range(R.ARC[0], R.ARC[1]+1)))
        field = clean[s, slots]
        rng = np.random.default_rng([SEED, list(SCENES).index(name), s])
        noise = (rng.standard_normal(len(field))+1j*rng.standard_normal(len(field)))/np.sqrt(2)
        noise *= NOISE*np.sqrt(np.mean(np.abs(field)**2))
        record["noise_rms"][str(s+1)] = float(np.sqrt(np.mean(np.abs(noise)**2)))
        incident = scan[(slots-R.RING//VIEWS*s) % R.RING]
        total, stored_incident = np.conj(GAIN*(field+noise+incident)), np.conj(GAIN*incident)   # exp(+i w t)
        lines += [f"{s+1} {slot+1} {R.GHZ:.1f} {t.real:.15e} {t.imag:.15e} {i.real:.15e} {i.imag:.15e}"
                  for slot, t, i in zip(slots, total, stored_incident)]
    Path(path).write_text("\n".join(lines)+"\n")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    (args.output/"tables").mkdir(parents=True, exist_ok=False)
    (args.output/"inputs").mkdir()
    manifest = dict(schema=R.SCHEMA, frequency_ghz=R.GHZ, transmitters=list(TRANSMITTERS), scenes={}, rows={})
    for name, scene in SCENES.items():
        path = args.output/"tables"/f"{name}.txt"
        made = write_table(path, name)
        table = R.FoamTable(path, VIEWS, scattered_open=True)
        calibration = R.calibrate(table)
        manifest["scenes"][name] = dict(
            made=made, bodies=[list(b) for b in scene["bodies"]], table_sha256=table.sha256, checks=table.check(),
            rule_read=calibration["chosen"], rule_recovered=calibration["chosen"] == scene["rule"],
            factor_error=abs(calibration["factor"]-GAIN)/abs(GAIN), incident_misfit=calibration["misfit"])
        for view in TRANSMITTERS:
            case = f"{name}_tx{view:02d}"
            manifest["rows"][case] = dict(
                scene=name, transmitter_label=view,
                sha256=R.write_row(args.output/"inputs"/f"{case}.npz", case, name, view, table, calibration))
    M.write_json(args.output/"manifest.json", manifest)
    print(json.dumps({name: (s["rule_recovered"], s["factor_error"]) for name, s in manifest["scenes"].items()}))


if __name__ == "__main__":
    main()
