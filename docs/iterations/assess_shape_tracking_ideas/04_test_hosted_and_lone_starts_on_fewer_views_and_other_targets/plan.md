# Plan: test hosted and lone starts on fewer views and on the other measured targets

**Written on 20 December 2026 by `investigator-claude`, on the coordinator's word.**
**Revised the same day, before any fit, after `opus-diagnostic`'s [review](review_opus_diagnostic.md)** (`0803a0470`, verdict: fix). The coordinator accepted all four must-fix findings and gave the go. Each change is listed at the end; the first text is at commit `fd4c44cdd`.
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
| "Accept all four and apply to plan.md and the driver, one resolution line each [...] Go; budget 150 fits" | The coordinator, 20 December 2026, on the review |

## Settings

As in activity 02, unchanged: `fit_regions`, shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage, 160 work units for each row fitted, the start's own view first.
The same endpoint rule, tie rule and records. Scores by activity 37's scorer against the published circles; the driver never reads them. Nothing under `solvers/` changes.

## Part A: arms on FoamDielInt

| Arm | Rows fitted | Start | Fits |
|---|---|---|---|
| `host_1view` | View j alone | View j's densest body in a host disc | 8 |
| `host_2views` | Views j and j+2 | The same | 8 |
| `host_4views` | Views j, j+2, j+4, j+6 | The same | 8 |
| `lone_2views` | Views j and j+2 | View j's densest body alone | 8 |

The host rule is activity 02's: a disc on the body's centre, of twice its area radius, at permittivity 1.5.

**The first stage of every arm has already run.** `fit_regions` starts with a band-1 warm-up on the first row, view j's, with the same start, band and 16-move limit as activity 02's `rod_in_host` and `densest` fits. So it should repeat those stages exactly, and its outcome is known:

| Start | Rod centre off after the warm-up, mm, by view 1 to 8 | Within 3 mm |
|---|---|---|
| Hosted (activity 02, `rod_in_host`) | 1.9, 2.1, **21.0**, **27.7**, 0.7, 1.4, **19.1**, 2.3 | 5 of 8; views 3, 4 and 7 are left off |
| Lone (activity 02, `densest`) | 21.6, 23.1, 24.5, 23.7, 22.6, 23.1, 23.3, 22.2 | 0 of 8 |

- `host_1view` adds a band-2 stage on the same row. `host_2views`, `host_4views` and `lone_2views` add a band-2 stage on more rows.
- **The report gives each start's warm-up endpoint** beside its end, and checks that each new warm-up repeats the saved losses.

## Part B: the candidate starts

Each candidate is built from **one saved single-view scene**, view j's, and fitted to **all views of the target** (8, 8 and 18), view j first.
"Densest" follows activity 02's rule: highest permittivity; within 10⁻⁶ of it, the largest area. "Second" is the densest of the remaining bodies by the same rule. Ties at the upper limit 3.2 are common, so the area often decides.

| Candidate | Start scene | Needs |
|---|---|---|
| `own` | The saved scene as it is | one body |
| `lone` | Its densest body alone | one body |
| `hosted` | Its densest body in a host disc | one body |
| `two` | Its two densest bodies, separate | two bodies |
| `hosted_two` | The densest in a host disc; the second outside it | two bodies |
| `two_hosted` | The second in a host disc; the densest outside it | two bodies |

- **Starts.** Every view whose saved scene has the bodies a candidate needs. Four views of FoamTwinDiel have no body and give no start.
- **No valid start.** If the solver's own scene check refuses a start (walls touching, a wall outside the box, the outside body not clear of the host), it is recorded as "no valid start", not fitted and not counted as a fit. The driver runs that check before any fit.
- **Same start, one fit.** Where two candidates give the same scene (`own` and `lone` on a one-body scene, `own` and `two` on a two-body scene), one fit serves both.
- **FoamDielInt's `own`, `lone` and `hosted` are activity 02's `eight`, `densest` and `rod_in_host` fits**, reused; the driver's fit call is the same. Before reusing them the driver compares its module hashes with those in the records.

**The choice rule, fixed before any fit.** For each target, over every returned scene of every candidate and start:

1. **The misfit of a scene** is the square root of the mean of the squared per-row relative misfits, over all rows of the target, for the scene the fit returned.
2. Take the lowest misfit.
3. Among scenes whose misfit is at most 1.05 times the lowest, take the one with the fewest walls, that is, interfaces; if still tied, the lowest misfit.
4. **A returned scene that fails activity 37's geometry check is left out of the choice and marked.** That can happen when a fit keeps its start: starts pass the solver's scene check, which asks for less clearance.

That scene is the target's answer. It is scored once by image error and area error. Every candidate is reported beside it.

## Reading rules, fixed before any fit

**Part A.** The 3 mm line is activity 02's: the densest body within 3 mm of the published rod centre in at least six of the eight fits.

- **The image-error bar is one-sided**: a mean image error of at most 0.373, which is the eight-view 0.323 plus 0.05.
- **"The host alone does it"**: `host_1view` passes the 3 mm line and the image-error bar. Otherwise: "joining is needed". The warm-up already has five starts within 3 mm, so the line rests on what the band-2 stage does with views 3, 4 and 7.
- **"k views are enough with a host"**, for k = 2 and 4: the arm passes the 3 mm line and the image-error bar, **and brings back the three starts the warm-up left off** (views 3, 4 and 7 end within 3 mm).
- **"Two views fix the range of a lone body"**: `lone_2views` passes the 3 mm line. The warm-up left all eight starts 21.6 to 24.5 mm off, so every one must be brought back.

**Part B, per target.**

- **"The lowest misfit picks well"**: the chosen scene's image error is within 0.02 of the lowest image error among all returned scenes of that target. **That lowest is an oracle**: it is picked with the truth, from up to 53 scenes.
- **"Joining with a chosen topology helps"**: the chosen scene's image error is below our single-view maps averaged on paper: 0.566, 0.770 and 0.810 for FoamDielInt, FoamDielExt and FoamTwinDiel. Each view alone scored 1.069, 1.161 and 1.090.
- Beside them, for scale: the published rods with no foam score 0.475, 0.502 and 0.356.
- **No lead over any comparator is read.** All rows were scored on 2 December. The comparators' joined numbers are pixel averages of single-view maps; the April network's are 0.300, 0.334 and 0.407.

## Chosen after seeing FoamDielInt

Said plainly, because Part B is only as blind as these allow.

- **The `lone` and `hosted` candidates and the host rule** (factor two, permittivity 1.5) come from activity 02, where they were tried on FoamDielInt and scored. On FoamDielInt, Part B's outcome among `own`, `lone` and `hosted` is already known: misfits 0.50, 0.38 and 0.09.
- **The endpoint rule's walk-back** was written after an activity 02 throwaway.
- **Part A's warm-up outcomes are known** from activity 02's saved states: the table under Part A. The arms and their bars were written knowing them.
- **The three two-body candidates are new.** No fit of them exists. I wrote them knowing all three published targets, and after reading the body lists of the other two targets' saved single-view scenes, to make the rules well defined. I did not read those scenes' maps again.
- **All three targets were scored on 2 December.** These are development rows throughout.

## Run budget

- **Up to 150 fits, base checks included.** Planned: at most 142.
  - Base check: 4 replays, one multi-body and one single-body view per new target: FoamDielExt views 1 and 3, FoamTwinDiel views 4 and 2. Each must repeat activity 37's saved refit exactly, or the run stops.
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

## Changes after the review

`opus-diagnostic` reviewed the plan at `fd4c44cdd` ([review](review_opus_diagnostic.md), `0803a0470`, verdict: fix). No fit ran for it. The coordinator accepted all four must-fix findings.

| Finding | Resolution |
|---|---|
| **1.** Part A's first stage has already run | The plan gives each start's warm-up endpoint from activity 02's saved states, names it under "Chosen after seeing FoamDielInt", reads the multi-view arms by whether they bring back the starts the warm-up left off, and has the report check that each new warm-up repeats the saved losses |
| **2.** "The host alone does it" also needs the image error | `host_1view` must pass the 3 mm line and a mean image error of at most 0.373. The bar is one-sided for one, two and four views. The coordinator raised the same point |
| **3.** The misfit and the 5% guard were not defined precisely | The misfit is the square root of the mean of the squared per-row relative misfits over all rows of the target. The guard is a misfit of at most 1.05 times the lowest. Walls are interfaces |
| **4.** One name meant two things | Part A's arms are `host_1view`, `host_2views`, `host_4views` and `lone_2views` |
| Note, the base-check views | FoamDielExt views 1 and 3, FoamTwinDiel views 4 and 2 |
| Note, module hashes before reuse | The driver compares them with the hashes in activity 02's records |
| Note, the "second" body | Defined under Part B |
| Note, refused starts | Checked before any fit, recorded as "no valid start", not counted |
| Note, a kept start can break the endpoint limits | Every returned scene gets the geometry check; a scene that fails is left out of the choice and marked |
| Note, the 0.02 bar is an oracle | Said in the reading rule |
