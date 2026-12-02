"""Activity 37: rows of the 2005 foam tables at one frequency, and the neutral one-transmitter row file.

A table is headerless with seven columns: source label, receiver label, GHz, Re/Im total field, Re/Im
incident field, stored with exp(+i w t). Every complex value is conjugated once on read, as in
experiments/compare_measured_circular_models/measured_rows.py, whose constants and line-source field
are reused here. Layout rule and calibration use the incident column only.

A scattered value is parsed only from a table opened with ``scattered_open=True``. The export step opens
the measured tables that way, after the freeze. Synthetic tables are always open.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import hashlib
from io import BytesIO
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models import measured_rows as M

SCHEMA = "fresnel-observation/1"
GHZ = 5.0
RING, RECEIVERS = 360, 241                      # receiver slots on the ring; measured per transmitter
ARC = (60, 300)                                 # receiver angle from the transmitter, degrees
BOX_M = np.array([[-0.075, -0.075], [0.075, 0.075]])
GRID = 64
RANGE = (1.0, 3.2)                              # relative permittivity, every method
TARGETS = {
    "FoamDielInt": dict(file="FoamDielIntTM.txt", views=8, group="not_touching",
                        sha256="fc12518b4ecdac3baa183717d8bc14bf9f464ce05744d2ae842bd50cc89b3a6b"),
    "FoamDielExt": dict(file="FoamDielExtTM.txt", views=8, group="touching",
                        sha256="178de5c1ba74177ded3ee79f03b50622f4e5a8fc9e4dacdb2a78fca40fb46c96"),
    "FoamTwinDiel": dict(file="FoamTwinDielTM.txt", views=18, group="touching",
                         sha256="d2949c5998a4cb0ae756fde3de3fcea822dd17b1ae6961a6b9dca94a4ffba32d"),
}
FOLDER = M.FRESNEL/"The_second_opus"
GRID_ORDER = ("relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); "
              "grid_x_m ascends, grid_y_m descends")
INCIDENT = "incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)"


class ScatteredClosed(PermissionError):
    """A total field was asked from a table that is not open for scattered values."""


def grid_axes():
    """Pixel centres of the release's 64 x 64 grid over the published box: x ascends, y descends."""
    return np.linspace(BOX_M[0, 0], BOX_M[1, 0], GRID), np.linspace(BOX_M[1, 1], BOX_M[0, 1], GRID)


class FoamTable:
    """One 2005 table with ``views`` transmitters. Labels of every row are parsed; values on demand."""

    def __init__(self, path, views, *, scattered_open=False):
        self.path, self.views, self.scattered_open = Path(path), int(views), bool(scattered_open)
        if RING % self.views:
            raise ValueError("The transmitters must divide the ring evenly.")
        self.step = RING//self.views
        raw = self.path.read_bytes()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self._lines = [line for line in raw.decode("ascii").splitlines() if line.strip()]
        labels = np.array([line.split(None, 3)[:3] for line in self._lines], float)
        if not np.array_equal(labels[:, :2], np.rint(labels[:, :2])):
            raise ValueError("Non-integer source or receiver label.")
        self.view, self.receiver, self.ghz = labels[:, 0].astype(int), labels[:, 1].astype(int), labels[:, 2]
        self.totals_parsed = 0

    def relative_deg(self, rows):
        """Receiver angle minus transmitter angle by the labels alone, whole degrees in 0..359."""
        return ((self.receiver[rows]-1)-self.step*(self.view[rows]-1)) % RING

    def rows(self, ghz, view=None):
        """File rows of one frequency, of one transmitter label if given, by ascending relative angle."""
        keep = self.ghz == ghz
        if view is not None:
            keep &= self.view == int(view)
        rows = np.flatnonzero(keep)
        return rows[np.lexsort((self.relative_deg(rows), self.view[rows]))]

    def _values(self, rows, column):
        pairs = [self._lines[i].split()[column:column+2] for i in rows]
        return np.array([complex(float(re), -float(im)) for re, im in pairs])   # conjugated once

    def incident(self, rows):
        return self._values(rows, 5)

    def total(self, rows):
        if not self.scattered_open:
            raise ScatteredClosed(f"{self.path.name}: this table is not open for scattered values.")
        self.totals_parsed += len(rows)
        return self._values(rows, 3)

    def check(self, ghz=GHZ):
        """Label checks at one frequency: whole blocks, the measured arc, seven columns."""
        rows = self.rows(ghz)
        out = dict(rows=int(len(rows)), rows_expected=self.views*RECEIVERS,
                   seven_columns=all(len(line.split()) == 7 for line in self._lines))
        whole = len(rows) == self.views*RECEIVERS
        out["views_as_declared"] = whole and bool(
            (self.view[rows].reshape(self.views, RECEIVERS) == np.arange(1, self.views+1)[:, None]).all())
        out["measured_arc"] = whole and bool(
            (self.relative_deg(rows).reshape(self.views, RECEIVERS) == np.arange(ARC[0], ARC[1]+1)).all())
        out["passes"] = bool(whole and out["seven_columns"] and out["views_as_declared"] and out["measured_arc"])
        return out


def layout(views, rule):
    """Transmitter angle per label, receiver angle per slot (entry i is label i+1), degrees, and the radius."""
    if rule not in M.RULES:
        raise ValueError(f"Unknown layout rule {rule!r}.")
    step = RING/views
    if rule == "labels":
        return step*np.arange(views), 1.*np.arange(RING), M.FOAM_RADIUS_M
    return step*np.arange(views)+.5, 1.*np.arange(RING)+1., M.CC_CSI_FOAM_RADIUS_M


def positions_m(views, rule):
    source_deg, receiver_deg, radius = layout(views, rule)

    def points(deg):
        return radius*np.c_[np.cos(np.radians(deg)), np.sin(np.radians(deg))]
    return points(source_deg), points(receiver_deg)


def _distance(table, rows, rule):
    sources, receivers = positions_m(table.views, rule)
    return np.linalg.norm(receivers[table.receiver[rows]-1]-sources[table.view[rows]-1], axis=1)


def factor(table, rule, ghz=GHZ):
    """One complex factor per table: measured incident over the unit line source at the receiver
    opposite transmitter 1."""
    rows = table.rows(ghz, 1)
    row = rows[table.relative_deg(rows) == 180]
    if len(row) != 1:
        raise ValueError("Expected one receiver opposite transmitter 1.")
    return complex(table.incident(row)[0]/M.unit_field(M.wavenumber(ghz), _distance(table, row, rule))[0])


def incident_misfit(table, rule, ghz=GHZ):
    """Relative distance between the measured incident field and the calibrated line source, all rows."""
    rows = table.rows(ghz)
    measured = table.incident(rows)
    model = factor(table, rule, ghz)*M.unit_field(M.wavenumber(ghz), _distance(table, rows, rule))
    return float(np.linalg.norm(measured-model)/np.linalg.norm(measured))


def calibrate(table, ghz=GHZ):
    """The incident-only step of the plan: the layout rule by incident misfit (tie to labels), its factor."""
    misfit = {rule: incident_misfit(table, rule, ghz) for rule in M.RULES}
    choice = M.choose_rule(misfit, "labels")
    return dict(misfit=misfit, **choice, factor=factor(table, choice["chosen"], ghz),
                factors={rule: factor(table, rule, ghz) for rule in M.RULES})


def row_arrays(table, view, calibration, ghz=GHZ):
    """Everything one transmitter's neutral file holds, apart from names."""
    rule = calibration["chosen"]
    rows = table.rows(ghz, view)
    if len(rows) != RECEIVERS:
        raise ValueError("Expected one whole transmitter block.")
    sources, receivers = positions_m(table.views, rule)
    grid_x, grid_y = grid_axes()
    return dict(
        scattered=(table.total(rows)-table.incident(rows))/calibration["factor"],
        sources_m=sources[[view-1]], receivers_m=receivers[table.receiver[rows]-1],
        relative_angle_deg=table.relative_deg(rows).astype(float),
        receiver_label=table.receiver[rows].astype(np.int64),
        wavenumber_per_m=M.wavenumber(ghz), frequency_hz=ghz*1e9, incident_strength=complex(1.),
        background_relative_permittivity=1.0, sampling_box_m=BOX_M, grid_x_m=grid_x, grid_y_m=grid_y,
        relative_permittivity_range=np.array(RANGE), calibration_factor=complex(calibration["factor"]))


def write_row(path, case_id, target, view, table, calibration, ghz=GHZ):
    """One neutral row file. No truth, no other transmitter."""
    arrays = row_arrays(table, view, calibration, ghz)
    with Path(path).open("xb") as handle:
        np.savez_compressed(handle, schema=SCHEMA, case_id=case_id, target=target, transmitter_label=int(view),
                            layout_rule=calibration["chosen"], table_sha256=table.sha256,
                            time_convention="exp(-i w t)", incident_convention=INCIDENT,
                            grid_axis_order=GRID_ORDER, **arrays)
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_row(path):
    """The neutral row as a dict of arrays and plain values, with its file hash."""
    content = Path(path).read_bytes()
    with np.load(BytesIO(content), allow_pickle=False) as archive:
        row = {key: archive[key] for key in archive.files}
    if str(row["schema"]) != SCHEMA:
        raise ValueError(f"{path}: not a {SCHEMA} file.")
    values, receivers = row["scattered"], row["receivers_m"]
    if (row["sources_m"].shape != (1, 2) or receivers.shape != (RECEIVERS, 2) or values.shape != (RECEIVERS,)
            or values.dtype.kind != "c" or not np.isfinite(values).all()):
        raise ValueError(f"{path}: expected one transmitter and {RECEIVERS} complex receiver values.")
    row["sha256"] = hashlib.sha256(content).hexdigest()
    return row


def observation(row):
    """The solver's Observation of one neutral row: a unit line source and calibrated scattered values."""
    from bem_inverse.continuation.forward import PointSourceAcquisition
    from bem_inverse.problem import Observation
    acquisition = PointSourceAcquisition(row["sources_m"], row["receivers_m"], paired=False,
                                         strength=complex(row["incident_strength"]),
                                         allow_coincident_scattered=True)
    return Observation(float(row["wavenumber_per_m"]), acquisition, row["scattered"][None, :],
                       float(row["frequency_hz"]))
