"""Time the fit-side model on the CPU and the GPU, and check the two against each other and against the data route.

Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.time_model <output json>

Two jobs are timed, both with the Jacobian in all numbers: the rows of three pairs (what one step of a fit needs) and the
whole 72 x 72 table (what a rule needs). States are development truths. Each timing is the best of three after a first
call, in states a second; the CPU runs on one thread, as a worker of a pool would.
"""
import json
import sys
from time import perf_counter

import numpy as np
import torch

from . import model as M
from . import scene as S
from . import table as T

PAIRS = np.array([[0, 20], [10, 45], [30, 66]])
REPEATS = 3


def states(count):
    return np.stack([S.numbers(S.draw_truth(seed % 1000)) for seed in range(count)])


def timed(call, device):
    best = np.inf
    for attempt in range(REPEATS+1):
        if device == 'cuda':
            torch.cuda.synchronize()
        started = perf_counter()
        call()
        if device == 'cuda':
            torch.cuda.synchronize()
        if attempt:
            best = min(best, perf_counter()-started)
    return best


def measure(device, nodes, batches, tables):
    model, out = M.Model(nodes, device=device), []
    for job, sizes in (('rows of 3 pairs with Jacobian', batches), ('whole table with Jacobian', tables)):
        for size in sizes:
            q = model.tensor(states(size))
            call = (lambda: model.pair_rows(q, PAIRS, jacobian=True)) if job.startswith('rows') else (lambda: model.table_parts(q, jacobian=True))
            if device == 'cuda':
                torch.cuda.reset_peak_memory_stats()
            seconds = timed(call, device)
            out.append(dict(device=device, nodes=nodes, job=job, batch=size, seconds=seconds, states_a_second=size/seconds,
                            gpu_gb=torch.cuda.max_memory_allocated()/2**30 if device == 'cuda' else None))
            print(out[-1], flush=True)
    return out


def agreement(nodes):
    """Largest differences over 64 development truths: CPU against GPU, against twice the nodes, and against the data route."""
    q = states(64)
    cpu = M.Model(nodes)
    rows, J = (v.numpy() for v in cpu.pair_rows(cpu.tensor(q), PAIRS, jacobian=True))
    out = dict(nodes=nodes, states=len(q))
    fine = M.Model(2*nodes)
    rows_fine, J_fine = (v.numpy() for v in fine.pair_rows(fine.tensor(q), PAIRS, jacobian=True))
    out['rows_against_twice_the_nodes'] = float(np.abs(rows-rows_fine).max()/np.abs(rows_fine).max())
    out['jacobian_against_twice_the_nodes'] = float(np.abs(J-J_fine).max()/np.abs(J_fine).max())
    if torch.cuda.is_available():
        gpu = M.Model(nodes, device='cuda')
        rows_gpu, J_gpu = (v.cpu().numpy() for v in gpu.pair_rows(gpu.tensor(q), PAIRS, jacobian=True))
        out['rows_gpu_against_cpu'] = float(np.abs(rows_gpu-rows).max()/np.abs(rows).max())
        out['jacobian_gpu_against_cpu'] = float(np.abs(J_gpu-J).max()/np.abs(J).max())
    worst = 0.
    for seed in range(8):                                                        # the data route's clean tables, in noise sizes
        case = T.make_case(seed)
        mine = cpu.predict(S.numbers(case.truth))
        i, j = S.all_pairs().T
        worst = max(worst, float(np.abs(mine-case.clean)[:, i, j].max()/case.eta))
    out['table_against_data_route_in_noise_sizes'] = worst
    return out


def main(path):
    torch.set_num_threads(1)
    out = dict(torch=torch.__version__, cpu_threads=1, agreement=agreement(M.NODES), timings=[])
    print(out['agreement'], flush=True)
    out['timings'] += measure('cpu', M.NODES, (1, 16, 64, 256), (1, 8))
    if torch.cuda.is_available():
        out['gpu'] = torch.cuda.get_device_name()
        out['timings'] += measure('cuda', M.NODES, (1, 64, 256, 1024, 2048), (8, 64))
    with open(path, 'w') as file:
        json.dump(out, file, indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
