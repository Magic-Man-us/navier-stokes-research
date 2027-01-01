from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections import defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import cast

import pytest
import test_arbitrary_bandwidth_seven_disjoint_matching_obstruction as seven
import test_arbitrary_bandwidth_six_support_obstruction as six

type Census = tuple[
    tuple[RationalVector, ...],
    tuple[ManifestRecord, ...],
    tuple[OpenRecord, ...],
]
type ManifestRecord = tuple[RationalVector, tuple[int, int, int, int], int]
type ModeVector = tuple[RationalVector, RationalVector]
type OpenRecord = tuple[RationalVector, tuple[tuple[RationalRow, ...], ...]]
type RationalMatrix = tuple[RationalVector, RationalVector, RationalVector]
type RationalRow = tuple[Fraction, ...]
type RationalVector = tuple[Fraction, Fraction, Fraction]

ZERO_VECTOR: RationalVector = (Fraction(0), Fraction(0), Fraction(0))
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "arbitrary-bandwidth-seven-ss-os-spare-obstruction.md"
)
CANDIDATE_DIGESTS = {
    False: "4ca700169d1eb6823d4f622f15421b8126d64a52c45f57c948c50f75f2eac8e4",
    True: "ef8a17ff3bcda1766d06dfe56c8de98188b06878dcf334a5d50f305f3fd72944",
}
MANIFEST_DIGESTS = {
    False: "968e7481c0264acabb9b0868a1eba8cb99b7baff76180c5ec9685ddb330d7afa",
    True: "9b6f9e011cb15fc9fbce056a063b91567c8da7ad97649cdc6058b847cbccdcfa",
}
OPEN_DIGESTS = {
    False: "ff889d38a84ece167f79b5aad6e508a9032ab5ca7c8d75d43f7472c130244810",
    True: "c9b18b6fcdaa990b1e58ea65d9e5450d1d0a41c30eeaec993b53c35744251223",
}
EXPECTED_TOTALS = {
    False: (93, 3_816, 323, 319, 4),
    True: (85, 3_797, 449, 443, 6),
}
COMMON_SUPPORT = frozenset(
    {
        (0, 1, -3),
        (0, 1, 3),
        (1, 0, -3),
        (1, 0, 3),
        (2, 0, 0),
        (3, -1, 0),
        (3, 1, 0),
    }
)
SECOND_OS_SUPPORT = frozenset(
    {
        (0, 1, -1),
        (1, -2, 1),
        (1, 1, -2),
        (1, 1, 2),
        (1, 2, 1),
        (2, -1, -1),
        (2, 1, 1),
    }
)


def _vector(first: int | Fraction, second: int | Fraction, third: int | Fraction) -> RationalVector:
    return Fraction(first), Fraction(second), Fraction(third)


def _row(*entries: int | Fraction) -> RationalRow:
    return tuple(Fraction(entry) for entry in entries)


def _add(left: RationalVector, right: RationalVector) -> RationalVector:
    return cast(
        RationalVector,
        tuple(first + second for first, second in zip(left, right, strict=True)),
    )


def _subtract(left: RationalVector, right: RationalVector) -> RationalVector:
    return _add(left, _negate(right))


def _negate(vector: RationalVector) -> RationalVector:
    return cast(RationalVector, tuple(-entry for entry in vector))


def _scale(factor: int | Fraction, vector: RationalVector) -> RationalVector:
    coefficient = Fraction(factor)
    return cast(RationalVector, tuple(coefficient * entry for entry in vector))


def _dot(left: RationalVector, right: RationalVector) -> Fraction:
    return sum(
        (first * second for first, second in zip(left, right, strict=True)),
        Fraction(0),
    )


def _cross(left: RationalVector, right: RationalVector) -> RationalVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _canonical(vector: RationalVector) -> RationalVector:
    return max(vector, _negate(vector))


def _core(same_sign: bool) -> dict[str, RationalVector]:
    return {
        "p": _vector(0, 1, 0),
        "q": _vector(0, 0, 1),
        "r": _vector(0, -1, -1),
        "a": _vector(1, 0, 0),
        "b": _vector(-1, 1, -1),
        "c": _vector(-1 if same_sign else 1, 2, 1),
    }


def _support_is_valid(named: dict[str, RationalVector]) -> bool:
    values = tuple(named.values())
    return all(value != ZERO_VECTOR for value in values) and len(
        {_canonical(value) for value in values}
    ) == len(values)


def _signed_support(named: dict[str, RationalVector]) -> tuple[RationalVector, ...]:
    return tuple(sorted(value for mode in named.values() for value in (mode, _negate(mode))))


def _pair_fibers(
    named: dict[str, RationalVector],
) -> dict[RationalVector, list[tuple[RationalVector, RationalVector]]]:
    fibers: defaultdict[RationalVector, list[tuple[RationalVector, RationalVector]]] = defaultdict(
        list
    )
    for left, right in itertools.combinations_with_replacement(_signed_support(named), 2):
        fibers[_add(left, right)].append((left, right))
    return dict(fibers)


def _breaker_points(same_sign: bool) -> tuple[tuple[RationalVector, ...], int]:
    core = _core(same_sign)
    signed = _signed_support(core)
    signed_set = set(signed)
    fibers = _pair_fibers(core)
    old_actual_absent = tuple(
        output for output in fibers if output != ZERO_VECTOR and output not in signed_set
    )
    raw: set[RationalVector] = set()
    for output in old_actual_absent:
        raw.add(_canonical(output))
        raw.add(_canonical(_scale(Fraction(1, 2), output)))
        for old_mode in signed:
            candidate = _subtract(output, old_mode)
            if candidate != ZERO_VECTOR:
                raw.add(_canonical(candidate))
    valid = tuple(
        sorted(
            spare
            for spare in raw
            if spare[0] > 0 and _support_is_valid(core | {"d": spare})
        )
    )
    return valid, len(old_actual_absent)


def _fraction_data(value: object) -> object:
    if isinstance(value, Fraction):
        return value.numerator, value.denominator
    if isinstance(value, (list, tuple)):
        return tuple(_fraction_data(entry) for entry in value)
    return value


def _digest(value: object) -> str:
    payload = json.dumps(_fraction_data(value), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


@cache
def _census(same_sign: bool) -> Census:
    core = _core(same_sign)
    points, _ = _breaker_points(same_sign)
    manifest: list[ManifestRecord] = []
    open_payload: list[OpenRecord] = []
    for spare in points:
        edges = six._unique_edges(core | {"d": spare})
        maximal = seven._maximal_compatible(edges)
        spaces = six._leaf_spaces(edges, maximal)
        open_spaces: list[tuple[RationalRow, ...]] = []
        psd_count = 0
        for rows in spaces:
            separator = six._psd_separator(rows)
            if separator is None:
                open_spaces.append(rows)
                continue
            assert six._positive_semidefinite_functional(separator)
            assert six._in_row_space(separator, rows)
            psd_count += 1
        ordered_open = tuple(sorted(open_spaces))
        manifest.append(
            (
                spare,
                (len(edges), len(maximal), len(spaces), psd_count),
                len(ordered_open),
            )
        )
        if ordered_open:
            open_payload.append((spare, ordered_open))
    return points, tuple(manifest), tuple(open_payload)


def _four_determinant(gram: RationalRow) -> Fraction:
    a, p, q, x, y, c = gram
    return 4 * a * p * q + x * y * c - a * c * c - p * y * y - q * x * x


def _gram(first: RationalVector, second: RationalVector, third: RationalVector) -> RationalRow:
    return (
        _dot(first, first),
        _dot(second, second),
        _dot(third, third),
        2 * _dot(first, second),
        2 * _dot(first, third),
        2 * _dot(second, third),
    )


def _is_rational_square(value: Fraction) -> bool:
    if value < 0:
        return False
    return (
        math.isqrt(value.numerator) ** 2 == value.numerator
        and math.isqrt(value.denominator) ** 2 == value.denominator
    )


def _prime_valuation(value: Fraction, prime: int) -> int:
    numerator = value.numerator
    denominator = value.denominator
    result = 0
    while numerator % prime == 0:
        numerator //= prime
        result += 1
    while denominator % prime == 0:
        denominator //= prime
        result -= 1
    return result


def _actual_support(named: dict[str, RationalVector]) -> frozenset[tuple[int, int, int]]:
    return frozenset(
        cast(tuple[int, int, int], tuple(int(entry) for entry in _canonical(mode)))
        for mode in named.values()
    )


def _tensor(triple: tuple[ModeVector, ModeVector, ModeVector]) -> Fraction:
    mode_sum = _add(_add(triple[0][0], triple[1][0]), triple[2][0])
    assert mode_sum == ZERO_VECTOR
    first_mode, first_vector = triple[0]
    _, second_vector = triple[1]
    third_mode, third_vector = triple[2]
    return _dot(first_mode, first_mode) * _dot(
        first_vector,
        _cross(second_vector, _cross(third_mode, third_vector)),
    )


def _grouped_tensor(triple: tuple[ModeVector, ModeVector, ModeVector]) -> Fraction:
    return sum(
        (
            _tensor(cast(tuple[ModeVector, ModeVector, ModeVector], permutation))
            for permutation in itertools.permutations(triple)
        ),
        Fraction(0),
    )


def _tensor_row(
    derivative: ModeVector,
    target_mode: RationalVector,
    target_basis: tuple[RationalVector, RationalVector],
    forced: ModeVector,
) -> tuple[Fraction, Fraction]:
    return cast(
        tuple[Fraction, Fraction],
        tuple(
            _grouped_tensor((derivative, (target_mode, target_vector), forced))
            for target_vector in target_basis
        ),
    )


def _assert_literal_fiber(
    named: dict[str, RationalVector],
    output: RationalVector,
    expected: tuple[RationalVector, RationalVector],
) -> None:
    signed = set(_signed_support(named))
    assert output != ZERO_VECTOR
    assert output not in signed
    pair = tuple(sorted(expected))
    assert _pair_fibers(named)[output] == [cast(tuple[RationalVector, RationalVector], pair)]


def test_breaker_sets_are_complete_symbolic_changes_to_old_absent_fibers() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    for required in (
        "SS/OS+off-plane-spare",
        "85",
        "93",
        CANDIDATE_DIGESTS[True],
        CANDIDATE_DIGESTS[False],
        "star/path",
        "t=1/2",
        "t=3",
        "does not prove the arbitrary-seven theorem",
    ):
        assert required in proof

    ss = _core(True)
    os = _core(False)
    assert _add(ss["a"], ss["b"]) == _subtract(ss["p"], ss["q"])
    assert _add(ss["a"], ss["c"]) == _subtract(ss["p"], ss["r"])
    assert _add(os["a"], os["b"]) == _subtract(os["p"], os["q"])
    assert _add(_negate(os["a"]), os["c"]) == _subtract(os["p"], os["r"])

    for same_sign, expected_absent in ((True, 50), (False, 54)):
        points, absent_count = _breaker_points(same_sign)
        assert absent_count == expected_absent
        assert len(points) == EXPECTED_TOTALS[same_sign][0]
        assert _digest(points) == CANDIDATE_DIGESTS[same_sign]
        assert all(point[0] > 0 for point in points)
        assert all(_support_is_valid(_core(same_sign) | {"d": point}) for point in points)


@pytest.mark.parametrize("same_sign", [True, False], ids=["SS", "OS"])
def test_every_breaker_shell_plane_branch_closes_except_stated_gram_rays(
    same_sign: bool,
) -> None:
    points, manifest, open_payload = _census(same_sign)
    expected_points, expected_maximal, expected_spaces, expected_psd, expected_open = (
        EXPECTED_TOTALS[same_sign]
    )
    assert len(points) == expected_points
    assert sum(record[1][1] for record in manifest) == expected_maximal
    assert sum(record[1][2] for record in manifest) == expected_spaces
    assert sum(record[1][3] for record in manifest) == expected_psd
    assert sum(record[2] for record in manifest) == expected_open
    assert _digest(manifest) == MANIFEST_DIGESTS[same_sign]
    assert _digest(open_payload) == OPEN_DIGESTS[same_sign]
    assert all(len(spaces) == 1 for _, spaces in open_payload)
    assert all(len(rows) == 5 for _, spaces in open_payload for rows in spaces)


def test_open_gram_rays_have_exact_lattice_closure() -> None:
    ss_expected: dict[RationalVector, tuple[RationalRow, Fraction]] = {
        _vector(1, -3, 0): (
            _row(Fraction(5, 2), 1, Fraction(5, 2), 3, Fraction(-3, 2), -1),
            Fraction(9, 4),
        ),
        _vector(1, -1, -2): (
            _row(Fraction(5, 2), Fraction(5, 2), 1, Fraction(9, 2), 0, -1),
            Fraction(9, 4),
        ),
        _vector(1, 1, 2): (
            _row(
                Fraction(5, 8),
                Fraction(5, 8),
                Fraction(5, 8),
                Fraction(9, 8),
                Fraction(-9, 8),
                -1,
            ),
            Fraction(9, 256),
        ),
        _vector(2, -4, 0): (
            _row(
                Fraction(16, 7),
                1,
                Fraction(16, 7),
                Fraction(20, 7),
                Fraction(-10, 7),
                -1,
            ),
            Fraction(684, 343),
        ),
        _vector(2, -2, -2): (
            _row(
                Fraction(16, 7),
                Fraction(16, 7),
                1,
                Fraction(29, 7),
                Fraction(-1, 7),
                -1,
            ),
            Fraction(684, 343),
        ),
        _vector(2, 0, 2): (
            _row(
                Fraction(16, 25),
                Fraction(16, 25),
                Fraction(16, 25),
                Fraction(29, 25),
                Fraction(-28, 25),
                -1,
            ),
            Fraction(684, 15_625),
        ),
    }
    os_expected: dict[RationalVector, tuple[RationalRow, Fraction]] = {
        _vector(1, 1, 2): (
            _row(Fraction(5, 2), 1, Fraction(5, 2), 0, Fraction(-9, 2), -1),
            Fraction(9, 4),
        ),
        _vector(2, 0, 2): (
            _row(Fraction(8, 3), 1, Fraction(8, 3), 0, Fraction(-14, 3), -1),
            Fraction(4),
        ),
        _vector(2, 1, 2): (
            _row(3, 1, 3, 0, -5, -1),
            Fraction(8),
        ),
        _vector(2, 2, 2): (
            _row(Fraction(8, 3), 1, Fraction(8, 3), 0, Fraction(-14, 3), -1),
            Fraction(4),
        ),
    }

    for same_sign, expected in ((True, ss_expected), (False, os_expected)):
        _, _, open_payload = _census(same_sign)
        open_by_point = dict(open_payload)
        assert set(open_by_point) == set(expected)
        for point, (gram, determinant) in expected.items():
            rows = open_by_point[point][0]
            assert six._annihilates(rows, gram)
            assert six._positive_definite_gram(gram)
            assert _four_determinant(gram) == determinant

    normalized_nonsquares = (
        Fraction(684, 343),
        Fraction(684, 343),
        Fraction(684, 15_625),
        Fraction(8),
    )
    assert not any(_is_rational_square(value) for value in normalized_nonsquares)

    ss_arithmetic_cases = (
        (ss_expected[_vector(2, -4, 0)], Fraction(532)),
        (ss_expected[_vector(2, -2, -2)], Fraction(532)),
        (ss_expected[_vector(2, 0, 2)], Fraction(1_900)),
    )
    for (gram, four_determinant), scale in ss_arithmetic_cases:
        scaled = _scale_row(scale, gram)
        assert all(entry.denominator == 1 for entry in scaled)
        assert all(entry.numerator % 2 == 0 for entry in scaled[3:])
        assert _is_rational_square(scale**3 * four_determinant / 4)

    fourth_scaled = _scale_row(Fraction(532), ss_expected[_vector(2, -4, 0)][0])
    fifth_scaled = _scale_row(Fraction(532), ss_expected[_vector(2, -2, -2)][0])
    sixth_scaled = _scale_row(Fraction(1_900), ss_expected[_vector(2, 0, 2)][0])
    assert fourth_scaled[0] - (fourth_scaled[3] / 2) ** 2 / fourth_scaled[1] == Fraction(
        17_328, 133
    )
    assert fifth_scaled[1] - (fifth_scaled[5] / 2) ** 2 / fifth_scaled[2] == Fraction(1_083)
    assert sixth_scaled[0] - (sixth_scaled[3] / 2) ** 2 / sixth_scaled[1] == Fraction(
        3_477, 16
    )

    norm_532 = _vector(18, 12, 8)
    perpendicular_532 = (_vector(2, -3, 0), _vector(12, 8, -39))
    assert _dot(norm_532, norm_532) == 532
    assert all(_dot(norm_532, vector) == 0 for vector in perpendicular_532)
    assert _dot(*perpendicular_532) == 0
    assert tuple(_dot(vector, vector) for vector in perpendicular_532) == (
        Fraction(13),
        Fraction(1_729),
    )

    norm_1216 = _vector(24, 24, 8)
    perpendicular_1216 = (_vector(1, -1, 0), _vector(1, 1, -6))
    assert _dot(norm_1216, norm_1216) == 1_216
    assert all(_dot(norm_1216, vector) == 0 for vector in perpendicular_1216)
    assert _dot(*perpendicular_1216) == 0
    assert tuple(_dot(vector, vector) for vector in perpendicular_1216) == (
        Fraction(2),
        Fraction(38),
    )

    reduced_coefficients_and_rhs = (
        (Fraction(133), Fraction(17_328, 1_729)),
        (Fraction(133), Fraction(1_083, 13)),
        (Fraction(19), Fraction(3_477, 32)),
    )
    for coefficient, right_hand_side in reduced_coefficients_and_rhs:
        assert coefficient.numerator % 3 == 1
        assert _prime_valuation(right_hand_side, 3) % 2 == 1

    assert all(
        denominator % 3 == 0
        for denominator in range(3)
        if (3 * (0 + 0) - 8 * denominator * denominator) % 3 == 0
    )
    assert all(
        first % 3 == 0 and second % 3 == 0
        for first, second in itertools.product(range(3), repeat=2)
        if (first * first + second * second) % 3 == 0
    )

    ss_fixtures = (
        (
            (_vector(3, 1, 0), _vector(2, 0, 0), _vector(-1, 0, 3)),
            _vector(1, -3, 0),
            ss_expected[_vector(1, -3, 0)][0],
            Fraction(4),
            False,
        ),
        (
            (_vector(0, 1, 3), _vector(-1, 0, 3), _vector(2, 0, 0)),
            _vector(1, -1, -2),
            ss_expected[_vector(1, -1, -2)][0],
            Fraction(4),
            False,
        ),
        (
            (_vector(-3, -1, 0), _vector(-3, 0, -1), _vector(3, 0, -1)),
            _vector(1, 1, 2),
            ss_expected[_vector(1, 1, 2)][0],
            Fraction(16),
            True,
        ),
    )
    for basis, spare, ray, scale, swap_coordinates in ss_fixtures:
        assert _gram(*basis) == _scale_row(scale, ray)
        support = _actual_support(
            _actual_named(True, *basis, _linear_combination(spare, basis))
        )
        if swap_coordinates:
            support = frozenset(
                cast(
                    tuple[int, int, int],
                    tuple(
                        int(entry)
                        for entry in _canonical(_vector(mode[2], mode[1], mode[0]))
                    ),
                )
                for mode in support
            )
        assert support == COMMON_SUPPORT

    os_basis = (_vector(0, 1, 3), _vector(2, 0, 0), _vector(-1, 0, -3))
    os_ray = os_expected[_vector(1, 1, 2)][0]
    assert _gram(*os_basis) == _scale_row(Fraction(4), os_ray)
    os_named = _actual_named(False, *os_basis, _linear_combination(_vector(1, 1, 2), os_basis))
    assert _actual_support(os_named) == COMMON_SUPPORT

    second_os_basis = (_vector(-2, -1, -1), _vector(0, -1, 1), _vector(1, 2, 1))
    second_os_ray = os_expected[_vector(2, 1, 2)][0]
    assert _gram(*second_os_basis) == _scale_row(Fraction(2), second_os_ray)
    second_os_named = _actual_named(
        False,
        *second_os_basis,
        _linear_combination(_vector(2, 1, 2), second_os_basis),
    )
    assert _actual_support(second_os_named) == SECOND_OS_SUPPORT


def _scale_row(factor: Fraction, row: RationalRow) -> RationalRow:
    return cast(RationalRow, tuple(factor * Fraction(entry) for entry in row))


def _linear_combination(
    coordinates: RationalVector,
    basis: tuple[RationalVector, RationalVector, RationalVector],
) -> RationalVector:
    result = ZERO_VECTOR
    for coefficient, vector in zip(coordinates, basis, strict=True):
        result = _add(result, _scale(coefficient, vector))
    return result


def _actual_named(
    same_sign: bool,
    actual_a: RationalVector,
    actual_p: RationalVector,
    actual_q: RationalVector,
    actual_d: RationalVector,
) -> dict[str, RationalVector]:
    basis = (actual_a, actual_p, actual_q)
    return {
        name: _linear_combination(formal, basis) for name, formal in _core(same_sign).items()
    } | {"d": actual_d}


def _apply_matrix(matrix: RationalMatrix, vector: RationalVector) -> RationalVector:
    return _vector(*(_dot(row, vector) for row in matrix))


def _apply_similarity(
    orthogonal: RationalMatrix,
    scale: Fraction,
    vector: RationalVector,
) -> RationalVector:
    return _scale(scale, _apply_matrix(orthogonal, vector))


def _matrix_determinant(matrix: RationalMatrix) -> Fraction:
    return _dot(matrix[0], _cross(matrix[1], matrix[2]))


def _ordered_pair(
    left: RationalVector,
    right: RationalVector,
) -> tuple[RationalVector, RationalVector]:
    return cast(tuple[RationalVector, RationalVector], tuple(sorted((left, right))))


def _fiber_ledger(
    named: dict[str, RationalVector],
) -> dict[RationalVector, tuple[tuple[RationalVector, RationalVector], ...]]:
    return {
        output: tuple(sorted(_ordered_pair(left, right) for left, right in pairs))
        for output, pairs in _pair_fibers(named).items()
    }


def _generic_singleton_outputs(named: dict[str, RationalVector]) -> set[RationalVector]:
    signed = set(_signed_support(named))
    result: set[RationalVector] = set()
    for output, pairs in _pair_fibers(named).items():
        if output == ZERO_VECTOR or output in signed or len(pairs) != 1:
            continue
        left, right = pairs[0]
        shells = (_dot(left, left), _dot(right, right), _dot(output, output))
        if _cross(left, right) != ZERO_VECTOR and len(set(shells)) == 3:
            result.add(output)
    return result


def _transverse_basis(mode: RationalVector) -> tuple[RationalVector, RationalVector]:
    for axis in (_vector(1, 0, 0), _vector(0, 1, 0), _vector(0, 0, 1)):
        first = _cross(mode, axis)
        if first != ZERO_VECTOR:
            return first, _cross(mode, first)
    raise AssertionError("a supported mode cannot be zero")


def _assert_similarity_preserves_fibers_and_shells(
    named: dict[str, RationalVector],
    orthogonal: RationalMatrix,
    scale: Fraction,
) -> None:
    transformed = {
        name: _apply_similarity(orthogonal, scale, mode) for name, mode in named.items()
    }
    expected_ledger = {
        _apply_similarity(orthogonal, scale, output): tuple(
            sorted(
                _ordered_pair(
                    _apply_similarity(orthogonal, scale, left),
                    _apply_similarity(orthogonal, scale, right),
                )
                for left, right in pairs
            )
        )
        for output, pairs in _pair_fibers(named).items()
    }
    assert _support_is_valid(transformed)
    assert _fiber_ledger(transformed) == expected_ledger

    source_signed = set(_signed_support(named))
    transformed_signed = set(_signed_support(transformed))
    for output, pairs in _pair_fibers(named).items():
        transformed_output = _apply_similarity(orthogonal, scale, output)
        assert (output == ZERO_VECTOR) == (transformed_output == ZERO_VECTOR)
        assert (output in source_signed) == (transformed_output in transformed_signed)
        for left, right in pairs:
            source_shells = (_dot(left, left), _dot(right, right), _dot(output, output))
            transformed_shells = tuple(
                _dot(vector, vector)
                for vector in (
                    _apply_similarity(orthogonal, scale, left),
                    _apply_similarity(orthogonal, scale, right),
                    transformed_output,
                )
            )
            assert transformed_shells == tuple(scale**2 * shell for shell in source_shells)
            assert (_cross(left, right) == ZERO_VECTOR) == (
                _cross(
                    _apply_similarity(orthogonal, scale, left),
                    _apply_similarity(orthogonal, scale, right),
                )
                == ZERO_VECTOR
            )

    assert _generic_singleton_outputs(transformed) == {
        _apply_similarity(orthogonal, scale, output)
        for output in _generic_singleton_outputs(named)
    }


def _assert_grouped_tensor_covariance(
    basis: RationalMatrix,
    orthogonal: RationalMatrix,
    scale: Fraction,
) -> None:
    modes = (basis[0], basis[1], _negate(_add(basis[0], basis[1])))
    transverse_bases = tuple(_transverse_basis(mode) for mode in modes)
    original_values: list[Fraction] = []
    for vectors in itertools.product(*transverse_bases):
        original = _grouped_tensor(
            cast(
                tuple[ModeVector, ModeVector, ModeVector],
                tuple(zip(modes, vectors, strict=True)),
            )
        )
        transformed = _grouped_tensor(
            cast(
                tuple[ModeVector, ModeVector, ModeVector],
                tuple(
                    (
                        _apply_similarity(orthogonal, scale, mode),
                        _apply_matrix(orthogonal, vector),
                    )
                    for mode, vector in zip(modes, vectors, strict=True)
                ),
            )
        )
        assert transformed == scale**3 * original
        original_values.append(original)
    assert any(value != 0 for value in original_values)


def test_all_five_surviving_rays_transport_by_exact_rational_similarity() -> None:
    proof = PROOF_PATH.read_text()
    orthogonal = (
        _vector(0, 0, 1),
        _vector(0, 1, 0),
        _vector(1, 0, 0),
    )
    scale = Fraction(3)
    assert _matrix_determinant(orthogonal) == -1
    assert all(
        _dot(first, second) == Fraction(first_index == second_index)
        for first_index, first in enumerate(orthogonal)
        for second_index, second in enumerate(orthogonal)
    )

    fixtures = (
        (
            "SS `(1,-3,0)`",
            True,
            (_vector(3, 1, 0), _vector(2, 0, 0), _vector(-1, 0, 3)),
            _vector(1, -3, 0),
            Fraction(4),
            _row(Fraction(5, 2), 1, Fraction(5, 2), 3, Fraction(-3, 2), -1),
        ),
        (
            "SS `(1,-1,-2)`",
            True,
            (_vector(0, 1, 3), _vector(-1, 0, 3), _vector(2, 0, 0)),
            _vector(1, -1, -2),
            Fraction(4),
            _row(Fraction(5, 2), Fraction(5, 2), 1, Fraction(9, 2), 0, -1),
        ),
        (
            "SS `(1,1,2)`",
            True,
            (_vector(-3, -1, 0), _vector(-3, 0, -1), _vector(3, 0, -1)),
            _vector(1, 1, 2),
            Fraction(16),
            _row(
                Fraction(5, 8),
                Fraction(5, 8),
                Fraction(5, 8),
                Fraction(9, 8),
                Fraction(-9, 8),
                -1,
            ),
        ),
        (
            "OS `(1,1,2)`",
            False,
            (_vector(0, 1, 3), _vector(2, 0, 0), _vector(-1, 0, -3)),
            _vector(1, 1, 2),
            Fraction(4),
            _row(Fraction(5, 2), 1, Fraction(5, 2), 0, Fraction(-9, 2), -1),
        ),
        (
            "OS `(2,1,2)`",
            False,
            (_vector(-2, -1, -1), _vector(0, -1, 1), _vector(1, 2, 1)),
            _vector(2, 1, 2),
            Fraction(2),
            _row(3, 1, 3, 0, -5, -1),
        ),
    )
    assert len(fixtures) == 5
    for label, same_sign, basis, spare, fixture_scale, normalized_ray in fixtures:
        assert label in proof
        assert _gram(*basis) == _scale_row(fixture_scale, normalized_ray)
        named = _actual_named(
            same_sign,
            *basis,
            _linear_combination(spare, basis),
        )
        _assert_similarity_preserves_fibers_and_shells(named, orthogonal, scale)
        _assert_grouped_tensor_covariance(basis, orthogonal, scale)

        transformed_basis = cast(
            RationalMatrix,
            tuple(_apply_similarity(orthogonal, scale, vector) for vector in basis),
        )
        gram_ratio = scale**2
        determinant_ratio = _matrix_determinant(transformed_basis) / _matrix_determinant(basis)
        assert _gram(*transformed_basis) == _scale_row(gram_ratio, _gram(*basis))
        assert gram_ratio**3 == determinant_ratio**2
        assert determinant_ratio == scale**3 * _matrix_determinant(orthogonal)
        assert scale**3 != 0


def test_common_lattice_orbit_is_closed_by_literal_generic_fibers_and_full_tensor() -> None:
    common_named = {
        "x_minus": _vector(1, 0, -3),
        "x_plus": _vector(1, 0, 3),
        "p": _vector(2, 0, 0),
        "z_minus": _vector(3, -1, 0),
        "z_plus": _vector(3, 1, 0),
        "y_minus": _vector(0, 1, -3),
        "y_plus": _vector(0, 1, 3),
    }
    edges = six._unique_edges(common_named)
    generic_edges = tuple(
        edge
        for edge in edges
        if len({_dot(vector, vector) for vector in edge[2:]}) == 3
    )
    assert len(generic_edges) == 2
    assert {edge[4] for edge in generic_edges} == {_vector(5, -1, 0), _vector(5, 1, 0)}
    for signed_y in (-1, 1):
        output = _vector(5, signed_y, 0)
        endpoint = _vector(3, signed_y, 0)
        _assert_literal_fiber(common_named, output, (_vector(2, 0, 0), endpoint))
        shells = (
            _dot(_vector(2, 0, 0), _vector(2, 0, 0)),
            _dot(endpoint, endpoint),
            _dot(output, output),
        )
        assert shells == (
            Fraction(4),
            Fraction(10),
            Fraction(26),
        )
    assert _dot(_vector(3, 1, 0), _vector(-1, 3, 0)) == 0
    assert _dot(_vector(3, -1, 0), _vector(1, 3, 0)) == 0

    ss_named = {
        "a": _vector(3, 1, 0),
        "p": _vector(2, 0, 0),
        "q": _vector(-1, 0, 3),
        "r": _vector(-1, 0, -3),
        "b": _vector(0, -1, -3),
        "c": _vector(0, -1, 3),
        "d": _vector(-3, 1, 0),
    }
    ss_target = _vector(1, 0, -3)
    ss_basis = (_vector(0, 3, 0), _vector(9, 0, 3))
    _assert_literal_fiber(
        ss_named,
        _vector(4, 1, -3),
        (ss_target, _vector(3, 1, 0)),
    )
    _assert_literal_fiber(
        ss_named,
        _vector(-4, 1, 3),
        (_vector(-3, 1, 0), _negate(ss_target)),
    )
    ss_first = _tensor_row(
        (_vector(-4, -1, 3), _vector(0, 3, 1)),
        ss_target,
        ss_basis,
        (_vector(3, 1, 0), _vector(-1, 3, 0)),
    )
    ss_second = _tensor_row(
        (_vector(4, -1, -3), _vector(0, 3, -1)),
        _negate(ss_target),
        ss_basis,
        (_vector(-3, 1, 0), _vector(1, 3, 0)),
    )
    assert ss_first == (Fraction(-288), Fraction(-3_840))
    assert ss_second == (Fraction(-288), Fraction(3_840))
    assert -ss_first[1] / ss_first[0] == Fraction(-40, 3)
    assert -ss_second[1] / ss_second[0] == Fraction(40, 3)

    os_named = {
        "a": _vector(0, 1, 3),
        "p": _vector(2, 0, 0),
        "q": _vector(-1, 0, -3),
        "r": _vector(-1, 0, 3),
        "b": _vector(3, -1, 0),
        "c": _vector(3, 1, 0),
        "d": _vector(0, 1, -3),
    }
    os_target = _vector(1, 0, 3)
    os_basis = (_vector(0, -3, 0), _vector(9, 0, -3))
    _assert_literal_fiber(
        os_named,
        _vector(4, 1, 3),
        (os_target, _vector(3, 1, 0)),
    )
    _assert_literal_fiber(
        os_named,
        _vector(4, -1, 3),
        (os_target, _vector(3, -1, 0)),
    )
    os_first = _tensor_row(
        (_vector(-4, -1, -3), _vector(0, -3, 1)),
        os_target,
        os_basis,
        (_vector(3, 1, 0), _vector(-1, 3, 0)),
    )
    os_second = _tensor_row(
        (_vector(-4, 1, -3), _vector(0, -3, -1)),
        os_target,
        os_basis,
        (_vector(3, -1, 0), _vector(1, 3, 0)),
    )
    assert os_first == (Fraction(-288), Fraction(3_840))
    assert os_second == (Fraction(288), Fraction(3_840))
    assert os_first[0] * os_second[1] - os_first[1] * os_second[0] == -2_211_840


def test_second_os_lattice_orbit_is_closed_by_two_full_tensor_covectors() -> None:
    named = {
        "p": _vector(0, -1, 1),
        "q": _vector(1, 2, 1),
        "r": _vector(-1, -1, -2),
        "a": _vector(-2, -1, -1),
        "b": _vector(1, -2, 1),
        "c": _vector(-1, -1, 2),
        "d": _vector(-2, 1, 1),
    }
    assert _actual_support(named) == SECOND_OS_SUPPORT

    generic_edges = tuple(
        edge
        for edge in six._unique_edges(named)
        if len({_dot(vector, vector) for vector in edge[2:]}) == 3
    )
    assert len(generic_edges) == 4
    normal = _vector(1, 1, 1)
    assert all(_cross(_cross(edge[2], edge[3]), normal) == ZERO_VECTOR for edge in generic_edges)

    generic_fibers = (
        (_vector(2, 0, -2), (_negate(named["p"]), _negate(named["d"]))),
        (_vector(2, -2, 0), (named["p"], _negate(named["d"]))),
        (_vector(1, 2, -3), (_negate(named["p"]), _negate(named["c"]))),
        (_vector(1, -3, 2), (named["p"], named["b"])),
    )
    for output, inputs in generic_fibers:
        _assert_literal_fiber(named, output, inputs)
        assert len({_dot(vector, vector) for vector in (*inputs, output)}) == 3

    line_b = _cross(named["b"], normal)
    line_c = _cross(named["c"], normal)
    assert line_b == _vector(-3, 0, 3)
    assert line_c == _vector(-3, 3, 0)
    assert _dot(named["b"], line_b) == _dot(normal, line_b) == 0
    assert _dot(named["c"], line_c) == _dot(normal, line_c) == 0

    target_basis = (_vector(0, -1, 1), _vector(1, 0, -2))
    first_output = _subtract(named["a"], named["b"])
    second_output = _add(named["a"], named["c"])
    _assert_literal_fiber(named, first_output, (named["a"], _negate(named["b"])))
    _assert_literal_fiber(named, second_output, (named["a"], named["c"]))

    first_covector = _tensor_row(
        (_negate(first_output), _vector(0, -2, -1)),
        named["a"],
        target_basis,
        (_negate(named["b"]), line_b),
    )
    second_covector = _tensor_row(
        (_negate(second_output), _vector(0, 1, 2)),
        named["a"],
        target_basis,
        (named["c"], line_c),
    )
    assert first_covector == (Fraction(-96), Fraction(-24))
    assert second_covector == (Fraction(-96), Fraction(216))
    assert (
        first_covector[0] * second_covector[1]
        - first_covector[1] * second_covector[0]
        == -23_040
    )

    canonical_target = _negate(named["r"])
    canonical_target_basis = (_vector(0, -2, 1), _vector(5, -1, -2))
    positive_line_b = _negate(line_b)
    first_pair_sum = _add(_negate(named["b"]), canonical_target)
    second_pair_sum = _add(named["b"], canonical_target)
    _assert_literal_fiber(
        named,
        first_pair_sum,
        (_negate(named["b"]), canonical_target),
    )
    _assert_literal_fiber(named, second_pair_sum, (named["b"], canonical_target))

    first_conjugate_rows = (
        _tensor_row(
            (_negate(first_pair_sum), _vector(0, -1, 3)),
            canonical_target,
            canonical_target_basis,
            (_negate(named["b"]), positive_line_b),
        ),
        _tensor_row(
            (_negate(first_pair_sum), _vector(10, 0, 0)),
            canonical_target,
            canonical_target_basis,
            (_negate(named["b"]), positive_line_b),
        ),
    )
    second_direct_rows = (
        _tensor_row(
            (_negate(second_pair_sum), _vector(0, -3, -1)),
            canonical_target,
            canonical_target_basis,
            (named["b"], positive_line_b),
        ),
        _tensor_row(
            (_negate(second_pair_sum), _vector(10, 2, -6)),
            canonical_target,
            canonical_target_basis,
            (named["b"], positive_line_b),
        ),
    )
    assert first_conjugate_rows == (
        (Fraction(-120), Fraction(-240)),
        (Fraction(600), Fraction(1_200)),
    )
    assert second_direct_rows == (
        (Fraction(0), Fraction(0)),
        (Fraction(-2_160), Fraction(-480)),
    )
    assert 1 * 2 - 2 * 9 == -16
