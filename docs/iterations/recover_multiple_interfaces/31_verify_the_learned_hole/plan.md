# Verify the learned model's hole with the measured row

Written 1 December 2026 by `investigator-claude`, before any run of this activity.
It follows the [blind test of activity 29](../29_test_the_air_core_fit_blind/results.md). There the learned model found 39 of 40 rings but drew a ring-sized hole in 9 of 40 filled copies; our fits drew few or no false holes but missed many rings.

## Question

Let the learned model propose and physics verify. Where the network's map shows an enclosed hole, does the measured row say the hole is there? If the check removes the false holes and keeps the true ones, the pair should beat either alone.

This is development on open rows. Nothing here is a blind result.

## Who chose what

| Choice | Who |
|---|---|
| The learned model proposes, our check verifies: compare the misfit of the network's map with that of the same map with its hole filled at the surrounding wall value, by the native pixel forward; call a cavity only if the hole lowers the misfit by the frozen gain margins. Development on the open activity 28 and 29 rows. No fit. Note that the network saw all 32 receivers, and look for a fair held-out form | The user's loop, through the coordinator, 1 December 2026 |
| How a hole is found and filled, the held-out form, the readings and the rule for "leads clearly" | Me, fixed here |

## Rows

The 40 open rows of [activity 19](../19_test_the_fine_mesh/results.md), on which activity 28 compared the methods, and the 80 rows of activity 29, now unsealed. Frozen scenes succeeding, at each method's locked reading:

| Rows | Learned model | Free two-fit | Air-core fit |
|---|---:|---:|---:|
| Activity 29, of 40 | 30 | 24 | 21 |
| Activity 19, of 20 | 11 | 11 | 16 |

## Method

No truth is read in steps 1 to 4.

1. **Proposal.** Take the released network's map. Mark its wall as the pixels at or above half its own peak contrast. Its holes are the enclosed regions of the rest.
2. **Filled map.** Fill every hole with the mean of the wall pixels within 3 pixels of it.
3. **Check.** Solve the native pixel forward for both maps and take each one's relative misfit on the measured receivers. The gain is the filled map's misfit minus the network map's.
4. **Call.** Cavity only if the gain is above 0.02 and above a tenth of the filled map's misfit: the two frozen margins of the [activity 16 rule](../../../../experiments/replicate_ring_recovery/cavity_call.py). A map with no enclosed hole is "no cavity". The selected map is the network's on "cavity", else the filled one.

**Two arms.**

| Arm | The network is given | The check uses |
|---|---|---|
| `replay` | all 32 measured receivers | all 32 |
| `held_out` | the 24 fit receivers as measured, and 8 values interpolated from them | only the 8 measured receivers the network never saw |

The `replay` arm is not a held-out test: the network has already seen every sample the check uses.

**The held-out form.** The receivers sit in 32 equal steps round the ring and our fits hold back every fourth. A field from an object this size is limited in angular order. If it has no order above 11, the 8 held-back samples follow exactly from the other 24, through 8 equations with a unitary matrix. The network gets those 8 interpolated values in place of the measured ones. On a made-up ring the interpolated values were within 2% of the true ones. With 5% noise each interpolated value carries about 1.7 times the noise of a measured one.

## Scoring and reading, fixed now

The scorer of activity 19, at the truth's wall level. A ring is found when the call is "cavity" and the selected map shows the true hole. A copy has a hole when the call is "cavity" or the selected map still shows one.

- **Primary:** only a ring-sized hole counts in a copy. This is the learned model's locked reading, so the counts compare with 30, 24 and 21.
- **Strict:** any enclosed hole counts in a copy, the rule our curve fits are held to. Reported beside it.

The network alone is scored again by the same code; it must read 30 and 11 scenes, or scoring stops.

**"Leads clearly"**: in the `held_out` arm, on both sets of rows, more scenes succeeding than every method in the table above at the primary reading, and no more copy holes than the network alone. Then I propose a fresh blind test from beyond the activity 29 cohort for review, and release nothing without the coordinator's word. The `replay` arm is reported as the coordinator asked, but it cannot carry that proposal alone.

## What may be claimed

- A development result on open rows. The margins are the frozen ones and nothing is tuned here; but these rows have been seen, and the idea was formed after seeing them.
- The pair is not training-free: it uses the released network.

## Budget

No fit. 120 runs of the network on the held-out inputs, and 480 pixel forward solves. One CPU thread, about three minutes.

## Before this plan

Three light tests ran on made-up data: the interpolation, the filling of a hole, and the check keeping a true hole while refusing a false one. One study file gave the acquisition only. No study row has been checked.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.verify_learned_holes.verify
$PY -B -m pytest experiments/verify_learned_holes/test_verify.py -q
$PY -B -m $M inputs              # the held-out inputs; no truth
$PY -B -m $M maps --workers 2    # the network on them
$PY -B -m $M check               # both arms: calls and selected maps; no truth. Push before scoring
$PY -B -m $M score               # outcomes beside the frozen counts
```

## Outputs

Code: [`experiments/verify_learned_holes/`](../../../../experiments/verify_learned_holes/). Evidence: `results/multiple_interfaces/2026-12-01_verify_the_learned_hole/` with `held_out_inputs.json`, `calls.json`, the maps in a committed archive, and `scores/`. The report is `results.md` here, with one figure.
