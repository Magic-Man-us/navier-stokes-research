from __future__ import annotations

import hashlib
import itertools
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import cast

import test_arbitrary_bandwidth_six_support_obstruction as six

type AffineMode = tuple[tuple[int, int, int], int]
type Edge = tuple[str, str, RationalVector, RationalVector, RationalVector]
type ManifestRecord = tuple[
    RationalVector,
    tuple[int, int, int, int],
    int,
]
type Polynomial = tuple[Fraction, ...]
type PolynomialMatrix = tuple[PolynomialVector, PolynomialVector, PolynomialVector]
type PolynomialModeVector = tuple[PolynomialVector, PolynomialVector]
type PolynomialVector = tuple[Polynomial, Polynomial, Polynomial]
type RationalRow = tuple[Fraction, ...]
type RationalVector = tuple[Fraction, Fraction, Fraction]

ZERO_VECTOR: RationalVector = (Fraction(0), Fraction(0), Fraction(0))
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "arbitrary-bandwidth-seven-disjoint-matching-obstruction.md"
)
ARRANGEMENT_DIGEST = "ecada5da8e005f8473761cb80365b955f9aefa6015594bdecb4204c1339078c2"
VALID_POINT_DIGEST = "e0a073ec7c6eafe1acbb7c999b2e4f0a9ec9d821b3c8e9fbb67c26f8be95b069"
MANIFEST_DIGEST = "d390e56db32ed424c3af2bc00039129c84327c2c61649e47e77d9e64d77859ec"
OPEN_ROW_DIGEST = "29333244f7021c326f08ada5f74b9c825f24a967978edc144ce572cc135e9990"
BRUTE_MASK_DIGEST = "e8c4ecbb744c50844fe1ba54b3efdc2805d00d9989d86d65c120d40b11320478"


def _add(left: RationalVector, right: RationalVector) -> RationalVector:
    return cast(RationalVector, tuple(left[index] + right[index] for index in range(3)))


def _negate(vector: RationalVector) -> RationalVector:
    return cast(RationalVector, tuple(-entry for entry in vector))


def _support(alpha: Fraction, beta: Fraction, gamma: Fraction) -> dict[str, RationalVector]:
    return {
        "p": (Fraction(0), Fraction(1), Fraction(0)),
        "q": (Fraction(0), Fraction(0), Fraction(1)),
        "r": (Fraction(0), Fraction(-1), Fraction(-1)),
        "a": (Fraction(1), Fraction(0), Fraction(0)),
        "b": (Fraction(-1), Fraction(1), Fraction(-1)),
        "c": (alpha, beta, gamma),
        "d": (-alpha, Fraction(2) - beta, Fraction(1) - gamma),
    }


def _valid_support(named: dict[str, RationalVector]) -> bool:
    values = tuple(named.values())
    return all(vector != ZERO_VECTOR for vector in values) and len(
        {six._canonical(vector) for vector in values}
    ) == len(values)


def _affine_add(left: AffineMode, right: AffineMode) -> AffineMode:
    return (
        cast(tuple[int, int, int], tuple(left[0][index] + right[0][index] for index in range(3))),
        left[1] + right[1],
    )


def _affine_negate(mode: AffineMode) -> AffineMode:
    return cast(tuple[int, int, int], tuple(-entry for entry in mode[0])), -mode[1]


def _special_points() -> set[RationalVector]:
    positive: dict[str, AffineMode] = {
        "p": ((0, 1, 0), 0),
        "q": ((0, 0, 1), 0),
        "r": ((0, -1, -1), 0),
        "a": ((1, 0, 0), 0),
        "b": ((-1, 1, -1), 0),
        "c": ((0, 0, 0), 1),
        "d": ((0, 2, 1), -1),
    }
    signed = tuple(mode for value in positive.values() for mode in (value, _affine_negate(value)))
    pair_sums = tuple(
        _affine_add(left, right)
        for left, right in itertools.combinations_with_replacement(signed, 2)
    )
    objects = (*pair_sums, *signed, (((0, 0, 0), 0)))
    result: set[RationalVector] = set()
    for left, right in itertools.combinations(objects, 2):
        base_difference = tuple(left[0][index] - right[0][index] for index in range(3))
        coefficient_difference = left[1] - right[1]
        if coefficient_difference:
            result.add(
                cast(
                    RationalVector,
                    tuple(Fraction(-entry, coefficient_difference) for entry in base_difference),
                )
            )
    return result


def _maximal_compatible(edges: tuple[Edge, ...]) -> tuple[int, ...]:
    edge_count = len(edges)
    conflict_masks = [0] * edge_count
    for left, right in itertools.combinations(range(edge_count), 2):
        if six._edges_conflict(edges[left], edges[right]):
            conflict_masks[left] |= 1 << right
            conflict_masks[right] |= 1 << left
    full_mask = (1 << edge_count) - 1
    result: list[int] = []

    def visit(chosen: int, candidates: int, excluded: int) -> None:
        if not candidates and not excluded:
            result.append(chosen)
            return
        union = candidates | excluded
        pivot = (union & -union).bit_length() - 1 if union else -1
        choices = candidates & (conflict_masks[pivot] | (1 << pivot)) if pivot >= 0 else candidates
        while choices:
            bit = choices & -choices
            vertex = bit.bit_length() - 1
            compatible = full_mask & ~conflict_masks[vertex] & ~bit
            visit(chosen | bit, candidates & compatible, excluded & compatible)
            candidates &= ~bit
            excluded |= bit
            choices &= ~bit

    visit(0, full_mask, 0)
    return tuple(sorted(result))


def _brute_maximal_compatible(edges: tuple[Edge, ...]) -> tuple[int, ...]:
    edge_count = len(edges)
    conflict_masks = [0] * edge_count
    for left, right in itertools.combinations(range(edge_count), 2):
        if six._edges_conflict(edges[left], edges[right]):
            conflict_masks[left] |= 1 << right
            conflict_masks[right] |= 1 << left
    result: list[int] = []
    for mask in range(1 << edge_count):
        if any(mask >> index & 1 and conflict_masks[index] & mask for index in range(edge_count)):
            continue
        if all(mask >> index & 1 or conflict_masks[index] & mask for index in range(edge_count)):
            result.append(mask)
    return tuple(result)


def _classify(
    point: RationalVector,
) -> tuple[ManifestRecord, tuple[tuple[RationalRow, ...], ...]]:
    edges = six._unique_edges(_support(*point))
    maximal = _maximal_compatible(edges)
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
    record: ManifestRecord = (
        point,
        (len(edges), len(maximal), len(spaces), psd_count),
        len(open_spaces),
    )
    return record, tuple(sorted(open_spaces))


def _fraction_data(value: object) -> object:
    if isinstance(value, Fraction):
        return value.numerator, value.denominator
    if isinstance(value, (list, tuple)):
        return tuple(_fraction_data(entry) for entry in value)
    return value


def _digest(value: object) -> str:
    payload = json.dumps(_fraction_data(value), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def _polynomial(*coefficients: int | Fraction) -> Polynomial:
    result = list(map(Fraction, coefficients))
    while result and not result[-1]:
        result.pop()
    return tuple(result)


def _polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    return _polynomial(
        *(
            (left[index] if index < len(left) else 0) + (right[index] if index < len(right) else 0)
            for index in range(max(len(left), len(right)))
        )
    )


def _polynomial_negate(value: Polynomial) -> Polynomial:
    return tuple(-entry for entry in value)


def _polynomial_subtract(left: Polynomial, right: Polynomial) -> Polynomial:
    return _polynomial_add(left, _polynomial_negate(right))


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    if not left or not right:
        return ()
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for left_index, left_entry in enumerate(left):
        for right_index, right_entry in enumerate(right):
            result[left_index + right_index] += left_entry * right_entry
    return _polynomial(*result)


def _polynomial_scale(factor: int | Fraction, value: Polynomial) -> Polynomial:
    return _polynomial_multiply(_polynomial(factor), value)


def _polynomial_products(*factors: Polynomial) -> Polynomial:
    result = _polynomial(1)
    for factor in factors:
        result = _polynomial_multiply(result, factor)
    return result


def _polynomial_covector(
    common_factor: Polynomial,
    first: Polynomial,
    second: Polynomial,
) -> tuple[Polynomial, Polynomial]:
    return (
        _polynomial_multiply(common_factor, first),
        _polynomial_multiply(common_factor, second),
    )


def _polynomial_determinant(
    first: tuple[Polynomial, Polynomial],
    second: tuple[Polynomial, Polynomial],
) -> Polynomial:
    return _polynomial_subtract(
        _polynomial_multiply(first[0], second[1]),
        _polynomial_multiply(first[1], second[0]),
    )


def _polynomial_vector(vector: RationalVector) -> PolynomialVector:
    return cast(PolynomialVector, tuple(_polynomial(entry) for entry in vector))


def _polynomial_vector_add(left: PolynomialVector, right: PolynomialVector) -> PolynomialVector:
    return cast(
        PolynomialVector,
        tuple(_polynomial_add(a, b) for a, b in zip(left, right, strict=True)),
    )


def _polynomial_vector_negate(vector: PolynomialVector) -> PolynomialVector:
    return cast(PolynomialVector, tuple(_polynomial_negate(entry) for entry in vector))


def _polynomial_vector_scale(factor: Polynomial, vector: PolynomialVector) -> PolynomialVector:
    return cast(
        PolynomialVector,
        tuple(_polynomial_multiply(factor, entry) for entry in vector),
    )


def _polynomial_dot(
    left: PolynomialVector,
    right: PolynomialVector,
    gram: PolynomialMatrix,
) -> Polynomial:
    result: Polynomial = ()
    for row in range(3):
        for column in range(3):
            result = _polynomial_add(
                result,
                _polynomial_multiply(
                    _polynomial_multiply(left[row], gram[row][column]),
                    right[column],
                ),
            )
    return result


def _polynomial_projection(
    mode: PolynomialVector,
    reference: PolynomialVector,
    gram: PolynomialMatrix,
) -> PolynomialVector:
    return _polynomial_vector_add(
        _polynomial_vector_scale(_polynomial_dot(mode, mode, gram), reference),
        _polynomial_vector_scale(
            _polynomial_negate(_polynomial_dot(mode, reference, gram)),
            mode,
        ),
    )


def _tensor_trilinear(
    triple: tuple[PolynomialModeVector, PolynomialModeVector, PolynomialModeVector],
    gram: PolynomialMatrix,
) -> Polynomial:
    mode_sum = _polynomial_vector_add(
        _polynomial_vector_add(triple[0][0], triple[1][0]),
        triple[2][0],
    )
    assert mode_sum == ((), (), ())
    first_mode, first_vector = triple[0]
    _, second_vector = triple[1]
    third_mode, third_vector = triple[2]
    return _polynomial_multiply(
        _polynomial_dot(first_mode, first_mode, gram),
        _polynomial_subtract(
            _polynomial_multiply(
                _polynomial_dot(first_vector, third_mode, gram),
                _polynomial_dot(second_vector, third_vector, gram),
            ),
            _polynomial_multiply(
                _polynomial_dot(first_vector, third_vector, gram),
                _polynomial_dot(second_vector, third_mode, gram),
            ),
        ),
    )


def _tensor_grouped(
    triple: tuple[PolynomialModeVector, PolynomialModeVector, PolynomialModeVector],
    gram: PolynomialMatrix,
) -> Polynomial:
    result: Polynomial = ()
    for permutation in itertools.permutations(triple):
        result = _polynomial_add(
            result,
            _tensor_trilinear(
                cast(
                    tuple[PolynomialModeVector, PolynomialModeVector, PolynomialModeVector],
                    permutation,
                ),
                gram,
            ),
        )
    return result


def _open_gram(beta: int) -> PolynomialMatrix:
    t = _polynomial(0, 1)
    a_q = _polynomial(Fraction(beta - 2, 2), Fraction(-1, 2))
    return (
        (t, _polynomial(Fraction(beta, 2)), a_q),
        (_polynomial(Fraction(beta, 2)), _polynomial(1), _polynomial(Fraction(-1, 2))),
        (a_q, _polynomial(Fraction(-1, 2)), t),
    )


def _open_leaf_tensor_covectors(beta: int) -> tuple[tuple[Polynomial, Polynomial], ...]:
    named = {
        name: _polynomial_vector(vector)
        for name, vector in _support(Fraction(-1), Fraction(beta), Fraction(0)).items()
    }
    gram = _open_gram(beta)
    target_basis = (
        _polynomial_projection(named["r"], named["a"], gram),
        _polynomial_projection(named["r"], named["p"], gram),
    )
    forced_d = _polynomial_projection(named["d"], named["p"], gram)
    forced_b = _polynomial_projection(named["b"], named["p"], gram)
    d_output = _polynomial_vector_add(named["d"], _polynomial_vector_negate(named["r"]))
    b_output = _polynomial_vector_negate(_polynomial_vector_add(named["r"], named["b"]))
    d_variation = _polynomial_projection(d_output, named["p"], gram)
    b_variation = _polynomial_projection(b_output, named["a"], gram)
    d_covector = tuple(
        _tensor_grouped(
            (
                (d_output, d_variation),
                (named["r"], target_vector),
                (_polynomial_vector_negate(named["d"]), forced_d),
            ),
            gram,
        )
        for target_vector in target_basis
    )
    b_covector = tuple(
        _tensor_grouped(
            (
                (b_output, b_variation),
                (named["r"], target_vector),
                (named["b"], forced_b),
            ),
            gram,
        )
        for target_vector in target_basis
    )
    return cast(tuple[tuple[Polynomial, Polynomial], ...], (d_covector, b_covector))


def _polynomial_product(*factors: tuple[int, ...]) -> tuple[int, ...]:
    result: tuple[int, ...] = (1,)
    for factor in factors:
        product = [0] * (len(result) + len(factor) - 1)
        for left_index, left in enumerate(result):
            for right_index, right in enumerate(factor):
                product[left_index + right_index] += left * right
        result = tuple(product)
    return result


def _evaluate(coefficients: tuple[int, ...], value: Fraction) -> Fraction:
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * value + coefficient
    return result


def test_disjoint_matching_normal_form_is_closed_exactly() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    for required in (
        "t=0 disjoint matching",
        "a+b=p-q",
        "c+d=p-r",
        "331",
        "226",
        "11,590",
        "d390e56db32ed424c3af2bc00039129c84327c2c61649e47e77d9e64d77859ec",
        "SS/OS+spare",
        "star/path",
        "t=1/2",
        "t=3",
        "does not prove the arbitrary-seven theorem",
    ):
        assert required in proof

    generic = _support(Fraction(3, 5), Fraction(7, 5), Fraction(11, 7))
    assert _add(generic["a"], generic["b"]) == _add(generic["p"], _negate(generic["q"]))
    assert _add(generic["c"], generic["d"]) == _add(generic["p"], _negate(generic["r"]))
    assert six._determinant(generic["a"], generic["p"], generic["q"]) != 0

    special_points = _special_points()
    valid_points = tuple(
        sorted(point for point in special_points if point[0] and _valid_support(_support(*point)))
    )
    assert len(special_points) == 331
    assert len(valid_points) == 226
    assert _digest(tuple(sorted(special_points))) == ARRANGEMENT_DIGEST
    assert _digest(valid_points) == VALID_POINT_DIGEST
    assert Counter(point[0] for point in valid_points) == {
        Fraction(-3): 8,
        Fraction(-2): 28,
        Fraction(-1): 41,
        Fraction(-1, 2): 28,
        Fraction(-1, 3): 8,
        Fraction(1, 3): 8,
        Fraction(1, 2): 28,
        Fraction(1): 41,
        Fraction(2): 28,
        Fraction(3): 8,
    }

    manifest: list[ManifestRecord] = []
    open_rows: dict[RationalVector, tuple[tuple[RationalRow, ...], ...]] = {}
    for point in valid_points:
        record, rows = _classify(point)
        manifest.append(record)
        if rows:
            open_rows[point] = rows
    assert _digest(tuple(manifest)) == MANIFEST_DIGEST
    assert sum(record[1][1] for record in manifest) == 11_590
    assert sum(record[1][2] for record in manifest) == 878
    assert sum(record[1][3] for record in manifest) == 864
    assert sum(record[2] for record in manifest) == 14

    canonical_betas = tuple(
        value if isinstance(value, Fraction) else Fraction(value)
        for value in (-2, -1, 1, Fraction(3, 2), 2, 4, 5)
    )
    canonical_points = tuple((Fraction(-1), beta, Fraction(0)) for beta in canonical_betas)
    swapped_points = tuple(
        (Fraction(1), Fraction(2) - beta, Fraction(1)) for beta in canonical_betas
    )
    assert set(open_rows) == {*canonical_points, *swapped_points}
    canonical_rows = tuple((point[1], open_rows[point][0]) for point in canonical_points)
    assert _digest(canonical_rows) == OPEN_ROW_DIGEST
    assert all(len(open_rows[point]) == 1 for point in open_rows)
    assert tuple(Fraction(3) - beta for beta in canonical_betas) == (
        Fraction(5),
        Fraction(4),
        Fraction(2),
        Fraction(3, 2),
        Fraction(1),
        Fraction(-1),
        Fraction(-2),
    )

    beta_three_halves_rows = open_rows[(Fraction(-1), Fraction(3, 2), Fraction(0))][0]
    all_shell_gram = cast(
        RationalRow,
        tuple(
            value if isinstance(value, Fraction) else Fraction(value)
            for value in (1, 1, 1, Fraction(3, 2), Fraction(-3, 2), -1)
        ),
    )
    assert six._annihilates(beta_three_halves_rows, all_shell_gram)
    assert six._positive_definite_gram(all_shell_gram)

    brute_edges = six._unique_edges(_support(Fraction(-1), Fraction(1), Fraction(0)))
    maximal = _maximal_compatible(brute_edges)
    brute = _brute_maximal_compatible(brute_edges)
    assert len(brute_edges) == 15
    assert len(maximal) == 33
    assert maximal == brute
    assert _digest(maximal) == BRUTE_MASK_DIGEST

    tensor_determinants = {
        Fraction(-2): _polynomial_product(
            (0, 0, 1),
            (-3, 2),
            (-4, 1),
            (-6, 1),
            (64, 80, 9, -10, 1),
        ),
        Fraction(-1): _polynomial_product(
            (0, 0, 1),
            (1, 2, 1),
            (-1, 1),
            (-3, 1),
            (-64, 48, -12, 1),
        ),
        Fraction(1): _polynomial_product((0, 0, 0, 0, 0, 1), (1, -4, 6, -4, 1)),
    }
    fixture_ratios = {
        Fraction(-2): Fraction(37),
        Fraction(-1): Fraction(13, 2),
        Fraction(1): Fraction(27, 2),
    }
    assert all(
        _evaluate(tensor_determinants[beta], ratio) for beta, ratio in fixture_ratios.items()
    )
    assert _polynomial_product((-8, -5, 1), (-8, -5, 1)) == (64, 80, 9, -10, 1)
    assert _polynomial_product((-4, 1), (-4, 1), (-4, 1)) == (-64, 48, -12, 1)
    assert _polynomial_product((-1, 1), (-1, 1), (-1, 1), (-1, 1)) == (
        1,
        -4,
        6,
        -4,
        1,
    )

    lambda_cubics = (
        (-3, 2, -6, 1),
        (-1, 6, -2, 3),
    )
    assert _evaluate(lambda_cubics[0], Fraction(2)) < 0
    assert _evaluate(lambda_cubics[0], Fraction(6)) > 0
    assert _evaluate(lambda_cubics[1], Fraction(0)) < 0
    assert _evaluate(lambda_cubics[1], Fraction(1, 2)) > 0


def test_open_leaf_tensor_covectors_are_derived_from_actual_absent_rows() -> None:
    t = _polynomial(0, 1)
    t_minus_one = _polynomial(-1, 1)
    quadratic = _polynomial(-8, -5, 1)
    expected_covectors = {
        -2: (
            _polynomial_covector(
                _polynomial_scale(
                    Fraction(9, 4),
                    _polynomial_products(t, _polynomial(-3, 2), quadratic),
                ),
                _polynomial(-7, 1),
                _polynomial(2),
            ),
            _polynomial_covector(
                _polynomial_scale(
                    3,
                    _polynomial_products(t, _polynomial(-4, 1), quadratic),
                ),
                _polynomial(-16, 3),
                _polynomial(-4),
            ),
        ),
        -1: (
            _polynomial_covector(
                _polynomial_scale(
                    Fraction(3, 2),
                    _polynomial_products(
                        t,
                        _polynomial(1, 1),
                        t_minus_one,
                        _polynomial(-4, 1),
                    ),
                ),
                _polynomial(-12, 3),
                _polynomial(5),
            ),
            _polynomial_covector(
                _polynomial_scale(
                    9,
                    _polynomial_products(
                        t,
                        _polynomial(1, 1),
                        _polynomial(-3, 1),
                        _polynomial(-4, 1),
                    ),
                ),
                _polynomial(-4, 1),
                _polynomial(-1),
            ),
        ),
        1: (
            _polynomial_covector(
                _polynomial_scale(
                    Fraction(9, 2),
                    _polynomial_products(t, t, t, t_minus_one),
                ),
                t,
                _polynomial(1),
            ),
            _polynomial_covector(
                _polynomial_scale(
                    3,
                    _polynomial_products(t, t, t_minus_one, t_minus_one),
                ),
                _polynomial(-4, 3),
                _polynomial(-1),
            ),
        ),
    }
    determinant_factors = {
        -2: _polynomial_products(
            t,
            t,
            _polynomial(-3, 2),
            _polynomial(-4, 1),
            _polynomial(-6, 1),
            quadratic,
            quadratic,
        ),
        -1: _polynomial_products(
            t,
            t,
            _polynomial(1, 1),
            _polynomial(1, 1),
            t_minus_one,
            _polynomial(-3, 1),
            _polynomial(-4, 1),
            _polynomial(-4, 1),
            _polynomial(-4, 1),
        ),
        1: _polynomial_products(t, t, t, t, t, t_minus_one, t_minus_one, t_minus_one, t_minus_one),
    }
    determinant_constants = {
        -2: Fraction(-135, 2),
        -1: Fraction(-108),
        1: Fraction(-54),
    }

    for beta in (-2, -1, 1):
        named = _support(Fraction(-1), Fraction(beta), Fraction(0))
        assert _valid_support(named)
        signed = tuple(
            sorted(vector for mode in named.values() for vector in (mode, _negate(mode)))
        )
        fibers: dict[RationalVector, list[tuple[RationalVector, RationalVector]]] = {}
        for left, right in itertools.combinations_with_replacement(signed, 2):
            pair = (left, right) if left <= right else (right, left)
            fibers.setdefault(_add(left, right), []).append(pair)

        p, r, a, b, d = (named[name] for name in ("p", "r", "a", "b", "d"))
        assert _add(b, d) == cast(
            RationalVector,
            tuple(Fraction(3 - beta) * entry for entry in p),
        )
        selected_pairs = (
            (r, _negate(d)),
            (r, b),
            (p, b),
            (p, d),
        )
        for left, right in selected_pairs:
            pair_sum = _add(left, right)
            ordered_pair = (left, right) if left <= right else (right, left)
            assert pair_sum != ZERO_VECTOR
            assert pair_sum not in signed
            assert fibers[pair_sum] == [ordered_pair]

        gram = _open_gram(beta)
        polynomial_named = {name: _polynomial_vector(mode) for name, mode in named.items()}
        assert _polynomial_dot(polynomial_named["p"], polynomial_named["p"], gram) == _polynomial(1)
        for name in ("a", "b", "c", "d", "q", "r"):
            assert _polynomial_dot(polynomial_named[name], polynomial_named[name], gram) == t
        output_shell = _polynomial(4 - beta, 1)
        assert (
            _polynomial_dot(
                _polynomial_vector_add(polynomial_named["p"], polynomial_named["b"]),
                _polynomial_vector_add(polynomial_named["p"], polynomial_named["b"]),
                gram,
            )
            == output_shell
        )
        assert (
            _polynomial_dot(
                _polynomial_vector_add(polynomial_named["p"], polynomial_named["d"]),
                _polynomial_vector_add(polynomial_named["p"], polynomial_named["d"]),
                gram,
            )
            == output_shell
        )

        forced_b = _polynomial_projection(polynomial_named["b"], polynomial_named["p"], gram)
        forced_d = _polynomial_projection(polynomial_named["d"], polynomial_named["p"], gram)
        target_basis = (
            _polynomial_projection(polynomial_named["r"], polynomial_named["a"], gram),
            _polynomial_projection(polynomial_named["r"], polynomial_named["p"], gram),
        )
        assert _polynomial_dot(polynomial_named["b"], forced_b, gram) == ()
        assert _polynomial_dot(polynomial_named["d"], forced_d, gram) == ()
        assert all(
            _polynomial_dot(polynomial_named["r"], vector, gram) == () for vector in target_basis
        )
        assert six._determinant(r, a, p)

        actual_covectors = _open_leaf_tensor_covectors(beta)
        assert actual_covectors == expected_covectors[beta]
        assert _polynomial_determinant(*actual_covectors) == _polynomial_scale(
            determinant_constants[beta],
            determinant_factors[beta],
        )

    assert _evaluate(tuple(int(entry) for entry in quadratic), Fraction(6)) < 0
    assert _evaluate(tuple(int(entry) for entry in quadratic), Fraction(13, 2)) > 0
    assert max((Fraction(0), Fraction(3, 2), Fraction(4), Fraction(6))) == Fraction(6)
    assert max((Fraction(-1), Fraction(0), Fraction(1), Fraction(3), Fraction(4))) == Fraction(4)
    assert max((Fraction(0), Fraction(1))) == Fraction(1)
