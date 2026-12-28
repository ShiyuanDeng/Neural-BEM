"""Check each unused previous answer on exactly the data of the new fit, without taking a step."""
import argparse
import json
from pathlib import Path

import numpy as np

from bem_inverse.io import digest, read, write

from . import checked_fit as K
from . import scene as S


def compare(before, after, eta):
    pairs = S.AnglePairs(after['pairs'])
    measured = np.asarray(after['real'])+1j*np.asarray(after['imag'])
    if (before['pairs'] != after['pairs'][:-1] or
            not np.array_equal(measured[:, :-1], np.array(before['real'])+1j*np.array(before['imag']))):
        raise ValueError('Mismatched history.')
    record = {name: after[name] for name in ('shape', 'repeat', 'n', 'fit_id', 'previous_id')}
    if not (before['valid'] and after['valid']):
        return dict(record, reversal=None)
    current, previous = [], []
    for fine, name in [(False, 'M'), (True, 'M_fine')]:
        values, _ = K.fields(np.asarray(before['fit']['q']), pairs, fine=fine)
        previous.append(float(np.sum(np.abs((values-measured)/eta)**2)))
        current.append(after['fit'][name])
    return dict(record, previous=previous, current=current,
                reversal=bool(np.all(np.array(previous)+1 < current)))


def run(folder):
    info = read(folder/'run.json')
    if info['status'] != 'complete' or (folder/'previous.json').exists():
        raise ValueError('Check a finished comparison once.')
    steps = folder/'steps.jsonl'
    rows = [json.loads(line) for line in steps.read_text().splitlines()]
    index = {(x['shape'], x['repeat'], x['fit_id']): x for x in rows if not x['reused']}
    comparisons = [compare(index[s, i, x['previous_id']], x, info['noise'])
                   for (s, i, _), x in index.items() if x['n'] > 3]
    write(folder/'previous.json', dict(steps_sha256=digest(steps), script_sha256=digest(Path(__file__)),
                                       nodes=[K.SETTINGS.nodes, 2*K.SETTINGS.nodes], comparisons=comparisons))
    print(len(comparisons), 'distinct transitions,', sum(x['reversal'] is True for x in comparisons), 'reversals')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
