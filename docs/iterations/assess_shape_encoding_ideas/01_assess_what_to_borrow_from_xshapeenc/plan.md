# Plan: assess what to borrow from XShapeEnc

Opened 19 December 2026 by the coordinator. Carried out by `investigator-claude` (Fable 5.2).

## The user's words

"in the doc there should be a few experiments, ask a fable subagent to acc think how would those
experiments/ideas potentially contribute to our work, if an idea turns out to be interestingf we can
even change the problem for it."

The doc is [source_what_to_borrow_from_xshapeenc.md](source_what_to_borrow_from_xshapeenc.md),
pasted by the user on 19 December 2026. Its project facts (26 of 30 recovered, the aphex and hook
failures, contrast 13.3, 48 ms per solve) come from notes dated 1 November 2026.

## Questions

1. For each of the doc's six ideas and seven experiments (E0 to E6): what would it add to our work,
   judged by the standing objective, the image error or area error of the recovered material map?
   Hole counts and topology are diagnostics only.
2. Which of our two lines does each one serve: the TG-002 single-object, multi-frequency benchmark,
   or the single-view, several-body material map of `recover_multiple_interfaces` (rings, discs,
   measured Fresnel targets, comparison with the April and October networks)?
3. Are the doc's project facts still true today, and does the doc misread our setting anywhere?
4. Is any idea worth changing the problem for? If so, which problem, and what would the first test
   be?

## Settings and limits

- Reading and thinking only. No solver runs, no network training.
- Small numeric checks of the doc's formulas are allowed (EMNerf env). Record each one with its
  output in the assessment.
- The paper may be read online. Do not clone or run the author's code without the coordinator's
  approval.
- Reads outside the checkout: the legacy workspace for history only, as `AGENTS.md` says.

## Output

`assessment.md` in this folder: a ranked recommendation with reasons, not a survey. For each idea,
what it would change in our image or area error, which line it serves, its cost, and its first
falsifiable test. A section on changing the problem. Any experiment it recommends is proposed in a
new activity with its own `plan.md`, not run here.

## Run budget

None. One assessment document.
