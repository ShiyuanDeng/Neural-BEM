# Compare the cavity decision with similar methods

Written 1 December 2026 by `investigator-claude`, before any comparator ran on a study row.
It follows [activity 27](../27_test_the_air_core_fit/plan.md). The user asked to "iterate by comparing with similiar methods, and summarise our innovation and advantages if there are any or potential ones".

## Questions

1. **Prior work.** What is the closest published work on finding a cavity or nested interface in a dielectric from one transmitter at one frequency, and which parts of our method does it already contain?
2. **Same rows, same rules.** On the 40 open rows of [activity 19](../19_test_the_fine_mesh/results.md), how do our two versions compare with a Born iterative method and with the released learned model?

## Who chose what

| Choice | Who |
|---|---|
| Compare with similar methods: read primary sources and reuse the [activity 06](../06_reconstruct_single_view/prior_art.md) and [activity 12](../12_run_final_single_view_comparison/research_contribution.md) memos; run BIM, the free two-fit rule and the SingleTX-EISP learned model if MNIST-trained weights exist; score with the same hole and copy rules; competent baselines first | The user, through the coordinator, 1 December 2026 |
| The BIM settings tried, the two readings of a pixel map, the success measure and the rule for "beats" | Me, fixed here |

## Part 1: prior work

Four elements of our method are checked against the literature:

- **E1.** A boundary-integral fit of two nested Fourier curves and the wall permittivity from one view at one frequency.
- **E2.** The inner region held at the background value, with the wall value refitted alone between curve stages.
- **E3.** "Cavity or solid" decided on receivers of the same illumination that were held out of the fit.
- **E4.** A filled copy of every ring as a control, to count false holes.

For each source the report gives its setup, its unknowns, which of E1 to E4 it contains, the sections read and one short quotation. A search that finds nothing is reported as that, with its terms; it is not proof that something is new.

## Part 2: methods on the same rows

| Method | Kind | Uses |
|---|---|---|
| Free two-fit rule, [activity 19](../19_test_the_fine_mesh/results.md), frozen | ours, curves | 24 fit receivers, 8 held back |
| Air-core fit, activity 27 | ours, curves | 24 fit receivers, 8 held back |
| Born iterative method, `eispy2d`, on the native 64 × 64 grid | comparator, pixels | all 32 receivers |
| October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe | comparator, pixels, learned | all 32 receivers |

**The learned model exists for MNIST.** The release's one-transmitter checkpoint was trained on CYLINDER and MNIST together with 5% noise, and the release has an MNIST test recipe for it. Our scenes come from the MNIST test set. The filled copies are made by us and are not in its training data.

**BIM gets its best showing.** Activity 07 froze 10 updates and a spectral cutoff of 0.05 for CYLINDER, whose contrast is at most 0.5. Here the contrast reaches 1.5. Eight settings are run: 10 and 30 updates, cutoff 0.2, 0.1, 0.05 and 0.02, with the contrast bounded to 0 to 1.5. The setting with the most scenes succeeding on these rows stands for BIM; ties go to the lower data misfit. This choice uses the truth of open rows, in BIM's favour.

**Reading a pixel map.** A pixel method makes no call, so its map is read directly, with the scorer of activity 19:

- a ring is **found** when the map shows a hole that matches the true one;
- a copy **has a hole** when the map shows an enclosed hole.

Two readings of "the map shows": at the truth's wall level, which is the rule our maps are held to, and at half the map's own peak. For a copy, two sizes: any enclosed hole, or only a hole that would qualify as a ring (50 pixels, inscribed radius 3 pixels). Each comparator is given whichever combination suits it best.

**Measure.** A scene **succeeds** when its ring is found and its filled copy has no hole. There are 10 scenes in each condition, 20 in all. Rings found and copy holes are reported beside it, and the image contrast error, where a pixel method may well be better.

**"Beats", fixed now.** One of our versions beats a comparator when it has more scenes succeeding of 20, under the truth-level rule, than the comparator has under its most favourable reading. If one of our versions beats every comparator, it is frozen and taken to a blind test on fresh zeros from index 306 (activity 29). If not, the report says so.

## What may be claimed

- These rows are open. Our versions were developed on them and BIM is tuned on them. Nothing here is a blind result.
- The learned model saw MNIST zeros in training; ours uses no training data. The filled copies test what each method does off that distribution.
- A pixel map and a two-level curve map are different outputs. The hole and copy rules compare them on one question only: is there a cavity.

## Budget

No fit. 320 BIM runs and 40 network runs, each under a second, one CPU thread, once each. A failed run is recorded and kept.

## Before this plan

Both comparator runners were tried on two made-up observations, a ring and a solid, built with our forward solver on the native acquisition. No study row has been given to either comparator. The scorer was run on our two curve methods only, whose results were already known.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY -B -m experiments.compare_cavity_methods.compare run --method bim --workers 4
$PY -B -m experiments.compare_cavity_methods.compare run --method learned --workers 2
$PY -B -m experiments.compare_cavity_methods.compare score
```

## Outputs

Code: [`experiments/compare_cavity_methods/`](../../../../experiments/compare_cavity_methods/). Evidence: `results/multiple_interfaces/2026-12-01_compare_cavity_methods/` with the comparator maps in a committed archive, the launch records and `scores/`. The reports are `prior_art.md` and `results.md` here, with one figure.
