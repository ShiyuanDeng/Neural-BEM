# Design pipeline extensions for nested and separate interfaces

## Question and choices

On 30 November 2026 the user asked what to add to the current pipeline to handle “nested curves, separate curves etc.” in measured scattering data. Investigate cavities, separate objects and the SingleTx dataset they recall.

The user wants two independent proposals for this hard task, followed by a short exchange to refine them. The coordinator steers the discussion and manages handoffs. Each investigator delegates detailed investigations to subagents. This activity ends with a proposed implementation plan.

## Work and settings

- Each investigator works independently with their own subagents until both proposals are saved. Trace the maintained A1–C12 path, the implemented slider default and measured-data adapters. Check earlier work for reusable pieces.
- Compare at least two ways to represent or discover interfaces. Cover fixed versus unknown topology, material regions, cavities, multiple scattering, refinement, identifiability and cost. Name a first implementable slice and the evidence that would justify the next.
- Trace SingleTx to its source. Establish its acquisition and data provenance, what geometry examples it actually contains, and which claims would need other measurements. Cite files or primary sources.
- Use existing sources, code and saved results. The run budget is zero fits and zero benchmark campaigns. TG-002 is the reference for proposed single-object regression checks. Describe separately any future validation that needs new scope.
- Use `rg`, `git log`, `git show` and primary dataset documentation. Each investigator writes `proposal_claude.md` or `proposal_codex.md` here. The coordinator saves dataset evidence and the settled plan alongside them.

## Discussion and completion

Once both proposals are in, exchange them in one bundled peer-review round. Resolve differences that would change the implementation order, physics or conclusions about the measurements. A second exchange is available for a remaining material disagreement. The coordinator records the decision and reason.

The result should let an implementer identify the first code change, checks, stopping conditions and limits of what a reconstruction can establish. Record agreement and any remaining uncertainty in `results.md`.
