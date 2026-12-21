# How much of each stage does a tracking fit use? Results

Activity 10 of [assess_shape_tracking_ideas](../). Read on 21 December 2026, around 03:15 UTC.

This is a reading of saved records only: no fit, no GPU and nothing written under `results/` or `solvers/`. Definitions and rule values are in [plan.md](plan.md); they were committed (`cfbc2b8bc`) before anything was counted. Every number below comes from [count_stage_use_output.md](count_stage_use_output.md), written by [count_stage_use.py](count_stage_use.py) in under a second on one CPU thread.

The user decides the new policy. This page reports evidence and lists options with their evidence. It does not choose one.

## Short answer

- **Most of a tracking fit's work comes after it is already within 5%.** Of 52 tracked fits at contrast 4, 50 were within 5% by the end of the first stage (`full_1_M11`). The median fit then spent 94% of its work units after that point: 1655 units, or 17 s on the fit clock with the GPU alone.
- **Stage use, as median (max) accepted steps against the limit of 22:**

  | Stages | Unit quota | Steps used | What ends the stage |
  |---|---|---|---|
  | 1 (`full_1_M11`) | 1500 | 5 (16) | in effect convergence: no proposed step is large enough to try |
  | 2–3 | 1500 | 3 (6) and 3 (22) | the same |
  | 4 | 304 | 3 (4) | mostly the same |
  | 5–15 | 304 | 2–3 (4) | mostly the quota |

  A 304-unit stage holds at most 4 accepted steps, so the 22-step limit never binds there.
- **With the truth, the steps that mattered** (those before the fit settles within 0.1 points of its final error) are:
  - all of stages 1–2;
  - about half of stage 3 on 5° steps, and all of it on 15° steps;
  - 1 (4) in stage 4;
  - 0 (median) in stages 5–10.

  A few slow 15° fits kept improving by tenths of a point late on.
- **Without the truth, the loss is a poor guide on clean data.** It keeps falling by more than 1% a step through every stage while the area error stays flat. In 43 of 52 fits the last such step came after the settled point.
- **Inside a stage the loss does show the stall.** The last accepted step of stage 1 usually cuts the loss by less than 1%.
- **Replay of simple stop rules** on the saved traces (median over tracked fits; full list in [Q6](#q6-replay-of-truth-free-stop-rules)):
  - **Handing over at the end of stage 1:** 190–450 units and 2–4.5 s, against 800–2650 units and 7–26 s for the full schedule. Area error is 0.6% on 5° steps and 2.3% on 15° steps, against 0.06–0.75% for the full schedule. One clean frame and one or two noisy frames go above 5%.
  - **Handing over after stage 3:** 650–970 units and 6–10.5 s. Area error is 0.24–1.03%.
  - Add about 2.9 s of setup to each of these.
- **Noisy fits already stop at the noise level,** after 570–2280 units (20 of 28 noisy fits). Every early rule except G(10%) hands over sooner than that; the stage-1 rules hand over at a quarter to a third of those units.
- **Drift is the main unknown.** Each frame is replayed from its saved start. In 09 the real capped arm (247 units) drifted frame by frame, which the replay cannot show.

## Q1. The schedule a carried fit runs, and its stop rules

**Code path.** Carried fits run `RealOnlyPolicy(fit_seconds=120, frequency_schedule='simultaneous')`, entered at `full_1_M11` with the stored band 192:
- the policy: [check_truth_band_starts.py L62–69](../../../../experiments/comparison/check_truth_band_starts.py#L62-L69), [bem.py L49](../../../../experiments/comparison/bem.py#L49);
- the stage list: [real_only_policy.py L117–138](../../../../solvers/bem_inverse/real_only_policy.py#L117-L138);
- quotas: [L62–63](../../../../solvers/bem_inverse/real_only_policy.py#L62-L63);
- bands, cleanup and frontier: [policy.py L84–93](../../../../solvers/bem_inverse/policy.py#L84-L93).

**Where this sits in the A1–C12 chain** of [the information chain](../../../reference/inverse_information_chain.md). Each stage is one call of [`fit_stage`](../../../../solvers/bem_inverse/fit_stage.py), the default path. Each accepted step is:
1. a C9 proposal;
2. the A1–A4 forward solves of the candidate and its B5 loss;
3. the C11 accept;
4. C12 rebuilds J (B7–B8).

**Who checks which limit.**
- `fit_stage` tests the per-step stop rules.
- The work ledger ([work.py L67–101](../../../../solvers/bem_inverse/work.py#L67-L101)) enforces the quotas, the cap and the wall.
- The runner ([runner.py L232–259](../../../../solvers/bem_inverse/runner.py#L232-L259)) ends a noisy fit at the noise level and adds the frontier-released stages.

**The stages:**

| # | Stage | Shape band | Step limit | Unit quota | Cleanup at entry (crop to band 64) |
|---|---|---|---|---|---|
| 1–3 | `full_1_M11`, `full_2_M15`, `full_3_M19` | 11, 15, 19 | 22 | 1500 | noisy data only |
| 4 | `full_4_M25` | 25 | 22 | 304 | always (clean data: only here) |
| 5–6 | `full_5_M31`, `full_6_M37` | 31, 37 | 22 | 304 | noisy data only |
| – | frontier measurement | – | – | 2 units | – |
| 7–15 | `full_7_M43` … `full_15_M91` | 43 … 91, by 6 | 22 | 304 | noisy data only |

Stages 7–15 are released only while the measured frontier lies above the previous band, up to 95 ([real_only_policy.py L126–138](../../../../solvers/bem_inverse/real_only_policy.py#L126-L138)).

**Stop rules inside a stage.** Each ends the stage, and the next stage starts.
- **No decreasing step.** Five damping tries of eight step lengths each, none of which lowers the loss ([fit_stage.py L298–422](../../../../solvers/bem_inverse/fit_stage.py#L298-L422)). A proposed step below the relative step tolerance (1e-7) is skipped without a solve.
- **Gradient.** The largest gradient entry is at most 1e-7 ([stage_types.py L57](../../../../solvers/bem_inverse/stage_types.py#L57), [fit_stage.py L466–471](../../../../solvers/bem_inverse/fit_stage.py#L466-L471)).
- **Tiny step.** The accepted step is at most 1e-7, relative.
- **Loss tolerance.**
  - Clean data: loss at most 1e-14.
  - Noisy data: loss at most 1.1² times the expected noise loss ([policy.py L114–118](../../../../solvers/bem_inverse/policy.py#L114-L118)). This also ends the whole fit ([runner.py L236–240](../../../../solvers/bem_inverse/runner.py#L236-L240)).
- **Step limit.** 22 accepted steps ([policy.py L121](../../../../solvers/bem_inverse/policy.py#L121), [fit_stage.py L270](../../../../solvers/bem_inverse/fit_stage.py#L270)).
- **Unit quota.** The next batch plus a 12-unit endpoint reserve would pass the quota ([work.py L96–99](../../../../solvers/bem_inverse/work.py#L96-L99)).

**Limits on the whole fit.**
- **The 13412-unit cap** ([policy.py L63](../../../../solvers/bem_inverse/policy.py#L63)). No carried fit came near it.
- **The 120 s wall** on the fit clock. It is checked before each batch and at each stage entry, so one long call can overrun it: 09's forecast frame 3 ran 234 s.
- **A numerical failure** also ends the fit.

**Progress exit: off.**
- `plain_progress_exit=False` is the default ([policy.py L71](../../../../solvers/bem_inverse/policy.py#L71)), and the `full` policy leaves it so.
- The shortened-step exit needs the `agreement` damping rule, but these fits use `schedule`.
- So no rule ends a stage for slow progress, only for no progress.

**What a stage costs, read from the ledger.**
- **Unit costs:** a forward batch (one solve per frequency) is 19 units. Building J is 38: 19 reciprocal units plus 19 for the contrast column.
- **Per stage:** a stage with k accepted steps and no rejected candidate costs 57 + 57k. This held for all 248 such stages.
- **So** a 304-unit stage holds at most 4 accepted steps, a 0-step stage costs 57 units (78 of 89 such stages), and 22 steps in a 1500-unit stage cost 1311.

**The records match the code**, with 0 mismatches:
- entry at `full_1_M11`, M as named, storage 192;
- quota 1500 for bands 11, 15 and 19, and 304 after;
- cap 13412 and wall 120 s;
- one trace row per accepted step;
- the last row's error equals the record's.

## What was read

**Fits.**
- **At contrast 4:** 70 tracking fits that ran, all with per-step traces.
  - 07 carry: 28 fits.
  - 09 carry: 23 fits.
  - 09 forecast: 19 fits. Its frame 1 is the carry fit itself and is counted once.
- **Groups.**
  - **Tracked** (end within 5%, read `held` or `corrected`): 52 fits. These make the main tables.
  - **Missed:** 12.
  - **No usable state:** 6.
- **Unavailable**, because their predecessor had no usable state: five slots, listed in the output.

**Records.** The kept `record.json` was used throughout. Eight 07 sequence slots also keep a `record_first_try.json`; those first tries were not counted. They are listed in the output.

**Seconds.** These are on the fit clock and given only for the 41 tracked fits that had the GPU alone. Setup is apart: median 2.88 s, range 0.76–3.36 s, over 59 GPU-alone fits. 09's forecast took another 0.33 s on the CPU.

| | clean 5° | clean 15° | clean 45° | noisy 5° | noisy 15° | noisy 45° |
|---|---|---|---|---|---|---|
| tracked | 15 | 16 | 0 | 12 | 9 | 0 |
| missed | 0 | 2 | 7 | 0 | 0 | 3 |
| no usable state | 0 | 0 | 2 | 0 | 3 | 1 |

## Q2. Use per stage (tracked fits)

Each cell gives the median and, in brackets, the maximum. Seconds are for GPU-alone fits.

| Stage | Quota | Clean fits entering | Clean steps | Clean units | Clean seconds | Noisy fits entering | Noisy steps | Noisy units |
|---|---|---|---|---|---|---|---|---|
| `full_1_M11` | 1500 | 31 | 5 (16) | 342 (1178) | 4.1 (20.9) | 21 | 5 (14) | 342 (855) |
| `full_2_M15` | 1500 | 31 | 3 (6) | 228 (741) | 2.2 (20.9) | 21 | 3 (5) | 228 (342) |
| `full_3_M19` | 1500 | 31 | 3 (22) | 228 (1311) | 1.7 (67.3) | 21 | 3 (5) | 228 (494) |
| `full_4_M25` | 304 | 31 | 3 (4) | 228 (285) | 1.9 (172) | 18 | 1 (4) | 114 (285) |
| `full_5_M31` | 304 | 30 | 3 (4) | 266 (285) | 2.1 (6.9) | 7 | 1 (3) | 114 (285) |
| `full_6_M37` | 304 | 29 | 3 (4) | 285 (285) | 2.5 (12.5) | 2 | 2.5 (3) | 257 (266) |
| `full_7_M43` | 304 | 29 | 2 (4) | 285 (285) | 2.7 (13.6) | 1 | 3 | 285 |
| `full_8_M49` … `full_15_M91` | 304 each | 18, 8, 6, 3, 2, 1, 1, 1 | 2–3 (4) | 229–285 | 2.9–9.8 | 1 each | 2–3 | 266–285 |

**What ended the stages.**
- **Stages 1–3: "no decreasing step"** (91 of 93 clean, 60 of 63 noisy). Across all fits, 287 of the 298 stages that ended this way tried no candidate after their last accepted step: every proposed step was under the step tolerance, so the stage had in effect converged.
- **Stages 5 and later: mostly the 304-unit quota**, with a median of 3–6 rejected candidates a stage from `full_6_M37` on.
- **On noisy data the noise stop ended the fit:** 3 times in stage 3, 11 in stage 4, 5 in stage 5 and once in stage 6. One noisy fit (07 c_shape frame 4) never reached the noise level and ran all 15 stages.

**Skipped stages.**
- Stages 8–15 were not released by the frontier on 11–27 of the 29 clean fits that reached them.
- Tracked fits took 0 steps in only 5 stages, all in clean fits from stage 5 on.

**Splits** (tables in the output):
- **Step size.** A 15° step uses more of stage 1: 7.5 (16) steps and 485 (1178) units, against 4 (6) steps and 285 (399) units for 5° steps. From stage 2 on, the medians differ by at most one step, except stage 4 on noisy data (1 against 3).
- **Case.** Stage 1 takes 6 (16) steps on asymmetric, 5 (7) on hook and 6 (9) on c_shape (clean). Later stages are alike.
- **Arm.** 07 carry, 09 carry and 09 forecast use the stages alike: stage 1 takes 5 (10), 6 (16) and 5 (14) steps.

## Q3. "Actually used"

### a. With the truth

**First within 5%.**
- 50 of 52 tracked fits were within 5% by the end of stage 1:
  - a 5° step needed 1 accepted step (76 units, 0.6–0.9 s);
  - a forecast that already started within 5% needed none (19 units);
  - a 15° step needed 1–8 steps (76–475 units), or none when the forecast already started within 5%.
- The two exceptions are the slow fits:
  - 09 clean asymmetric frame 3 carry, first within 5% at 2584 units and 105 s (`full_4_M25`), at the wall;
  - 07 noisy c_shape frame 4, at 2356 units (`full_6_M37`).
- In every tracked fit but one, the fit stayed within 5% from that point on. The exception is 07 clean hook frame 3, which rose above 5% again between 1881 and 2263 units.

**End-of-stage error, median (max) %, and the count of fits settled within 0.1 points of their final error by that stage's end:**

| Stage | Clean end error % | Clean settled | Noisy end error % | Noisy settled |
|---|---|---|---|---|
| `full_1_M11` | 1.51 (11.81) | 0 of 31 | 0.84 (6.09) | 2 of 21 |
| `full_2_M15` | 0.57 (9.13) | 7 of 31 | 0.72 (5.77) | 7 of 21 |
| `full_3_M19` | 0.30 (5.49) | 11 of 31 | 0.56 (5.75) | 11 of 21 |
| `full_4_M25` | 0.23 (4.14) | 21 of 31 | 0.58 (6.02) | 16 of 18 |
| `full_5_M31` | 0.18 (5.12) | 22 of 30 | 0.95 (5.62) | 6 of 7 |
| `full_6_M37` | 0.17 (5.02) | 25 of 29 | 2 fits left | 1 of 2 |
| `full_7_M43` | 0.18 (4.59) | 25 of 29 | 1 fit left | 0 of 1 |

Counts are out of the fits that entered the stage.

**Steps that mattered** (at or before the settled row), median (max):

| Stage | Clean 5° | Clean 15° | Noisy 5° | Noisy 15° |
|---|---|---|---|---|
| `full_1_M11` | 4 (6) | 7.5 (16) | 4 (6) | 7 (14) |
| `full_2_M15` | 3 (4) | 4 (6) | 2 (4) | 4 (5) |
| `full_3_M19` | 1 (3) | 3 (22) | 0.5 (3) | 3 (5) |
| `full_4_M25` | 0 (3) | 2.5 (4) | 0 (1) | 1 (4) |
| `full_5_M31` | 0 (4) | 1 (4) | 0 (0) | 0 (2) |
| `full_6_M37` and later | 0 (1) | 0 (3) | – | 0–3 (one fit) |

The late "mattered" steps come from a few 15° fits whose error was still creeping down by tenths of a point:
- 07 clean asymmetric frame 4, ending at 0.19%;
- 07 clean c_shape frame 4, ending at 0.17%;
- 07 clean hook frame 3, ending at 1.45%;
- 09 clean hook frame 4, ending at 0.52%;
- 07 noisy c_shape frame 4, ending at 3.00%.

All of them were already within 5% by then.

### b. Without the truth (steps that cut the loss by more than 1%)

**Per stage.** "Useful" steps, median (max), are:
- 3 (15) in stage 1;
- 1 (3) in stage 2 and 1 (17) in stage 3;
- 1–3 (4) in every later stage.

The loss keeps falling in each new band, most clearly on clean data, where it goes down to 1e-14 on c_shape.

**Per fit.** The last useful step came:
- after the settled row in 43 of 52 tracked fits;
- at it in the other 9.

The median fit's last useful step lies 38 units before its end. So on clean data a loss-cut threshold of 1% does not mark the point where the outline stops changing.

**What does mark a stall** is the in-stage pattern. Each stage ends with one or more steps that barely move the loss, and its next proposal is too small to try. The S rules below use that.

## Q5. Plain answer: steps allowed against steps that mattered

| Stage | Steps allowed | Quota | Steps taken | Mattered (truth) | Useful (loss cut > 1%) |
|---|---|---|---|---|---|
| `full_1_M11` | 22 | 1500 | 5 (16) | 5 (16) | 3 (15) |
| `full_2_M15` | 22 | 1500 | 3 (6) | 3 (6) | 1 (3) |
| `full_3_M19` | 22 | 1500 | 3 (22) | 3 (22) | 1 (17) |
| `full_4_M25` | 22 (4 by quota) | 304 | 3 (4) | 1 (4) | 1 (3) |
| `full_5_M31` | 22 (4 by quota) | 304 | 3 (4) | 0 (4) | 2 (4) |
| `full_6_M37` … `full_10_M61` | 22 (4 by quota) | 304 | 2–3 (4) | 0 (3) | 2–3 (4) |
| `full_11_M67` … `full_15_M91` (1–3 fits) | 22 (4 by quota) | 304 | 2–3 (4) | 0–1.5 (4) | 2–3 (4) |

All values are median (max) over the tracked fits that entered the stage.

**Work after each point**, median (max). The share is of the fit's own units; seconds are for GPU-alone fits, setup excluded:

| Group | After first within 5% | After settled | After last useful step |
|---|---|---|---|
| clean 5° (15 fits) | 1807 units, 96%, 16.7 s | 1123 units, 68%, 9.8 s | 38 units, 2% |
| clean 15° (16) | 2377 units, 94%, 22.7 s (228 s max) | 848 units, 38%, 9.5 s | 48 units, 2% |
| noisy 5° (12) | 722 units, 91%, 6.9 s | 238 units, 34%, 1.3 s | 38 units, 5% |
| noisy 15° (9) | 1121 units, 89%, 11.8 s | 494 units, 32%, 5.1 s | 38 units, 3% |
| all (52) | 1655 units, 94%, 17.0 s | 762 units, 46%, 8.2 s | 38 units, 3% |

## Q6. Replay of truth-free stop rules

**The rules** were fixed in [plan.md](plan.md#replay-of-simple-stop-rules-added-at-the-coordinators-request-21-december) before counting:
- **S(k, ε):** hand over once each of the last k steps of a stage cut the loss by less than ε.
- **G(ε):** hand over after the first stage whose loss falls by less than ε.
- **F(n):** hand over at the end of stage n.

**How the replay works.** A rule can only end the fit early, so the hand-over state is a saved accepted state.

**The replay matches real truncated runs exactly.** 09's `capped` frame 1 starts from the same outline as carry frame 1 and was stopped at 247 units. All five such runs (three cases clean, two noisy) match carry's trace at 247 units to the printed digits:
- loss to 7 significant figures;
- area error to 4 decimals (for example 0.6647% on clean asymmetric).

**Tracked fits:** median hand-over units, median seconds (GPU alone, setup apart) and median area error at hand-over. Brackets give how many of the group were within 5% at hand-over.

| Rule | Clean 5° (15) | Clean 15° (16) | Noisy 5° (12) | Noisy 15° (9) |
|---|---|---|---|---|
| full schedule | 1826 u, 17.3 s, 0.06% (15) | 2643 u, 26.0 s, 0.25% (16) | 798 u, 7.3 s, 0.26% (12) | 1197 u, 13.0 s, 0.75% (9) |
| S(1, 1%) | 247 u, 2.0 s, 0.57% (15) | 304 u, 3.3 s, 2.32% (15) | 219 u, 2.3 s, 0.76% (12) | 304 u, 3.3 s, 2.26% (8) |
| S(2, 1%) | 361 u, 3.2 s, 0.53% (15) | 361 u, 4.0 s, 2.32% (15) | 361 u, 3.1 s, 0.72% (12) | 361 u, 3.9 s, 2.26% (8) |
| S(1, 10%) | 190 u, 1.9 s, 0.57% (15) | 304 u, 3.1 s, 2.32% (15) | 190 u, 2.0 s, 0.76% (12) | 247 u, 3.0 s, 2.26% (7) |
| S(2, 10%) | 247 u, 2.5 s, 0.53% (15) | 361 u, 3.8 s, 2.32% (15) | 247 u, 2.5 s, 0.74% (12) | 304 u, 3.7 s, 2.26% (7) |
| G(10%) | 1769 u, 16.3 s, 0.06% (15) | 2330 u, 21.6 s, 0.25% (16) | 770 u, 7.3 s, 0.26% (12) | 1197 u, 13.0 s, 0.75% (8) |
| G(50%) | 1482 u, 12.4 s, 0.06% (15) | 1720 u, 17.9 s, 0.39% (15) | 618 u, 5.5 s, 0.35% (12) | 1159 u, 13.0 s, 0.78% (8) |
| G(90%) | 532 u, 4.5 s, 0.27% (15) | 789 u, 7.7 s, 1.40% (15) | 475 u, 4.4 s, 0.54% (12) | 703 u, 6.9 s, 1.58% (8) |
| F(1) | 247 u, 2.4 s, 0.57% (15) | 447 u, 4.5 s, 2.32% (15) | 247 u, 2.4 s, 0.76% (12) | 418 u, 4.4 s, 2.26% (8) |
| F(3) | 646 u, 5.9 s, 0.24% (15) | 969 u, 9.2 s, 0.76% (15) | 646 u, 6.1 s, 0.39% (12) | 931 u, 10.5 s, 1.03% (8) |

**What the table shows.**
- **The S rules and F(1) hand over at the end of stage 1,** about where 09's cap (247 units) did. Stage 1's last step usually cuts the loss by less than 1%.
- **G(10%) and G(50%) save little on clean data,** because every stage still cuts the loss by more than half.
- **The fits that drop above 5% under early hand-over are the slow, hard ones,** which the full schedule itself only rescued late:
  - **09 clean asymmetric frame 3 carry.** The full schedule reached 4.14% at the wall, after 2851 units and 124 s. Hand-over gives 11.8% under S(1, ·) and F(1), 9.1% under G(50%) and 5.5% under F(3). Only G(10%) keeps it within 5%.
  - **07 noisy c_shape frame 4.** The full schedule reached 3.00% after 4904 units and 95 s. Every rule hands over above 5% (5.6–6.1%).
  - **09 noisy asymmetric frame 3 forecast.** The full schedule reached 1.48%. Under the 10% S rules it is 7.5–8.1%; under the 1% S rules, 2.77%.
- **Area error at hand-over against the full schedule** (S rules), median (max) points:
  - clean 5° steps: +0.18 to +0.36 (+0.79);
  - clean 15° steps: +1.9 to +2.0 (+3.0 to +9.8);
  - noisy 5° steps: +0.25 to +0.28;
  - noisy 15° steps: +1.5 to +1.7.

**Noisy fits already stop at the noise level.**
- 20 of 28 noisy carried and forecast fits ended there, all of them tracked. The noise stop came after 570–2280 units: 3 fits stopped in stage 3, 11 in stage 4, 5 in stage 5 and 1 in stage 6.
- The other 8 did not reach it:
  - 07 noisy c_shape frame 4, tracked, ran the whole schedule (4904 units);
  - the rest missed or had no usable state.

Against the noise stop:

| Rule | Hands over earlier | Units, share of the noise stop's | Area error change |
|---|---|---|---|
| S rules | 20 of 20 | 23–31% | +0.53 points median (max +1.8 to +6.7) |
| F(1) | 20 of 20 | 32% | +0.53 |
| G(90%) | 20 of 20 | 60% | +0.17 |
| F(3) | 20 of 20 | 82% | +0.06 |
| G(50%) | 18 of 20 | 94% | +0.00 |
| G(10%) | 3 of 20 | nearly 100% | +0.00 |

**Missed and no-usable-state fits** (18):
- **No rule makes one of them good.** Every hand-over is still above 5%; the lowest is 5.11%, for 07 noisy hook frame 3 under G(10%).
- **Early rules do cut the time lost on a failing frame.** The full schedule spent a median of 1712 units and 92 s on a miss (GPU alone). The S rules hand over at a median of 133–418 units and 4.5–13 s.
- **Hand-over states of no-usable-state fits** are saved accepted states, but their outlines were not checked for self-crossing here.

## Contrast 13.3 (03 and 06), reported apart

Only stage ends are kept: steps, final loss and area error per stage. There are no units, seconds, stop reasons or per-step rows.

**03 carry** (8 tracked fits, clean model data).
- **Steps:** 9 (17) in stage 1, 5 (11) in stage 2, 4 (10) in stage 3, and 3–4 (4) in each 304-unit stage.
- **Error:** all 8 were within 5% at the end of stage 1 (1.26% median, 2.54% max).
- **The error keeps falling to the end:** 0.35% after stage 3, 0.19% after stage 4, 0.07% after stage 7 and 0.008–0.034% by stages 9–11. These data come from the reference solver and are almost noise-free, so later bands still sharpen the outline, but only well below 5%.

**03 known turn** (10 fits) starts at the true outline. It took 0 accepted steps in every one of its 9–11 stages, yet ran them all.

**03 single moves** (56 tracked) show the same pattern. On 45° turns, stage 1 used all 22 steps in the median. One of these, cog turned by 45°, is its own shape and took 0 steps.

**06 carry under 1% noise** (16 fits, draws 0 and 1).
- All 16 were within 5% at the end of stage 1 (1.25% median).
- The noise stop ended them at stage 3–6.

## Options for the user (evidence only; none chosen)

1. **Hand over at the end of stage 1,** by S(k, ε), F(1) or a unit cap near 250–450.
   - Cost: about 2–4.5 s plus about 2.9 s setup, against 7–26 s plus setup for the full schedule.
   - Error: 0.6% on 5° steps and 2.3% on 15° steps (medians).
   - Loses: 1 of 31 clean and 1–2 of 21 noisy tracked frames in this replay.
   - Evidence from a real sequence: 09's capped arm drifted (c_shape frame 4 missed at 5.70%, hook frame 4 at 4.77% against carry's 0.52%). Forecast + cap held hook and c_shape ([09 results](../09_test_tracking_a_smoothly_deforming_target/results.md)).
2. **Hand over after the first stage whose loss falls by less than 90%,** G(90%).
   - Cost: 30–60% of the units, 4.4–7.7 s.
   - Error: 0.27–1.58%.
   - The same frames as option 1 drop above 5%.
3. **Keep the three 1500-unit stages and drop the 304-unit ones,** F(3).
   - Cost: 38–83% of the units, 5.9–10.5 s.
   - Error: 0.24–1.03%; the same frames drop above 5%.
   - Note: on noisy data the noise stop already ends most fits at stage 3–5.
4. **Keep the schedule but stop at the noise level only,** as now. This gives no saving on clean data.
5. **Any of 1–3 with a forecast start.**
   - Frame for frame at the end of stage 1 (09 clean frames 2–4, F(1)), the forecast's hand-over error is within 0.05 points of carry's or lower: for example 2.39% against 2.66% on hook frame 4, and 4.30% against 11.81% on asymmetric frame 3.
   - In 09's real runs, forecast + cap held hook and c_shape where the cap alone drifted.
   - The arm medians in the output's per-arm table are not like for like: the forecast covers frames 2–5 only.

**What this reading cannot settle:**
- **Drift along a sequence.** That needs rerunning 07 and 09 with the chosen rule on the GPU.
- **Rules that end a stage early and then go on.** Their next stage would start from an outline no saved fit has.
- **Whether a hard frame (the three above) can be detected without the truth** before handing over.

## Files

- [plan.md](plan.md): questions, definitions and rule values, committed before counting (`cfbc2b8bc`).
- [count_stage_use.py](count_stage_use.py): the reader. It imports no solver code.
- [count_stage_use_output.md](count_stage_use_output.md): every table, the per-fit lists and the replay per fit.
- ![area error against work](figures/area_error_against_work.png)

  [figures/area_error_against_work.png](figures/area_error_against_work.png) (and `.pdf`): area error inside each carried fit of 07 and 09, against work units, with stage entries marked and the 5% line.
