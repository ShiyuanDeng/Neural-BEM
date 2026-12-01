"""Pair the native activity 08 endpoints against published development controls."""
from scoring_freezes import ARM_SETS
from scoring_pairs import SCORES, summarize

if __name__=="__main__":
    out = SCORES/"activity08"
    v3 = [f"v3_{arm}" for arm in ARM_SETS["v3"]]
    controls = ("classical","april","april_clipped","october","october_clipped")
    pairs = [(m,m+"_clipped") for m in ("april","october")]
    pairs.extend((control,method) for control in (*controls,"v2_raw") for method in v3)
    pairs.extend([(v3[0],v3[1]), (v3[1],v3[2]), (v3[0],v3[2])])
    paths = [SCORES/(name+".json") for name in ("v2","classical","april","october")]
    paths.extend(out/(name+".json") for name in ("april_clipped","october_clipped","v3"))
    summarize(paths,pairs,out/"paired")
