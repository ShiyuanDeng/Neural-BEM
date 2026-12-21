"""Rebuild the summaries of settings B and D in memory with the code on PYTHONPATH and compare every key of the
committed files. Nothing is written. Usage: python replay_summaries.py <repository root> [setting ...]"""
import hashlib, json, math, subprocess, sys
from pathlib import Path

from experiments.fit_space_time_shapes import run_setting as R
from experiments.fit_space_time_shapes import truth_data as T

root = Path(sys.argv[1]).resolve()
T.OUT = root/'results/bem/space_time_shapes'            # the records of the repository, also when the code is a scratch copy
print('code:', Path(R.__file__).resolve())


def differences(old, new, path=''):
    """Keys of ``old`` whose value differs in ``new`` (or is missing there), and keys only ``new`` has."""
    changed, added = [], []
    if isinstance(old, dict) and isinstance(new, dict):
        for key in old:
            if key not in new:
                changed.append(f'{path}/{key}: missing in the replay')
            else:
                c, a = differences(old[key], new[key], f'{path}/{key}'); changed += c; added += a
        added += [f'{path}/{key}' for key in new if key not in old]
    elif isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            changed.append(f'{path}: length {len(old)} against {len(new)}')
        for i, (o, n) in enumerate(zip(old, new)):
            c, a = differences(o, n, f'{path}[{i}]'); changed += c; added += a
    elif isinstance(old, float) and isinstance(new, float) and math.isnan(old) and math.isnan(new):
        pass
    elif type(old) is not type(new) or old != new:
        changed.append(f'{path}: {old!r} against {new!r}')
    return changed, added


for setting in sys.argv[2:] or ['B', 'D']:
    relative = f'results/bem/space_time_shapes/2026-12-21/setting_{setting}/noise_0.05/summary.json'
    committed = subprocess.run(['git', 'show', f'HEAD:{relative}'], cwd=root, capture_output=True, text=True, check=True).stdout
    on_disk = (root/relative).read_bytes()
    before = hashlib.sha256(on_disk).hexdigest()
    same_as_head = on_disk.decode() == committed
    old = json.loads(committed)
    new = json.loads(json.dumps(R.summarise('2026-12-21', setting, 0.05, [0, 1, 2, 3, 4, 5], write=False)))
    changed, added = differences(old, new)
    kinds = sorted({a.split('/')[-1] for a in added})
    after = hashlib.sha256((root/relative).read_bytes()).hexdigest()
    print(f'setting {setting}: file on disk equals HEAD: {same_as_head}; keys with another value: {len(changed)}; '
          f'keys only in the replay: {len(added)} {kinds}; file untouched: {before == after} ({before[:12]})')
    for line in changed[:20]:
        print('   ', line)
    v = new['verdict']
    print('    verdict:', {k: v.get(k) for k in ('passed', 'outcome', 'table_mean', 'static_mean', 'ratio', 'withheld') if k in v})
