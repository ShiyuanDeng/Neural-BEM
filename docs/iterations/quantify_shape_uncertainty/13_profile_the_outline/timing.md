# Time the first position

29 December 2026, 18:22 UTC. [Plan](plan.md) and code at `fee1f97ad`.
One foreground CPU thread, circle repeat 2, position zero, both sides.
No other position ran. [Receipt](../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/circle-2-0.json).

**0.790 seconds elapsed, 0.789 CPU seconds.** This includes reading the
records, rechecking three saved states and the contact derivative check.
It excludes Python imports, writing the receipt and scoring the region.
There were 189 working and 8 fine field evaluations, each with all five
frequencies. The contact derivative passed its finite-difference check.

| Target in mm | Misfit, 48 nodes | Misfit, 96 nodes | Outcome |
|---:|---:|---:|---|
| −0.5 | 18.937 | 18.937 | Settled and passed |
| −1 | 22.573 | 22.573 | Settled and passed |
| −2 | 38.426 | 38.426 | Settled and passed |
| −4 | 106.005 | 106.005 | Step limit, above the data limit |
| +0.5 | 18.717 | 18.717 | Step limit, passed |

Four endpoints met the absolute limit of 43.773 at both resolutions.
The 24-step limit stopped both sides. No time or geometry limit fired.
The +0.5 mm endpoint is a valid example. Its remaining predicted drop
was 0.02085 against the 0.000001 stopping rule. The −4 mm attempt
also had further room to improve. **Neither side located a crossing.**

This position took only five targets of a possible sixteen. Multiplying
its time by 32 would assume the same early stops elsewhere. The full
cost and whole-outline score remain open. Review the early stops before
running any more positions. No setting changed after timing.

After timing, unrelated cross-pair edits changed the original folder-wide
hash. I checked that the archived hash matches commit `fee1f97ad`.
The launcher now checks the timed receipt by its file hash and compares
the profile calculation and relevant dependencies with that commit.
The read-only check passed. No fit was repeated.
