"""Run fixed slots with activity 05 receipts, without rerunning shared phases."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import multiprocessing as mp

from experiments.test_one_refit_after_a_failed_search import arms as prior_arms, cases as prior_cases
from experiments.test_one_refit_after_a_failed_search import run as prior

from . import arms, cases

NAME = 'test_a_material_fallback'
OUTPUT = prior.ROOT / 'results' / 'shape_uncertainty' / f'2026-12-27_{NAME}'
PLAN = prior.ROOT / 'docs' / 'iterations' / 'quantify_shape_uncertainty' / f'07_{NAME}' / 'plan.md'


def check_manifest(folder, create=False):
    path = folder / 'manifest.json'
    current = prior.manifest()
    for source in [PLAN, *sorted((prior.ROOT / 'experiments' / NAME).glob('*.py'))]:
        current['source'][str(source.relative_to(prior.ROOT))] = sha256(source.read_bytes()).hexdigest()
    current.update(entropy=list(cases.ENTROPY), activity=NAME,
                   fallback_permittivity=arms.FALLBACK_PERMITTIVITY, max_workers=5)
    if path.exists():
        if prior.read_record(path) != current:
            raise RuntimeError('Source, plan or runtime differs from this run manifest.')
    elif create and not (folder / 'subjects').exists():
        prior.write_record(path, current)
    else:
        raise RuntimeError('Run manifest is missing.')


def subject(task):
    output, cohort, ordinal = task
    folder = prior.subject_folder(output, cohort, ordinal)
    folder.mkdir(parents=True, exist_ok=True)
    generated = prior.phase(folder, 'data', prior_arms.CAP, lambda: cases.generate(
        cohort, ordinal, lambda truth: prior.write_record(folder / 'truth.json', truth)))
    if generated['status'] != 'done':
        return cohort, ordinal
    observed = prior_cases.Observations.from_record(generated['value'])
    default = prior.phase(folder, 'default', prior_arms.CAP, lambda: prior_arms.default_fit(observed))
    if prior_arms.rescue_allowed(default):
        projection = prior.phase(folder, 'projection', prior_arms.CAP - default['cpu_seconds'],
                                 lambda: arms.project(default['value']['end']))
        name, remaining = arms.next_fit(default, projection)
        if name:
            prior.phase(folder, name, remaining, lambda: arms.fit_projected(observed, projection['value'], name))
    return cohort, ordinal


def launch(workers):
    if not 1 <= workers <= 5:
        raise ValueError('Use one to five workers.')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with prior.exclusive(OUTPUT):
        check_manifest(OUTPUT, create=True)
        with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context('spawn')) as pool:
            jobs = [pool.submit(subject, (OUTPUT, cohort, ordinal)) for cohort, ordinal in prior.slots()]
            for job in as_completed(jobs):
                cohort, ordinal = job.result()
                print(f'{cohort}/{ordinal:03d} saved', flush=True)
