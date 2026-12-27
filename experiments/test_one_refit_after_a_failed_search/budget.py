"""CPU deadline and work receipts for the reused solver entry points."""
from collections import Counter
from contextlib import ExitStack, contextmanager
import gzip
import json
import os
from shutil import copyfileobj
import signal
from tempfile import NamedTemporaryFile
from time import process_time
from traceback import format_exc

from bem_inverse import a4_fields, b7_data_jacobian
from bem_inverse.continuation import forward
from bem_inverse.forward_solvers import modal_muller


class CpuLimit(BaseException):
    """Pass through the solvers' numerical exception handlers."""


def limit_expired(*_):
    raise CpuLimit


@contextmanager
def deadline(seconds):
    if seconds <= 0:
        raise CpuLimit
    previous = signal.signal(signal.SIGPROF, limit_expired)
    try:
        signal.setitimer(signal.ITIMER_PROF, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)


def rhs_columns(*args, **kwargs):
    rhs = args[1] if len(args) > 1 else kwargs['b']
    return rhs.shape[1] if rhs.ndim == 2 else 1


@contextmanager
def work_log(path, started):
    """Keep call boundaries so failures and work before an interrupt remain visible."""
    with path.open('xb', buffering=0) as stream, ExitStack() as stack:
        index = 0

        def write(event, **fields):
            stream.write((json.dumps(dict(event=event, cpu=process_time() - started, **fields)) + '\n').encode())

        def instrument(module, method, kind, columns=None):
            original = getattr(module, method)

            def observed(*args, **kwargs):
                nonlocal index
                index += 1
                call = index
                write('start', call=call, kind=kind, columns=columns(*args, **kwargs) if columns else 0)
                try:
                    result = original(*args, **kwargs)
                except Exception as exc:
                    write('failed', call=call, error=type(exc).__name__, message=str(exc))
                    raise
                except CpuLimit:
                    write('interrupted', call=call)
                    raise
                write('done', call=call)
                return result

            stack.callback(setattr, module, method, original)
            setattr(module, method, observed)

        instrument(modal_muller, 'forward_solve', 'modal_forward')
        instrument(modal_muller.ModalMuller, '_derivative', 'modal_derivative')
        instrument(forward, 'solve', 'nodal_forward')
        instrument(a4_fields, 'lu_factor', 'factorisation')
        instrument(forward, 'lu_factor', 'factorisation')
        instrument(a4_fields, 'lu_solve', 'forward_rhs', rhs_columns)
        instrument(forward, 'lu_solve', 'forward_rhs', rhs_columns)
        instrument(b7_data_jacobian, 'lu_solve', 'reciprocal_rhs', rhs_columns)
        yield
        os.fsync(stream.fileno())


WORK_KEYS = tuple(f'{kind}_{status}' for kind in (
    'modal_forward', 'modal_derivative', 'nodal_forward', 'factorisation', 'forward_rhs', 'reciprocal_rhs'
) for status in ('done', 'failed', 'interrupted'))


def work_summary(path):
    calls, endings, latest = {}, {}, 0.0
    archive = path.with_suffix(path.suffix + '.gz')
    if path.exists() or archive.exists():
        with (path.open('rb') if path.exists() else gzip.open(archive, 'rb')) as lines:
            for line in lines:
                if not line.endswith(b'\n'):
                    break
                item = json.loads(line)
                latest = max(latest, item['cpu'])
                if item['event'] == 'start':
                    calls[item['call']] = item
                else:
                    endings[item['call']] = item['event']
    counts = Counter(dict.fromkeys(WORK_KEYS, 0))
    for call, item in calls.items():
        status = endings.get(call, 'interrupted')
        units = item['columns'] if item['kind'].endswith('_rhs') else 1
        counts[f"{item['kind']}_{status}"] += units
    return dict(counts), latest


def compress_work_log(path):
    """Publish a lossless archive before retiring the completed plain journal."""
    if not path.exists():
        return
    archive = path.with_suffix(path.suffix + '.gz')
    with path.open('rb') as source, NamedTemporaryFile(
            dir=path.parent, prefix=f'.{archive.name}.', delete=False) as destination:
        with gzip.GzipFile(filename='', mode='wb', fileobj=destination, mtime=0, compresslevel=3) as packed:
            copyfileobj(source, packed)
        destination.flush()
        os.fsync(destination.fileno())
    os.replace(destination.name, archive)
    path.unlink()


def execute(path, seconds, operation):
    started = process_time()
    status, value, error = 'done', None, None
    with work_log(path, started):
        try:
            with deadline(seconds - (process_time() - started)):
                value = operation()
        except CpuLimit:
            status = 'timeout'
        except Exception:
            status, error = 'error', format_exc()
        duration = process_time() - started
    if duration >= seconds:
        status = 'timeout'
    work, _ = work_summary(path)
    return dict(status=status, value=value, error=error, cpu_seconds=duration,
                cpu_is_lower_bound=False, work=work)
