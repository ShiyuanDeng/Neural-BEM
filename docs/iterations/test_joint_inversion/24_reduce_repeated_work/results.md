# Reuse saved 37 ms on joint without changing any accepted fit

1 January 2027 · [Plan](plan.md) · [All 896 trajectories](tables.md).
**Keep reuse, retire three steps.** Wall 78.64 s. Corrected work counts
include warm-up. Joint repeated at .05497 loss and two failures. Five
returned .06775 and two. Comparisons against single changes and frozen
selection remain mixed. Both interactions include zero.

Reusing the entry evaluation, 192 order probes and skipping the terminal
warm derivative saved 25 factors per uninterrupted joint path. All 64
accepted paths matched exactly. Joint fell from .488 to .451 s, mean
saving .037 [.026,.048]. Fixed saved .028 s. The 62 uninterrupted fixed
pairs matched exactly. This saving is below the 20% target. All 320 joint
decisions entered fitting. Two invalid final polygons fell back to earlier
valid answers. All paths stayed within caps.

Star 5 still drifted at stage three on both draws. Its residual rose on
adding the next band. Stage five gave 60 small accepts across the cohort,
but final accepts improved shape by .00036 on average. Keep those steps.
Smooth 4 changed little and development star 29 draw 0 gained most.

Three warm steps brought joint to .368 s but .08818 loss. Both notch 18
draws ended warm-up near .69 loss and never recovered centre and material.
Star 29 draw 1 entered with .74 loss then both late outlines crossed.
Star 5 draw 0 still failed. Fixed with three steps failed six times, all
stars. The paired traces show which stage diverged for every method.
Try lower warm resolution at six steps and earlier detail in [25](../25_resolve_detail_earlier/plan.md).

`bash experiments/joint-inversion/local/cpu.sh choices.py detail dev five cache_five light_five cache_111 light_111 detail_111 early_111`
