"""Run a module of this folder in the setting 'further out' (truth centres uniform in 0.17 m). Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.further <module> <its arguments>

It sets NEXT_PAIR_SETTING before anything of the scene is imported. Give such runs their own run folder
(``round0_further_out``): their files have the names of the main setting and must never be pooled with it.
"""
import os
import runpy
import sys

os.environ['NEXT_PAIR_SETTING'] = 'further out'
if 'further_out' not in ' '.join(sys.argv[2:]):
    raise SystemExit('Give a run folder whose name says further_out.')
module, sys.argv = sys.argv[1], sys.argv[1:]
runpy.run_module(f'experiments.choose_next_pair.{module}', run_name='__main__')
