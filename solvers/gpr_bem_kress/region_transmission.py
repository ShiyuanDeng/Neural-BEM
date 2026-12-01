"""Direct Müller transmission matrix for nested, equal-permeability regions."""

from collections import defaultdict

import numpy as np

from .multicomponent import _exterior_cross_blocks_from_adapters
from .operators import build_muller_difference_blocks


def build_region_muller_matrix(boundary, outside_regions, inside_regions, wavenumbers):
    """Assemble on a topology-validated ordered boundary at one frequency.

    Each curve has one total Dirichlet trace and one normal derivative. Its
    normal points from its inside region to its outside region. The global
    unknown stacks all Dirichlet traces followed by all normal derivatives.

    Add the two Green representation equations at each target interface.
    Each contributes one half jump. A source that bounds a shared region
    contributes D*u - S*q to its field on the source's outside, and the
    opposite on its inside. Differentiate this same representation along
    the target curve's fixed normal for the second row. Only interfaces
    incident to the same region can couple, even for identical materials.
    """
    if len(outside_regions) != boundary.num_components or len(inside_regions) != boundary.num_components:
        raise ValueError("Each interface must have one outside region and one inside region.")
    count = boundary.num_nodes
    matrix = np.zeros((2 * count, 2 * count), dtype=np.complex128)
    a11, a12 = matrix[:count, :count], matrix[:count, count:]
    a21, a22 = matrix[count:, :count], matrix[count:, count:]
    slices = boundary.component_slices
    adapters = []
    region_sides = defaultdict(list)

    for i, (curve, outside, inside) in enumerate(
        zip(boundary.components, outside_regions, inside_regions)
    ):
        block = build_muller_difference_blocks(curve, wavenumbers[outside], wavenumbers[inside])
        nodes = slices[i]
        a11[nodes, nodes] = -block.delta_k
        a12[nodes, nodes] = block.delta_v
        a21[nodes, nodes] = -block.delta_t
        a22[nodes, nodes] = block.delta_kp
        adapters.append(block.geometry_adapter)
        region_sides[outside].append((i, +1))
        region_sides[inside].append((i, -1))

    matrix.flat[::matrix.shape[0] + 1] += 1.0
    for region, sides in region_sides.items():
        for target, _ in sides:
            for source, sign in sides:
                if target == source:
                    continue
                cross = _exterior_cross_blocks_from_adapters(
                    adapters[target], adapters[source], wavenumbers[region]
                )
                rows, cols = slices[target], slices[source]
                a11[rows, cols] = -sign * cross.k
                a12[rows, cols] = sign * cross.v
                a21[rows, cols] = -sign * cross.t
                a22[rows, cols] = sign * cross.kp
    return matrix
