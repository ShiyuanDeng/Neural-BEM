"""Rows of the two measured tables: labels, layout rules, incident-only calibration, selection.

Both tables are headerless with seven columns: source label, receiver label, GHz, Re/Im total
field, Re/Im incident field, stored with exp(+i w t). Every complex value is conjugated once on
read, so fields here follow exp(-i w t) like the series. Labels are parsed for every row. Field
values are parsed only for the rows asked for, and a total field only for views the caller names
in ``allowed_views``: that guard keeps the held-out rows closed while the fits run.

Views, layout rules and the calibration row are fixed in
docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md.
No model of a target and no published target value appears here.
"""
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.special import hankel1

C0 = 299792458.0                              # m/s
FRESNEL = Path.home()/'neural_bem_external/CC-CSI/FresnelData'
RULES = ('labels', 'cc_csi')
TIE = 0.01                                    # misfits closer than this, relative to each other, are a tie
FOAM_RADIUS_M = 1.67
CC_CSI_FOAM_RADIUS_M = 1.67 + 0.20066/0.6964/2   # the CC-CSI driver's ring for the 2005 tables
SWAP_PAIRS_EXPECTED = 11                      # among the six training views of the 2005 table

DATASETS = {
    'foam': dict(   # 2005 nested target
        path=FRESNEL/'The_second_opus/FoamDielIntTM.txt',
        sha256='fc12518b4ecdac3baa183717d8bc14bf9f464ce05744d2ae842bd50cc89b3a6b',
        acquisition='FoamDielIntTM', views=8, receivers=241, ring=360,
        frequencies_ghz=tuple(float(g) for g in range(2, 11)), lowest_ghz=2., main_ghz=5.,
        training=(1, 2, 4, 5, 7, 8), heldout=(3, 6), one_view=(1,),
        tie_rule='labels', factor_per='frequency'),
    'rod': dict(    # 2001 single rod, the control
        path=FRESNEL/'The_first_opus/dielTM_dec8f.txt',
        sha256='e5c56f595f28e674fe93793587dc4c53af0b5c4ee2571043d61f88e6218f0acd',
        acquisition='dielTM_dec8f', views=36, receivers=49, ring=72,
        frequencies_ghz=tuple(float(g) for g in range(1, 9)), lowest_ghz=1., main_ghz=5.,
        training=(1, 5, 14, 19, 28, 32), heldout=(10, 23), one_view=None,
        tie_rule='cc_csi', factor_per='source and frequency'),
}


class ViewNotAllowed(PermissionError):
    """A total field was asked for a view outside the allowed views."""


class Table:
    """One table. Labels of every row are parsed; field values only for the rows asked for."""

    def __init__(self, dataset, path=None):
        self.dataset, self.spec = dataset, DATASETS[dataset]
        self.path = Path(path) if path else self.spec['path']
        raw = self.path.read_bytes()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self._lines = [line for line in raw.decode('ascii').splitlines() if line.strip()]
        labels = np.array([line.split(None, 3)[:3] for line in self._lines], float)
        if not np.array_equal(labels[:, :2], np.rint(labels[:, :2])):
            raise ValueError('Non-integer source or receiver label.')
        self.view, self.receiver, self.ghz = labels[:, 0].astype(int), labels[:, 1].astype(int), labels[:, 2]
        self.read = dict(incident=set(), total=set())    # view labels whose field values were parsed

    def rows(self, frequency_ghz, views=None):
        """File rows of one frequency, of the given view labels if any, in file order."""
        keep = self.ghz == frequency_ghz
        if views is not None:
            keep &= np.isin(self.view, list(views))
        return np.flatnonzero(keep)

    def _values(self, rows, column):
        pairs = [self._lines[i].split()[column:column+2] for i in rows]
        return np.array([complex(float(re), -float(im)) for re, im in pairs])   # conjugated once

    def incident(self, rows):
        """Incident field of file rows. It is not a scattered field, so any view may be read."""
        self.read['incident'].update(self.view[rows].tolist())
        return self._values(rows, 5)

    def total(self, rows, allowed_views):
        """Total field of file rows. Refuses any row whose view is not in ``allowed_views``."""
        refused = sorted(set(self.view[rows].tolist())-set(allowed_views))
        if refused:
            raise ViewNotAllowed(f'{self.dataset}: views {refused} are not open to this step '
                                 f'(allowed: {sorted(allowed_views)}).')
        self.read['total'].update(self.view[rows].tolist())
        return self._values(rows, 3)


# ---- layout rules ---------------------------------------------------------------------------

def angles_deg(dataset, rule):
    """Source angle per view label, receiver angle per receiver label (entry i is label i+1), in
    degrees, and the two radii in metres."""
    if rule not in RULES:
        raise ValueError(f'Unknown layout rule {rule!r}.')
    if dataset == 'foam':
        if rule == 'labels':
            return 45.*np.arange(8), 1.*np.arange(360), FOAM_RADIUS_M, FOAM_RADIUS_M
        return 45.*np.arange(8)+.5, 1.*np.arange(360)+1., CC_CSI_FOAM_RADIUS_M, CC_CSI_FOAM_RADIUS_M
    return 10.*np.arange(36)-(2.5 if rule == 'cc_csi' else 0.), 5.*np.arange(72), .72, .76


def positions_m(dataset, rule):
    """Source positions by view label and receiver positions by receiver label, in metres."""
    source_deg, receiver_deg, source_radius, receiver_radius = angles_deg(dataset, rule)

    def points(deg, radius):
        return radius*np.c_[np.cos(np.radians(deg)), np.sin(np.radians(deg))]
    return points(source_deg, source_radius), points(receiver_deg, receiver_radius)


def distances_m(table, rows, rule):
    """Source-receiver distance of file rows under a rule."""
    sources, receivers = positions_m(table.dataset, rule)
    return np.linalg.norm(receivers[table.receiver[rows]-1]-sources[table.view[rows]-1], axis=1)


def wavenumber(frequency_ghz):
    return 2*np.pi*frequency_ghz*1e9/C0


def unit_field(k, distance_m):
    """Unit line-source field (i/4) H0^(1)(k d), time factor exp(-i w t)."""
    return .25j*hankel1(0, k*np.asarray(distance_m))


# ---- label checks (no field value) ----------------------------------------------------------

def label_angle_deg(table, rows):
    """Receiver angle minus source angle by the labels alone, in whole degrees, 0..359."""
    step_source, step_receiver = (45, 1) if table.dataset == 'foam' else (10, 5)
    return (step_receiver*(table.receiver[rows]-1)-step_source*(table.view[rows]-1)) % 360


def calibration_rows(table, frequency_ghz):
    """File row of each view's calibration receiver at one frequency: {view label: row}.

    The same row serves both layout rules: the row whose labels are 180 degrees apart (2005),
    or the 25th row of the source block (2001)."""
    rows = table.rows(frequency_ghz)
    if table.dataset == 'foam':
        chosen = rows[label_angle_deg(table, rows) == 180]
    else:
        chosen = rows.reshape(table.spec['views'], table.spec['receivers'])[:, 24]
    out = {int(table.view[row]): int(row) for row in chosen}
    if len(chosen) != table.spec['views'] or sorted(out) != list(range(1, table.spec['views']+1)):
        raise ValueError('Expected one calibration row per view.')
    return out


def check_rows(table):
    """Label checks of the whole table: block sizes, the measured arc, the calibration row."""
    spec = table.spec
    views, receivers = spec['views'], spec['receivers']
    found = [float(g) for g in np.unique(table.ghz)]
    out = dict(rows=len(table.view), rows_expected=len(found)*views*receivers, frequencies_ghz=found,
               frequencies_as_declared=found == list(spec['frequencies_ghz']),
               needed_frequencies_present=spec['lowest_ghz'] == found[0] and spec['main_ghz'] in found,
               seven_columns=all(len(line.split()) == 7 for line in table._lines))
    blocks = arc = calibration = same_pairs = True
    first = None
    for ghz in found:
        rows = table.rows(ghz)
        if len(rows) != views*receivers:
            blocks = arc = calibration = same_pairs = False
            continue
        view = table.view[rows].reshape(views, receivers)
        receiver = table.receiver[rows].reshape(views, receivers)
        angle = label_angle_deg(table, rows).reshape(views, receivers)
        blocks &= bool((view == np.arange(1, views+1)[:, None]).all())
        if table.dataset == 'foam':   # relative angles 60..300 degrees, each once per view
            arc &= all(sorted(row) == list(range(60, 301)) for row in angle.tolist())
            calibration &= bool(((angle == 180).sum(axis=1) == 1).all())
        else:                         # row j of block s has receiver label (2s + 12 + j) mod 72 + 1
            expected = (2*np.arange(views)[:, None]+12+np.arange(receivers)[None, :]) % spec['ring']+1
            arc &= bool((receiver == expected).all())
            calibration &= bool((angle[:, 24] == 180).all())
        pairs = (view*1000+receiver).ravel()
        same_pairs &= first is None or bool(np.array_equal(pairs, first))
        first = pairs if first is None else first
    out.update(source_blocks=blocks, measured_arc=arc, calibration_row_is_opposite_by_labels=calibration,
               same_pairs_every_frequency=same_pairs)
    out['passes'] = bool(out['rows'] == out['rows_expected'] and out['seven_columns'] and blocks and arc
                         and calibration and same_pairs and out['needed_frequencies_present'])
    return out


# ---- incident-only calibration --------------------------------------------------------------

def calibration(table, frequency_ghz, rule, views=None, conjugate=True):
    """Complex factor of each view at one frequency: {view label: factor}.

    Factor = measured incident field over the unit line-source field at the calibration row.
    2005: one factor per frequency, set on view 1 and shared by every view. 2001: one per source.
    ``conjugate=False`` uses the stored values as they are (only for the time-convention check)."""
    views = list(range(1, table.spec['views']+1)) if views is None else list(views)
    where = calibration_rows(table, frequency_ghz)
    used = [1] if table.dataset == 'foam' else views
    rows = np.array([where[view] for view in used])
    measured = table.incident(rows)
    factors = (measured if conjugate else measured.conj())/unit_field(wavenumber(frequency_ghz),
                                                                      distances_m(table, rows, rule))
    if table.dataset == 'foam':
        return {view: complex(factors[0]) for view in views}
    return {view: complex(factor) for view, factor in zip(views, factors)}


def incident_spread(table, frequency_ghz):
    """2005: largest difference of the incident column between views at equal relative angle.

    Zero when the column is one empty-scene scan copied to every view."""
    rows = table.rows(frequency_ghz)
    order = np.lexsort((label_angle_deg(table, rows), table.view[rows]))
    values = table.incident(rows[order]).reshape(table.spec['views'], table.spec['receivers'])
    return float(np.abs(values-values[0]).max())


def incident_misfit(table, frequency_ghz, rule, views, conjugate=True):
    """Relative distance between the measured incident field and the calibrated line source, on
    all rows of the given views."""
    rows = table.rows(frequency_ghz, views)
    measured = table.incident(rows)
    measured = measured if conjugate else measured.conj()
    factors = calibration(table, frequency_ghz, rule, views, conjugate)
    model = (np.array([factors[view] for view in table.view[rows].tolist()])
             * unit_field(wavenumber(frequency_ghz), distances_m(table, rows, rule)))
    return float(np.linalg.norm(measured-model)/np.linalg.norm(measured))


def choose_rule(misfit, tie_rule):
    """The rule with the smaller incident misfit; a tie within 1% of each other goes to tie_rule."""
    a, b = misfit['labels'], misfit['cc_csi']
    tie = a == b or abs(a-b) < TIE*min(a, b)
    chosen = tie_rule if tie else min(RULES, key=misfit.get)
    why = (f'the two misfits differ by less than {TIE:.0%} of each other, so the tie rule gives {tie_rule}'
           if tie else f'{chosen} has the smaller incident misfit')
    return dict(chosen=chosen, tie=bool(tie), tie_rule=tie_rule, why=why)


# ---- swapped pairs among training views (2005) ----------------------------------------------

def swap_pairs(table, frequency_ghz, views):
    """Pairs of file rows (a, b) among the given views whose labels are swaps of each other:
    the receiver label of each row sits on the source label of the other, n - 1 = 45 (s' - 1)."""
    rows = table.rows(frequency_ghz, views)
    where = {(int(table.view[row]), int(table.receiver[row])): int(row) for row in rows}
    pairs = []
    for i, s in enumerate(views):
        for t in views[i+1:]:
            a, b = where.get((s, 45*(t-1)+1)), where.get((t, 45*(s-1)+1))
            if a is not None and b is not None:
                pairs.append((a, b))
    return pairs


def swap_mismatch(table, pairs, rule):
    """Per pair: how far each receiver slot is from the other view's source under a rule."""
    source_deg, receiver_deg, _, _ = angles_deg(table.dataset, rule)
    sources, receivers = positions_m(table.dataset, rule)
    out = []
    for pair in pairs:
        ends = []
        for own, other in (pair, pair[::-1]):
            slot, source = table.receiver[own]-1, table.view[other]-1
            ends.append((float(np.linalg.norm(receivers[slot]-sources[source])*1e3),
                         float((receiver_deg[slot]-source_deg[source]+180) % 360-180)))
        out.append(dict(rows=[[int(table.view[row]), int(table.receiver[row])] for row in pair],
                        distance_mm=[end[0] for end in ends], angle_deg=[end[1] for end in ends]))
    return out


def swap_level(table, frequency_ghz, views, factors):
    """Level sigma from swapped pairs: rms difference of the two calibrated scattered fields over
    sqrt(2), relative to the rms field of those rows. Reads total fields of the given views only."""
    pairs = swap_pairs(table, frequency_ghz, views)
    rows = np.array(pairs, int).reshape(-1)
    scattered = ((table.total(rows, views)-table.incident(rows))
                 / np.array([factors[view] for view in table.view[rows].tolist()]))
    difference = scattered[0::2]-scattered[1::2]

    def rms(values):
        return float(np.sqrt(np.mean(np.abs(values)**2)))
    return dict(pairs=pairs, rms_difference=rms(difference), rms_field=rms(scattered),
                sigma=rms(difference)/np.sqrt(2)/rms(scattered))


# ---- row selection --------------------------------------------------------------------------

@dataclass(frozen=True)
class Rows:
    """Rows of some views at one frequency, in file order, with what a model needs to predict them."""
    keys: tuple                 # (acquisition, frequency_hz, view_label, receiver_label) per row
    data: np.ndarray            # calibrated scattered field, exp(-i w t)
    wavenumber: float           # rad/m
    sources: np.ndarray         # (V, 2) source positions of the selected views, metres
    receivers: np.ndarray       # (U, 2) positions of the receiver slots used, metres
    source_index: np.ndarray    # per row, into sources
    receiver_index: np.ndarray  # per row, into receivers
    views: tuple
    frequency_ghz: float
    file_rows: np.ndarray

    def by_view(self):
        """{view label: row positions} in this selection."""
        labels = np.array([key[2] for key in self.keys])
        return {view: np.flatnonzero(labels == view) for view in self.views}

    def audit(self):
        return dict(frequency_ghz=self.frequency_ghz, views=list(self.views), n_rows=len(self.keys),
                    file_rows_sha256=hashlib.sha256(self.file_rows.astype(np.int64).tobytes()).hexdigest())


def select_rows(table, frequency_ghz, views, *, allowed_views, rule, factors):
    """Calibrated scattered data of whole views at one frequency.

    ``allowed_views`` is the caller's permission: asking for any other view raises ViewNotAllowed
    before a field value is parsed. ``factors`` is {view label: calibration factor} of the chosen
    rule at this frequency; data = (total - incident)/factor."""
    views = tuple(int(view) for view in views)
    refused = sorted(set(views)-set(allowed_views))
    if refused:
        raise ViewNotAllowed(f'{table.dataset}: views {refused} are not open to this step '
                             f'(allowed: {sorted(allowed_views)}).')
    rows = table.rows(frequency_ghz, views)
    if len(rows) != len(views)*table.spec['receivers']:
        raise ValueError('The selection is not a set of whole views.')
    view, receiver = table.view[rows], table.receiver[rows]
    data = ((table.total(rows, allowed_views)-table.incident(rows))
            / np.array([factors[label] for label in view.tolist()]))
    sources, receivers = positions_m(table.dataset, rule)
    slots = np.unique(receiver)
    frequency_hz = float(frequency_ghz)*1e9
    keys = tuple((table.spec['acquisition'], frequency_hz, int(s), int(n)) for s, n in zip(view, receiver))
    return Rows(keys=keys, data=data, wavenumber=wavenumber(frequency_ghz),
                sources=sources[np.array(views)-1], receivers=receivers[slots-1],
                source_index=np.array([views.index(label) for label in view.tolist()]),
                receiver_index=np.searchsorted(slots, receiver), views=views,
                frequency_ghz=float(frequency_ghz), file_rows=rows)


# ---- small shared helpers for the three steps -----------------------------------------------

def pair(value):
    """A complex number as [re, im]."""
    return [float(np.real(value)), float(np.imag(value))]


def unpair(value):
    return complex(value[0], value[1])


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stored_factors(summary, dataset, frequency_ghz, views):
    """{view label: factor} of the chosen rule at one frequency, from step 1's summary.json."""
    entry = summary['calibration'][dataset]
    stored = entry['factors'][entry['rule']][ghz_key(frequency_ghz)]
    if DATASETS[dataset]['factor_per'] == 'frequency':
        return {view: unpair(stored) for view in views}
    return {view: unpair(stored[str(view)]) for view in views}


def plain(value):
    """json.dumps default: numpy scalars and arrays, paths, sets and complex numbers."""
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, (complex, np.complexfloating)):
        return pair(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (set, frozenset)):
        return sorted(value)
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f'Cannot write {type(value).__name__} to JSON.')


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, default=plain, allow_nan=False)+'\n')


def ghz_key(frequency_ghz):
    """Frequency as a JSON key: '5' for 5 GHz."""
    return f'{frequency_ghz:g}'


def open_log(output):
    """Create the output folder and return (say, close): say prints a line and appends it to run.log."""
    output.mkdir(parents=True, exist_ok=True)
    log = (output/'run.log').open('w')

    def say(*parts):
        line = ' '.join(str(part) for part in parts)
        print(line, flush=True)
        log.write(line+'\n')
        log.flush()
    return say, log.close
