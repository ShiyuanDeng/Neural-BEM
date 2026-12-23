# E2 plan review · tell a missed fit from ambiguous data

**Hold before test seeds.** Keep the four-trace group. Resolve the missing
births, the definition of Missed, the gap constraint and the cost counts
before locking the run. These affect what a pass could mean.

Reviewed by `reviewer-codex`, 23 December 2026. [Plan](plan.md) at
`dafe33985`, [instructions](../source_experiment_instructions.md) lines 8–26
and 44–54, [coordinator's brief](../brief_investigator_fable.md), and
[code](../../../../experiments/tell_missed_from_ambiguous/) through `be1ed519d`.
I read existing development records only. No fits, test seeds or GPU.

## Must fix before running

### 1. Separate a missed area from a failed check

Plan lines 98 and 148 give the rule credit for “compute more” even when it
finds nothing. [The label](../../../../experiments/tell_missed_from_ambiguous/checks.py#L56)
only needs a failed default and one passing area class. A default just above
the cutoff can have exactly the best area. A crash can have no area at all.

For the user's “ends elsewhere”, require a returned, valid default whose
area differs by the fixed factor 1.3 from the lowest-M passing state, with
no differing pair among the 200 passing ends. Keep invalid defaults, failed
checks with agreeing area, and exceptions in separate reported rows. Neither
a failed check nor an exception alone shows a missed area.

Apply the same membership test to [scheduling](../../../../experiments/tell_missed_from_ambiguous/label.py#L104)
and final selection. Keep seed order and the 600-seed limit. If fewer than
20 qualify, the requested group is short. If the coordinator retains the
broader group, name it “default failed, search passed” and report the strict
subset and its size separately. Do not claim 20 demonstrated area misses.

On development MANY seeds 11 and 16 both defaults ended in numerical
failure outside the material range. They explain the two apparent misses
in the table. Neither demonstrates a valid competing default fit.

### 2. Decide the scope of births explicitly

**Area alone can define ambiguity.** Step 1 gives alternatives. Step 2
explicitly gives the rule look-ahead births as well as cut, extend and open.
[Finite changes](../../../../experiments/tell_missed_from_ambiguous/finite_changes.py#L109)
keep a single outline. The current experiment answers a narrower one-body
question. Get the user's agreement to that omission or include a birth test.

The [earlier look-ahead](../../../../experiments/find_why_the_fit_drops_discs/driver.py#L113)
tries another body on a rejected scene and judges the pair. A further
random circle replacing the original body would just be another start.

**Smallest useful addition.** Freeze one residual-based proposal for a
separate disc on a valid one-body end, including a refused end. Jointly
refit the pair on the same noisy traces. Check both walls, separation,
non-vanishing contrast and the same M at both resolutions. Log no valid
proposal, refusal and cost. Fix the proposal and tie order before test data.

- One common proposal from start 0 can be reused across budgets. Charge it
  to each policy that uses it. This costs at most 40 extra joint fits on
  the pass-line cases, or about 200 across the planned searched cases.
  An invalid default needs a declared alternative or an explicit skip.
- Using each budget's best valid end gives at most 120 or about 600 joint
  fits respectively, before reuse. Add proposal and verification solves.
  These are counts. The non-default [region fit](../../../../solvers/bem_inverse/region_fit.py#L366)
  uses nodal physics, outside the coordinator's modal-fit decision. Clear
  that exception, use different node counts from generation and time one
  development case before quoting seconds.
- A rule-only birth is a challenge to the one-body labels. Report it apart.
  For a scored one-versus-two decision, put independent two-body attempts
  inside the 200 label starts as well, replacing a predeclared subset of
  drawn starts. Never let Part B supply a label. One such attempt per case
  is a minimal check with very limited coverage.

### 3. Make Part C answer the question its constraint supports

**The current threefold count is a useful search diagnostic, but it is
not the area-held gap.** [The refit](../../../../experiments/tell_missed_from_ambiguous/gaps.py#L151)
fixes permittivity and filters the final area. Holding exact area would
allow material changes. The current test allows area changes and forbids
material changes. Neither feasible set contains the other. Delete “can
only give a smaller gap” at line 169. The bias can go either way.

For the area question, constrain area during refitting and free the material.
Alternatively, keep A and B about area and explicitly make Part C a separate
**permittivity** question, as in the user's small check. Identify a rival
with a disputed permittivity, hold that value, allow area to move freely
and report the area change. Do not silently call that an area test.

Compare the single and shared searches under the same constraint, including
the unchanged rival. The [label ends](../../../../experiments/tell_missed_from_ambiguous/gaps.py#L165)
have other permittivities. Their lower M cannot establish overstatement
under a fixed permittivity. Keep that comparison separate and descriptive.

Use total G for step 5, with the excess secondary. Report eligible cases,
no rival, incomplete searches and the denominator out of at most 180
candidate comparisons. [Completeness](../../../../experiments/tell_missed_from_ambiguous/gaps.py#L289)
currently counts six listed starts even if a refit raised. Distinguish
exceptions from valid searches finding no better feasible end. Record
missing shared attempts and zero-step outcomes. Keep both resolutions.

### 4. Count the work that sets the prices

[Fit work](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L198)
includes the final coarse misfit. [Start work](../../../../experiments/tell_missed_from_ambiguous/many_starts.py#L60)
leaves the fine check outside it. [Cost](../../../../experiments/tell_missed_from_ambiguous/label.py#L264)
then omits that work and its time from both the policy and price reference.

- Charge five more factorisations per completed fine check, with one forward
  right-hand side per trace per frequency. Count the one weak-start solve.
  Keep start 0 in actual work. If it is sunk for every policy, remove it
  from the price of continuing the search too, or explicitly price a fresh
  200-start rerun. Calculate all three trace prices after correcting counts.
- Report generation separately, ten nodal factorisations per case. In C
  include object 1 predictions, the unchanged rival, retained and known
  states scored across candidates at both resolutions. The [report](../../../../experiments/tell_missed_from_ambiguous/report.py#L241)
  currently totals refits alone. Separate post-run truth scoring.
- On the default modal path [A4](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L157)
  factors once per frequency. [B7](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L315)
  reuses factors for receiver columns. Flag missing work on exceptions.
  Do not price unknown work as zero if it could decide the pass.

Count numerical failures, invalid returned states and fine-check exceptions
separately. [The current failed count](../../../../experiments/tell_missed_from_ambiguous/checks.py#L78)
tests only for missing M. Development MANY seed 16, start 46 has M and a
fine-check exception. Specify whether a numerically interrupted but valid,
independently checked end is eligible. Do not label infrastructure errors
as physical misses.

## Other decisions to freeze

### Middle group and the meaning of a pass

**Keep seeds 100–139 without selection.** Fixed geometry removes the trace
count shortcut. The six development MIDDLE searches had only 60 starts each.
They motivate the check but do not guarantee both classes at 200 starts.

At budget 20 split by the **reference** answer. On the measure side count
only “measure more”. On the other side require the exact three-way answer,
including “compute more” for stuck and “stop” for a passing unique default.
Use at least the ceiling of 80% of each denominator. With either side below
eight, give counts and no overall middle pass. Show the three-way confusion
table, stuck count and a reading excluding stuck.

[The current report](../../../../experiments/tell_missed_from_ambiguous/report.py#L76)
groups by label and lacks this split. A unique middle case can require
either stop or compute. Add the calculation and a small made-up table test.
Stuck means no passing end found. “Compute more” there is a convention.
Delete “No restart can” at line 187. A failed middle test means the
fixed-layout test failed, without identifying the cause.

The planned rule distinguishes measure from everything else. Once it sees
no differing pair, the default check alone separates compute and stop.
Missed therefore passes unless the independent rule finds a differing
passing pair often enough. Report how many misses the budget actually
repairs, how many valid alternatives it finds and how often finite changes
alter the answer. Report label doubts without relabelling.

**Cost is favourable by construction, though a pass is not guaranteed.**
Under [the price rule](../../../../experiments/tell_missed_from_ambiguous/rule.py#L77)
everyone pays the correct action. Only search overhead and unnecessary
actions separate policies. Always compute wastes the searches on Ambiguous.
Always measure wastes 20 eight-trace purchases on Missed. A wrong stop adds
zero penalty. The two wasted totals need not match at the middle price.

Trace count plus the default check is perfect on the selected groups by
definition and has no search cost. Even always stop would tie that cost
under this accounting despite zero correct answers there. Keep the user's
line and show the no-search comparison beside it. Suggested wording if it
passes — “The rule met the two selected-group thresholds and cost less than
both constant actions at the stated prices. Layout and the default check
alone answered every selected case at lower cost.” Report the fixed-layout
result alongside. This cannot establish savings over an informed policy.

### Data check and truth access

**Keep the 95% point of N as a declared noise tolerance.** It describes
a fixed true prediction under the noise model. It supplies no 95% guarantee
about a fitted alternative or a pair selected among 200 ends. At N = 20,
31.41 gives substantially more room than the discrepancy stop at 24.2.
Subtracting a nominal parameter count assumes a regular fit with known
effective dimension. This stopped, nonlinear search does not supply one.

I recounted [development records](../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous_throwaway/dev_search/)
for seeds 0, 1, 2, 3, 11 and 16 using valid ends and both resolutions.
All six FEW cases were ambiguous at 31.41. Five remained so at 24.2.
Seed 0 went from 180 passing ends with area ratio 2.019 to 159 with ratio
1.189. The cutoff matters but cannot explain the other five. Both MIDDLE
ambiguities survived the tighter check. Keep the planned sensitivity table
on identical cases, including labels that appear only at alternative limits.
Report default-pass and answer changes as well as label names.

**No direct test-truth lookup found in selection.** [Generation](../../../../experiments/tell_missed_from_ambiguous/line_data.py#L57)
sets eta from the clean signal. This supplies a case-specific noise scale
to the [B5 weighting and discrepancy stop](../../../../solvers/bem_inverse/policy.py#L108)
and the check. Say explicitly that it is known simulator metadata. Freeze
it when generating data. Do not claim the procedure estimates noise from
observations or that it has no clean-data dependence.

[Case files and starts](../../../../experiments/tell_missed_from_ambiguous/many_starts.py#L51)
separate truth, noise, label draws and rule draws. Start 0 is deliberately
shared. The rule uses observed data and independent draws. Thresholds and
geometry limits are fixed. Development truth informed model checks and
settings. Keep that disclosure. The 512-point checks, nodal 128/256 data
and doubled modal checks match the intended separation.

### Run notes

- Add the exact launch and report commands to the plan. Freeze all choices
  before Part A. The [launcher](../../../../experiments/tell_missed_from_ambiguous/launch.sh)
  proceeds directly through B and C. Keep the truth report after the commit.
- Check the all-group timing estimate against the completed records.
  Including fine checks, mean elapsed seconds per saved start were 11.5
  FEW, 7.7 MIDDLE and 9.6 MANY across 1,200, 360 and 1,198 records. These
  are development timings under load, with slow fits included. One block
  has 240 initial FEW/MANY fits, not 480. Two blocks have 480.
- Keep the fixed finite changes and separate streams. Record skipped
  changes and compare with no changes. Describe unseen minima as a
  heuristic on area classes. The stopped ends need not be local minima.
  Quick gap, information gain and polarisation are outside E2.
