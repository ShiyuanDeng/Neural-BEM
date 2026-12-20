# Plan: test hosted and lone starts on fewer views and on the other measured targets

**Written on 20 December 2026 by `investigator-claude`, on the coordinator's word. `opus-diagnostic` reviews it; no fit runs before the coordinator sends that review.**
It follows the [results of activity 02](../02_join_views_of_the_measured_nested_target/results.md): on FoamDielInt, eight views fitted at once gave the rod and the foam once a host was offered (image error 0.323 against 1.067 for one view).
The same measured Fresnel rows, 5 GHz, one transmitter per row. Not TG-002 and not single view: the user's go of 20 December covers it (see the [plan of activity 02](../02_join_views_of_the_measured_nested_target/plan.md)).

## Questions

**Part A, controls on FoamDielInt.**

1. **Does the host alone do it, without joining?** The hosted start fitted to one view.
2. **How few views does the hosted fit need?** Two and four views.
3. **Do two views fix the range of a lone body?** This is the review's symmetry test without the collision.

**Part B, a choice without the truth, on all three measured targets.**

4. From a fixed set of start topologies, built by rules from the saved single-view scenes only, **does the lowest misfit pick a good scene?**
5. **Does the chosen scene beat our single-view maps averaged**, on each target?

## Who chose what

| Choice | Who |
|---|---|
| Judge by image error and area error | The user, 2 December 2026 |
| This activity, its two parts, the three targets, "choose by misfit on the fitted rows, the rule fixed before the fits", "say plainly which choices were made after seeing FoamDielInt", budget "up to 150 fits" | The coordinator, 20 December 2026 |
| The arms, the six candidate rules, the choice rule and the reading rules below | `investigator-claude`, proposed |

## Settings

As in activity 02, unchanged: `fit_regions`, shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage, 160 work units for each row fitted, the start's own view first.
The same endpoint rule, tie rule and records. Scores by activity 37's scorer against the published circles; the driver never reads them. Nothing under `solvers/` changes.

## Part A: arms on FoamDielInt

| Arm | Rows fitted | Start | Fits |
|---|---|---|---|
| `hosted_one` | View j alone | View j's densest body in a host disc | 8 |
| `hosted_two` | Views j and j+2 | The same | 8 |
| `hosted_four` | Views j, j+2, j+4, j+6 | The same | 8 |
| `lone_two` | Views j and j+2 | View j's densest body alone | 8 |

The host rule is activity 02's: a disc on the body's centre, of twice its area radius, at permittivity 1.5.

## Part B: the candidate starts

Each candidate is built from **one saved single-view scene**, view j's, and fitted to **all views of the target** (8, 8 and 18), view j first.
"Densest" and "second" follow activity 02's rule: highest permittivity, then largest area.

| Candidate | Start scene | Needs |
|---|---|---|
| `own` | The saved scene as it is | one body |
| `lone` | Its densest body alone | one body |
| `hosted` | Its densest body in a host disc | one body |
| `two` | Its two densest bodies, separate | two bodies |
| `hosted_two` | The densest in a host disc; the second outside it | two bodies |
| `two_hosted` | The second in a host disc; the densest outside it | two bodies |

- **Starts.** Every view whose saved scene has the bodies a candidate needs. Four views of FoamTwinDiel have no body and give no start.
- **No valid start.** If the solver's own scene check refuses a start (walls touching, a wall outside the box, the outside body not clear of the host), it is recorded and not fitted.
- **Same start, one fit.** Where two candidates give the same scene (`own` and `lone` on a one-body scene, `own` and `two` on a two-body scene), one fit serves both.
- **FoamDielInt's `own`, `lone` and `hosted` are activity 02's `eight`, `densest` and `rod_in_host` fits**, reused; the driver's fit call is the same.

**The choice rule, fixed before any fit.** For each target, over every returned scene of every candidate and start:

1. Take the lowest root-mean-square misfit over all rows of the target.
2. Among scenes within 5% of that misfit, take the one with the fewest walls; if still tied, the lowest misfit.

That scene is the target's answer. It is scored once by image error and area error. Every candidate is reported beside it.

## Reading rules, fixed before any fit

**Part A.** The 3 mm line is activity 02's: the densest body within 3 mm of the published rod centre in at least six of the eight fits.

- **"The host alone does it"**: `hosted_one` passes the 3 mm line. Otherwise: "joining is needed".
- **"k views are enough with a host"**, for k = 2 and 4: the arm passes the 3 mm line and its mean image error is within 0.05 of the eight-view 0.323.
- **"Two views fix the range of a lone body"**: `lone_two` passes the 3 mm line.

**Part B, per target.**

- **"The lowest misfit picks well"**: the chosen scene's image error is within 0.02 of the lowest image error among all returned scenes of that target.
- **"Joining with a chosen topology helps"**: the chosen scene's image error is below our single-view maps averaged on paper: 0.566, 0.770 and 0.810 for FoamDielInt, FoamDielExt and FoamTwinDiel. Each view alone scored 1.069, 1.161 and 1.090.
- Beside them, for scale: the published rods with no foam score 0.475, 0.502 and 0.356.
- **No lead over any comparator is read.** All rows were scored on 2 December. The comparators' joined numbers are pixel averages of single-view maps; the April network's are 0.300, 0.334 and 0.407.

## Chosen after seeing FoamDielInt

Said plainly, because Part B is only as blind as these allow.

- **The `lone` and `hosted` candidates and the host rule** (factor two, permittivity 1.5) come from activity 02, where they were tried on FoamDielInt and scored. On FoamDielInt, Part B's outcome among `own`, `lone` and `hosted` is already known: misfits 0.50, 0.38 and 0.09.
- **The endpoint rule's walk-back** was written after an activity 02 throwaway.
- **The three two-body candidates are new.** No fit of them exists. I wrote them knowing all three published targets, and after reading the body lists of the other two targets' saved single-view scenes, to make the rules well defined. I did not read those scenes' maps again.
- **All three targets were scored on 2 December.** These are development rows throughout.

## Run budget

- **Up to 150 fits, base checks included.** Planned: at most 142.
  - Base check: 4 replays, two views each of FoamDielExt and FoamTwinDiel. Each must repeat activity 37's saved refit exactly, or the run stops.
  - Part A: 32.
  - Part B: at most 19 on FoamDielInt, 34 on FoamDielExt and 53 on FoamTwinDiel. The driver lists the valid starts before any fit.
- **One 18-row fit is timed first**; it counts as a fit of the plan. Four fits at a time on the CPU.
- Order: base check, Part A, then Part B on FoamDielInt, FoamDielExt and FoamTwinDiel.

## Commands and outputs

- Driver and tests, pushed before any fit: `experiments/join_measured_views/candidates.py`, built on activity 02's [`run.py`](../../../../experiments/join_measured_views/run.py).
- Raw fits: `results/multiple_interfaces/<run date>_test_start_topologies/`, one record per fit, failed ones and refused starts included.
- Report: `results.md` here, with one figure per target: the truth, one view alone, the chosen scene, and every candidate's misfit against its image error.

## Limits known beforehand

- **Two of the three targets are outside the scene model.** In FoamDielExt and FoamTwinDiel a rod touches the foam. Our bodies must stay about 6 mm apart at this resolution, so no candidate can draw those targets exactly.
- **The misfit is read on the rows that were fitted.** A candidate with more walls has more freedom; the 5% rule is the only guard. No row is held out.
- **The choice runs over topologies and starts**: it is a search by misfit, with up to 14 starts per candidate.
- **A two-body start depends on what one view happened to find.** On FoamDielInt the second body is often a small spurious one.
- **Three targets, all scored before, one frequency.** Whatever Part B shows is a development reading.
