"""Check a fixed ellipse witness. No inverse solve or parameter optimization.

The ordered proof uses interval arithmetic at ten of the original 4096
angles. The unordered proof also bounds the distance from the entire
curve to five outward half-rays, using exact rational circle samples.
"""
from fractions import Fraction
import json
from math import isqrt
from pathlib import Path

from mpmath import iv

from experiments.separate_shape_bias_from_noise import archive

OUT = Path("results/shape_uncertainty/2026-12-28_bound_unavoidable_shape_error")
DOC = Path("docs/iterations/quantify_shape_uncertainty/12_bound_unavoidable_shape_error")
ORDINALS = (32, 529, 1024, 1388, 1721, 2074, 2580, 3085, 3442, 3776)
# All ray origins are offsets in micrometres from the nominal centre.
RAYS = ((16170, 23330), (-18750, 34070), (-26260, 3813), (6280, -34760), (28655, -21771))
CENTRE = (-28000, 128000)
D = 4096
SPEED_LIMIT = 54000                   # micrometres per radian
RAY_CLEARANCE = 1345                  # micrometres at rational samples


def require(condition, message):
    if not condition:
        raise ValueError(message)


def coefficients(index, name):
    """Cartesian integer micrometres relative to CENTRE, with a uniform error bound."""
    truth = json.loads(archive.load(index, name+".json"))["truth"]
    require(len(truth["real"]) == len(truth["imag"]) == 9, "Expected orders -4 to 4")
    terms, error = {}, Fraction()
    for k, (x, y) in enumerate(zip(truth["real"], truth["imag"]), -4):
        components = (10**6*Fraction(x), 10**6*Fraction(y))
        a, b = map(round, components)
        error += abs(components[0]-a)+abs(components[1]-b)
        if k == 0:
            a, b = a-CENTRE[0], b-CENTRE[1]
        if a or b:
            terms[k] = a, b
    require(error < Fraction(1, 1000), "Input rounding may move the curve by 0.001 micrometre")
    return terms


def ellipse(x, y):
    """Quadratic with x,y in mm. The result is scaled by 1000."""
    return 1230*x*x+686*x*y+770*y*y-3904*x-2272*y-884736


def witness(terms, i):
    t = 2*iv.pi*i/4096
    x, y = iv.mpf(0), iv.mpf(0)
    for k, (a, b) in terms.items():
        u, v = iv.cos(k*t), iv.sin(k*t)
        x += (a*u-b*v)/1000
        y += (b*u+a*v)/1000
    return x, y


def disk_test(terms, primary):
    # Largest eigenvalue < 1414 follows from the two eigenvalues
    # 1000 +/- sqrt(230**2+343**2). The ellipse interior is convex.
    require(230**2+343**2 < 414**2, "Incorrect quadratic bound")
    radius = iv.mpf("1.331")      # more than 1.33 mm plus input rounding
    rows = []
    for j, i in enumerate(ORDINALS):
        x, y = witness(terms, i)
        value = ellipse(x, y)
        require(value > 0 or value < 0, "Unresolved sign")
        sign = 1 if value > 0 else -1
        gx, gy = 2460*x+686*y-3904, 686*x+1540*y-2272
        variation = radius*iv.sqrt(gx*gx+gy*gy)+1414*radius**2
        clearance = sign*value-variation
        if primary:
            require(sign == (-1)**j and clearance > 0, f"Sign margin at node {i}")
            if j % 2 == 0:
                # The entire outward disk is in the sector ending at RAYS[j//2].
                a, b = RAYS[j//2-1]
                c, d = RAYS[j//2]
                require(a*y-b*x > radius*iv.sqrt(a*a+b*b), "First sector edge")
                require(x*d-y*c > radius*iv.sqrt(c*c+d*d), "Second sector edge")
        rows.append(dict(node=i, x_mm=float(x.mid), y_mm=float(y.mid), sign=sign,
                         ellipse=float(value.mid)/1000, variation_bound=float(variation.mid)/1000,
                         residual_margin=float(clearance.mid)/1000))
    return rows


def rational_sample(terms, k, sign):
    """Right semicircle at tan(theta/2) = k/D and its antipode. Integer coordinates over den**4."""
    den = D*D+k*k
    u, v = sign*(D*D-k*k), sign*2*D*k
    powers = [(1, 0)]
    for _ in range(4):
        a, b = powers[-1]
        powers.append((a*u-b*v, a*v+b*u))
    x = y = 0
    for m, (a, b) in terms.items():
        re, im = powers[abs(m)]
        if m < 0:
            im = -im
        scale = den**(4-abs(m))
        x += (a*re-b*im)*scale
        y += (a*im+b*re)*scale
    return x, y, den**4


def ray_distance_floor(x, y, den, ray):
    """Floor of the distance in micrometres from (x,y)/den to s*ray, s >= 1."""
    a, b = ray
    dx, dy = x-den*a, y-den*b
    if a*dx+b*dy <= 0:
        return isqrt((dx*dx+dy*dy)//(den*den))
    return isqrt((a*dy-b*dx)**2//((a*a+b*b)*den**2))


def ray_test(terms):
    # The five directions are in quadrants I, II, II, IV, IV in this order.
    require([(a > 0, b > 0) for a, b in RAYS] ==
            [(True, True), (False, True), (False, True), (True, False), (True, False)],
            "Check angular order")
    require(ellipse(0, 0) < 0, "Centre outside")
    for j, (a, b) in enumerate(RAYS):
        c, d = RAYS[j-1]
        require(c*b-a*d > 0, "Sector not strictly between zero and pi")
        require(ellipse(Fraction(a, 1000), Fraction(b, 1000)) < 0, "Ray root outside")
    upper = sum(abs(m)*(1+isqrt(a*a+b*b)) for m, (a, b) in terms.items())
    require(upper <= SPEED_LIMIT, "Derivative exceeds bound")
    closest = [10**9]*len(RAYS)
    for k in range(-D, D+1):
        for side in (-1, 1):
            x, y, den = rational_sample(terms, k, side)
            for j, ray in enumerate(RAYS):
                closest[j] = min(closest[j], ray_distance_floor(x, y, den, ray))
    # Angle changes at most twice as fast as the rational parameter. The
    # nearest sample in parameter is within 1/(2D) of any point of either half.
    require(min(closest) >= RAY_CLEARANCE, "Insufficient clearance at a sample")
    allowance = Fraction(SPEED_LIMIT, D) + Fraction(1, 1000)
    require(RAY_CLEARANCE-allowance > 1330, "Insufficient continuous clearance")
    return dict(origins_um=RAYS, min_sample_distance_floor_um=closest,
                speed_bound_um=SPEED_LIMIT, sample_denominator=D, allowance_um=float(allowance),
                continuous_clearance_um=float(RAY_CLEARANCE-allowance))


def verify():
    index = archive.hashes()
    iv.dps = 30
    flags = {}
    primary = coefficients(index, "minus4")
    for name in ("base", "plus2", "minus4"):
        rows = disk_test(coefficients(index, name), name == "minus4")
        switches = sum(r["sign"] != rows[i-1]["sign"] for i, r in enumerate(rows))
        require(switches == 10 if name == "minus4" else switches <= 8, "Sign count")
        flags[name] = dict(signs=[r["sign"] for r in rows], changes=switches)
        if name == "minus4":
            flags[name]["disks"] = rows
    return dict(source_index=archive.INDEX, centre_um=CENTRE, terms_um=primary, controls=flags,
                rays=ray_test(primary), ordered_lower_mm=1.33, hausdorff_lower_mm=1.33)


if __name__ == "__main__":
    result = verify()
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/"witness.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print("Ordered and symmetric distance bounds in mm:", result["ordered_lower_mm"],
          result["hausdorff_lower_mm"])
    print("Ray clearances at rational samples, micrometres:", result["rays"]["min_sample_distance_floor_um"])
