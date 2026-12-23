"""E1 of choose_measurements_actively: which view each rule adds, from the scores alone. Truth-free.

A rule sees the rows in use, the starting view (for ties) and that row set's entry of ``scores.json``;
the full refitted gap also sees its own search results. Nothing here fits, solves or reads a row.

How a pick was made:
- ``score``: the largest score; equal scores go to the farthest view, then the first after the start;
- ``rule``: the farthest-view rule itself;
- ``fallback``: a gap rule with no rival that passes the data check: the farthest view (the instructions);
- ``incomplete``: object 1 unresolved, or a score missing or failed. No view is picked and the path
  ends there: an incomplete comparison is never turned into a fallback or a large gap.
Plan: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/plan.md.
"""
VIEWS, ADDED = 8, 3
GAP_RULES = ("raw", "quick", "full")
RULES = (*GAP_RULES, "information_gain", "farthest")


def key(members):
    return "".join(str(view) for view in sorted(members))


def search_name(members, rival):
    return f"{key(members)}__{rival}"


def apart(a, b):
    """Steps of 45 degrees between two views, the short way round."""
    return min((a-b) % VIEWS, (b-a) % VIEWS)


def farthest_order(first, members):
    """Candidates from farthest to nearest by the smallest angle to a view in use; ties: the first after ``first``."""
    candidates = [view for view in range(1, VIEWS+1) if view not in members]
    return sorted(candidates, key=lambda view: (-min(apart(view, used) for used in members), (view-first) % VIEWS))


def values(rule, scored, full=None):
    """(scores by candidate, None), (None, 'fallback') or (None, 'incomplete'). A search not yet run raises KeyError."""
    if scored["object_1"] is None:
        return None, "incomplete"
    candidates = [view for view in range(1, VIEWS+1) if view not in scored["rows"]]
    if rule == "information_gain":
        scores = {view: scored["candidates"].get(str(view), {}).get("information_gain") for view in candidates}
    elif scored["rival"] is None:
        return None, "fallback"
    elif rule == "full":
        name = search_name(scored["rows"], scored["rival"])
        if full is None or name not in full:
            raise KeyError(f"The full refitted gap {name} has not been searched.")
        if full[name]["status"] != "ok":
            return None, "incomplete"
        scores = {view: full[name]["gap"].get(str(view)) for view in candidates}
    else:
        scores = {view: scored["candidates"].get(str(view), {}).get(rule) for view in candidates}
    if any(value is None for value in scores.values()):
        return None, "incomplete"
    return scores, None


def choose(rule, first, members, scored, full=None):
    """(the view added or None, how it was picked)."""
    order = farthest_order(first, members)
    if rule == "farthest":
        return order[0], "rule"
    scores, why = values(rule, scored, full)
    if why == "fallback":
        return order[0], "fallback"
    if why == "incomplete":
        return None, "incomplete"
    top = max(scores.values())
    return next(view for view in order if scores[view] == top), "score"


def path(rule, first, sets, full=None, added=ADDED):
    """The views a rule adds to a starting view, with the rows in use before each. Ends at an incomplete step."""
    members, steps = [first], []
    for _ in range(added):
        view, how = choose(rule, first, members, sets[key(members)], full)
        steps.append(dict(rows=sorted(members), pick=view, how=how, farthest=farthest_order(first, members)[0]))
        if view is None:
            break
        members.append(view)
    return steps
