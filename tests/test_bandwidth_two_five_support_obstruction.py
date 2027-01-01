from __future__ import annotations

import hashlib
import itertools
import json
import math
import struct
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from typing import cast

type GaussianInteger = tuple[int, int]
type Exponents = tuple[int, int, int, int]
type IntegerPolynomial = dict[Monomial, int]
type Mode = tuple[int, int, int]
type ModePair = tuple[Mode, Mode]
type Monomial = tuple[int, int]
type Rotation = tuple[Mode, Mode, Mode]
type Support = tuple[Mode, ...]
type Triad = tuple[Mode, Mode, Mode]
type Variable = tuple[Mode, int]
type Vector = tuple[int, int, int]

ZERO_MODE: Mode = (0, 0, 0)
POLARIZATIONS = 2
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "bandwidth-two-five-support-obstruction.md"
)
ORBIT_DIGEST = "3fe45a26559d8607ecb93a4b456985f898c5ebc56d0b87ffc4221f1117f51fed"
REDUCTION_DIGEST = "b988ae96614f27274bc853ca8dd2263bfe1ba1e7334ed6f25bf151ee1b85ca6b"
LOCAL_MATRIX_DIGEST = "1df948b4a5acdf28d83dc3fb2620f73040a0e3827b7a6c6ec2f3878be2fb813f"
CERTIFICATE_PRIME = 1_000_000_007
PIVOT_ROWS = tuple(
    itertools.chain(
        range(0, 4),
        range(12, 20),
        range(28, 36),
        range(44, 72),
        range(152, 180),
        range(188, 196),
        range(204, 212),
        range(220, 228),
        range(236, 244),
        range(252, 260),
        range(268, 296),
        range(376, 392),
        range(640, 652),
        range(676, 688),
        range(712, 724),
    )
)


def _is_representative(mode: Mode) -> bool:
    return next(component for component in mode if component) > 0


def _negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _subtract(left: Mode, right: Mode) -> Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _dot(left: Vector, right: Vector) -> int:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _cross(left: Vector, right: Vector) -> Vector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _norm_squared(mode: Mode) -> int:
    return _dot(mode, mode)


def _canonical_pair(mode: Mode) -> Mode:
    return mode if _is_representative(mode) else _negate(mode)


def _ordered_pair(left: Mode, right: Mode) -> ModePair:
    return (left, right) if left <= right else (right, left)


def _add_exponents(left: Exponents, right: Exponents) -> Exponents:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
        left[3] + right[3],
    )


def _sorted_triad(first: Mode, second: Mode, third: Mode) -> Triad:
    ordered = sorted((first, second, third))
    return ordered[0], ordered[1], ordered[2]


@cache
def _representatives(bandwidth: int) -> tuple[Mode, ...]:
    return tuple(
        mode
        for first in range(-bandwidth, bandwidth + 1)
        for second in range(-bandwidth, bandwidth + 1)
        for third in range(-bandwidth, bandwidth + 1)
        for mode in ((first, second, third),)
        if mode != ZERO_MODE and _is_representative(mode)
    )


def _signed_support(support: Support) -> frozenset[Mode]:
    return frozenset(support) | frozenset(_negate(mode) for mode in support)


@cache
def _transverse_basis(mode: Mode) -> tuple[Vector, Vector]:
    representative = _canonical_pair(mode)
    reference = (0, 1, 0) if representative[1:] == (0, 0) else (1, 0, 0)
    first = _cross(reference, representative)
    return first, _cross(representative, first)


@cache
def _stripped_trilinear(first: Variable, second: Variable, third: Variable) -> int:
    if _add(_add(first[0], second[0]), third[0]) != ZERO_MODE:
        return 0
    first_vector = _transverse_basis(first[0])[first[1]]
    second_vector = _transverse_basis(second[0])[second[1]]
    third_vector = _transverse_basis(third[0])[third[1]]
    return _norm_squared(first[0]) * _dot(
        first_vector,
        _cross(second_vector, _cross(third[0], third_vector)),
    )


@cache
def _grouped_coefficient(output: Variable, first: Variable, second: Variable) -> int:
    total = (
        _stripped_trilinear(output, first, second)
        + _stripped_trilinear(first, output, second)
        + _stripped_trilinear(first, second, output)
    )
    if first != second:
        total += (
            _stripped_trilinear(output, second, first)
            + _stripped_trilinear(second, output, first)
            + _stripped_trilinear(second, first, output)
        )
    return total


def _cubic_permutation_sum(variables: tuple[Variable, Variable, Variable]) -> int:
    return sum(
        _stripped_trilinear(*permutation)
        for permutation in itertools.permutations(variables)
    )


def _noncollinear_triads(signed: frozenset[Mode]) -> tuple[Triad, ...]:
    found: set[Triad] = set()
    ordered = sorted(signed)
    for left_index, left in enumerate(ordered):
        for right in ordered[left_index + 1 :]:
            third = _negate(_add(left, right))
            if (
                third not in signed
                or len({left, right, third}) != 3
                or _cross(left, right) == ZERO_MODE
            ):
                continue
            triad = _sorted_triad(left, right, third)
            conjugate = _sorted_triad(*(_negate(mode) for mode in triad))
            found.add(min(triad, conjugate))
    return tuple(sorted(found))


def _pair_representations(signed: frozenset[Mode]) -> dict[Mode, tuple[ModePair, ...]]:
    result: defaultdict[Mode, set[ModePair]] = defaultdict(set)
    ordered = sorted(signed)
    for left_index, left in enumerate(ordered):
        for right in ordered[left_index:]:
            result[_add(left, right)].add(_ordered_pair(left, right))
    return {mode: tuple(sorted(pairs)) for mode, pairs in result.items()}


def _actual_absent_set(signed: frozenset[Mode]) -> frozenset[Mode]:
    return frozenset(
        _negate(_add(left, right))
        for left in signed
        for right in signed
        if _add(left, right) != ZERO_MODE and _negate(_add(left, right)) not in signed
    )


def _triad_survives(
    triad: Triad,
    signed: frozenset[Mode],
    representations: dict[Mode, tuple[ModePair, ...]],
) -> bool:
    if len({_norm_squared(mode) for mode in triad}) == 1:
        return False
    for left, right in (
        (triad[0], triad[1]),
        (triad[1], triad[2]),
        (triad[2], triad[0]),
    ):
        difference = _subtract(left, right)
        if difference in signed:
            continue
        length_squares = (
            _norm_squared(left),
            _norm_squared(right),
            _norm_squared(difference),
        )
        if len(representations[difference]) == 1 and len(set(length_squares)) == 3:
            return False
    return True


def _parity(mode: Mode) -> Mode:
    return abs(mode[0]) % 2, abs(mode[1]) % 2, abs(mode[2]) % 2


def _mixed_parity(support: Support) -> bool:
    parities = {_parity(mode) for mode in support}
    return len(parities) >= 2 and parities != {ZERO_MODE}


def _determinant(matrix: Rotation) -> int:
    first, second, third = matrix
    return (
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


@cache
def _proper_cube_rotations() -> tuple[Rotation, ...]:
    rotations: list[Rotation] = []
    for permutation in itertools.permutations(range(3)):
        for signs in itertools.product((-1, 1), repeat=3):
            rows: list[Mode] = []
            for row, column in enumerate(permutation):
                values = [0, 0, 0]
                values[column] = signs[row]
                rows.append((values[0], values[1], values[2]))
            matrix = rows[0], rows[1], rows[2]
            if _determinant(matrix) == 1:
                rotations.append(matrix)
    assert len(rotations) == 24
    return tuple(rotations)


def _rotate(matrix: Rotation, mode: Mode) -> Mode:
    return (
        _dot(matrix[0], mode),
        _dot(matrix[1], mode),
        _dot(matrix[2], mode),
    )


def _orbit_key(support: Support) -> Support:
    return min(
        tuple(sorted(_canonical_pair(_rotate(rotation, mode)) for mode in support))
        for rotation in _proper_cube_rotations()
    )


def _signed_orbit_key(signed: frozenset[Mode]) -> tuple[Mode, ...]:
    return min(
        tuple(sorted(_rotate(rotation, mode) for mode in signed))
        for rotation in _proper_cube_rotations()
    )


def _generic_unique_pairs(
    signed: frozenset[Mode],
    representations: dict[Mode, tuple[ModePair, ...]],
) -> tuple[tuple[Mode, Mode, Mode], ...]:
    result: list[tuple[Mode, Mode, Mode]] = []
    for output, pairs in representations.items():
        if output == ZERO_MODE or output in signed or len(pairs) != 1:
            continue
        left, right = pairs[0]
        if _cross(left, right) == ZERO_MODE:
            continue
        lengths = _norm_squared(left), _norm_squared(right), _norm_squared(output)
        if len(set(lengths)) == 3:
            result.append((output, left, right))
    return tuple(sorted(result))


def _primitive_normal(left: Mode, right: Mode) -> Mode:
    raw = _cross(left, right)
    common = math.gcd(*(abs(component) for component in raw))
    normal = tuple(component // common for component in raw)
    normalized = normal[0], normal[1], normal[2]
    if next(component for component in normalized if component) < 0:
        return _negate(normalized)
    return normalized


def _rank_of_support(support: Support) -> int:
    if all(_cross(support[0], mode) == ZERO_MODE for mode in support[1:]):
        return 1
    if any(_determinant(matrix) for matrix in itertools.combinations(support, 3)):
        return 3
    return 2


def _planar_line(mode: Mode, normal: Vector) -> tuple[int, int]:
    first, second = _transverse_basis(mode)
    raw = _dot(normal, second), -_dot(normal, first)
    common = math.gcd(*(abs(component) for component in raw))
    line = raw[0] // common, raw[1] // common
    assert line != (0, 0)
    return line


def _cubic_with_two_lines(
    first: Mode,
    first_line: tuple[int, int],
    second: Mode,
    second_line: tuple[int, int],
    third: Mode,
    third_polarization: int,
) -> int:
    return sum(
        first_line[first_polarization]
        * second_line[second_polarization]
        * _cubic_permutation_sum(
            (
                (first, first_polarization),
                (second, second_polarization),
                (third, third_polarization),
            )
        )
        for first_polarization in range(POLARIZATIONS)
        for second_polarization in range(POLARIZATIONS)
    )


def _block_polynomials(
    output: Mode,
    active: tuple[Mode, ...],
    pairs: tuple[ModePair, ...],
) -> tuple[IntegerPolynomial, IntegerPolynomial]:
    variables = tuple((mode, polarization) for mode in active for polarization in range(2))
    variable_index = {variable: index for index, variable in enumerate(variables)}
    rows: list[IntegerPolynomial] = []
    for output_polarization in range(POLARIZATIONS):
        row: IntegerPolynomial = {}
        for left, right in pairs:
            for left_polarization in range(POLARIZATIONS):
                for right_polarization in range(POLARIZATIONS):
                    coefficient = _grouped_coefficient(
                        (output, output_polarization),
                        (left, left_polarization),
                        (right, right_polarization),
                    )
                    if coefficient:
                        first_index, second_index = sorted(
                            (
                                variable_index[left, left_polarization],
                                variable_index[right, right_polarization],
                            )
                        )
                        monomial = first_index, second_index
                        row[monomial] = coefficient
        rows.append(row)
    return rows[0], rows[1]


def _polynomial_row_rank(rows: tuple[IntegerPolynomial, IntegerPolynomial]) -> int:
    first, second = rows
    if not first and not second:
        return 0
    if not first or not second:
        return 1
    common = next(iter(set(first) | set(second)))
    left, right = first.get(common, 0), second.get(common, 0)
    proportional = all(
        first.get(key, 0) * right == second.get(key, 0) * left
        for key in set(first) | set(second)
    )
    return 1 if proportional else 2


def _generate_five_support_candidates() -> tuple[set[Support], int]:
    representatives = _representatives(2)
    triads = _noncollinear_triads(_signed_support(representatives))
    candidates: set[Support] = set()
    for triad in triads:
        base = frozenset(_canonical_pair(mode) for mode in triad)
        remaining = tuple(mode for mode in representatives if mode not in base)
        for first, second in itertools.combinations(remaining, 2):
            candidates.add(tuple(sorted((*base, first, second))))
    return candidates, len(triads)


def _five_support_orbit_records() -> tuple[
    list[dict[str, object]],
    Counter[tuple[int, int, int, int, int]],
    Counter[str],
    Counter[int],
    int,
    int,
    int,
]:
    candidates, _ = _generate_five_support_candidates()
    orbit_members: defaultdict[Support, int] = defaultdict(int)
    parity_rejected = 0
    triad_filter_rejected = 0
    raw_survivors = 0
    for support in sorted(candidates):
        if not _mixed_parity(support):
            assert all(_parity(mode) == ZERO_MODE for mode in support)
            assert all(max(map(abs, mode)) == 2 for mode in support)
            parity_rejected += 1
            continue
        signed = _signed_support(support)
        triads = _noncollinear_triads(signed)
        representations = _pair_representations(signed)
        unresolved = tuple(
            triad
            for triad in triads
            if _triad_survives(triad, signed, representations)
        )
        if not unresolved:
            triad_filter_rejected += 1
            continue
        raw_survivors += 1
        orbit_members[_orbit_key(support)] += 1

    records: list[dict[str, object]] = []
    distributions: Counter[tuple[int, int, int, int, int]] = Counter()
    certificates: list[dict[str, object]] = []
    reasons: Counter[str] = Counter()
    conflict_mode_counts: Counter[int] = Counter()
    for support in sorted(orbit_members):
        signed = _signed_support(support)
        triads = _noncollinear_triads(signed)
        representations = _pair_representations(signed)
        unresolved = tuple(
            triad
            for triad in triads
            if _triad_survives(triad, signed, representations)
        )
        absent = _actual_absent_set(signed)
        positive_absent = tuple(sorted(mode for mode in absent if _is_representative(mode)))
        generic_pairs = _generic_unique_pairs(signed, representations)
        positive_generic = tuple(
            {
                "output": output,
                "inputs": (left, right),
                "length_squares": (
                    _norm_squared(left),
                    _norm_squared(right),
                    _norm_squared(output),
                ),
            }
            for output, left, right in generic_pairs
            if _is_representative(output)
        )
        support_rank = _rank_of_support(support)
        parity_count = len({_parity(mode) for mode in support})
        distribution_key = (
            len(triads),
            len(unresolved),
            support_rank,
            parity_count,
            len(absent) // 2,
        )
        distributions[distribution_key] += 1
        records.append(
            {
                "support": support,
                "orbit_member_count": orbit_members[support],
                "active_triad_count": len(triads),
                "surviving_triad_count": len(unresolved),
                "support_rank": support_rank,
                "parity_count": parity_count,
                "positive_absent_mode_count": len(absent) // 2,
                "positive_absent_modes": positive_absent,
                "outer_coordinate_maximum": max(
                    max(map(abs, mode)) for mode in absent
                ),
                "generic_unique_signed_block_count": len(generic_pairs),
                "positive_generic_unique_blocks": positive_generic,
                "triad_length_squares": [
                    tuple(_norm_squared(mode) for mode in triad)
                    for triad in unresolved
                ],
            }
        )

        planes: defaultdict[Mode, set[Mode]] = defaultdict(set)
        for _output, left, right in generic_pairs:
            left_representative = _canonical_pair(left)
            right_representative = _canonical_pair(right)
            normal = _primitive_normal(left_representative, right_representative)
            planes[left_representative].add(normal)
            planes[right_representative].add(normal)
        conflicts = tuple(
            (mode, tuple(sorted(normals)))
            for mode, normals in sorted(planes.items())
            if len(normals) >= 2
        )
        if conflicts:
            assert support_rank == 3
            reason = "distinct_pair_planes_force_zero_mode"
            conflict_mode_counts[len(conflicts)] += 1
            certificate: dict[str, object] = {
                "support": support,
                "reason": reason,
                "conflicts": conflicts,
                "generic_unique_signed_block_count": len(generic_pairs),
            }
        else:
            assert support_rank == 2
            triad_rows: list[dict[str, object]] = []
            for triad in triads:
                length_squares = tuple(_norm_squared(mode) for mode in triad)
                if len(set(length_squares)) == 1:
                    triad_rows.append(
                        {
                            "triad": triad,
                            "length_squares": length_squares,
                            "reason": "equal_shell_vandermonde_zero",
                        }
                    )
                    continue
                normal = _primitive_normal(triad[0], triad[1])
                forced_modes = tuple(
                    mode
                    for mode in triad
                    if normal in planes.get(_canonical_pair(mode), set())
                )
                assert len(forced_modes) >= 2
                first, second = forced_modes[:2]
                third = next(mode for mode in triad if mode not in {first, second})
                cubic_values = tuple(
                    _cubic_with_two_lines(
                        first,
                        _planar_line(first, normal),
                        second,
                        _planar_line(second, normal),
                        third,
                        polarization,
                    )
                    for polarization in range(POLARIZATIONS)
                )
                assert cubic_values == (0, 0)
                triad_rows.append(
                    {
                        "triad": triad,
                        "length_squares": length_squares,
                        "reason": "two_triad_coefficients_forced_planar",
                        "forced_modes": forced_modes,
                        "plane_normal": normal,
                    }
                )
            reason = "all_active_triads_zero"
            certificate = {
                "support": support,
                "reason": reason,
                "triads": triad_rows,
                "generic_unique_signed_block_count": len(generic_pairs),
            }
        reasons[reason] += 1
        certificates.append(certificate)

    orbit_serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    reduction_serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in certificates
    )
    assert hashlib.sha256(orbit_serialized.encode()).hexdigest() == ORBIT_DIGEST
    assert hashlib.sha256(reduction_serialized.encode()).hexdigest() == REDUCTION_DIGEST
    return (
        records,
        distributions,
        reasons,
        conflict_mode_counts,
        parity_rejected,
        triad_filter_rejected,
        raw_survivors,
    )


def _gaussian_add(left: GaussianInteger, right: GaussianInteger) -> GaussianInteger:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_scale(value: GaussianInteger, scalar: int) -> GaussianInteger:
    return value[0] * scalar, value[1] * scalar


def _gaussian_multiply(
    left: GaussianInteger,
    right: GaussianInteger,
) -> GaussianInteger:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_conjugate(value: GaussianInteger) -> GaussianInteger:
    return value[0], -value[1]


def _integer_core() -> dict[Variable, GaussianInteger]:
    core: dict[Variable, GaussianInteger] = {}
    for index, mode in enumerate(_representatives(1)):
        values = (
            (index % 5 + 1, (2 * index) % 7 + 1),
            ((3 * index) % 7 + 1, (5 * index) % 11 + 1),
        )
        for polarization, value in enumerate(values):
            core[mode, polarization] = value
            core[_negate(mode), polarization] = _gaussian_conjugate(value)
    return core


def _quadratic_covector(
    output: Variable,
    coefficients: dict[Variable, GaussianInteger],
    active: tuple[Mode, ...],
) -> GaussianInteger:
    total = (0, 0)
    active_index = {mode: index for index, mode in enumerate(active)}
    for left in active:
        right = _negate(_add(output[0], left))
        if right not in active_index or active_index[left] > active_index[right]:
            continue
        for left_polarization in range(POLARIZATIONS):
            left_value = coefficients.get((left, left_polarization), (0, 0))
            if left_value == (0, 0):
                continue
            for right_polarization in range(POLARIZATIONS):
                right_value = coefficients.get((right, right_polarization), (0, 0))
                if right_value == (0, 0):
                    continue
                coefficient = _grouped_coefficient(
                    output,
                    (left, left_polarization),
                    (right, right_polarization),
                )
                product = _gaussian_multiply(left_value, right_value)
                total = _gaussian_add(total, _gaussian_scale(product, coefficient))
    return total


def _local_linear_entry(
    output: Variable,
    shell_mode: Mode,
    shell_polarization: int,
    quadrature: int,
    core: dict[Variable, GaussianInteger],
) -> GaussianInteger:
    positive_direction = (1, 0) if quadrature == 0 else (0, 1)
    total = (0, 0)
    for signed_shell, direction in (
        (shell_mode, positive_direction),
        (_negate(shell_mode), _gaussian_conjugate(positive_direction)),
    ):
        core_mode = _negate(_add(output[0], signed_shell))
        for core_polarization in range(POLARIZATIONS):
            core_value = core.get((core_mode, core_polarization), (0, 0))
            if core_value == (0, 0):
                continue
            coefficient = _grouped_coefficient(
                output,
                (core_mode, core_polarization),
                (signed_shell, shell_polarization),
            )
            product = _gaussian_multiply(core_value, direction)
            total = _gaussian_add(total, _gaussian_scale(product, coefficient))
    return total


def _determinant_modulo(matrix: list[list[int]], prime: int) -> int:
    work = [[value % prime for value in row] for row in matrix]
    determinant = 1
    for column in range(len(work)):
        pivot = next(
            (row for row in range(column, len(work)) if work[row][column]),
            None,
        )
        if pivot is None:
            return 0
        if pivot != column:
            work[column], work[pivot] = work[pivot], work[column]
            determinant = -determinant
        pivot_value = work[column][column]
        determinant = determinant * pivot_value % prime
        inverse = pow(pivot_value, -1, prime)
        pivot_row = work[column]
        for row_index in range(column + 1, len(work)):
            row = work[row_index]
            if not row[column]:
                continue
            factor = row[column] * inverse % prime
            for entry in range(column, len(row)):
                row[entry] = (row[entry] - factor * pivot_row[entry]) % prime
    return determinant % prime


def test_dense_exterior_census_and_extreme_radical_data_are_exact() -> None:
    representatives = _representatives(2)
    active = representatives + tuple(_negate(mode) for mode in representatives)
    exterior_representatives = tuple(
        mode for mode in _representatives(4) if max(map(abs, mode)) > 2
    )
    expected = {
        (0, 0, 3): (6, 25, 2),
        (0, 0, 4): (6, 13, 2),
        (0, 1, 3): (24, 20, 2),
        (0, 1, 4): (24, 10, 2),
        (0, 2, 3): (24, 15, 2),
        (0, 2, 4): (24, 8, 2),
        (0, 3, 3): (12, 10, 2),
        (0, 3, 4): (24, 5, 2),
        (0, 4, 4): (12, 3, 1),
        (1, 1, 3): (24, 16, 2),
        (1, 1, 4): (24, 8, 2),
        (1, 2, 3): (48, 12, 2),
        (1, 2, 4): (48, 6, 2),
        (1, 3, 3): (24, 8, 2),
        (1, 3, 4): (48, 4, 2),
        (1, 4, 4): (24, 2, 2),
        (2, 2, 3): (24, 9, 2),
        (2, 2, 4): (24, 5, 2),
        (2, 3, 3): (24, 6, 2),
        (2, 3, 4): (48, 3, 2),
        (2, 4, 4): (24, 2, 2),
        (3, 3, 3): (8, 4, 2),
        (3, 3, 4): (24, 2, 2),
        (3, 4, 4): (24, 1, 2),
        (4, 4, 4): (8, 1, 0),
    }
    observed: defaultdict[tuple[int, int, int], Counter[tuple[int, int]]] = defaultdict(
        Counter
    )
    total_rank = 0
    for output in exterior_representatives + tuple(
        _negate(mode) for mode in exterior_representatives
    ):
        pairs = tuple(
            sorted(
                {
                    _ordered_pair(left, right)
                    for left_index, left in enumerate(active)
                    for right in active[left_index:]
                    if _add(left, right) == _negate(output)
                }
            )
        )
        rank = _polynomial_row_rank(_block_polynomials(output, active, pairs))
        absolute_components = sorted(map(abs, output))
        kind = absolute_components[0], absolute_components[1], absolute_components[2]
        observed[kind][len(pairs), rank] += 1
        total_rank += rank

    assert len(representatives) == 62
    assert len(active) == 124
    assert len(exterior_representatives) == 302
    assert {
        kind: (sum(counter.values()), *next(iter(counter)))
        for kind, counter in observed.items()
    } == expected
    assert total_rank == 1180

    output, left, right = (3, 4, 4), (-1, -2, -2), (-2, -2, -2)
    matrices = tuple(
        tuple(
            tuple(
                _grouped_coefficient(
                    (output, output_polarization),
                    (left, left_polarization),
                    (right, right_polarization),
                )
                for right_polarization in range(POLARIZATIONS)
            )
            for left_polarization in range(POLARIZATIONS)
        )
        for output_polarization in range(POLARIZATIONS)
    )
    assert matrices == (((0, -4096), (3712, 0)), ((-384, 0), (0, 0)))
    assert (_norm_squared(left), _norm_squared(right), _norm_squared(output)) == (
        9,
        12,
        41,
    )
    a: Exponents = (1, 0, 0, 1)
    b: Exponents = (0, 1, 1, 0)
    c: Exponents = (1, 0, 1, 0)
    d: Exponents = (0, 1, 0, 1)
    assert (-4096 // -128, 3712 // 128) == (32, 29)
    assert _add_exponents(a, b) == _add_exponents(c, d)


def test_every_four_representative_exception_has_zero_cubic() -> None:
    representatives = _representatives(2)
    ambient_signed = _signed_support(representatives)
    ambient_triads = _noncollinear_triads(ambient_signed)
    for triad in ambient_triads:
        triad_support = _signed_support(triad)
        assert not _triad_survives(
            triad,
            triad_support,
            _pair_representations(triad_support),
        )
    dangerous: defaultdict[tuple[Mode, ...], set[tuple[int, int, int]]] = defaultdict(set)
    for triad in ambient_triads:
        triad_representatives = {_canonical_pair(mode) for mode in triad}
        for fourth in representatives:
            if fourth in triad_representatives:
                continue
            signed = _signed_support((*triad, fourth))
            representations = _pair_representations(signed)
            if not _triad_survives(triad, signed, representations):
                continue
            length_squares = sorted(_norm_squared(mode) for mode in triad)
            dangerous[_signed_orbit_key(signed)].add(
                (length_squares[0], length_squares[1], length_squares[2])
            )

    expected_positive_supports: tuple[Support, ...] = (
        ((0, 1, -1), (0, 2, -2), (2, 1, 2), (2, 2, 1)),
        ((1, -2, 1), (1, 1, 0), (2, -1, 1), (2, 2, 0)),
        ((1, -2, 0), (1, 1, 0), (2, -1, 0), (2, 2, 0)),
        ((0, 1, -2), (1, 0, 2), (1, 1, 0), (2, 2, 0)),
        ((0, 1, 0), (1, 0, 0), (1, 1, 0), (2, 2, 0)),
    )
    expected = {
        _signed_orbit_key(_signed_support(support))
        for support in expected_positive_supports
    }
    assert len(ambient_triads) == 534
    assert set(dangerous) == expected
    assert len(dangerous) == 5

    for support_key in dangerous:
        signed = frozenset(support_key)
        representations = _pair_representations(signed)
        generic_pairs = _generic_unique_pairs(signed, representations)
        forced = frozenset(
            mode
            for _output, left, right in generic_pairs
            for endpoint in (left, right)
            for mode in (endpoint, _negate(endpoint))
        )
        triads = _noncollinear_triads(signed)
        assert len(triads) == 1
        triad = triads[0]
        normal = _cross(triad[0], triad[1])
        assert all(_dot(normal, mode) == 0 for mode in signed)
        assert all(
            _cross(_cross(left, right), normal) == ZERO_MODE
            for _output, left, right in generic_pairs
        )
        forced_in_triad = tuple(mode for mode in triad if mode in forced)
        assert len(forced_in_triad) >= 2
        first, second = forced_in_triad[:2]
        third = next(mode for mode in triad if mode not in {first, second})
        assert tuple(
            _cubic_with_two_lines(
                first,
                _planar_line(first, normal),
                second,
                _planar_line(second, normal),
                third,
                polarization,
            )
            for polarization in range(POLARIZATIONS)
        ) == (0, 0)


def test_all_five_representative_survivor_orbits_have_exact_certificates() -> None:
    (
        records,
        distributions,
        reasons,
        conflict_mode_counts,
        parity_rejected,
        triad_filter_rejected,
        raw_survivors,
    ) = _five_support_orbit_records()

    assert math.comb(62, 5) == 6_471_002
    assert parity_rejected == 771
    assert triad_filter_rejected == 874_503
    assert raw_survivors == 3_252
    assert parity_rejected + triad_filter_rejected + raw_survivors == 878_526
    assert len(records) == 190
    assert sum(cast(int, record["orbit_member_count"]) for record in records) == 3_252
    assert Counter(record["orbit_member_count"] for record in records) == {
        6: 14,
        12: 88,
        24: 88,
    }
    assert Counter(record["active_triad_count"] for record in records) == {
        1: 173,
        2: 5,
        3: 12,
    }
    assert Counter(record["surviving_triad_count"] for record in records) == {1: 190}
    assert Counter(record["support_rank"] for record in records) == {2: 50, 3: 140}
    assert Counter(record["parity_count"] for record in records) == {
        2: 6,
        3: 8,
        4: 110,
        5: 66,
    }
    assert Counter(record["positive_absent_mode_count"] for record in records) == {
        11: 12,
        13: 18,
        14: 10,
        16: 3,
        18: 147,
    }
    assert Counter(record["generic_unique_signed_block_count"] for record in records) == {
        6: 4,
        8: 17,
        10: 28,
        12: 15,
        14: 16,
        16: 29,
        18: 37,
        20: 44,
    }
    assert reasons == {
        "all_active_triads_zero": 50,
        "distinct_pair_planes_force_zero_mode": 140,
    }
    assert conflict_mode_counts == {1: 20, 3: 11, 4: 109}
    assert sum(distributions.values()) == 190
    has_interior_hole = False
    for record in records:
        support = cast(Support, record["support"])
        signed = _signed_support(support)
        absent = _actual_absent_set(signed)
        positive_absent = cast(tuple[Mode, ...], record["positive_absent_modes"])
        assert set(positive_absent) == {
            mode for mode in absent if _is_representative(mode)
        }
        has_interior_hole |= any(max(map(abs, mode)) <= 2 for mode in absent)
    assert has_interior_hole


def test_explicit_core_has_no_local_shell_thickening() -> None:
    core = _integer_core()
    active_representatives = _representatives(2)
    active = active_representatives + tuple(
        _negate(mode) for mode in active_representatives
    )
    inner = _representatives(1)
    shell = tuple(mode for mode in active_representatives if max(map(abs, mode)) == 2)
    exterior = tuple(mode for mode in _representatives(4) if max(map(abs, mode)) > 2)
    columns = tuple(
        (mode, polarization, quadrature)
        for mode in shell
        for polarization in range(POLARIZATIONS)
        for quadrature in range(2)
    )
    output_rows = tuple(
        (mode, polarization, quadrature)
        for mode in exterior
        for polarization in range(POLARIZATIONS)
        for quadrature in range(2)
    )

    stretching_times_three = (0, 0)
    for mode in inner + tuple(_negate(item) for item in inner):
        for polarization in range(POLARIZATIONS):
            term = _gaussian_multiply(
                core[mode, polarization],
                _quadratic_covector((mode, polarization), core, active),
            )
            stretching_times_three = _gaussian_add(stretching_times_three, term)
    assert stretching_times_three == (0, 21_342)

    shell_rows = tuple(
        (mode, polarization, _quadratic_covector((mode, polarization), core, active))
        for mode in shell
        for polarization in range(POLARIZATIONS)
    )
    nonzero_shell_rows = tuple(row for row in shell_rows if row[2] != (0, 0))
    assert len(shell_rows) == 98
    assert len(nonzero_shell_rows) == 84
    assert nonzero_shell_rows[0] == ((0, 0, 2), 0, (1912, -184))

    matrix: list[list[int]] = []
    payload = bytearray()
    maximum_entry = 0
    for output_mode, output_polarization, output_quadrature in output_rows:
        row: list[int] = []
        for shell_mode, shell_polarization, shell_quadrature in columns:
            value = _local_linear_entry(
                (output_mode, output_polarization),
                shell_mode,
                shell_polarization,
                shell_quadrature,
                core,
            )[output_quadrature]
            row.append(value)
            payload.extend(struct.pack("<q", value))
            maximum_entry = max(maximum_entry, abs(value))
        matrix.append(row)

    assert len(matrix) == 1208
    assert len(matrix[0]) == 196
    assert maximum_entry == 78_400
    assert hashlib.sha256(payload).hexdigest() == LOCAL_MATRIX_DIGEST
    assert len(PIVOT_ROWS) == 196
    minor = [matrix[row] for row in PIVOT_ROWS]
    assert _determinant_modulo(minor, CERTIFICATE_PRIME) == 614_650_793


def test_proof_states_dependencies_branch_logic_and_strict_scope() -> None:
    proof = PROOF_PATH.read_text()
    normalized_proof = " ".join(proof.split())
    dependency = PROOF_PATH.with_name("bandwidth-one-outer-system-reduction.md")

    assert "A(K)=(-(K+K)) minus (K union {0})" in proof
    assert "includes holes inside `B_2`" in proof
    assert "separately sealed global bandwidth-one" in proof
    assert "not discharged by the four-representative result" in proof
    assert "If a coefficient takes a zero branch" in proof
    assert "at most four representatives" in proof
    assert "finite-dimensional" in proof
    assert "at least six positive representative" in proof
    assert "does not solve the Clay Millennium problem" in normalized_proof
    assert "breakthrough-8-bandwidth-one-no-go" in proof
    assert "58777862b1ef97e1ee468b338111e9ce59530bd6" in proof
    assert hashlib.sha256(dependency.read_bytes()).hexdigest() == (
        "4d7d9fc734ff30ef42dd12da12bc61d728b9d6a577a958fd3de19f05b071a030"
    )
