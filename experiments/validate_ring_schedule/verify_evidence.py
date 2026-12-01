"""Check that a checkout holds the frozen evidence of activity 18, with no live local directory.

Extract the three committed archives at the run root, then compare every hash in the release manifest,
the endpoint freeze and the freeze. No truth is used and nothing is solved.

    cd results/multiple_interfaces/2026-12-01_validate_the_revised_schedule
    for a in inputs maps trial_histories; do tar xzf $a.tar.gz; done
    python experiments/validate_ring_schedule/verify_evidence.py --root <that folder>
"""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def verify(root):
    release = json.loads((root/'release_manifest.json').read_text())
    freeze = json.loads((root/'freeze.json').read_text())
    endpoints = json.loads((root/'endpoint_freeze.json').read_text())
    bad = [f'input {case}' for case, f in release['files'].items() if sha(root/'inputs'/Path(f['file']).name) != f['sha256']]
    bad += [f'frozen {name}' for name, digest in freeze['files'].items() if sha(root/name) != digest]
    bad += [f'endpoint {key}/{name}' for key, files in endpoints['files'].items() for name, digest in files.items()
            if sha(root/'cases'/key/name) != digest]
    histories = sum((root/'cases'/key/'trajectory'/'result.json').is_file() for key in endpoints['files'])
    print(f'{len(release["files"])} inputs, {len(freeze["files"])} frozen files, {2*len(endpoints["files"])} endpoint files checked; '
          f'{histories} of {len(endpoints["files"])} trial histories present; {len(bad)} mismatches')
    for item in bad[:20]:
        print('  mismatch:', item)
    return not bad and histories == len(endpoints['files'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    raise SystemExit(0 if verify(parser.parse_args().root) else 1)
