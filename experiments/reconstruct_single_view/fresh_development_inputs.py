"""Lock and export the activity 09 fresh SingleTX development slice."""

import argparse
import hashlib
import io
import json
import os
import pickle
import pickletools
import struct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from experiments.reconstruct_single_view import neutral_inputs as original


ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs"
LOCK = INPUTS / "draw.json"
# ID-only union from historical named examples, after removing the entire original exclusion set.
ADDITIONAL = (328, 715, 921, 1062, 1072, 1120, 1164, 1178)
GENERATOR_SHA256 = "35239a44f72e9d02c4c0dcfe8dde5719a918c05e7c67952a2158ef3577087464"
DRAW_COMMIT = "94033088012cf0c1a788ed14c181a77485795d48"
DRAW_SHA256 = "07150f72de144765f29ce383154b492aed1d55312b0f8903de0ab50738e4c14d"
# SHA-256 of all 1,081 pickle metadata bytes, omitting ndarray payloads.
LAYOUT_SHA256 = "9b3376773ed46e79e2fa334090fd69a09031ac1378bc6180750b3102860dc057"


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


class ArraySpan:
    """Layout recorded by numpy.ndarray's protocol-4 pickle state."""

    def __setstate__(self, state):
        version, self.shape, self.dtype, fortran, location = state
        self.offset, size = struct.unpack("<QQ", location)
        if version != 1 or fortran or self.dtype.hasobject or size != self.dtype.itemsize * np.prod(self.shape):
            raise ValueError("Unsupported release array layout")

    def read(self, fd, index=None):
        shape = self.shape if index is None else self.shape[1:]
        size = int(np.prod(shape)) * self.dtype.itemsize
        offset = self.offset if index is None else self.offset + index * size
        return np.frombuffer(os.pread(fd, size, offset), dtype=self.dtype).reshape(shape)


class LayoutReader(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ("numpy._core.multiarray", "_reconstruct"):
            return lambda *args: ArraySpan()
        if (module, name) == ("numpy", "ndarray"):
            return np.ndarray
        if (module, name) == ("numpy", "dtype"):
            return np.dtype
        raise ValueError("Unexpected global in the release layout")


def release_layout(stream):
    """Decode shapes and shared scalar parameters. Seek across every numeric array."""
    layout = bytearray()
    metadata = bytearray()
    while True:
        start = stream.tell()
        op = pickletools.code2op[stream.read(1).decode("latin1")]
        if op.name in ("BINBYTES", "SHORT_BINBYTES"):
            size = int.from_bytes(stream.read(4 if op.name == "BINBYTES" else 1), "little")
            if size > 1:
                offset = stream.tell()
                metadata.extend(os.pread(stream.fileno(), offset - start, start))
                stream.seek(size, os.SEEK_CUR)
                # Substitute (offset, length) for numpy's raw bytes.
                layout.extend(pickle.SHORT_BINBYTES + bytes([16]) + struct.pack("<QQ", offset, size))
                continue
            stream.seek(size, os.SEEK_CUR)  # one-byte numpy type marker
        elif op.arg:
            op.arg.reader(stream)
        encoded = os.pread(stream.fileno(), stream.tell() - start, start)
        metadata.extend(encoded)
        if op.name != "FRAME":  # removing payloads changes the original frame lengths
            layout.extend(encoded)
        if op.name == "STOP":
            break
    if digest(metadata) != LAYOUT_SHA256:
        raise ValueError("The serialized release layout changed")
    return LayoutReader(io.BytesIO(layout)).load()


def selected_archive(indices):
    if list(indices) != draw()["ordered_indices"]:
        raise ValueError("Source reads are restricted to the locked fresh slice")
    # The retained activity 06 verification covered the complete release. A new
    # full-file read here would include unrelated scenes. Bind that receipt to
    # this same unchanged local file, then verify its metadata and row layout.
    provenance = json.loads(original.ARCHIVE.with_name("provenance.json").read_text())
    if provenance["sha256"] != original.ARCHIVE_SHA256:
        raise ValueError("Unexpected release provenance")
    with original.ARCHIVE.open("rb", buffering=0) as stream:
        fd = stream.fileno()
        stat = os.fstat(fd)
        if (stat.st_size != provenance["uncompressed_bytes"] or stat.st_ino != 37647965
                or stat.st_ctime_ns // 10**9 != 1791155305):
            raise ValueError("Source differs from the local file already verified for activity 06")
        layout = release_layout(stream)
        spans = layout["data"]
        data = {key: spans[key].read(fd) for key in ("x_dom", "y_dom", "xy_t")}
        expected = {"E_s_real": (1200, 32, 16), "E_s_imag": (1200, 32, 16),
                    "epsilon_gt": (1200, 64, 64)}
        for key, shape in expected.items():
            if spans[key].shape != shape:
                raise ValueError(f"Unexpected release shape for {key}")
            data[key] = {i: spans[key].read(fd, i) for i in indices}
        if os.fstat(fd).st_ctime_ns != stat.st_ctime_ns:
            raise ValueError("Source changed during export")
    return dict(params=layout["params"], data=data)


def export():
    expected_lock = json_bytes(draw())
    relative_lock = str(LOCK.relative_to(ROOT))
    published = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{DRAW_COMMIT}:{relative_lock}"])
    if LOCK.read_bytes() != expected_lock or published != expected_lock or digest(published) != DRAW_SHA256:
        raise ValueError("Fresh draw differs from the published lock")
    record = json.loads(published)
    indices = record["ordered_indices"]
    identity = dict(set="fresh_development", draw_commit=DRAW_COMMIT, draw_sha256=DRAW_SHA256,
                    ordered_case_ids=record["ordered_case_ids"])
    names = ["fresh_development", "fresh_development_noise05", "truth_scoring_only"]
    products = [*names, *(name + "_manifest.json" for name in names[:2])]
    if any((INPUTS / item).exists() for item in products):
        raise FileExistsError("Fresh export products already exist")

    archive = selected_archive(indices)
    with tempfile.TemporaryDirectory(dir=INPUTS, prefix=".fresh-export-") as scratch:
        tmp = Path(scratch)
        for name, noise in ((names[0], 0.0), (names[1], 0.05)):
            observation = original.export(indices, tmp / name, archive=archive, noise_level=noise)
            for case in observation["cases"].values():
                del case["scattered_norm"]
            observation.update(identity, condition=name)
            (tmp / f"{name}_manifest.json").write_bytes(json_bytes(observation))

        truth_folder = tmp / "truth_scoring_only/fresh_development"
        truth_folder.mkdir(parents=True)
        data = archive["data"]
        files = {}
        for index in indices:
            case = original.case_id(index)
            path = truth_folder / f"{case}.npz"
            # The original scorer writer is guarded for the old development
            # split. Keep its five fields, dtypes and axes on the separate lock.
            np.savez(path, case_id=case, release_sha256=original.ARCHIVE_SHA256,
                     relative_permittivity=np.asarray(data["epsilon_gt"][index], float),
                     scattered_all_transmitters=(data["E_s_real"][index] + 1j * data["E_s_imag"][index]).astype(complex),
                     sources_m=np.asarray(data["xy_t"], float))
            files[case] = dict(index=index, file=path.name, sha256=digest(path.read_bytes()))
        truth = dict(schema="singletx-scoring-truth/1", archive_sha256=original.ARCHIVE_SHA256,
                     cases=files, **identity)
        (truth_folder.parent / "fresh_development_manifest.json").write_bytes(json_bytes(truth))
        for item in products:
            (tmp / item).rename(INPUTS / item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["draw", "export"])
    if parser.parse_args().operation == "export":
        export()
    else:
        INPUTS.mkdir(parents=True, exist_ok=True)
        with LOCK.open("xb") as handle:
            handle.write(json_bytes(draw()))
