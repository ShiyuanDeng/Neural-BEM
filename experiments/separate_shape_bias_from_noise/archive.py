"""Access the released activity 08 controls. Verify each file before using it."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path("results/shape_uncertainty/2026-12-27_check_a_wider_shape_family")
INDEX = "2a1c27af7c82f535eb05880b556f4f81bba6b19bf8cde6661fc78b0d6eb6d439"
GROUPS = ("base_local", "plus2_local", "minus4_local", "plus2_search")
DRAWS = 100


def digest(data):
    return hashlib.sha256(data).hexdigest()


def hashes():
    data = (ROOT/"sha256.txt").read_bytes()
    if digest(data) != INDEX:
        raise ValueError("Different archive index")
    return {path: checksum for checksum, path in (row.split() for row in data.decode().splitlines())}


def load(index, name):
    data = (ROOT/name).read_bytes()
    if digest(data) != index[name]:
        raise ValueError(f"Changed input {name}")
    return gzip.decompress(data) if name.endswith(".gz") else data


def record(index, group, draw):
    if group not in GROUPS or draw not in range(DRAWS):
        raise ValueError((group, draw))
    stored = json.loads(load(index, f"records/{group}/{draw:03d}.json.gz"))
    name, arm = group.split("_")
    if stored["key"] != [name, arm, draw]:
        raise ValueError("Wrong observation")
    return stored["records"]


def scores(index):
    rows = {}
    for line in load(index, "scores.jsonl.gz").splitlines():
        pair = json.loads(line)
        group = pair["name"]+"_"+pair["arm"]
        if group in GROUPS:
            key = group, pair["draw"]
            if key in rows:
                raise ValueError("Duplicate score")
            rows[key] = pair
    if set(rows) != {(g, d) for g in GROUPS for d in range(DRAWS)}:
        raise ValueError("Incomplete score table")
    return rows
