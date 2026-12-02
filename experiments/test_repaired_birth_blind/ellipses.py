"""Activity 44: the geometry of the ellipse scenes. Pure functions: no solve, no file, no set.

An ellipse is (centre x, centre y, long half-axis, short half-axis, angle of the long axis); a disc is
one with equal half-axes. The draw rule is the plan's: per body, in this order, from
default_rng([seed, 44, geometry]): the equivalent radius, the axis ratio, the angle of the long axis, the
centre x and then y (so that the body's bounding box stays inside the extent), the permittivity. Every
two bodies are at least two pixels apart, edge to edge; a scene that breaks this is drawn again whole.

Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import numpy as np

STREAM = 44                                      # the ellipse draws are default_rng([seed, 44, geometry]); the discs keep activity 38's 38
RATIO = (1.5, 2.0)                               # long axis over short axis
EDGE_POINTS = 720                                # points on each edge, for the distance between two bodies
PERMITTIVITY = (1.001, 1.5)                      # as the discs': the release's documented CYLINDER range
MIN_GAP_PIXELS, TRIES, COUNTS = 2, 1000, (1, 2, 3)   # as the discs'


def inside(x, y, body):
    """Points inside an ellipse."""
    cx, cy, a, b, angle = body[:5]
    c, s = np.cos(angle), np.sin(angle)
    u, v = (x-cx)*c+(y-cy)*s, -(x-cx)*s+(y-cy)*c
    return (u/a)**2+(v/b)**2 < 1


def edge(body):
    """Points on the edge of an ellipse: (EDGE_POINTS, 2)."""
    cx, cy, a, b, angle = body[:5]
    t = 2*np.pi*np.arange(EDGE_POINTS)/EDGE_POINTS
    c, s = np.cos(angle), np.sin(angle)
    return np.column_stack([cx+a*np.cos(t)*c-b*np.sin(t)*s, cy+a*np.cos(t)*s+b*np.sin(t)*c])


def gap(first, second):
    """Edge-to-edge distance of two ellipses from their edge points; -inf if either holds a point of the other."""
    p, q = edge(first), edge(second)
    if inside(p[:, 0], p[:, 1], second).any() or inside(q[:, 0], q[:, 1], first).any():
        return -np.inf
    return float(np.hypot(p[:, None, 0]-q[None, :, 0], p[:, None, 1]-q[None, :, 1]).min())


def draw_geometry(seed, geometry, count, ranges, pixel_m):
    """The ellipses of one geometry, in the plan's draw order."""
    rng = np.random.default_rng([seed, STREAM, geometry])
    (low, high), extent = ranges["radius_m"], ranges["extent_m"]
    for attempt in range(1, TRIES+1):
        found, drawn = [], []
        for _ in range(count):
            radius, ratio, angle = rng.uniform(low, high), rng.uniform(*RATIO), rng.uniform(0., np.pi)
            a, b = radius*np.sqrt(ratio), radius/np.sqrt(ratio)
            reach_x, reach_y = np.hypot(a*np.cos(angle), b*np.sin(angle)), np.hypot(a*np.sin(angle), b*np.cos(angle))   # half the bounding box
            x = rng.uniform(-(extent-reach_x), extent-reach_x)
            y = rng.uniform(-(extent-reach_y), extent-reach_y)
            found.append((x, y, a, b, angle))
            drawn.append((radius, ratio, rng.uniform(*PERMITTIVITY)))
        gaps = [gap(found[p], found[q]) for p in range(count) for q in range(p)]
        if not gaps or min(gaps) >= MIN_GAP_PIXELS*pixel_m:
            return dict(geometry=int(geometry), discs=count, shape="ellipse", attempts=attempt,
                        centres_m=[[float(b[0]), float(b[1])] for b in found], radii_m=[float(d[0]) for d in drawn],
                        semi_axes_m=[[float(b[2]), float(b[3])] for b in found], axis_ratio=[float(d[1]) for d in drawn],
                        angle_rad=[float(b[4]) for b in found], relative_permittivity=[float(d[2]) for d in drawn],
                        smallest_gap_m=float(min(gaps)) if gaps else None)
    raise RuntimeError(f"Geometry {geometry}: no separated scene in {TRIES} tries.")


def geometries(seed, per_count, ranges, pixel_m):
    """Geometry g holds 1 + g // per_count ellipses."""
    return [draw_geometry(seed, g, COUNTS[g//per_count], ranges, pixel_m) for g in range(per_count*len(COUNTS))]


def bodies(scene):
    """The bodies of a drawn scene as ellipses; a scene of discs gives discs."""
    if "semi_axes_m" in scene:
        return [(x, y, a, b, angle) for (x, y), (a, b), angle in zip(scene["centres_m"], scene["semi_axes_m"], scene["angle_rad"])]
    return [(x, y, r, r, 0.) for (x, y), r in zip(scene["centres_m"], scene["radii_m"])]


def truth_map(scene, shift, acq):
    """A grid node takes the permittivity of the body it lies in, else the background: the discs' rule."""
    x, y = np.meshgrid(acq["grid_x_m"], acq["grid_y_m"], indexing="xy")
    image = np.full(x.shape, acq["background_relative_permittivity"])
    for body, eps in zip(bodies(scene), scene["relative_permittivity"]):
        image[inside(x, y, body)] = eps+shift
    return image


def noise_draw(seed, geometry):
    """One standard normal draw per geometry, shared by both groups: real and imaginary parts, (2, 32, 16)."""
    return np.random.default_rng([seed, STREAM, geometry, 1]).standard_normal((2, 32, 16))
