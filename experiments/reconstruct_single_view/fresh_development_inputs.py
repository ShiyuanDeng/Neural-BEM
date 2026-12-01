"""Lock and export the activity 09 fresh SingleTX development slice."""

import argparse
import hashlib
import json
from pathlib import Path

from experiments.reconstruct_single_view import neutral_inputs as original


ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs"
LOCK = INPUTS / "draw.json"
# ID-only union from historical named examples, after removing the entire original exclusion set.
ADDITIONAL = (328, 715, 921, 1062, 1072, 1120, 1164, 1178)
GENERATOR_SHA256 = "35239a44f72e9d02c4c0dcfe8dde5719a918c05e7c67952a2158ef3577087464"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(record):
    return (json.dumps(record, indent=2) + "\n").encode()


def draw():
    if digest(Path(original.__file__).read_bytes()) != GENERATOR_SHA256:
        raise ValueError("Activity 06 generator differs from its frozen version")
    prior = original.split()
    excluded = set(original.QUARANTINE).union(*prior.values(), ADDITIONAL)
    order = sorted(set(range(1200)) - excluded,
                   key=lambda i: digest(original.SALT.format(index=i).encode("ascii")))
    indices = order[:24]
    return dict(schema="singletx-fresh-development-draw/1", source_count=1200,
                rank_by="ascending SHA-256 of ASCII salt with decimal zero-based index",
                salt=original.SALT, original_generator_sha256=GENERATOR_SHA256,
                base_exclusion="union of activity 06 quarantine + development + evaluation + reserve",
                original_sizes={k: len(v) for k, v in prior.items()},
                historical_additional_indices=ADDITIONAL, excluded_union_count=len(excluded),
                ordered_indices=indices, ordered_case_ids=[original.case_id(i) for i in indices],
                ordered_rank_sha256=[digest(original.SALT.format(index=i).encode("ascii")) for i in indices])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["draw"])
    parser.parse_args()
    INPUTS.mkdir(parents=True, exist_ok=True)
    with LOCK.open("xb") as handle:
        handle.write(json_bytes(draw()))
