# Film six fixed pairs against our rule

30 December 2026, by the visualiser (Claude Opus 5.6). This is the second of the two pages asked for in
[activity 30](../30_film_active_against_mixed/plan.md), which has the user's words.

## Question

With six links each at the end, how does an even fixed ring compare with three crossed links and three chosen ones?

| | Left: six fixed pairs | Right: our rule |
|---|---|---|
| Sites | 0°, 60°, 120°, 180°, 240°, 300°, transmitter and receiver at one spot | 0°, 120°, 240°, then three pairs chosen by the fit |
| Links | 1→1 to 6→6 | 1→2, 2→3, 3→1, then one link per new pair |
| When the links are there | **All six from the very start** | Three, then 4, 5 and 6 |
| Fit | One, five frequency stages on all six links | The same stages on three links, then one more stage per pair |

## Where the fits come from

As in activity 30: I run nothing. Both sides are read from activity 29 (activity 27's modal Müller and slider solver, star and C shape,
draw 2, one 65 mm circle at contrast 2). The right side is the same fit as in activity 30.

## What the film shows

Activity 26's layout, controls, panels and timing, with these differences:

- **The left side never gains a pair.** All six sites and links are there from the first scene, before the fit starts. No scene
  shows them arriving in turn.
- After the fifth frequency the left fit is finished. While the right side chooses and adds pairs, the left stays on its final outline and
  says so. It has one area error, at six pairs.
- The two sides hold the same number of readings only at the end. The page says this next to every earlier comparison.

## Success criteria

As in activity 30. In addition, the left side has exactly one fit per shape, on all six links in every stage.

## Budget, outputs and commands

No fits. Up to twelve render jobs, a few minutes. Page and films in `page/`, figures in `figures/`. The environment and commands of
activity 30, with `--film fixed` and this folder.

**Chosen by the user:** "6 uniform fixed same location sensor pairs", and the right side as in activity 30. **By the coordinator:** all six
links from the start and no staged acquisition on screen, star and C shape, draw 2, activity 29's fits only, a new page.
**By me:** the names on screen, and what the left shows while the right goes on.
