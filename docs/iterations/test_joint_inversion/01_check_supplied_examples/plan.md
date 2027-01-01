# 01 · Check the supplied circle and scoring examples

1 January 2027 · Coordinator · R00, before local checks · parent e023b410b

The user asked us to follow the two Downloads. The standalone instructions
match the packaged [assignment](../../../../experiments/joint-inversion/AGENTS.md).
Keep the workspace rules and the supplied scripts unchanged.

| Check | Expected result and stop rule |
|---|---|
| Independent plane wave circle | Reproduce the angle rankings at both cutoffs and the curvature counterexample at all six settings. Any failed assertion blocks use of this example. |
| Scoring fixture | Two object groups, three invented cases, four methods, seed 37. Recover mean gain 0.15 and interaction 0.08. Reject broken pairs, invalid scores and cap violations. Repair any failure before local scoring. |

One run per script. No inverse fit, test split, measured readings, GPU
or timing comparison. The 5 placements, 25 readings and 3 s in the
fixture are artificial limits. Budget 30 s per script and under 1 MB.
Use gf5 Python 3.12.13, NumPy 2.4.6 and SciPy 1.17.1 on one CPU thread.
Record elapsed process time and peak resident memory including setup.
Keep both logs on failure. Continue with the local checks in 02.
Run at the repository root into a fresh output folder.

```bash
set -e
out=$PWD/results/joint_inversion/2027-01-01_check_supplied_examples
mkdir -p "$(dirname "$out")"
mkdir "$out"
cd experiments/joint-inversion
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH"
/usr/bin/time -f 'elapsed_s=%e max_rss_kib=%M exit=%x' timeout 30 python check_tm_circle.py > "$out/circle.log" 2>&1
/usr/bin/time -f 'elapsed_s=%e max_rss_kib=%M exit=%x' timeout 30 python score.py --self-test > "$out/score.log" 2>&1
```

SHA-256 of the input archive is
`058e08d6fa27e3f51f803a5362b8ce914a84e911acaa571d1c8d3c7c7d8b3e98`.
The shared instructions have digest
`5bd7bb7fe951762064deb6cbcf06362658432e10b2178c1fa85ebb48106d559e`.
