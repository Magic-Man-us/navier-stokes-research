from __future__ import annotations

import itertools
from collections import Counter
from fractions import Fraction

import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_nine_component_obstruction as component
import test_bandwidth_two_seven_support_obstruction as seven

type Mode = tuple[int, int, int]
type Vector = tuple[Fraction, Fraction, Fraction]

ZERO_MODE: Mode = (0, 0, 0)
ZERO_VECTOR: Vector = (Fraction(0), Fraction(0), Fraction(0))


def _add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _dot(left: Mode | Vector, right: Mode | Vector) -> Fraction:
    return (
        Fraction(left[0]) * Fraction(right[0])
        + Fraction(left[1]) * Fraction(right[1])
        + Fraction(left[2]) * Fraction(right[2])
    )


def _cross(left: Mode | Vector, right: Mode | Vector) -> Vector:
    return (
        Fraction(left[1]) * Fraction(right[2]) - Fraction(left[2]) * Fraction(right[1]),
        Fraction(left[2]) * Fraction(right[0]) - Fraction(left[0]) * Fraction(right[2]),
        Fraction(left[0]) * Fraction(right[1]) - Fraction(left[1]) * Fraction(right[0]),
    )


def _vadd(left: Vector, right: Vector) -> Vector:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _vscale(value: Vector, scalar: Fraction | int) -> Vector:
    return scalar * value[0], scalar * value[1], scalar * value[2]


def _norm_squared(mode: Mode) -> int:
    return sum(component_value * component_value for component_value in mode)


def _determinant(first: Mode, second: Mode, third: Mode) -> int:
    return int(_dot(first, _cross(second, third)))


def _vector(mode: Mode) -> Vector:
    return Fraction(mode[0]), Fraction(mode[1]), Fraction(mode[2])


def _transverse_basis(mode: Mode) -> tuple[Vector, Vector]:
    first, second = seven._transverse_basis(mode)
    return _vector(first), _vector(second)


def _stripped_trilinear(
    first_mode: Mode,
    first: Vector,
    second_mode: Mode,
    second: Vector,
    third_mode: Mode,
    third: Vector,
) -> Fraction:
    assert _add(_add(first_mode, second_mode), third_mode) == ZERO_MODE
    return Fraction(_norm_squared(first_mode)) * _dot(
        first, _cross(second, _cross(third_mode, third))
    )


def _stripped_outer_covector(
    output: Mode, direction: Vector, field: dict[Mode, Vector]
) -> Fraction:
    total = Fraction(0)
    for left_mode, left in field.items():
        right_mode = seven._negate(_add(output, left_mode))
        if right_mode not in field:
            continue
        right = field[right_mode]
        total += _stripped_trilinear(output, direction, left_mode, left, right_mode, right)
        total += _stripped_trilinear(left_mode, left, output, direction, right_mode, right)
        total += _stripped_trilinear(left_mode, left, right_mode, right, output, direction)
    return total


def _outer_block_determinant(
    new_mode: Mode, old_mode: Mode, first_coordinate: int, second_coordinate: int
) -> Fraction:
    new_basis = _transverse_basis(new_mode)
    old_basis = _transverse_basis(old_mode)
    output = seven._negate(_add(new_mode, old_mode))
    output_basis = _transverse_basis(output)
    new_value = _vadd(
        _vscale(new_basis[0], first_coordinate),
        _vscale(new_basis[1], second_coordinate),
    )
    rows = tuple(
        tuple(
            _stripped_outer_covector(
                output,
                direction,
                {new_mode: new_value, old_mode: old_value},
            )
            for old_value in old_basis
        )
        for direction in output_basis
    )
    return rows[0][0] * rows[1][1] - rows[0][1] * rows[1][0]


def _determinant_factor(new_mode: Mode, old_mode: Mode) -> Fraction:
    coefficient_xx = _outer_block_determinant(new_mode, old_mode, 1, 0)
    coefficient_yy = _outer_block_determinant(new_mode, old_mode, 0, 1)
    coefficient_xy = (
        _outer_block_determinant(new_mode, old_mode, 1, 1)
        - coefficient_xx
        - coefficient_yy
    )
    normal = _cross(new_mode, old_mode)
    new_basis = _transverse_basis(new_mode)
    normal_x = _dot(new_basis[0], normal)
    normal_y = _dot(new_basis[1], normal)
    factor = (
        coefficient_xx / (normal_x * normal_x)
        if normal_x
        else coefficient_yy / (normal_y * normal_y)
    )
    assert coefficient_xx == factor * normal_x * normal_x
    assert coefficient_xy == 2 * factor * normal_x * normal_y
    assert coefficient_yy == factor * normal_y * normal_y
    assert factor != 0
    return factor


def _pair_representations(
    target: Mode, support: tuple[Mode, ...]
) -> tuple[tuple[Mode, Mode], ...]:
    return tuple(
        (left, right)
        for left_index, left in enumerate(support)
        for right in support[left_index:]
        if _add(left, right) == target
    )


def _off_plane_representatives() -> tuple[Mode, ...]:
    return tuple(
        (x, y, z)
        for x in (1, 2)
        for y in range(-2, 3)
        for z in range(-2, 3)
    )


def _support_stabilizer() -> tuple[five.Rotation, ...]:
    support = set(component.SUPPORT)
    stabilizer = tuple(
        rotation
        for rotation in five._proper_cube_rotations()
        if {
            seven._canonical(five._rotate(rotation, mode))
            for mode in component.SUPPORT
        }
        == support
    )
    assert len(stabilizer) == 4
    return stabilizer


def _extension_orbits(
    representatives: tuple[Mode, ...], stabilizer: tuple[five.Rotation, ...]
) -> tuple[tuple[Mode, ...], ...]:
    remaining = set(representatives)
    orbits: list[tuple[Mode, ...]] = []
    while remaining:
        seed = min(remaining)
        orbit = tuple(
            sorted(
                {
                    seven._canonical(five._rotate(rotation, seed))
                    for rotation in stabilizer
                }
            )
        )
        assert set(orbit) <= remaining
        remaining.difference_update(orbit)
        orbits.append(orbit)
    return tuple(orbits)


def test_all_one_mode_rank_three_extensions_have_two_exact_pair_certificates() -> None:
    old_signed = tuple(sorted(seven._signed_support(component.SUPPORT)))
    new_modes = _off_plane_representatives()
    assert len(new_modes) == 50
    certificate_count = 0
    checked_block_count = 0

    for new_mode in new_modes:
        extended = tuple(sorted((*old_signed, new_mode, seven._negate(new_mode))))
        absent = seven._absent_set(frozenset(extended))
        assert len(absent) == 80
        mixed_outputs = {
            seven._negate(_add(signed_new, old_mode))
            for signed_new in (new_mode, seven._negate(new_mode))
            for old_mode in old_signed
        }
        assert len(mixed_outputs) == 36
        assert mixed_outputs <= absent
        assert all(
            len(_pair_representations(seven._negate(output), extended)) == 1
            for output in mixed_outputs
        )

        candidates: list[tuple[Mode, Fraction]] = []
        for old_mode in old_signed:
            target = _add(new_mode, old_mode)
            assert _pair_representations(target, extended) == (
                tuple(sorted((new_mode, old_mode))),
            )
            if (
                _norm_squared(new_mode) == _norm_squared(old_mode)
                or _norm_squared(new_mode) == _norm_squared(target)
            ):
                continue
            candidates.append((old_mode, _determinant_factor(new_mode, old_mode)))
            checked_block_count += 1

        selected = next(
            (
                (first, second)
                for first, second in itertools.combinations(candidates, 2)
                if _determinant(new_mode, first[0], second[0]) != 0
            ),
            None,
        )
        assert selected is not None
        assert selected[0][1] != 0 and selected[1][1] != 0
        assert _determinant(new_mode, selected[0][0], selected[1][0]) != 0
        certificate_count += 2

    assert checked_block_count == 764
    assert certificate_count == 100


def test_support_stabilizer_reduces_fifty_extensions_to_eighteen_orbits() -> None:
    stabilizer = _support_stabilizer()
    orbits = _extension_orbits(_off_plane_representatives(), stabilizer)
    assert len(stabilizer) == 4
    assert len(orbits) == 18
    assert Counter(map(len, orbits)) == {1: 2, 2: 8, 4: 8}
    assert tuple(orbit[0] for orbit in orbits) == (
        (1, -2, -2),
        (1, -2, -1),
        (1, -2, 0),
        (1, -2, 1),
        (1, -2, 2),
        (1, -1, -1),
        (1, -1, 0),
        (1, -1, 1),
        (1, 0, 0),
        (2, -2, -2),
        (2, -2, -1),
        (2, -2, 0),
        (2, -2, 1),
        (2, -2, 2),
        (2, -1, -1),
        (2, -1, 0),
        (2, -1, 1),
        (2, 0, 0),
    )
