"""Objects and holes of a permittivity map, and how a map's objects pair with the truth's.

Definitions are fixed in docs/iterations/recover_multiple_interfaces/13_score_topology_cases/plan.md.
Material pixels join edge to edge (four neighbours). Everything else joins by edge or corner
(eight neighbours); a group of it that does not reach the image edge is a hole.
"""
import numpy as np
from scipy import ndimage

EIGHT = np.ones((3, 3), int)


def objects(mask):
    """Labels of the four-connected groups of a boolean mask, and their number."""
    return ndimage.label(mask)


def holes(mask):
    """Boolean masks of the enclosed groups of the complement, eight-connected."""
    labels, count = ndimage.label(~mask, structure=EIGHT)
    edge = set(np.r_[labels[0], labels[-1], labels[:, 0], labels[:, -1]].tolist())
    return [labels == k for k in range(1, count+1) if k not in edge]


def actual_support(truth):
    return truth > 1.


def map_support(image, truth):
    """Actual-support reading of a map: contrast at or above half the weakest true material contrast."""
    return image-1. >= .5*float((truth[truth > 1.]-1.).min())


def half_peak(image):
    """The published reading: contrast strictly above half the image's own peak."""
    contrast = image-1.
    return contrast > max(0., .5*contrast.max())


def match(true_mask, map_mask):
    """Pair true and map objects that are each other's largest overlap. Counts and the overlap of the supports."""
    t, nt = objects(true_mask)
    p, npred = objects(map_mask)
    overlap = np.zeros((nt, npred), int)
    np.add.at(overlap, (t[(t > 0) & (p > 0)]-1, p[(t > 0) & (p > 0)]-1), 1)
    pairs = [(i, j) for i in range(nt) for j in range(npred)
             if overlap[i, j] > 0 and j == overlap[i].argmax() and i == overlap[:, j].argmax()]
    union = np.count_nonzero(true_mask | map_mask)
    return dict(true_objects=nt, map_objects=npred, found=len(pairs), missed=nt-len(pairs), false=npred-len(pairs),
                iou=np.count_nonzero(true_mask & map_mask)/union if union else 1.,
                map_holes=[int(h.sum()) for h in holes(map_mask)])


def cores(truth):
    """Filled cores: patches of one material value with no background (or image edge) beside them."""
    found = []
    background = np.pad(truth <= 1., 1, constant_values=True)
    for value in np.unique(truth[truth > 1.]):
        labels, count = objects(truth == value)
        for k in range(1, count+1):
            patch = np.pad(labels == k, 1)
            near = ndimage.binary_dilation(patch) & ~patch
            if not (near & background).any():
                around = np.pad(truth, 1, constant_values=1.)[near]
                found.append(dict(value=float(value), pixels=int(patch.sum()), surrounding_min=float(around.min()),
                                  surrounding_max=float(around.max())))
    return found


def describe_truth(truth):
    """Objects, holes, material values and filled cores of a truth map, and the same after the half-peak cut."""
    material, cut = actual_support(truth), half_peak(truth)
    cut_holes = holes(cut)
    return dict(objects=int(objects(material)[1]), enclosed_background_pixels=[int(h.sum()) for h in holes(material)],
                material_values=sorted(float(v) for v in np.unique(truth[material])), filled_cores=cores(truth),
                half_peak_objects=int(objects(cut)[1]),
                half_peak_holes=[dict(pixels=int(h.sum()), true_background_pixels=int((h & ~material).sum()),
                                      material_pixels=int((h & material).sum())) for h in cut_holes],
                material_pixels=int(material.sum()), half_peak_pixels=int(cut.sum()))


def cavity_outcome(map_mask, cavity, centre, radius, x, y):
    """Which map holes count as the true cavity. cavity is its pixel mask (or None); centre and radius in metres."""
    passed, false = [], []
    for hole in holes(map_mask):
        size = int(hole.sum())
        record = dict(pixels=size)
        if cavity is not None:
            inside = int((hole & cavity).sum())
            distance = float(np.hypot(x[hole].mean()-centre[0], y[hole].mean()-centre[1]))
            record.update(inside_cavity=inside, share_of_hole=inside/size, share_of_cavity=inside/int(cavity.sum()),
                          centroid_distance_m=distance)
            if inside >= .5*size and inside >= .25*cavity.sum() and distance <= .5*radius:
                passed.append(record)
                continue
        false.append(record)
    return dict(cavity_true=bool(passed), cavity_missed=cavity is not None and not passed, passing_holes=passed,
                false_holes=false)


def dip(image, cavity, wall):
    """1 minus mean map contrast in the cavity pixels over mean map contrast in the wall pixels."""
    inside, around = float((image[cavity]-1.).mean()), float((image[wall]-1.).mean())
    return dict(cavity_mean_contrast=inside, wall_mean_contrast=around, dip=1.-inside/around if around > 0 else None)
