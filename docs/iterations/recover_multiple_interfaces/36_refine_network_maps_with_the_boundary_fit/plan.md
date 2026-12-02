# Refine the network's map with the boundary fit: a sizing on open rows

Written 2 December 2026 by `investigator-claude`, before any run of this activity.
It follows [activity 35](../35_revise_the_cylinder_search/results.md): no change to the search loop earned a blind test, and the search is the main loss on touching cylinders.

**Open rows only. This activity sizes an idea; it tests nothing blind.** No sealed case is read. Nothing under `solvers/` is changed.

## Aim, set by the coordinator

The coordinator, 2 December 2026, under the user's overnight permission:

> Open activity 36: start our fit from the network map and let the physics refine shapes and material values. Develop on open rows of both data sets: MNIST (where we are far behind; say first whether the MNIST truths are piecewise constant or graded, since a piecewise fit cannot beat a graded truth) and the CYLINDER touching group [...]. Comparators: the network alone and the activity 12 selector; image error primary, area error at the truth level secondary; go rule and guard fixed in the plan before any fit.

And afterwards: "activity 36 is the sizing on open rows only, with its go rule fixed first and no blind plan unless it passes. Keep it cheap."

**The method uses a released network**, as the activity 12 selector does. It is not training-free. Any gain is a gain of "network plus our physics" over the network or over the selector.

## Questions

1. Are the MNIST truths piecewise constant or graded, and what image error can a piecewise scene reach on them at best?
2. On open rows, does a boundary fit started from the network's map beat the network alone and the activity 12 selector?

## Step 0: what a piecewise scene can reach, from the truth alone

No fit and no map. For each open scene I compute the best image error a scene of the solver's kind could have if its shapes were perfect:

| Floor | Scene it stands for |
|---|---|
| One material | Each connected object gets one value, its own mean. The level that bounds the object is chosen per scene to give the lowest error |
| Two nested materials | As above, with a second level inside the first, each connected piece at its own mean |
| Gap, CYLINDER only | The truth with a 2.6-pixel gap along every shared edge, as in activity 35 |

I also report how many distinct values a truth holds, which answers "piecewise or graded".

**The gate, fixed here.** A data set stays in this activity only if its lowest floor is at least 0.05 below the network's mean image error on the same rows. Otherwise it is dropped before any fit, and the report says a piecewise fit cannot lead there.

## Step 0 result, recorded before any fit

Run on 2 December 2026, about 06:50 UTC. Record: `results/multiple_interfaces/2026-12-02_refine_network_maps/floors.json` and `floors.csv`.

| Rows | Distinct values in a truth | One material | Two nested | Gap | Network | Gate |
|---|---|---|---|---|---|---|
| CYLINDER, all 64 scenes | 1 to 3 | 0.090 | | 0.124 | 0.356 | passes |
| CYLINDER, 30 touching scenes | 2 to 3 | 0.192 | | 0.264 | 0.377 | passes |
| MNIST, 20 rings | about 240 | 0.295 | 0.178 | | 0.267 | passes |
| MNIST, 20 filled copies | about 225 | 0.188 | 0.116 | | 0.321 | passes |

Mean image error of the best piecewise stand-in with perfect shapes; clean rows.

- **CYLINDER truths are piecewise constant. MNIST truths are graded**: a digit holds over two hundred distinct values.
- **On touching cylinders, one body over the whole cluster with one value (0.192) is a better stand-in than separate bodies kept 2.6 pixels apart (0.264).** That favours a seed taken from the network's blob.
- **On MNIST rings a one-material scene cannot lead.** Its floor, 0.295, is above the network's 0.267. Only two nested materials with perfect shapes would (0.178).
- **The gate passes for both data sets as written**, MNIST by its two-material floor. But this plan's seed gives each body one material. So on MNIST rings `R` cannot lead on the mean, whatever the fit does; only `S3` could, by choosing row by row. I keep MNIST in, as the gate says, run it second, and expect a fail on rings. Filled copies have room: 0.188 against 0.321.

## The method

**Seed: a scene read off the network's map.**

1. Take the pixels at or above half the map's own peak contrast. Each connected region of at least 6 pixels is a body; at most the three largest are kept.
2. Each body's outline is its region's boundary, as a closed curve of order 5. Its material is the map's mean over the region, held within the data set's bounds.
3. An enclosed background region of at least 6 pixels inside a body is a nested interface holding the background material.
4. If two outlines are closer than the solver allows, both are shrunk about their centres in steps of 5%, up to ten steps. If that fails, the smaller body is dropped.
5. If the map shows nothing, there is no seed and the network's map is returned.

**Refinement.** One fit of all outlines and materials on 24 of the 32 receivers, with the solver's `fit_regions`, the work cap of 160 and the endpoint rule as committed. Then the same held-out rule as the search loop, against the seed: the refined scene is kept only if both held-out groups improve by more than 0.02 and by more than a tenth. If kept, one refit on all receivers.

**Output.**

| Name | What it returns |
|---|---|
| `R` | The refined scene's map if it was kept; otherwise the network's map |
| `S3` | Of three maps, the one that replays the measured row best: the network's, the boundary fit's saved map, and `R`'s. The replay is that of the activity 12 selector (`NativeTX0.replay`, all rows) |

**Two settings of the fit are run**, to choose one by the rule below: shape order 4 (`R4`, `S3-4`) and shape order 2 (`R2`, `S3-2`).

`B` of activity 35 stays on the shelf, as the coordinator decided. `P` is not used.

## Rows and comparators

| Data set | Rows | Network | Comparators |
|---|---|---|---|
| CYLINDER | The 128 open rows of activity 34: 64 scenes, clean and 5% noise | April, clipped as the selector uses it | The network alone; **the activity 12 selector**, from its saved maps |
| MNIST, if it passes the gate | The 20 open zeros of activity 29: rings and filled copies, clean and noisy, 80 rows | October, as run in activity 29 | The network alone; the selector's rule applied to the saved two-fit map and the network's map |

The CYLINDER touching group (60 rows) is reported on its own. A blind test could not pick it out, so the method is judged on all 128 rows.

## Measures and rules, fixed here

- **Image error is primary; area error at the truth level is secondary.** Both as in activity 33.
- **Which setting goes forward:** the `S3` with the lower mean image error over its data set's open rows; within 0.005, order 2.
- **Guard, CYLINDER:** against the activity 12 selector, the mean image error may not rise by more than 0.01 on the one-cylinder rows, nor by more than 0.02 on the several-apart rows.
- **Go rule, CYLINDER:** the chosen `S3` beats the activity 12 selector on the 128 rows: the 95% paired interval of selector minus `S3` over the 64 scenes is clear of zero in the clean rows and in the noisy rows.
- **Go rule, MNIST:** the chosen `S3` beats the network alone on the ring rows, clean and noisy, in the same way.
- The interval is that of activity 12: 10,000 resamples of the scenes, seed 20261201.
- **Only a pass earns a blind-test plan** (activity 37), for Codex's review and the coordinator's release. A fail is reported as a fail. I tune nothing on these rows.

## Checks

1. My replay reproduces the saved selector: on the 48 final rows, the same map is chosen from the same two candidates.
2. A seed's drawn map covers the network's half-peak support: the overlap is reported for every row.
3. Every run records its input hash, the network map's hash, the source commit, the seed, the fit and the held-out errors.
4. A failed run is kept, and its output is the network's map.

## Budget

- Step 0: no fit.
- Per run: at most two fits (the refinement and the refit). CYLINDER: 128 rows, two settings, **at most 512 fits**. MNIST, if kept: 80 rows, two settings, **at most 320 fits**.
- Workers follow the memory guard: free memory over 8 GB a run, never more than the idle cores. Detached, with a state file and no time stop.
- Fits used so far: 4,493.

## Commands and outputs

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
export PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1
$PY -m experiments.refine_network_maps.floors                  # step 0
$PY -m experiments.refine_network_maps.refine run --data cylinder --order 4 2
$PY -m experiments.refine_network_maps.refine score
```

| What | Where |
|---|---|
| Code | `experiments/refine_network_maps/` |
| Floors, runs, scores | `results/multiple_interfaces/2026-12-02_refine_network_maps/` |
| Report and figures | `results.md` and `figures/` in this folder |

## Who chose what

| Choice | Who |
|---|---|
| The idea; both data sets; the two comparators; image error primary and area error secondary; the go rule and guard fixed before any fit; a sizing only, kept cheap; `B` on the shelf | The coordinator, 2 December 2026 |
| The floors and the gate; the seed; the keep rule; the two outputs and two settings; the tolerances; the checks | Me, fixed here |

## After this activity

The coordinator approved the next one whatever this shows: the measured Fresnel targets in the one-transmitter setting, training-free, with real comparators on the same measured rows. It is not started until this activity is reported.
