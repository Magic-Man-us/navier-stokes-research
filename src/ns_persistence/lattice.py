from __future__ import annotations

from math import gcd

from ns_persistence.types import (
    FourierMode,
    FourierSupport,
    FourierTriad,
    LatticeRank,
    PrimitiveIntegerNormal,
    RotatedPlanarFlag,
    TriadClosureFlag,
)

ZERO_MODE: FourierMode = (0, 0, 0)
CANONICAL_ZERO_RANK_NORMAL: PrimitiveIntegerNormal = (1, 0, 0)


def _cross(left: FourierMode, right: FourierMode) -> FourierMode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _canonical_primitive(mode: FourierMode) -> PrimitiveIntegerNormal:
    common_divisor = gcd(abs(mode[0]), abs(mode[1]), abs(mode[2]))
    primitive = (
        mode[0] // common_divisor,
        mode[1] // common_divisor,
        mode[2] // common_divisor,
    )
    first_nonzero = next(component for component in primitive if component != 0)
    if first_nonzero < 0:
        return (-primitive[0], -primitive[1], -primitive[2])
    return primitive


def integer_lattice_rank(support: FourierSupport) -> LatticeRank:
    first_nonzero = next((mode for mode in support if mode != ZERO_MODE), None)
    if first_nonzero is None:
        return 0

    plane_normal = next(
        (
            cross_product
            for mode in support
            if (cross_product := _cross(first_nonzero, mode)) != ZERO_MODE
        ),
        None,
    )
    if plane_normal is None:
        return 1

    if any(
        plane_normal[0] * mode[0]
        + plane_normal[1] * mode[1]
        + plane_normal[2] * mode[2]
        != 0
        for mode in support
    ):
        return 3
    return 2


def primitive_integer_normal(
    support: FourierSupport,
) -> PrimitiveIntegerNormal | None:
    first_nonzero = next((mode for mode in support if mode != ZERO_MODE), None)
    if first_nonzero is None:
        return CANONICAL_ZERO_RANK_NORMAL

    plane_normal = next(
        (
            cross_product
            for mode in support
            if (cross_product := _cross(first_nonzero, mode)) != ZERO_MODE
        ),
        None,
    )
    if plane_normal is not None:
        if any(
            plane_normal[0] * mode[0]
            + plane_normal[1] * mode[1]
            + plane_normal[2] * mode[2]
            != 0
            for mode in support
        ):
            return None
        return _canonical_primitive(plane_normal)

    if first_nonzero[0] != 0 or first_nonzero[1] != 0:
        return _canonical_primitive((first_nonzero[1], -first_nonzero[0], 0))
    return CANONICAL_ZERO_RANK_NORMAL


def is_rotated_planar(support: FourierSupport) -> RotatedPlanarFlag:
    return integer_lattice_rank(support) <= 2


def is_closed_triad(triad: FourierTriad) -> TriadClosureFlag:
    return (
        triad[0][0] + triad[1][0] + triad[2][0] == 0
        and triad[0][1] + triad[1][1] + triad[2][1] == 0
        and triad[0][2] + triad[1][2] + triad[2][2] == 0
    )
