"""Prescribed Fourier interfaces and materials for the opt-in nodal forward solve."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from numbers import Real
from types import MappingProxyType

import numpy as np

from gpr_bem_kress.geometry import adapt_periodic_curve
from gpr_bem_kress.multicomponent import (
    MultiComponentAssemblyConfig, _component_pair_clearance, _inside_closed_polygon,
    _required_pair_clearance,
)
from ordered_boundary import OrderedBoundary2D

from .continuation.geometry import FourierCurve


def _require_id(value, name):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{name} must be a nonempty string without surrounding whitespace.")


def _coefficient_record(coefficients):
    return {"real": coefficients.real.tolist(), "imag": coefficients.imag.tolist()}


@dataclass(frozen=True)
class RegionInterface:
    """A simple CCW curve with its adjacent connected regions, in that order."""
    id: str
    curve: FourierCurve
    inside: str
    outside: str

    def __post_init__(self):
        _require_id(self.id, "interface ID")
        _require_id(self.inside, "inside region ID")
        _require_id(self.outside, "outside region ID")
        if self.inside == self.outside:
            raise ValueError("An interface must separate two distinct regions.")
        if not isinstance(self.curve, FourierCurve):
            raise TypeError("RegionInterface requires a FourierCurve.")
        self.curve.validate()


@dataclass(frozen=True)
class RegionScene:
    """One unbounded region and one bounded region inside each interface.

    `regions` maps each connected region ID to a material ID; `materials`
    maps each material ID to a positive real relative permittivity. A cavity
    has its own region ID and may share the exterior material. Interface order
    sets the trace order and need not follow the nesting order.
    """
    interfaces: tuple[RegionInterface, ...]
    regions: Mapping[str, str]
    materials: Mapping[str, float]
    exterior: str = "air"
    _ancestors: Mapping[str, frozenset[str]] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        interfaces = tuple(self.interfaces)
        if not interfaces:
            raise ValueError("A region scene requires at least one interface.")
        if not all(isinstance(interface, RegionInterface) for interface in interfaces):
            raise TypeError("RegionScene requires RegionInterface objects.")
        if len({interface.id for interface in interfaces}) != len(interfaces):
            raise ValueError("Each interface must have a unique ID.")
        _require_id(self.exterior, "exterior region ID")
        if not isinstance(self.regions, Mapping) or not isinstance(self.materials, Mapping):
            raise TypeError("regions and materials must be mappings keyed by ID.")
        regions = dict(self.regions)
        materials = {}
        for material, permittivity in self.materials.items():
            _require_id(material, "material ID")
            if isinstance(permittivity, bool) or not isinstance(permittivity, Real):
                raise ValueError(f"Material {material!r} requires a positive real permittivity.")
            permittivity = float(permittivity)
            if not np.isfinite(permittivity) or permittivity <= 0:
                raise ValueError(f"Material {material!r} requires a finite positive permittivity.")
            materials[material] = permittivity
        for region, material in regions.items():
            _require_id(region, "region ID")
            _require_id(material, "material ID")
            if material not in materials:
                raise ValueError(f"Region {region!r} refers to unknown material {material!r}.")
        if self.exterior not in regions:
            raise ValueError(f"Unknown exterior region {self.exterior!r}.")
        parents = {}
        for interface in interfaces:
            if interface.inside not in regions or interface.outside not in regions:
                raise ValueError(f"Interface {interface.id!r} refers to an unknown region.")
            if interface.inside == self.exterior or interface.inside in parents:
                raise ValueError("Each interface must enclose a distinct bounded region.")
            parents[interface.inside] = interface.outside
        if set(parents) != set(regions) - {self.exterior}:
            raise ValueError("Each bounded region must have exactly one enclosing interface.")

        ancestors = {}
        for region in parents:
            chain = set()
            ancestor = region
            while ancestor != self.exterior:
                ancestor = parents[ancestor]
                if ancestor in chain:
                    raise ValueError(f"Region adjacency contains a cycle at {ancestor!r}.")
                chain.add(ancestor)
            ancestors[region] = frozenset(chain)
        object.__setattr__(self, "interfaces", interfaces)
        object.__setattr__(self, "regions", MappingProxyType(regions))
        object.__setattr__(self, "materials", MappingProxyType(materials))
        object.__setattr__(self, "_ancestors", MappingProxyType(ancestors))

    def to_record(self):
        """Return detached JSON values sufficient to reconstruct this scene at any resolution."""
        return dict(
            interfaces=[dict(id=i.id, inside=i.inside, outside=i.outside,
                             coefficients=_coefficient_record(i.curve.coefficients))
                        for i in self.interfaces],
            regions=dict(self.regions), materials=dict(self.materials), exterior=self.exterior,
        )

    @classmethod
    def from_record(cls, record):
        """Restore the exact interface order, Fourier coefficients and material assignments."""
        interfaces = []
        for row in record["interfaces"]:
            parts = row["coefficients"]
            real, imag = np.asarray(parts["real"]), np.asarray(parts["imag"])
            if (real.ndim != 1 or real.shape != imag.shape
                    or real.dtype.kind not in "fiu" or imag.dtype.kind not in "fiu"):
                raise ValueError("Real and imaginary coefficients must be matching real vectors.")
            coefficients = np.empty(real.shape, dtype=complex)
            coefficients.real, coefficients.imag = real, imag
            interfaces.append(RegionInterface(row["id"], FourierCurve(coefficients),
                                              row["inside"], row["outside"]))
        return cls(tuple(interfaces), record["regions"], record["materials"], record["exterior"])

    def nodes(self, count):
        """Build the A1 nodal boundary and check the declared nesting on this grid."""
        components = tuple(interface.curve.nodes(count, component_id=interface.id)
                           for interface in self.interfaces)
        for component in components:
            adapt_periodic_curve(component)
        settings = MultiComponentAssemblyConfig()
        for i, first in enumerate(components):
            first_region = self.interfaces[i].inside
            for j in range(i + 1, len(components)):
                second = components[j]
                second_region = self.interfaces[j].inside
                pair = f"Interfaces {first.component_id!r} and {second.component_id!r}"
                clearance, intersects, nested = _component_pair_clearance(first, second)
                if intersects:
                    raise ValueError(f"{pair} intersect or touch.")
                required = _required_pair_clearance(first, second, settings)
                if clearance <= required:
                    raise ValueError(f"{pair} are too close for ordinary quadrature: "
                                     f"minimum {clearance:.6e}, required > {required:.6e}.")
                first_in_second = nested and _inside_closed_polygon(first.points[:1], second.points)[0]
                second_in_first = nested and not first_in_second
                if (first_in_second != (second_region in self._ancestors[first_region])
                        or second_in_first != (first_region in self._ancestors[second_region])):
                    raise ValueError(f"{pair} have geometric containment inconsistent with "
                                     "their declared region adjacency.")
        return OrderedBoundary2D(components)
