"""Fit one topology with a named schedule. The pinned activity 15 caller does the work; only its schedule changes.

A schedule sets the nodes per curve, the accepted moves per stage, the work cap and the inner start radius as a
fraction of the outer one. `original` is the pinned caller untouched. Names joined by '+' combine changes.
Rules: docs/iterations/recover_multiple_interfaces/17_revise_the_ring_schedule/plan.md.
"""
import argparse
import os
from pathlib import Path

if __name__ == "__main__":
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"

from bem_inverse import FourierCurve, RegionInterface, RegionScene
from experiments.diagnose_ring_recovery import fit_hypothesis as FH

ORIGINAL = dict(nodes=64, moves=11, work=160, inner_fraction=.5)
CHANGES = dict(original={}, nodes128=dict(nodes=128), moves33=dict(moves=33, work=480), inner375=dict(inner_fraction=.75))


def schedule(name):
    """The settings of a schedule name such as 'nodes128' or 'nodes128+moves33'."""
    settings = dict(ORIGINAL)
    for part in name.split("+"):
        settings.update(CHANGES[part])
    return settings


def initial_scene(hypothesis, box, background, interval, inner_fraction):
    """The pinned centred start, with the inner circle a chosen fraction of the outer one."""
    centre = complex(*box.mean(axis=0))
    radius = float(min(box[1]-box[0]))/4
    host = sum(interval)/2
    walls = [RegionInterface("outer", FourierCurve.circle(radius, centre), "host", "exterior")]
    materials = {"background": background, "host": host}
    regions = {"exterior": "background", "host": "host"}
    if hypothesis == "nested":
        walls.append(RegionInterface("inner", FourierCurve.circle(radius*inner_fraction, centre), "core", "host"))
        materials["core"] = (background+host)/2
        regions["core"] = "core"
    return RegionScene(tuple(walls), regions, materials, exterior="exterior")


def run(name, input_path, expected_sha256, hypothesis, output):
    settings = schedule(name)
    if settings != ORIGINAL:                      # the original schedule runs the pinned caller untouched
        FH.NODES, FH.MOVES_PER_STAGE, FH.MAX_WORK = settings["nodes"], settings["moves"], settings["work"]
        fraction = settings["inner_fraction"]
        FH.initial_scene = lambda h, box, background, interval: initial_scene(h, box, background, interval, fraction)
    return FH.run(input_path, expected_sha256, hypothesis, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schedule", required=True)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--hypothesis", required=True, choices=FH.HYPOTHESES)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run(args.schedule, args.input, args.input_sha256, args.hypothesis, args.output)
    raise SystemExit(int(result["status"] == "failed" or result["training_replay"]["status"] == "failed"))
