"""Which errors are the end of a fit, and which say nothing about it.

A known numerical failure (``NUMERICAL``, by name: what the solver itself treats as one) is a result and is recorded.
Everything else is raised, and the pool runs the task again: a resource failure (memory, files, threads), also when
another error wraps it, and any error that is not on the list. An unknown error is never recorded as the end of a fit.
A fit that meets the budget on its log series ends by the solver's own ValueError, so it is a known end and is never parked.

All decisions read the traceback as text, because the runner returns an error inside a fit in that form. Every error
of a chain must be on the list, so a numerical error raised while another kind was handled is not taken for one.
"""
import builtins
import re
import traceback

NUMERICAL = ('ValueError', 'UpdateRefused', 'ArithmeticError', 'FloatingPointError', 'OverflowError', 'ZeroDivisionError',
             'LinAlgError', '_LinAlgError', 'NumericalFailure')
RESOURCE_WORDS = re.compile(
    r"can(?:'|no)t allocate memory|unable to allocate|out of memory|can't start new thread|no space left on device|"
    r'too many open files|disk quota exceeded|resource temporarily unavailable|input/output error|stale file handle', re.I)
HEADER = 'Traceback (most recent call last):'


class NotNumerical(RuntimeError):
    """The runner returned an error that is not a known numerical failure. The message is its traceback."""


def error_names(text):
    """The types named in a traceback, one for each error of the chain: the first unindented line after the frames."""
    names, inside = [], False
    for line in text.splitlines():
        if line.strip() == HEADER:
            inside = True
        elif inside and line and not line[0].isspace():
            found = re.match(r'([A-Za-z_][\w.]*)(?::|$)', line)
            names.append(found[1].split('.')[-1] if found else line)
            inside = False
    return names


def is_resource(name):
    kind = getattr(builtins, name, None)
    return name.endswith(('MemoryError', 'BrokenProcessPool')) or isinstance(kind, type) and issubclass(kind, OSError)


def kind_of(text):
    """'numerical', 'resource' or 'unknown', from a traceback."""
    names = error_names(text)
    if any(map(is_resource, names)) or RESOURCE_WORDS.search(text):
        return 'resource'
    return 'numerical' if names and all(name in NUMERICAL for name in names) else 'unknown'


def numerical_traceback():
    """Call in an ``except`` block: the traceback of a known numerical failure. Any other error is raised again."""
    text = traceback.format_exc()
    if kind_of(text) != 'numerical':
        raise
    return text


def raise_unless_numerical(result):
    """Raise any error that the runner returned and that is not numerical.

    It returns errors in two places: as the outcome EXCEPTION, and, for a solve that raised a ValueError, among the
    ``physics_failures`` of the stage, which then ends as a numerical failure. Such a ValueError can wrap another error.
    """
    returned = [failure.get('traceback', '') for stage in result['stages'] for failure in stage['physics_failures']]
    if result['outcome'] == 'EXCEPTION':
        returned.append(result['detail'])
    for text in returned:
        if kind_of(text) != 'numerical':
            raise NotNumerical(text)
