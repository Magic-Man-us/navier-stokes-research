from __future__ import annotations

from math import gcd

import pytest

from ns_persistence.lattice import (
    integer_lattice_rank,
    is_closed_triad,
    is_rotated_planar,
    primitive_integer_normal,
)
from ns_persistence.types import (
    FourierSupport,
    FourierTriad,
    LatticeRank,
    PrimitiveIntegerNormal,
)

ROTATED_TRIAD: FourierTriad = (
    (1, 0, 1),
    (0, 1, 1),
    (-1, -1, -2),
)


@pytest.mark.parametrize(
    ("support", "expected_rank"),
    (
        ((), 0),
        (((0, 0, 0),), 0),
        (((2, 4, 6), (-1, -2, -3), (0, 0, 0)), 1),
        (ROTATED_TRIAD, 2),
        ((*ROTATED_TRIAD, (0, 0, 1)), 3),
    ),
)
def test_integer_lattice_rank_is_exact(
    support: FourierSupport,
    expected_rank: LatticeRank,
) -> None:
    assert integer_lattice_rank(support) == expected_rank


def test_rank_uses_unbounded_integer_arithmetic() -> None:
    large_integer = 2**63 + 159
    support: FourierSupport = (
        (large_integer, 0, large_integer),
        (0, large_integer, large_integer),
        (large_integer, large_integer, 2 * large_integer),
    )

    assert integer_lattice_rank(support) == 2
    assert primitive_integer_normal(support) == (1, 1, -1)


@pytest.mark.parametrize(
    ("support", "expected_normal"),
    (
        ((), (1, 0, 0)),
        (((0, 0, 0),), (1, 0, 0)),
        (((0, 0, 9), (0, 0, -3)), (1, 0, 0)),
        (((2, 4, 6), (-1, -2, -3)), (2, -1, 0)),
        (ROTATED_TRIAD, (1, 1, -1)),
    ),
)
def test_primitive_integer_normal_is_canonical_and_common(
    support: FourierSupport,
    expected_normal: PrimitiveIntegerNormal,
) -> None:
    normal = primitive_integer_normal(support)

    assert normal == expected_normal
    assert gcd(*normal) == 1
    assert next(component for component in normal if component != 0) > 0
    assert all(
        sum(
            normal_component * mode_component
            for normal_component, mode_component in zip(normal, mode, strict=True)
        )
        == 0
        for mode in support
    )


def test_rank_three_support_has_no_common_integer_normal() -> None:
    support: FourierSupport = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

    assert primitive_integer_normal(support) is None
    assert not is_rotated_planar(support)


def test_rotated_planar_classification_does_not_use_kz() -> None:
    assert all(mode[2] != 0 for mode in ROTATED_TRIAD)
    assert integer_lattice_rank(ROTATED_TRIAD) == 2
    assert is_rotated_planar(ROTATED_TRIAD)


@pytest.mark.parametrize(
    "triad",
    (
        ROTATED_TRIAD,
        ((1, 0, 0), (-1, 0, 0), (0, 0, 0)),
        ((0, 0, 0), (0, 0, 0), (0, 0, 0)),
    ),
)
def test_closed_triads_include_degenerate_cases(triad: FourierTriad) -> None:
    assert is_closed_triad(triad)
    assert integer_lattice_rank(triad) <= 2
    assert is_rotated_planar(triad)


def test_nonclosed_mode_triple_is_rejected() -> None:
    triad: FourierTriad = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

    assert not is_closed_triad(triad)


def test_conjugate_modes_do_not_change_rank_or_normal() -> None:
    support_with_conjugates: FourierSupport = ROTATED_TRIAD + tuple(
        (-mode[0], -mode[1], -mode[2]) for mode in ROTATED_TRIAD
    )
    reversed_support: FourierSupport = tuple(reversed(support_with_conjugates))

    assert integer_lattice_rank(support_with_conjugates) == 2
    assert primitive_integer_normal(support_with_conjugates) == (1, 1, -1)
    assert primitive_integer_normal(reversed_support) == (1, 1, -1)
