"""Timing hooks for activity 28. Enabled only in separate, untimed profiling fits."""
from collections import Counter
from contextlib import ExitStack, contextmanager
import inspect
import sys
from time import perf_counter
from unittest.mock import patch

from bem_inverse import checks
from bem_inverse.forward_solvers import modal_muller as MM
from . import ladder_a as L, modal_fit as MF, model as nodal


@contextmanager
def nodal_sections(seconds):
    """Time the fused old material derivative without replacing its numerical code.

    Python 3.12 local line events switch buckets only at the three boundaries
    in Model.solve and Model.rows. The wrapped calls complete the last bucket.
    """
    monitor = sys.monitoring
    tool = monitor.PROFILER_ID
    monitor.use_tool_id(tool, 'activity28')
    labels = {}
    for function, boundaries in [
            (nodal.Model.solve, {'if derivative:': 'material'}),
            (nodal.Model.rows, {'N = self.nodes': 'shape', 'X = torch.cat': 'material'})]:
        lines, base = inspect.getsourcelines(function)
        for prefix, name in boundaries.items():
            line, = [base+i for i, s in enumerate(lines) if s.strip().startswith(prefix)]
            labels[function.__code__, line] = name

    def change(name):
        nonlocal current, start
        now = perf_counter()
        if current:
            seconds[current] += now-start
        current, start = name, now

    def switch(code, line):
        if (code, line) not in labels:
            return monitor.DISABLE
        change(labels[code, line])

    def timed(fn):
        def measure(*args, **kwargs):
            change('field')
            try:
                return fn(*args, **kwargs)
            finally:
                change(None)
        return measure

    current, start = None, None
    try:
        monitor.register_callback(tool, monitor.events.LINE, switch)
        for fn in (nodal.Model.solve, nodal.Model.rows):
            monitor.set_local_events(tool, fn.__code__, monitor.events.LINE)
        with patch.object(nodal.Model, 'solve', timed(nodal.Model.solve)), \
                patch.object(nodal.Model, 'rows', timed(nodal.Model.rows)):
            yield
    finally:
        for fn in (nodal.Model.solve, nodal.Model.rows):
            monitor.set_local_events(tool, fn.__code__, 0)
        monitor.register_callback(tool, monitor.events.LINE, None)
        monitor.free_tool_id(tool)


@contextmanager
def profile(method, driver, result):
    """Partition post-warm-up wall time. Additional subtotals overlap that partition."""
    seconds, counts, subtotals, devices = Counter(), Counter(), Counter(), Counter()
    active = False

    def timed(function, name, *, fine_only=False):
        def wrapper(*args, **kwargs):
            if not active or (fine_only and not kwargs.get('fine')):
                return function(*args, **kwargs)
            now = perf_counter()
            key = name() if callable(name) else name
            counts[key] += 1
            try:
                return function(*args, **kwargs)
            finally:
                (subtotals if fine_only else seconds)[key] += perf_counter()-now
        return wrapper

    run_stage = driver.M.frequency_stage

    def stage(*args):
        nonlocal active
        active = True
        try:
            return run_stage(*args)
        finally:
            active = False

    def forward_kind():
        return 'field' if counts['material'] == 2*counts['field'] else 'material'

    record = MM.Counters.record

    def count(self, kind, seconds=0., device=None, fallback=None):
        if active:
            if device:
                devices[device] += 1
            if fallback:
                devices['fallback'] += 1
            if seconds:
                subtotals[kind] += seconds
        return record(self, kind, seconds, device, fallback)

    with ExitStack() as stack:
        def hook(obj, name, label, **kw):
            stack.enter_context(patch.object(obj, name, timed(getattr(obj, name), label, **kw)))
        stack.enter_context(patch.object(driver.M, 'frequency_stage', stage))
        stack.enter_context(patch.object(MM.Counters, 'record', count))
        for n in (range(1, 6) if method == 'nodal' else (5,)):
            model = L.stage_model(n)
            hook(model, 'problem', 'checks')
            if method == 'nodal':
                hook(model, 'step', 'proposal')
                hook(model, 'evaluate', 'fine_linearization', fine_only=True)
        if method == 'nodal':
            stack.enter_context(nodal_sections(seconds))
        else:
            hook(MF, 'prepare', 'slider')
            hook(MF, 'trial', 'slider')
            hook(MF, 'step', 'proposal')
            for name in ('check_area', 'check_speed', 'check_intersection'):
                hook(checks, name, 'slider_checks')
            hook(MF, 'linearize', 'fine_linearization', fine_only=True)
            if method == 'batch':
                hook(MF, 'fields', 'joint_fields_and_derivatives')
            else:
                hook(MM, 'forward_solve', forward_kind)
                hook(MM.ModalMuller, 'derivative', 'shape')
        yield
    seconds['slider'] -= seconds['slider_checks']
    seconds['checks'] += seconds.pop('slider_checks', 0.)
    result.update(seconds=seconds, calls=counts, overlapping_seconds=subtotals, devices=devices)
