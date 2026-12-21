"""No reading of a run that still holds a placeholder of the second table pool. Not hashed.

``run_tables_helper.hold`` writes a marked placeholder (``status: "claimed"``, not a result) at a table's
record path so that the running launcher skips that table. Before any summary, table or figure is written,
each placeholder must have become a result or been removed (the coordinator's condition, 21 December 2026).
Every reader of the records calls ``refuse`` first.
"""
import json

from . import truth_data as T


def left(run_date, root=None):
    """Paths of the placeholders still under the run date."""
    base = (T.OUT if root is None else root)/run_date
    found = []
    for target in sorted(base.glob('setting_*/noise_*/draw_*/*.json')):
        with open(target) as lines:
            head = lines.read(64)
        if '"claimed"' in head and json.loads(target.read_text()).get('status') == 'claimed':
            found.append(str(target.relative_to(base)))
    return found


def refuse(run_date, root=None):
    found = left(run_date, root)
    if found:
        raise SystemExit(f'{len(found)} placeholders of the second table pool remain under {run_date}; each must become a '
                         f'result or be removed before anything is read: {found}')
