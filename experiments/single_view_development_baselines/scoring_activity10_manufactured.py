"""Check both directional gain derivatives and the public cap on manufactured pixels."""
from pathlib import Path
import subprocess
import sys

import numpy as np

from experiments.reconstruct_single_view import local_correction
from classical_io import ROOT, RUNS, file_sha, sha, write_json
from scoring_freezes import published, revision


def main():
    ref = revision("c962b9853")
    tests = "experiments/reconstruct_single_view/test_local_correction.py"
    pins = {str(p.relative_to(ROOT)):sha(published(p,ref)) for p in (Path(local_correction.__file__), ROOT/tests,
            ROOT/"experiments/reconstruct_single_view/test_prior_correction.py")}
    # At gain 1.25 the four pixels span background, interior, exact cap and strict saturation.
    contrast = np.array([[0., .125, .4, .5]])
    gain = 1.25
    centre = 1. + np.minimum(.5, gain*contrast)
    checks = []
    for side, tangent, _, _ in local_correction._gain_sides(contrast, gain):
        h = 1.e-6 if side == "grow" else -1.e-6
        oracle = 1. + np.minimum(.5,(gain+h)*contrast)
        finite = (oracle-centre)/h
        np.testing.assert_allclose(tangent, finite, rtol=1.e-8, atol=1.e-10)
        assert tangent[0,-1] == 0. and tangent[0,2] == (.4 if side=="shrink" else 0.)
        checks.append(dict(direction=side,step=h,expected_contrast_derivative=tangent.tolist(),
                           finite_difference=finite.tolist(),max_abs_error=float(np.abs(finite-tangent).max())))
    assert [row["direction"] for row in checks] == ["shrink","grow"]
    target = tests+"::test_april_gain_uses_correct_one_sided_column_and_full_clipped_trials"
    result = subprocess.run([sys.executable,"-B","-m","pytest","-q","-p","no:cacheprovider",target],
                            cwd=ROOT,capture_output=True,text=True)
    evidence = dict(final_numerical_commit=ref,published_source_sha256=pins,test=target,solver_fixture="manufactured native geometry; dense volume forward reference",
                    targets=[.82,1.22],checks=checks,pytest_returncode=result.returncode,
                    pytest_output=result.stdout+result.stderr,source_sha256={str(p.relative_to(ROOT)):file_sha(p)
                    for p in (Path(__file__),Path(local_correction.__file__),ROOT/tests,
                              ROOT/"experiments/reconstruct_single_view/test_prior_correction.py")})
    dest = RUNS/"2026-12-01_test_local_contrast_updates/scores/manufactured_gain_final.json"
    dest.parent.mkdir(parents=True,exist_ok=True)
    write_json(dest,evidence)
    print(result.stdout+result.stderr,flush=True)
    result.check_returncode()


if __name__=="__main__":
    main()
