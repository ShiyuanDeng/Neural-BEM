"""The reconciled final cohort of the single-view comparison, and the release of its neutral inputs.

`draw` computes the cohort from the original split and the recorded historical exposures, with no
archive access. `export` writes the observation files of both conditions for that cohort and a
manifest of their hashes. Truth is not read or written here. Rules:
docs/iterations/recover_multiple_interfaces/12_run_final_single_view_comparison/plan.md.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/'reconstruct_single_view'))
import neutral_inputs as N  # noqa: E402  the original split and the input writer, unchanged

OUT = ROOT/'results/multiple_interfaces/2026-12-01_run_final_single_view_comparison'
# Case IDs named in two archived inspection logs. IDs only; what the logs say about a case is not recorded here.
EXPOSURE_LOGS = {
    '71668b38cd068c6ad6a0cd26fec4b54737ab0c285c2bdcebbe13400824776aba':
        (3, 7, 9, 10, 11, 12, 13, 16, 18, 21, 22, 25, 81, 88, 448, 542, 715, 864, 887, 921, 1062, 1120, 1178),
    '9e4539080ed6f4e33d22d6d0faff04aa2eee22b1e7b7a01405785ce9e00bc01b':
        (2, 3, 8, 81, 328, 353, 448, 542, 543, 619, 715, 864, 887, 1008, 1062, 1072, 1120, 1164),
}
CONDITIONS = dict(evaluation=0.0, evaluation_noise05=0.05)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def cohort():
    """Drop exposed cases from the evaluation order; fill from the reserve order, first untouched first."""
    original = N.split()
    exposed = sorted(set().union(*EXPOSURE_LOGS.values()))
    kept = [i for i in original['evaluation'] if i not in exposed]
    untouched = [i for i in original['reserve'] if i not in exposed]
    need = len(original['evaluation'])-len(kept)
    final, reserve = kept+untouched[:need], untouched[need:]
    lists = dict(evaluation=final, reserve=reserve)
    return dict(
        schema='final-cohort/1', rule='remove recorded exposures from the evaluation order, then append the first untouched reserve cases',
        original=dict(evaluation=original['evaluation'], reserve=original['reserve'], development=original['development'],
                      generator='experiments/reconstruct_single_view/neutral_inputs.py',
                      generator_sha256=hashlib.sha256((HERE.parent/'reconstruct_single_view/neutral_inputs.py').read_bytes()).hexdigest()),
        exposure_logs_sha256=list(EXPOSURE_LOGS), exposed_case_ids=exposed,
        removed_from_evaluation=[i for i in original['evaluation'] if i in exposed],
        removed_from_reserve=[i for i in original['reserve'] if i in exposed],
        substitutes=untouched[:need], final=lists, final_case_ids=[N.case_id(i) for i in final],
        final_sha256=digest(lists), sizes=dict(evaluation=len(final), reserve=len(reserve)))


def draw():
    OUT.mkdir(parents=True, exist_ok=True)
    record = cohort()
    (OUT/'cohort.json').write_text(json.dumps(record, indent=2)+'\n')
    print('final evaluation', record['final']['evaluation'])
    print('final cohort sha256', record['final_sha256'])


def export():
    record = json.loads((OUT/'cohort.json').read_text())
    if record != cohort():
        raise ValueError('cohort.json does not match the rule; nothing exported.')
    if (OUT/'release_manifest.json').exists():
        raise FileExistsError('The cohort is already released; a release is never overwritten.')
    archive = N.load_archive()
    release = dict(schema='final-release/1', cohort_sha256=record['final_sha256'], input_schema=N.INPUT_SCHEMA,
                   archive_sha256=N.ARCHIVE_SHA256, transmitter_index=N.TRANSMITTER, conditions={})
    for name, level in CONDITIONS.items():
        manifest = N.export(record['final']['evaluation'], OUT/'inputs'/name, archive=archive, noise_level=level)
        release['conditions'][name] = dict(noise_level=level, folder=f'inputs/{name}', order=record['final_case_ids'],
                                           files={case: entry['sha256'] for case, entry in manifest['cases'].items()})
    (OUT/'release_manifest.json').write_text(json.dumps(release, indent=2)+'\n')
    print('released', {name: len(entry['files']) for name, entry in release['conditions'].items()})
    print('release manifest sha256', hashlib.sha256((OUT/'release_manifest.json').read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=('draw', 'export'))
    {'draw': draw, 'export': export}[parser.parse_args().step]()
