"""Which cases, ends and pools the refit of E2's stuck cases reads (plan 02). No truth, and nothing here runs a solve.

- The stuck cases are those of ``labels.json`` with outcome "stuck". The control is E2's group "found" and the first 20
  "middle and unique" cases in seed order whose start 0 passes.
- A pool is the first k label starts of a case and one method. ``Sizes`` holds every k, with the plan's numbers.
- E2's folder is read only. Seeds from 100 on are refused without ``test_seeds``, and always in a throwaway folder.

A development run in a throwaway folder may name a JSON file with any of: ``stuck`` and ``control`` ([[seed, layout], ...]
in place of the lists from ``labels.json``), ``starts`` (stored starts a case), ``sizes`` and ``reference`` (another file of
pools of activity 01 for the control).
"""
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from experiments.quantify_shape_uncertainty import refit as R          # first: limits the threads

from experiments.quantify_shape_uncertainty import family as F
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L

SMALL = (0, 1, -1)                                # centre, radius and ellipse part: 5 outline numbers
MAIN, COLD, DEFAULT, SMALLER = METHODS = ('main', 'cold', 'default', 'small')
FAMILY_METHODS = (MAIN, COLD, SMALLER)            # those whose pools are settled
CONTROL, WIDER = 'control', 'wider'
FAMILY_OF = {MAIN: F.A, COLD: F.A, SMALLER: SMALL, CONTROL: F.A}
CONTROL_CASES = 20                                # of each layout
REFERENCE = 'results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread/pools.json.gz'
DEVELOPMENT_KEYS = {'stuck', 'control', 'starts', 'sizes', 'reference'}


@dataclass(frozen=True)
class Sizes:
    """The plan's budgets, in label starts. Only development runs change them."""
    budgets: tuple = (1, 2, 5, 10, 20)            # every case and method; the last is the first step and the main budget
    after: tuple = (40, 100, 200)                 # the cases that go on; the last is the last start

    def __post_init__(self):
        for name in ('budgets', 'after'):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        every = self.budgets+self.after
        if not self.budgets or not self.after or every[0] < 1 or list(every) != sorted(set(every)):
            raise ValueError(f'The budgets must rise: {every}.')

    @property
    def first(self):
        return self.budgets[-1]

    @property
    def last(self):
        return self.after[-1]

    @property
    def wider(self):
        """The pools that can ask for the 9-number family: one start, the first step, and the end of the extension."""
        return tuple(dict.fromkeys((self.budgets[0], self.first, self.last)))


def stuck_cases(labels):
    return [(c['seed'], c['layout']) for c in labels['cases'] if c.get('outcome') == 'stuck' and 'label' in c]


def control_cases(labels, wanted=CONTROL_CASES):
    """E2's group "found", then as many MIDDLE cases chosen the same way: one answer, and start 0 passes."""
    pick = lambda name: sorted((c['seed'], c['layout']) for c in labels['cases'] if c.get('label') == name and c['default_passes'])
    return pick('found')+pick('middle_and_unique')[:wanted]


def name_of(index):
    return f'start_{index:04d}'


def index_of(name):
    return int(name.split('_')[1])


def folder_of(out, kind, case):
    return Path(out)/kind/L.case_folder('', case).name


def stored(e2, case, name):
    """E2's record of one label start."""
    return json.loads((L.case_folder(e2, case)/f'{name}.json').read_text())


def is_throwaway(out):
    return 'throwaway' in str(Path(out).resolve())


class Files:
    """Our own folder: one local JSON file a task."""

    def __init__(self, out):
        self.out = Path(out)

    def folder(self, kind, case):
        return folder_of(self.out, kind, case)

    def read(self, kind, case, name):
        path = self.folder(kind, case)/f'{name}.json'
        if not path.exists():
            raise ValueError(f'{path} is missing: an earlier part has not ended.')
        return json.loads(path.read_text())


class Run(Files):
    """The two folders of a run, E2's (read only) and ours, with the lists of cases and the budgets."""

    def __init__(self, out, e2, test_seeds=False, development=None):
        super().__init__(out)
        self.e2, self.test_seeds, self.development = Path(e2), test_seeds, development or {}
        if is_throwaway(out) and test_seeds:
            raise ValueError('test seeds never go into a throwaway folder')
        if self.development and not is_throwaway(out):
            raise ValueError('a development file is for a throwaway folder only')
        if set(self.development)-DEVELOPMENT_KEYS:
            raise ValueError(f'unknown keys in the development file: {sorted(set(self.development)-DEVELOPMENT_KEYS)}')
        path = self.e2/'labels.json'
        self.labels = json.loads(path.read_text()) if path.exists() else None
        if self.labels is None and not {'stuck', 'control', 'starts'} <= set(self.development):
            raise ValueError(f'{path} is missing.')
        self.sizes = Sizes(**self.development.get('sizes', {}))
        self.starts = self.development.get('starts') or self.labels['sizes']['starts']
        listed = lambda name, rule: [(seed, layout) for seed, layout in self.development[name]] if name in self.development else rule(self.labels)
        self.stuck, self.control = listed('stuck', stuck_cases), listed('control', control_cases)
        self.reference = Path(self.development.get('reference', REFERENCE))
        for seed, _ in self.cases:
            R.refuse_test_seed(seed, test_seeds)
        if len(set(self.cases)) != len(self.cases):
            raise ValueError('A case is listed twice.')
        if self.sizes.last > self.starts:
            raise ValueError(f'The last start is {self.sizes.last}, but a case has {self.starts} stored starts.')
        self._records = {}

    @property
    def cases(self):
        return self.stuck+self.control

    @property
    def given(self):
        """What a task needs of a run."""
        return str(self.out), str(self.e2), self.test_seeds

    def described(self):
        """What ``run.json`` pins of the lists and sizes."""
        return dict(e2=str(self.e2), test_seeds=self.test_seeds, stuck=[list(c) for c in self.stuck], control=[list(c) for c in self.control], starts=self.starts,
                    sizes=json.loads(json.dumps(asdict(self.sizes))), reference=str(self.reference), development=self.development)

    def records(self, case):
        """E2's records of all label starts of a case, in order. One that is absent is refused."""
        if case not in self._records:
            found = L.read_records(L.case_folder(self.e2, case), self.starts)
            if [r['index'] for r in found] != list(range(self.starts)):
                missing = sorted(set(range(self.starts))-{r['index'] for r in found})
                raise ValueError(f'seed {case[0]} {case[1]}: {len(missing)} of {self.starts} label starts are missing, first {missing[:3]}.')
            self._records[case] = found
        return self._records[case]

    def control_names(self, case):
        """The ends of a control case that do not pass."""
        return [name_of(r['index']) for r in self.records(case) if not C.passes(r)]
