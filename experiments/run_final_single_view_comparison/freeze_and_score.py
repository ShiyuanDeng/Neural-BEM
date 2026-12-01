"""Freeze every output of the final comparison, then score it against truth.

`freeze` reads no truth. It checks every map of both conditions against the hashes its owner
published, validates it, and writes freeze.json. `score` refuses to run until that file is
committed and pushed; only then does it read the truth maps and the unseen transmitters of the
24 final cases. Rules: docs/iterations/recover_multiple_interfaces/12_run_final_single_view_comparison/plan.md.
"""
import os
for _name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[_name] = '1'
import argparse  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_run_final_single_view_comparison'
CONDITIONS = ('evaluation', 'evaluation_noise05')
# arm -> file inside a case folder. The first is the finalist; the others are scored against it.
ARMS = dict(
    finalist='method/selector/prediction.npz',
    bounded_raw='method/bounded_raw/prediction.npz',
    april='method/april/prediction.npz',
    april_clipped='method/prior09/april_clipped/prediction.npz',
    october='october.npz',
    october_clipped='april_bim_october/october_clipped.npz',
    bim='bim.npz',
    pool_april_bim='april_bim/prediction.npz',
    pool_april_bim_october='april_bim_october/prediction.npz')
METHOD_ARMS = dict(finalist='selector', bounded_raw='bounded_raw', april='april', april_clipped='april_clipped')
CONTROLS = tuple(arm for arm in ARMS if arm != 'finalist')
STRONG = ('april', 'october', 'bim', 'pool_april_bim', 'pool_april_bim_october')
RESAMPLES, SEED = 10000, 20261201


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(('git',)+args, capture_output=True, text=True, cwd=ROOT)


def freeze(release_sha, receipts_sha):
    release = json.loads((RUN/'release_manifest.json').read_text())
    if sha_file(RUN/'release_manifest.json') != release_sha or sha_file(RUN/'method_receipts.json') != receipts_sha:
        raise ValueError('The release manifest or the method receipts are not the expected files.')
    receipts = {(p['condition'], p['case_id']): p for p in json.loads((RUN/'method_receipts.json').read_text())['packages']}
    entries, failures = [], []
    for condition in CONDITIONS:
        for case in release['conditions'][condition]['order']:
            folder, input_sha = RUN/'cases'/condition/case, release['conditions'][condition]['files'][case]
            package = receipts[condition, case]
            manifest = json.loads((folder/'method/manifest.json').read_text())
            owner = dict(package_manifest_matches_receipts=sha_file(folder/'method/manifest.json') == package['package_manifest_sha256'],
                         input_matches_release=package['input_sha256'] == input_sha == manifest['input_sha256'])
            for arm, relative in ARMS.items():
                path, entry = folder/relative, dict(condition=condition, case=case, arm=arm, file=f'cases/{condition}/{case}/{relative}',
                                                    input_sha256=input_sha, valid=False)
                try:
                    entry['sha256'] = sha_file(path)
                    with np.load(path, allow_pickle=False) as z:
                        image = np.asarray(z['relative_permittivity'])
                        entry.update(case_id=str(z['case_id']), method=str(z['method']), dtype=str(image.dtype),
                                     wall_seconds=float(z['wall_seconds']),
                                     map_f64_sha256=hashlib.sha256(image.astype('<f8').tobytes()).hexdigest(),
                                     receipt_input_sha256=json.loads(str(z['receipts_json'])).get('input_sha256'))
                    if arm in METHOD_ARMS:      # the method owner's published hash of this file
                        entry['published_sha256'] = manifest['endpoints'][METHOD_ARMS[arm]]['sha256']
                    elif arm in ('bim', 'october'):   # the hash the comparator printed when it wrote the file
                        entry['published_sha256'] = (folder/f'{arm}.sha.log').read_text().split()[-1]
                    else:
                        result = json.loads((folder/relative).with_name('result.json').read_text())
                        entry['published_sha256'] = result['prediction_sha256'] if relative.endswith('prediction.npz') else None
                        entry.update(pool_chosen=result.get('chosen'), pool_status=result.get('status'), pool_fallback=result.get('fallback'))
                    problems = [name for name, bad in (
                        ('case id', entry['case_id'] != case), ('shape', image.shape != (64, 64)),
                        ('non-finite map', not np.isfinite(image).all()),
                        ('published hash', entry['published_sha256'] not in (None, entry['sha256'])),
                        ('input hash in receipt', entry['receipt_input_sha256'] not in (None, input_sha)),
                        ('method package', arm in METHOD_ARMS and not all(owner.values()))) if bad]
                    entry.update(valid=not problems, problems=problems)
                except Exception as error:   # a missing or unreadable map is a failure, kept
                    entry.update(problems=[f'{type(error).__name__}: {error}'])
                if not entry['valid']:
                    failures.append(dict(condition=condition, case=case, arm=arm, problems=entry['problems']))
                entries.append(entry)
            if package['failures'] or package['status'] != 'complete' or manifest['failures']:
                failures.append(dict(condition=condition, case=case, arm='method package', problems=[package['status'], package['failures']]))
    record = dict(schema='final-freeze/1', release_manifest_sha256=release_sha, method_receipts_sha256=receipts_sha,
                  method_lock_sha256=json.loads((RUN/'method_receipts.json').read_text())['method_manifest_sha256'],
                  cohort_sha256=release['cohort_sha256'], arms=ARMS, conditions=list(CONDITIONS),
                  cases=release['conditions']['evaluation']['order'], maps=len(entries), valid_maps=sum(e['valid'] for e in entries),
                  failures=failures, truth_read=False, entries=entries)
    (RUN/'freeze.json').write_text(json.dumps(record, indent=1)+'\n')
    print(f'frozen {record["maps"]} maps, {record["valid_maps"]} valid, {len(failures)} failures')
    print('freeze sha256', sha_file(RUN/'freeze.json'))


def require_pushed(freeze_sha):
    """The lock: freeze.json must be the expected file, committed unchanged, and on the remote branch."""
    if sha_file(RUN/'freeze.json') != freeze_sha:
        raise PermissionError('freeze.json is not the expected file.')
    relative = str((RUN/'freeze.json').relative_to(ROOT))
    if git('ls-files', '--error-unmatch', relative).returncode or git('status', '--porcelain', '--', relative).stdout.strip():
        raise PermissionError('freeze.json is not committed unchanged.')
    commit = git('log', '-1', '--format=%H', '--', relative).stdout.strip()
    git('fetch', '--quiet', 'origin', 'organised')
    if git('merge-base', '--is-ancestor', commit, 'origin/organised').returncode:
        raise PermissionError('The freeze commit is not pushed.')
    return commit


def score(freeze_sha):
    freeze_commit = require_pushed(freeze_sha)
    record = json.loads((RUN/'freeze.json').read_text())
    sys.path[:0] = [str(HERE.parent/'single_view_development_baselines'), str(HERE.parent/'reconstruct_single_view')]
    import neutral_inputs as N
    from classical_geometry import NativeOperator
    from scoring_activity09 import map_scores      # the development scorer's per-map metrics, unchanged
    cohort = json.loads((RUN/'cohort.json').read_text())
    if cohort['final_sha256'] != record['cohort_sha256'] or [N.case_id(i) for i in cohort['final']['evaluation']] != record['cases']:
        raise ValueError('The frozen cases are not the final cohort.')
    index_of = {N.case_id(i): i for i in cohort['final']['evaluation']}
    data = N.load_archive()['data']                 # truth is opened here, for the 24 final cases only
    entries = {(e['condition'], e['case'], e['arm']): e for e in record['entries']}
    rows, checks = [], []
    for case in record['cases']:
        index = index_of[case]
        truth = np.asarray(data['epsilon_gt'][index], float)
        field = (data['E_s_real'][index]+1j*data['E_s_imag'][index]).astype(complex)
        sources = np.asarray(data['xy_t'], float)
        cache = {}
        for condition in CONDITIONS:
            with np.load(RUN/'inputs'/condition/f'{case}.npz', allow_pickle=False) as z:
                observation = {key: z[key] for key in z.files}
            if condition == 'evaluation':
                if not np.array_equal(observation['scattered'], field[:, 0]):
                    raise ValueError(f'{case}: the released clean row is not the archive row.')
                operator = NativeOperator(observation, sources)
                replay = operator.predict(truth-1.)[1]
                checks.append(dict(case=case, truth_forward_worst_transmitter=max(
                    float(np.linalg.norm(p-t)/np.linalg.norm(t)) for p, t in zip(replay.T, field.T))))
            for arm in ARMS:
                entry = entries[condition, case, arm]
                image = np.ones((64, 64))                                   # a failure is scored as the background map
                if entry['valid']:
                    with np.load(RUN/entry['file'], allow_pickle=False) as z:
                        image = np.asarray(z['relative_permittivity']).astype(float)
                key = hashlib.sha256(image.tobytes()).hexdigest()
                if key not in cache:
                    cache[key] = operator.predict(image-1.)[1]
                scores = map_scores(image, truth, cache[key], observation['scattered'], field)
                rows.append(dict(condition=condition, case=case, arm=arm, failed=not entry['valid'], prediction_sha256=entry.get('sha256'),
                                 wall_seconds=entry.get('wall_seconds'), pool_chosen=entry.get('pool_chosen'), **scores))
    out = RUN/'scores'
    out.mkdir(exist_ok=True)
    with (out/'per_case.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    cases = record['cases']
    resamples = np.random.default_rng(SEED).integers(len(cases), size=(RESAMPLES, len(cases)))
    summary = dict(schema='final-scores/1', freeze_sha256=freeze_sha, freeze_commit=freeze_commit, cases=cases,
                   estimand='mean over cases of control contrast error minus finalist contrast error; positive favours the finalist',
                   resamples=RESAMPLES, seed=SEED, interval='95% percentile over paired case resamples',
                   truth_forward_check=dict(worst=max(c['truth_forward_worst_transmitter'] for c in checks), cases=checks), conditions={})
    for condition in CONDITIONS:
        value = lambda arm, key: np.array([next(r[key] for r in rows if r['condition'] == condition and r['case'] == c and r['arm'] == arm)
                                           for c in cases], float)
        arms = {arm: dict(failures=int(sum(r['failed'] for r in rows if r['condition'] == condition and r['arm'] == arm)),
                          **{key: dict(mean=float(value(arm, key).mean()), median=float(np.median(value(arm, key))))
                             for key in ('contrast_error', 'field_measured', 'field_unseen15', 'support_iou', 'release_rrmse',
                                         'release_psnr', 'release_ssim', 'wall_seconds')}) for arm in ARMS}
        pairs = {}
        for control in CONTROLS:
            difference = value(control, 'contrast_error')-value('finalist', 'contrast_error')
            low, high = np.quantile(difference[resamples].mean(axis=1), [.025, .975])
            pairs[control] = dict(mean_difference=float(difference.mean()), interval_95=[float(low), float(high)],
                                  finalist_better_cases=int((difference > 0).sum()), control_better_cases=int((difference < 0).sum()),
                                  ties=int((difference == 0).sum()), named_advantage=bool(low > 0), control_advantage=bool(high < 0),
                                  per_case=difference.tolist())
        chosen = {pool: {name: sum(r['pool_chosen'] == name for r in rows if r['condition'] == condition and r['arm'] == pool)
                         for name in sorted({r['pool_chosen'] for r in rows if r['condition'] == condition and r['arm'] == pool})}
                  for pool in ('pool_april_bim', 'pool_april_bim_october')}
        summary['conditions'][condition] = dict(arms=arms, finalist_minus_controls=pairs, pool_choices=chosen,
                                                best_on_native_rows=bool(all(pairs[c]['named_advantage'] for c in STRONG)),
                                                strong_controls=list(STRONG))
    (out/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    for condition in CONDITIONS:
        block = summary['conditions'][condition]
        print(condition)
        for arm in ARMS:
            a = block['arms'][arm]
            line = f'  {arm:24s} contrast mean {a["contrast_error"]["mean"]:.4f} median {a["contrast_error"]["median"]:.4f} failures {a["failures"]}'
            if arm != 'finalist':
                p = block['finalist_minus_controls'][arm]
                line += f'  control-finalist {p["mean_difference"]:+.4f} [{p["interval_95"][0]:+.4f}, {p["interval_95"][1]:+.4f}]'
            print(line)
        print('  best on native rows:', block['best_on_native_rows'], '| pool choices', block['pool_choices'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=('freeze', 'score'))
    parser.add_argument('--release-sha256')
    parser.add_argument('--receipts-sha256')
    parser.add_argument('--freeze-sha256')
    arguments = parser.parse_args()
    if arguments.step == 'freeze':
        freeze(arguments.release_sha256, arguments.receipts_sha256)
    else:
        score(arguments.freeze_sha256)
