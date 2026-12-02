"""Activity 43: the repaired birth, built from activity 42's two proposals. Nothing of activity 42 or of solvers/ is edited.

exact_or_born: at every site in air two births are priced by the share of the row they would explain:
activity 42's three-size exact scan, and the solver's bounded first-Born disc, whose material is continuous.
The body is born where the larger share is, by the rule that gave it. Both proposals already use the
first-Born rule inside a kept body, so "the better of the two proposals" is exactly that.

install() adds the rule to activity 42's driver and points its run folder at this activity's.
Rules: docs/iterations/recover_multiple_interfaces/43_repair_the_weak_disc_birth/plan.md.
"""
from experiments.start_bodies_inside_dense_discs import births as B
from experiments.start_bodies_inside_dense_discs import rows as R

RUN_42 = R.RESULTS/"2026-12-02_start_bodies_inside_dense_discs"
RUN = R.RESULTS/"2026-12-02_repair_the_weak_disc_birth"
PLAN = "docs/iterations/recover_multiple_interfaces/43_repair_the_weak_disc_birth/plan.md"
RULE, ACCEPT = "exact_or_born", "look_ahead_no_top"
CHANGE, CHOSEN_42 = f"{RULE}+{ACCEPT}", f"exact_sizes+{ACCEPT}"
_propose = B.propose                             # activity 42's rules, as they are


def share(proposal):
    """The share of the row a proposal would explain; nothing if it places no body."""
    scene, record = proposal
    return float(record.get("predicted_fractional_loss_decrease", 0.)) if scene is not None else 0.


def propose(rule, *args):
    """Activity 42's propose, with one more rule: the better of its exact three-size scan and its bounded first-Born disc."""
    if rule != RULE:
        return _propose(rule, *args)
    exact, born = _propose("exact_sizes", *args), _propose("bounded_disc", *args)
    took, (scene, record) = ("exact_sizes", exact) if share(exact) >= share(born) else ("bounded_disc", born)
    return scene, dict(record, rule=RULE, took=took, share_exact_sizes=share(exact), share_bounded_disc=share(born))


def install():
    """Register the rule with activity 42's driver and write into this activity's run folder."""
    if RULE not in B.RULES:
        B.RULES = (*B.RULES, RULE)
    B.propose = propose
    R.RUN, R.PLAN = RUN, PLAN
    return R
