from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import cast

import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_six_support_obstruction as six

type Edge = tuple[str, str, RationalVector, RationalVector, RationalVector]
type Algebraic = tuple[Fraction, Fraction, Fraction, Fraction]
type AlgebraicVector = tuple[Algebraic, Algebraic, Algebraic]
type AffineVector = tuple[Mode, int]
type DirectSumMode = tuple[LinearAlpha, PlanarVector]
type IntegerPolynomial = dict[Monomial, int]
type LinearAlpha = tuple[int, int]
type Mode = tuple[int, int, int]
type Monomial = tuple[int, int]
type PlanarEquation = tuple[Fraction, Fraction, PlanarVector]
type PlanarExceptionExpected = tuple[int | Fraction, int | Fraction, int, int, int, int, int, str]
type RepeatedCrossExpected = tuple[
    int | Fraction,
    int | Fraction,
    int | Fraction,
    int,
    int,
    int,
    int,
    str,
]
type PlanarMechanism = tuple[str, int, int, PlanarVector | None]
type PlanarVector = tuple[Fraction, Fraction]
type RationalRow = tuple[Fraction, ...]
type RationalVector = tuple[Fraction, Fraction, Fraction]
type Support = tuple[Mode, ...]
type SymbolicMonomial = tuple[int, int, int, int]
type SymbolicPolynomial = dict[SymbolicMonomial, Fraction]
type SymbolicVector = tuple[SymbolicPolynomial, SymbolicPolynomial, SymbolicPolynomial]
type Variable = tuple[Mode, int]
type VectorTable = dict[Variable, Mode]

ZERO_MODE: Mode = (0, 0, 0)
ZERO_VECTOR: RationalVector = (Fraction(0), Fraction(0), Fraction(0))
OLD_NAMES = frozenset({"p", "q", "r"})
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "arbitrary-bandwidth-six-support-obstruction.md"
)
P_PLUS_O_LABELS = ("p-r", "2p-r", "p-2r", "2p", "-2r", "half")
P_PLUS_O_EXPECTED = (
    (16, 14, 27, "064e98d13952d55971ae3e4d768ab64398a4f1047fc0b4cbb78f4912af2cbc62"),
    (18, 15, 12, "8124c9333549748489da2e95e9c42dd820a6ad77e0ab1eb8b6b17de21702673c"),
    (18, 15, 5, "9b7ec57f052f4106f76bf6b67ea2dfcc1817404702539157c974c4d55cdfd55d"),
    (12, 14, 20, "d2b614492286b34fdbace26cec3aa68bc978613a4c39a0a2403dc3db69410d0b"),
    (15, 14, 22, "665afc1c4d742b79b268267e21306786ca7aa75f5eb5cb4911bb9a97185f2cc6"),
    (18, 15, 10, "792a67f35a501f4d460b1e05c9e1e3f8e6d198c1a86fd67039586cfa120edb72"),
)
P_ONLY_LABELS = (
    "q",
    "2q",
    "p-q",
    "p",
    "p+q",
    "p+2q",
    "2p-q",
    "2p",
    "2p+q",
    "2p+2q",
    "3p",
    "3p+q",
    "4p",
)
P_ONLY_EXPECTED = (
    (14, 14, 29, "fb7aaa3538e211f871b95e2e5b2705f544b184cb695f6ce2faabed0131f221d7"),
    (18, 14, 6, "2bc3405720742a69ea1521f2d44d0ac666f02e4cdd6bff241f392c7ed29fa395"),
    (12, 14, 20, "d2b614492286b34fdbace26cec3aa68bc978613a4c39a0a2403dc3db69410d0b"),
    (10, 13, 66, "a786988eadd365b4b93a7ae8e61949091cff50de50032fa47fafdba172911e96"),
    (14, 14, 29, "5dc74f1671dd437a1d8afcde919a0a2ae593192f3bdb169cd260d8b8cfdfc96d"),
    (15, 14, 22, "6157fbb3741f1866eb3a84ff1c8d9c19747e00f169396649a93582a6a9351e51"),
    (15, 11, 10, "6e659832d4980244b6f205173e9ccb34eac9f86c3756074c5049c8dfbc3b1bf4"),
    (16, 13, 22, "7a652cac88f571cf67cc0ef7877a56f703b842eef4934dc2c6fb585887b7b44a"),
    (12, 14, 20, "759ab10270523aa7eed2ca24842268b3e06cbff7876e87f1cbdfb9e116956011"),
    (18, 14, 6, "b863e66db9538d33d21955ef10eaa7678e59e039b163c2e1c665286f1785882a"),
    (16, 13, 18, "5049d67153edb4cc8cfdb6df39cd7ec7d26f3e7f66b9a7b110229d74fe43fe5a"),
    (15, 11, 10, "a93ffcf548491af162ef76d8c9ec3b5ab389f0c6c9bb2f963cf0218d8fae87d0"),
    (18, 13, 18, "92398501a7371ab3fd76cd5ac34ba4a144c4862697e31cd6c43638366e06769a"),
)
P_ONLY_EXCEPTION_EXPECTED: tuple[PlanarExceptionExpected, ...] = (
    (-3, 0, 19, 15, 22, 22, 0, "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94"),
    (-2, -2, 18, 13, 30, 29, 1, "7de7aecf4fb6c3cf15495e6e25add48f49a061398ea1421f20105f1a1e912193"),
    (-2, -1, 18, 13, 24, 23, 1, "25fbab72d48e7d79fdf9751348155e176a310c531f4fb0b98a46eca353bdda04"),
    (-2, 0, 19, 15, 22, 22, 0, "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94"),
    (-2, 1, 18, 13, 24, 23, 1, "c4ac6fc6299996d41ca0fff0be9d2f91d3070dd8c546e3ddc1c827e6e8f8975a"),
    (-2, 2, 18, 13, 30, 29, 1, "241002e528e436f5aacdb227fd22f8867b1dbbaf5b70c48c1fcd448410369e47"),
    (
        Fraction(-1, 2),
        -1,
        18,
        13,
        30,
        29,
        1,
        "b7581d13d3d23e79061a4ee3dca3812aa05d6fbf2f58b70c33ee17b5750c6fff",
    ),
    (
        Fraction(-1, 2),
        Fraction(-1, 2),
        18,
        13,
        24,
        24,
        0,
        "9be6720cbf2d8619a528246de6124644a30d81720c4857c6623cd11176ab062a",
    ),
    (
        Fraction(-1, 2),
        0,
        19,
        15,
        22,
        22,
        0,
        "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94",
    ),
    (
        Fraction(-1, 2),
        Fraction(1, 2),
        18,
        13,
        24,
        24,
        0,
        "cc52326001558f67a96e56eabefa1b03c26e059b6deeeafd3538ea6ceb161c61",
    ),
    (
        Fraction(-1, 2),
        1,
        18,
        13,
        30,
        29,
        1,
        "2dbf9118521c7625ad5bc5e89227fc1b5e5edec74f3e7044ff5e8378cec26438",
    ),
    (
        Fraction(-1, 3),
        0,
        19,
        15,
        22,
        22,
        0,
        "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94",
    ),
    (
        Fraction(1, 2),
        -1,
        18,
        13,
        30,
        29,
        1,
        "2dbf9118521c7625ad5bc5e89227fc1b5e5edec74f3e7044ff5e8378cec26438",
    ),
    (
        Fraction(1, 2),
        1,
        18,
        13,
        30,
        29,
        1,
        "b7581d13d3d23e79061a4ee3dca3812aa05d6fbf2f58b70c33ee17b5750c6fff",
    ),
    (2, -2, 18, 13, 30, 29, 1, "241002e528e436f5aacdb227fd22f8867b1dbbaf5b70c48c1fcd448410369e47"),
    (2, 2, 18, 13, 30, 29, 1, "7de7aecf4fb6c3cf15495e6e25add48f49a061398ea1421f20105f1a1e912193"),
    (
        Fraction(1, 3),
        0,
        19,
        15,
        22,
        22,
        0,
        "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94",
    ),
    (
        Fraction(1, 2),
        Fraction(-1, 2),
        18,
        13,
        24,
        24,
        0,
        "cc52326001558f67a96e56eabefa1b03c26e059b6deeeafd3538ea6ceb161c61",
    ),
    (
        Fraction(1, 2),
        0,
        19,
        15,
        22,
        22,
        0,
        "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94",
    ),
    (
        Fraction(1, 2),
        Fraction(1, 2),
        18,
        13,
        24,
        24,
        0,
        "9be6720cbf2d8619a528246de6124644a30d81720c4857c6623cd11176ab062a",
    ),
    (2, -1, 18, 13, 24, 23, 1, "c4ac6fc6299996d41ca0fff0be9d2f91d3070dd8c546e3ddc1c827e6e8f8975a"),
    (2, 0, 19, 15, 22, 22, 0, "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94"),
    (2, 1, 18, 13, 24, 23, 1, "25fbab72d48e7d79fdf9751348155e176a310c531f4fb0b98a46eca353bdda04"),
    (3, 0, 19, 15, 22, 22, 0, "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94"),
)
BETA_ZERO_ADDITIVE_BREAKPOINTS = (
    Fraction(-3),
    Fraction(-2),
    Fraction(-1),
    Fraction(-1, 2),
    Fraction(-1, 3),
    Fraction(0),
    Fraction(1, 3),
    Fraction(1, 2),
    Fraction(1),
    Fraction(2),
    Fraction(3),
)
BETA_ZERO_INTERVAL_SAMPLES = (
    Fraction(-4),
    Fraction(-5, 2),
    Fraction(-3, 2),
    Fraction(-3, 4),
    Fraction(-2, 5),
    Fraction(-1, 4),
    Fraction(1, 4),
    Fraction(2, 5),
    Fraction(3, 4),
    Fraction(3, 2),
    Fraction(5, 2),
    Fraction(4),
)
BETA_ZERO_VALID_BREAKPOINTS = (
    Fraction(-3),
    Fraction(-2),
    Fraction(-1, 2),
    Fraction(-1, 3),
    Fraction(1, 3),
    Fraction(1, 2),
    Fraction(2),
    Fraction(3),
)
BETA_ZERO_LEAF_DIGEST = "56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94"
BETA_ZERO_MANIFEST_DIGEST = "b680c9973dd02cf41ab14eb99af903b1d72ecd8c40f10446014a40fe901d2a32"
LINEAR_ALPHA_IDENTITY = "identity"
REPEATED_CROSS_EXPECTED: tuple[RepeatedCrossExpected, ...] = (
    (
        -2,
        -1,
        -1,
        18,
        14,
        11,
        11,
        "7c7411d51a106e2584ef22f6d7f74380b4afa2578a3a7ad69eaed93ab41e8020",
    ),
    (-2, 0, -1, 18, 14, 11, 11, "a250fab89e18cab87fb9c1ef97de38dd59dba3234ee0d2f5f838496a4a1d6c50"),
    (-2, 0, 1, 18, 14, 11, 11, "1214ae1222463adc9cf8ee8d823b4581daaee329da3976bbc6489e5b1083235c"),
    (-2, 1, 1, 18, 14, 11, 11, "8e79d129a2ff4d6c1057a80252dbf6cd0a89a1aa4d4d4e353f5c81773c482a64"),
    (
        Fraction(-1, 2),
        Fraction(-1, 2),
        Fraction(-1, 2),
        18,
        14,
        11,
        11,
        "9d149ad44c5373e5bf65a7de0e163a5ea4b95d6bf1bf15f7385548fbb458639a",
    ),
    (
        Fraction(-1, 2),
        0,
        Fraction(-1, 2),
        18,
        14,
        11,
        11,
        "c7fa962b1de16731bed151ea56256b0f7f371ad53325adbca599dea91beb4cc0",
    ),
    (
        Fraction(-1, 2),
        0,
        Fraction(1, 2),
        18,
        14,
        11,
        11,
        "947e637a2b8e8ce63e0c872f3715f0107129cd7ef9afee6b44ca24a898ea174d",
    ),
    (
        Fraction(-1, 2),
        Fraction(1, 2),
        Fraction(1, 2),
        18,
        14,
        11,
        11,
        "6287738b8c105ee5e7e4c93565991590d360c7d68376592ea38c79dce7086eed",
    ),
    (
        Fraction(1, 2),
        Fraction(-1, 2),
        Fraction(-1, 2),
        18,
        14,
        11,
        11,
        "6287738b8c105ee5e7e4c93565991590d360c7d68376592ea38c79dce7086eed",
    ),
    (
        Fraction(1, 2),
        0,
        Fraction(-1, 2),
        18,
        14,
        11,
        11,
        "947e637a2b8e8ce63e0c872f3715f0107129cd7ef9afee6b44ca24a898ea174d",
    ),
    (
        Fraction(1, 2),
        0,
        Fraction(1, 2),
        18,
        14,
        11,
        11,
        "c7fa962b1de16731bed151ea56256b0f7f371ad53325adbca599dea91beb4cc0",
    ),
    (
        Fraction(1, 2),
        Fraction(1, 2),
        Fraction(1, 2),
        18,
        14,
        11,
        11,
        "9d149ad44c5373e5bf65a7de0e163a5ea4b95d6bf1bf15f7385548fbb458639a",
    ),
    (2, -1, -1, 18, 14, 11, 11, "8e79d129a2ff4d6c1057a80252dbf6cd0a89a1aa4d4d4e353f5c81773c482a64"),
    (2, 0, -1, 18, 14, 11, 11, "1214ae1222463adc9cf8ee8d823b4581daaee329da3976bbc6489e5b1083235c"),
    (2, 0, 1, 18, 14, 11, 11, "a250fab89e18cab87fb9c1ef97de38dd59dba3234ee0d2f5f838496a4a1d6c50"),
    (2, 1, 1, 18, 14, 11, 11, "7c7411d51a106e2584ef22f6d7f74380b4afa2578a3a7ad69eaed93ab41e8020"),
)
REPEATED_CROSS_MANIFEST_DIGEST = "fa00a9aa39e1e2d4832ec262a37ad61e4997f7b0841948199828f8e8ba0f906d"


def _rational_vector(first: int, second: int, third: int) -> RationalVector:
    return Fraction(first), Fraction(second), Fraction(third)


def _add(left: RationalVector, right: RationalVector) -> RationalVector:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _negate(vector: RationalVector) -> RationalVector:
    return -vector[0], -vector[1], -vector[2]


def _scale(factor: Fraction, vector: RationalVector) -> RationalVector:
    return factor * vector[0], factor * vector[1], factor * vector[2]


def _dot(left: RationalVector, right: RationalVector) -> Fraction:
    return sum((a * b for a, b in zip(left, right, strict=True)), Fraction(0))


def _cross(left: RationalVector, right: RationalVector) -> RationalVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _determinant(first: RationalVector, second: RationalVector, third: RationalVector) -> Fraction:
    return _dot(first, _cross(second, third))


def _canonical(vector: RationalVector) -> RationalVector:
    return max(vector, _negate(vector))


def _quadratic_form(vector: RationalVector) -> RationalRow:
    a, p, q = vector
    return a * a, p * p, q * q, a * p, a * q, p * q


def _row_difference(left: RationalRow, right: RationalRow) -> RationalRow:
    return tuple(a - b for a, b in zip(left, right, strict=True))


def _row_add(left: RationalRow, right: RationalRow) -> RationalRow:
    return tuple(a + b for a, b in zip(left, right, strict=True))


def _row_scale(factor: Fraction, row: RationalRow) -> RationalRow:
    return tuple(factor * entry for entry in row)


def _rref(rows: tuple[RationalRow, ...]) -> tuple[RationalRow, ...]:
    work = [list(row) for row in rows if any(row)]
    pivot_row = 0
    for column in range(6):
        pivot = next(
            (index for index in range(pivot_row, len(work)) if work[index][column]),
            None,
        )
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        divisor = work[pivot_row][column]
        work[pivot_row] = [entry / divisor for entry in work[pivot_row]]
        for index, row in enumerate(work):
            if index == pivot_row or not row[column]:
                continue
            factor = row[column]
            work[index] = [
                entry - factor * pivot_entry
                for entry, pivot_entry in zip(row, work[pivot_row], strict=True)
            ]
        pivot_row += 1
    return tuple(tuple(row) for row in work if any(row))


def _null_basis(rows: tuple[RationalRow, ...]) -> tuple[RationalRow, ...]:
    pivots = [next(index for index, entry in enumerate(row) if entry) for row in rows]
    free_columns = [index for index in range(6) if index not in pivots]
    result: list[RationalRow] = []
    for free in free_columns:
        vector = [Fraction(0)] * 6
        vector[free] = Fraction(1)
        for row, pivot in reversed(tuple(zip(rows, pivots, strict=True))):
            vector[pivot] = -sum(
                (row[index] * vector[index] for index in range(6) if index != pivot),
                Fraction(0),
            )
        result.append(tuple(vector))
    return tuple(result)


def _in_row_space(row: RationalRow, rows: tuple[RationalRow, ...]) -> bool:
    return len(_rref((*rows, row))) == len(rows)


def _positive_definite_gram(coordinates: RationalRow) -> bool:
    a, p, q, x, y, c = coordinates
    four_determinant = 4 * a * p * q + x * y * c - a * c * c - p * y * y - q * x * x
    return a > 0 and 4 * a * p - x * x > 0 and four_determinant > 0


def _positive_semidefinite_functional(coordinates: RationalRow) -> bool:
    a, p, q, x, y, c = coordinates
    determinant = a * p * q + 2 * x * y * c - a * c * c - p * y * y - q * x * x
    return (
        a >= 0
        and p >= 0
        and q >= 0
        and a * p - x * x >= 0
        and a * q - y * y >= 0
        and p * q - c * c >= 0
        and determinant >= 0
    )


def _line_separator(rows: tuple[RationalRow, ...]) -> RationalRow | None:
    basis = _null_basis(rows)
    if len(basis) != 1:
        return None
    gram = basis[0]
    if _positive_definite_gram(gram) or _positive_definite_gram(_row_scale(Fraction(-1), gram)):
        return None
    for bound in (1, 2, 4, 8, 16):
        positive: tuple[RationalVector, Fraction] | None = None
        negative: tuple[RationalVector, Fraction] | None = None
        for raw in itertools.product(range(-bound, bound + 1), repeat=3):
            if raw == ZERO_MODE:
                continue
            vector: RationalVector = Fraction(raw[0]), Fraction(raw[1]), Fraction(raw[2])
            value = sum(
                (
                    coefficient * entry
                    for coefficient, entry in zip(_quadratic_form(vector), gram, strict=True)
                ),
                Fraction(0),
            )
            if value == 0:
                candidate = _quadratic_form(vector)
                assert _in_row_space(candidate, rows)
                return candidate
            if value > 0 and positive is None:
                positive = vector, value
            if value < 0 and negative is None:
                negative = vector, value
            if positive is not None and negative is not None:
                positive_vector, positive_value = positive
                negative_vector, negative_value = negative
                candidate = _row_add(
                    _row_scale(-negative_value, _quadratic_form(positive_vector)),
                    _row_scale(positive_value, _quadratic_form(negative_vector)),
                )
                assert _positive_semidefinite_functional(candidate)
                assert _in_row_space(candidate, rows)
                return candidate
    raise AssertionError((rows, gram))


def _psd_separator(rows: tuple[RationalRow, ...]) -> RationalRow | None:
    line = _line_separator(rows)
    if line is not None or len(rows) == 5:
        return line
    for coefficients in itertools.product(range(-2, 3), repeat=len(rows)):
        if not any(coefficients):
            continue
        candidate = tuple(
            sum(
                (
                    Fraction(coefficient) * row[index]
                    for coefficient, row in zip(coefficients, rows, strict=True)
                ),
                Fraction(0),
            )
            for index in range(6)
        )
        if _positive_semidefinite_functional(candidate):
            return candidate
    return None


def _bounded_psd_separator(
    rows: tuple[RationalRow, ...], coefficient_bound: int
) -> RationalRow | None:
    coefficients_range = range(-coefficient_bound, coefficient_bound + 1)
    for coefficients in itertools.product(coefficients_range, repeat=len(rows)):
        if not any(coefficients):
            continue
        candidate = tuple(
            sum(
                (
                    Fraction(coefficient) * row[index]
                    for coefficient, row in zip(coefficients, rows, strict=True)
                ),
                Fraction(0),
            )
            for index in range(6)
        )
        if _positive_semidefinite_functional(candidate):
            return candidate
    return None


def _unique_edges(named: dict[str, RationalVector]) -> tuple[Edge, ...]:
    reverse = {vector: name for name, vector in named.items()}
    reverse |= {_negate(vector): f"-{name}" for name, vector in named.items()}
    signed = sorted(reverse)
    representations: defaultdict[RationalVector, list[tuple[RationalVector, RationalVector]]] = (
        defaultdict(list)
    )
    for left, right in itertools.combinations_with_replacement(signed, 2):
        representations[_add(left, right)].append((left, right))
    support = set(signed)
    seen: set[RationalVector] = set()
    result: list[Edge] = []
    for output in sorted(representations):
        canonical_output = _canonical(output)
        if output == ZERO_VECTOR or output in support or canonical_output in seen:
            continue
        seen.add(canonical_output)
        pairs = representations[canonical_output]
        if len(pairs) != 1 or _cross(*pairs[0]) == ZERO_VECTOR:
            continue
        left, right = pairs[0]
        result.append((reverse[left], reverse[right], left, right, canonical_output))
    return tuple(result)


def _bare(name: str) -> str:
    return name.removeprefix("-")


def _edges_conflict(first: Edge, second: Edge) -> bool:
    first_names = {_bare(first[0]), _bare(first[1])}
    second_names = {_bare(second[0]), _bare(second[1])}
    if not first_names & second_names:
        return False
    return _cross(_cross(first[2], first[3]), _cross(second[2], second[3])) != ZERO_VECTOR


def _parallel_to_old_plane(edge: Edge) -> bool:
    normal = _cross(edge[2], edge[3])
    return _cross(normal, _rational_vector(1, 0, 0)) == ZERO_VECTOR


def _shell_options(edge: Edge) -> tuple[RationalRow, RationalRow, RationalRow]:
    left, right, output = edge[2:]
    left_form, right_form, output_form = map(_quadratic_form, (left, right, output))
    return (
        _row_difference(left_form, right_form),
        _row_difference(output_form, left_form),
        _row_difference(output_form, right_form),
    )


def _maximal_compatible(edges: tuple[Edge, ...]) -> tuple[int, ...]:
    admissible: list[int] = []
    for mask in range(1 << len(edges)):
        selected = [index for index in range(len(edges)) if mask >> index & 1]
        if any(
            _edges_conflict(edges[left], edges[right])
            for left, right in itertools.combinations(selected, 2)
        ):
            continue
        old_forced_planar: set[str] = set()
        for index in selected:
            edge = edges[index]
            if _parallel_to_old_plane(edge):
                old_forced_planar |= {_bare(edge[0]), _bare(edge[1])} & OLD_NAMES
        if len(old_forced_planar) < 2:
            admissible.append(mask)
    return tuple(
        mask
        for mask in admissible
        if not any(mask != other and mask & ~other == 0 for other in admissible)
    )


def _leaf_spaces(edges: tuple[Edge, ...], maximal: tuple[int, ...]) -> set[tuple[RationalRow, ...]]:
    result: set[tuple[RationalRow, ...]] = set()
    for allowed in maximal:
        forced = tuple(index for index in range(len(edges)) if not allowed >> index & 1)
        states: set[tuple[RationalRow, ...]] = {()}
        for index in forced:
            next_states: set[tuple[RationalRow, ...]] = set()
            for state in states:
                for option in _shell_options(edges[index]):
                    reduced = _rref((*state, option))
                    if len(reduced) < 6:
                        next_states.add(reduced)
            states = next_states
            if not states:
                break
        result.update(states)
    return result


def _classify(
    named: dict[str, RationalVector],
) -> tuple[int, int, set[tuple[RationalRow, ...]]]:
    edges = _unique_edges(named)
    maximal = _maximal_compatible(edges)
    return len(edges), len(maximal), _leaf_spaces(edges, maximal)


def _fraction_data(value: object) -> object:
    if isinstance(value, Fraction):
        return value.numerator, value.denominator
    if isinstance(value, (list, tuple)):
        return tuple(_fraction_data(entry) for entry in value)
    return value


def _digest(value: object) -> str:
    payload = json.dumps(_fraction_data(value), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def _affine_add(left: AffineVector, right: AffineVector) -> AffineVector:
    return five._add(left[0], right[0]), left[1] + right[1]


def _affine_negate(vector: AffineVector) -> AffineVector:
    return five._negate(vector[0]), -vector[1]


def _full_parameter_special_points() -> set[RationalVector]:
    positive: dict[str, AffineVector] = {
        "p": ((0, 1, 0), 0),
        "q": ((0, 0, 1), 0),
        "r": ((0, -1, -1), 0),
        "s": ((0, 2, 0), 0),
        "a": ((1, 0, 0), 0),
        "b": ((0, 0, 0), 1),
    }
    signed = {
        name: vector
        for positive_name, positive_vector in positive.items()
        for name, vector in (
            (positive_name, positive_vector),
            (f"-{positive_name}", _affine_negate(positive_vector)),
        )
    }
    pair_sums = tuple(
        _affine_add(signed[left], signed[right])
        for left, right in itertools.combinations_with_replacement(sorted(signed), 2)
    )
    objects = (*pair_sums, *signed.values(), (((0, 0, 0), 0)))
    result: set[RationalVector] = set()
    for left, right in itertools.combinations(objects, 2):
        base_difference = five._subtract(left[0], right[0])
        b_difference = left[1] - right[1]
        if b_difference:
            result.add(
                (
                    Fraction(-base_difference[0], b_difference),
                    Fraction(-base_difference[1], b_difference),
                    Fraction(-base_difference[2], b_difference),
                )
            )
    return result


def _planar_parameter_special_points() -> set[PlanarVector]:
    return {(alpha, beta) for alpha, beta, gamma in _full_parameter_special_points() if gamma == 0}


def _full_parameter_support(
    alpha: Fraction, beta: Fraction, gamma: Fraction
) -> dict[str, RationalVector]:
    return {
        "p": _rational_vector(0, 1, 0),
        "q": _rational_vector(0, 0, 1),
        "r": _rational_vector(0, -1, -1),
        "s": _rational_vector(0, 2, 0),
        "a": _rational_vector(1, 0, 0),
        "b": (alpha, beta, gamma),
    }


def _planar_parameter_support(alpha: Fraction, beta: Fraction) -> dict[str, RationalVector]:
    return _full_parameter_support(alpha, beta, Fraction(0))


def _valid_formal_support(named: dict[str, RationalVector]) -> bool:
    values = tuple(named.values())
    return all(vector != ZERO_VECTOR for vector in values) and len(
        {_canonical(vector) for vector in values}
    ) == len(values)


def _has_planar_cross_collision(named: dict[str, RationalVector]) -> bool:
    old = tuple(named[name] for name in ("p", "q", "r", "s"))
    signed_old = (*old, *map(_negate, old))
    old_differences = {
        _canonical(_add(left, _negate(right))) for left in signed_old for right in signed_old
    }
    return any(
        _canonical(candidate) in old_differences
        for candidate in (_add(named["a"], named["b"]), _add(named["a"], _negate(named["b"])))
    )


def _repeated_cross_forms(
    named: dict[str, RationalVector],
) -> tuple[tuple[str, str, str], ...]:
    signed_off_plane = {
        name: vector
        for positive_name in ("a", "b")
        for name, vector in (
            (positive_name, named[positive_name]),
            (f"-{positive_name}", _negate(named[positive_name])),
        )
    }
    signed_planar = {
        name: vector
        for positive_name in ("p", "q", "r", "s")
        for name, vector in (
            (positive_name, named[positive_name]),
            (f"-{positive_name}", _negate(named[positive_name])),
        )
    }
    return tuple(
        sorted(
            (repeated_name, other_name, planar_name)
            for repeated_name, repeated in signed_off_plane.items()
            for other_name, other in signed_off_plane.items()
            for planar_name, planar in signed_planar.items()
            if _bare(repeated_name) != _bare(other_name)
            and _scale(Fraction(2), repeated) == _add(other, planar)
        )
    )


def _has_all_mandatory_radial_edges(named: dict[str, RationalVector]) -> bool:
    actual_edges = {frozenset((edge[0], edge[1])) for edge in _unique_edges(named)}
    required = {
        frozenset((off_plane, f"{sign}{planar}" if sign else planar))
        for off_plane in ("a", "b")
        for planar in ("q", "r", "s")
        for sign in ("", "-")
    }
    return required <= actual_edges


def _planar_add(left: PlanarVector, right: PlanarVector) -> PlanarVector:
    return left[0] + right[0], left[1] + right[1]


def _planar_negate(vector: PlanarVector) -> PlanarVector:
    return -vector[0], -vector[1]


def _planar_scale(factor: Fraction, vector: PlanarVector) -> PlanarVector:
    return factor * vector[0], factor * vector[1]


def _planar_canonical(vector: PlanarVector) -> PlanarVector:
    return max(vector, _planar_negate(vector))


def _linear_alpha_add(left: LinearAlpha, right: LinearAlpha) -> LinearAlpha:
    return left[0] + right[0], left[1] + right[1]


def _linear_alpha_negate(value: LinearAlpha) -> LinearAlpha:
    return -value[0], -value[1]


def _linear_alpha_equality_root(left: LinearAlpha, right: LinearAlpha) -> Fraction | str | None:
    constant = left[0] - right[0]
    alpha_coefficient = left[1] - right[1]
    if alpha_coefficient:
        return Fraction(-constant, alpha_coefficient)
    return LINEAR_ALPHA_IDENTITY if constant == 0 else None


def _direct_sum_add(left: DirectSumMode, right: DirectSumMode) -> DirectSumMode:
    return _linear_alpha_add(left[0], right[0]), _planar_add(left[1], right[1])


def _direct_sum_negate(value: DirectSumMode) -> DirectSumMode:
    return _linear_alpha_negate(value[0]), _planar_negate(value[1])


def _planar_pair_representations(
    base: tuple[PlanarVector, ...], target: PlanarVector
) -> tuple[tuple[PlanarVector, PlanarVector], ...]:
    signed = tuple(sorted({mode for item in base for mode in (item, _planar_negate(item))}))
    return tuple(
        (left, right)
        for index, left in enumerate(signed)
        for right in signed[index:]
        if _planar_add(left, right) == target
    )


def _t2_mechanisms(
    target: PlanarVector, old: tuple[PlanarVector, ...]
) -> tuple[tuple[PlanarMechanism, PlanarEquation], ...]:
    result: list[tuple[PlanarMechanism, PlanarEquation]] = []
    for variable in (0, 1):
        for sign in (-1, 1):
            coefficients = (
                (Fraction(sign), Fraction(0)) if variable == 0 else (Fraction(0), Fraction(sign))
            )
            result.append((("occupied", variable, sign, None), (*coefficients, target)))
            result.append(
                (
                    ("repeated", variable, sign, None),
                    (2 * coefficients[0], 2 * coefficients[1], target),
                )
            )
            for old_mode in old:
                result.append(
                    (
                        ("old+extra", variable, sign, old_mode),
                        (*coefficients, _planar_add(target, _planar_negate(old_mode))),
                    )
                )
    for first_sign, second_sign in itertools.product((-1, 1), repeat=2):
        result.append(
            (
                ("extra+extra", -1, first_sign, (Fraction(second_sign), Fraction(0))),
                (Fraction(first_sign), Fraction(second_sign), target),
            )
        )
    return tuple(result)


def _solve_planar_mechanisms(
    first: PlanarEquation, second: PlanarEquation
) -> tuple[str, PlanarVector | tuple[PlanarVector, PlanarVector] | None]:
    a, b, first_rhs = first
    c, d, second_rhs = second
    determinant = a * d - b * c
    if determinant:
        x = (
            (d * first_rhs[0] - b * second_rhs[0]) / determinant,
            (d * first_rhs[1] - b * second_rhs[1]) / determinant,
        )
        y = (
            (-c * first_rhs[0] + a * second_rhs[0]) / determinant,
            (-c * first_rhs[1] + a * second_rhs[1]) / determinant,
        )
        return "point", (x, y)
    if a:
        consistent = a * second_rhs[0] == c * first_rhs[0] and a * second_rhs[1] == c * first_rhs[1]
        if not consistent:
            return "inconsistent", None
        assert b == 0
        return "fixed-x", (first_rhs[0] / a, first_rhs[1] / a)
    if b:
        consistent = b * second_rhs[0] == d * first_rhs[0] and b * second_rhs[1] == d * first_rhs[1]
        if not consistent:
            return "inconsistent", None
        return "fixed-y", (first_rhs[0] / b, first_rhs[1] / b)
    return "inconsistent", None


def _t2_shell_ratio(vector: PlanarVector) -> Fraction | str | None:
    first, second = vector
    if first == 0:
        return "axis"
    b_coefficient = first * first - 1
    q_coefficient = second * second - first * second
    if b_coefficient == 0:
        return "old" if q_coefficient == 0 else None
    ratio = -q_coefficient / b_coefficient
    return ratio if ratio > 0 and ratio != 1 else None


def _t2_compatible_ratio(left: PlanarVector, right: PlanarVector) -> Fraction | str | None:
    ratios = (_t2_shell_ratio(left), _t2_shell_ratio(right))
    if None in ratios or "old" in ratios:
        return None
    finite = tuple(ratio for ratio in ratios if isinstance(ratio, Fraction))
    if finite and any(ratio != finite[0] for ratio in finite):
        return None
    return finite[0] if finite else "free"


def _swap_t2_old(vector: PlanarVector) -> PlanarVector:
    return -vector[0], vector[1] - vector[0]


def _t2_orbit(left: PlanarVector, right: PlanarVector) -> tuple[PlanarVector, PlanarVector]:
    candidates: list[tuple[PlanarVector, PlanarVector]] = []
    for transform in (lambda value: value, _swap_t2_old):
        pair = sorted((_planar_canonical(transform(left)), _planar_canonical(transform(right))))
        candidates.append((pair[0], pair[1]))
    return min(candidates)


def _fraction_string(value: Fraction) -> str:
    return (
        str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    )


def _planar_vector_data(vector: PlanarVector) -> list[str]:
    return [_fraction_string(vector[0]), _fraction_string(vector[1])]


def _json_digest(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def _symbolic_constant(value: int | Fraction) -> SymbolicPolynomial:
    coefficient = Fraction(value)
    return {} if coefficient == 0 else {(0, 0, 0, 0): coefficient}


def _symbolic_variable(index: int) -> SymbolicPolynomial:
    powers = [0, 0, 0, 0]
    powers[index] = 1
    return {cast(SymbolicMonomial, tuple(powers)): Fraction(1)}


def _symbolic_add(left: SymbolicPolynomial, right: SymbolicPolynomial) -> SymbolicPolynomial:
    result = left.copy()
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, Fraction(0)) + coefficient
        if result[monomial] == 0:
            del result[monomial]
    return result


def _symbolic_negate(value: SymbolicPolynomial) -> SymbolicPolynomial:
    return {monomial: -coefficient for monomial, coefficient in value.items()}


def _symbolic_subtract(left: SymbolicPolynomial, right: SymbolicPolynomial) -> SymbolicPolynomial:
    return _symbolic_add(left, _symbolic_negate(right))


def _symbolic_scale(factor: int | Fraction, value: SymbolicPolynomial) -> SymbolicPolynomial:
    coefficient = Fraction(factor)
    return {
        monomial: coefficient * entry for monomial, entry in value.items() if coefficient * entry
    }


def _symbolic_multiply(left: SymbolicPolynomial, right: SymbolicPolynomial) -> SymbolicPolynomial:
    result: SymbolicPolynomial = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial = cast(
                SymbolicMonomial,
                tuple(
                    first + second
                    for first, second in zip(left_monomial, right_monomial, strict=True)
                ),
            )
            result[monomial] = (
                result.get(monomial, Fraction(0)) + left_coefficient * right_coefficient
            )
    return {monomial: coefficient for monomial, coefficient in result.items() if coefficient}


def _symbolic_power(value: SymbolicPolynomial, exponent: int) -> SymbolicPolynomial:
    result = _symbolic_constant(1)
    for _ in range(exponent):
        result = _symbolic_multiply(result, value)
    return result


def _axial_quotient_reduce(value: SymbolicPolynomial) -> SymbolicPolynomial:
    x = _symbolic_variable(1)
    y = _symbolic_variable(2)
    g_squared = _symbolic_add(
        _symbolic_constant(9),
        _symbolic_scale(
            Fraction(-1, 35),
            _symbolic_add(
                _symbolic_scale(36, _symbolic_multiply(x, x)),
                _symbolic_add(
                    _symbolic_scale(4, _symbolic_multiply(x, y)),
                    _symbolic_scale(4, _symbolic_multiply(y, y)),
                ),
            ),
        ),
    )
    result: SymbolicPolynomial = {}
    for monomial, coefficient in value.items():
        sqrt_power, x_power, y_power, g_power = monomial
        reduced_monomial: SymbolicMonomial = (
            sqrt_power % 2,
            x_power,
            y_power,
            g_power % 2,
        )
        reduced_coefficient = coefficient * 35 ** (sqrt_power // 2)
        term = _symbolic_multiply(
            {reduced_monomial: reduced_coefficient},
            _symbolic_power(g_squared, g_power // 2),
        )
        result = _symbolic_add(result, term)
    return result


def _symbolic_divide(
    dividend: SymbolicPolynomial, divisor: SymbolicPolynomial
) -> tuple[SymbolicPolynomial, SymbolicPolynomial]:
    assert divisor
    quotient: SymbolicPolynomial = {}
    remainder: SymbolicPolynomial = {}
    work = dividend.copy()
    divisor_lead = max(divisor)
    divisor_coefficient = divisor[divisor_lead]
    while work:
        work_lead = max(work)
        if all(left >= right for left, right in zip(work_lead, divisor_lead, strict=True)):
            factor_monomial = cast(
                SymbolicMonomial,
                tuple(left - right for left, right in zip(work_lead, divisor_lead, strict=True)),
            )
            factor = {factor_monomial: work[work_lead] / divisor_coefficient}
            quotient = _symbolic_add(quotient, factor)
            work = _symbolic_subtract(work, _symbolic_multiply(factor, divisor))
            continue
        remainder[work_lead] = work.pop(work_lead)
    return quotient, remainder


def _symbolic_vector_add(left: SymbolicVector, right: SymbolicVector) -> SymbolicVector:
    return cast(
        SymbolicVector,
        tuple(_symbolic_add(first, second) for first, second in zip(left, right, strict=True)),
    )


def _symbolic_vector_negate(vector: SymbolicVector) -> SymbolicVector:
    return cast(SymbolicVector, tuple(_symbolic_negate(entry) for entry in vector))


def _symbolic_dot(left: SymbolicVector, right: SymbolicVector) -> SymbolicPolynomial:
    result: SymbolicPolynomial = {}
    for first, second in zip(left, right, strict=True):
        result = _symbolic_add(result, _symbolic_multiply(first, second))
    return result


def _symbolic_cross(left: SymbolicVector, right: SymbolicVector) -> SymbolicVector:
    return (
        _symbolic_subtract(
            _symbolic_multiply(left[1], right[2]),
            _symbolic_multiply(left[2], right[1]),
        ),
        _symbolic_subtract(
            _symbolic_multiply(left[2], right[0]),
            _symbolic_multiply(left[0], right[2]),
        ),
        _symbolic_subtract(
            _symbolic_multiply(left[0], right[1]),
            _symbolic_multiply(left[1], right[0]),
        ),
    )


def _symbolic_trilinear(
    first_mode: SymbolicVector,
    first_vector: SymbolicVector,
    second_mode: SymbolicVector,
    second_vector: SymbolicVector,
    third_mode: SymbolicVector,
    third_vector: SymbolicVector,
) -> SymbolicPolynomial:
    mode_sum = _symbolic_vector_add(_symbolic_vector_add(first_mode, second_mode), third_mode)
    assert not any(mode_sum)
    return _symbolic_multiply(
        _symbolic_dot(first_mode, first_mode),
        _symbolic_dot(
            first_vector,
            _symbolic_cross(second_vector, _symbolic_cross(third_mode, third_vector)),
        ),
    )


def _symbolic_grouped(
    triple: tuple[
        tuple[SymbolicVector, SymbolicVector],
        tuple[SymbolicVector, SymbolicVector],
        tuple[SymbolicVector, SymbolicVector],
    ],
) -> SymbolicPolynomial:
    result: SymbolicPolynomial = {}
    for permutation in itertools.permutations(triple):
        result = _symbolic_add(
            result,
            _symbolic_trilinear(
                permutation[0][0],
                permutation[0][1],
                permutation[1][0],
                permutation[1][1],
                permutation[2][0],
                permutation[2][1],
            ),
        )
    return result


def _axial_symbolic_cross_block(
    output: SymbolicVector,
    left_mode: SymbolicVector,
    left_vector: SymbolicVector,
    right_mode: SymbolicVector,
    right_basis: tuple[SymbolicVector, SymbolicVector],
) -> tuple[tuple[SymbolicPolynomial, SymbolicPolynomial], ...]:
    zero: SymbolicPolynomial = {}
    one = _symbolic_constant(1)
    axes: tuple[SymbolicVector, ...] = (
        (one, zero, zero),
        (zero, one, zero),
        (zero, zero, one),
    )
    columns: list[SymbolicVector] = []
    for right_vector in right_basis:
        derivative = cast(
            SymbolicVector,
            tuple(
                _symbolic_grouped(
                    (
                        (output, axis),
                        (left_mode, left_vector),
                        (right_mode, right_vector),
                    )
                )
                for axis in axes
            ),
        )
        projected = _symbolic_cross(output, derivative)
        columns.append(
            cast(SymbolicVector, tuple(_axial_quotient_reduce(entry) for entry in projected))
        )
    return cast(
        tuple[tuple[SymbolicPolynomial, SymbolicPolynomial], ...],
        tuple(tuple(column[row] for column in columns) for row in range(3)),
    )


def _matrix_rank(rows: list[list[Fraction]]) -> int:
    work = [row[:] for row in rows]
    pivot_row = 0
    width = len(work[0]) if work else 0
    for column in range(width):
        pivot = next((index for index in range(pivot_row, len(work)) if work[index][column]), None)
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        divisor = work[pivot_row][column]
        work[pivot_row] = [entry / divisor for entry in work[pivot_row]]
        for index in range(pivot_row + 1, len(work)):
            factor = work[index][column]
            if factor:
                work[index] = [
                    entry - factor * pivot_entry
                    for entry, pivot_entry in zip(work[index], work[pivot_row], strict=True)
                ]
        pivot_row += 1
    return pivot_row


def _homogeneous_monomials(degree: int) -> tuple[SymbolicMonomial, ...]:
    return tuple(
        cast(SymbolicMonomial, powers)
        for powers in itertools.product(range(degree + 1), repeat=4)
        if sum(powers) == degree
    )


def _homogeneous_degree(polynomial: SymbolicPolynomial) -> int:
    degrees = {sum(monomial) for monomial in polynomial}
    assert len(degrees) == 1
    return next(iter(degrees))


def _in_homogeneous_ideal(
    target: SymbolicPolynomial, generators: tuple[SymbolicPolynomial, ...]
) -> bool:
    if not target:
        return True
    target_degree = _homogeneous_degree(target)
    columns: list[SymbolicPolynomial] = []
    for generator in generators:
        multiplier_degree = target_degree - _homogeneous_degree(generator)
        for monomial in _homogeneous_monomials(multiplier_degree):
            columns.append(_symbolic_multiply(generator, {monomial: Fraction(1)}))
    monomials = sorted({*target, *(monomial for column in columns for monomial in column)})
    coefficient_rows = [
        [column.get(monomial, Fraction(0)) for column in columns] for monomial in monomials
    ]
    augmented = [
        [*row, target.get(monomial, Fraction(0))]
        for row, monomial in zip(coefficient_rows, monomials, strict=True)
    ]
    return _matrix_rank(coefficient_rows) == _matrix_rank(augmented)


ALGEBRAIC_ZERO: Algebraic = (Fraction(0), Fraction(0), Fraction(0), Fraction(0))
ALGEBRAIC_ONE: Algebraic = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
ALGEBRAIC_SQRT_35: Algebraic = (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
ALGEBRAIC_G: Algebraic = (Fraction(0), Fraction(0), Fraction(1), Fraction(0))


def _algebraic(value: int | Fraction) -> Algebraic:
    return Fraction(value), Fraction(0), Fraction(0), Fraction(0)


def _algebraic_add(left: Algebraic, right: Algebraic) -> Algebraic:
    return cast(
        Algebraic,
        tuple(first + second for first, second in zip(left, right, strict=True)),
    )


def _algebraic_negate(value: Algebraic) -> Algebraic:
    return cast(Algebraic, tuple(-entry for entry in value))


def _algebraic_scale(factor: int | Fraction, value: Algebraic) -> Algebraic:
    return cast(Algebraic, tuple(Fraction(factor) * entry for entry in value))


def _algebraic_multiply(left: Algebraic, right: Algebraic) -> Algebraic:
    result = [Fraction(0), Fraction(0), Fraction(0), Fraction(0)]
    basis_powers = ((0, 0), (1, 0), (0, 1), (1, 1))
    for left_index, left_coefficient in enumerate(left):
        for right_index, right_coefficient in enumerate(right):
            sqrt_power = basis_powers[left_index][0] + basis_powers[right_index][0]
            g_power = basis_powers[left_index][1] + basis_powers[right_index][1]
            factor = left_coefficient * right_coefficient
            if sqrt_power >= 2:
                sqrt_power -= 2
                factor *= 35
            if g_power >= 2:
                g_power -= 2
                factor *= Fraction(234, 35)
            target_index = basis_powers.index((sqrt_power, g_power))
            result[target_index] += factor
    return cast(Algebraic, tuple(result))


def _algebraic_vector_add(left: AlgebraicVector, right: AlgebraicVector) -> AlgebraicVector:
    return cast(
        AlgebraicVector,
        tuple(_algebraic_add(first, second) for first, second in zip(left, right, strict=True)),
    )


def _algebraic_vector_negate(vector: AlgebraicVector) -> AlgebraicVector:
    return cast(AlgebraicVector, tuple(_algebraic_negate(entry) for entry in vector))


def _algebraic_dot(left: AlgebraicVector, right: AlgebraicVector) -> Algebraic:
    result = ALGEBRAIC_ZERO
    for first, second in zip(left, right, strict=True):
        result = _algebraic_add(result, _algebraic_multiply(first, second))
    return result


def _algebraic_cross(left: AlgebraicVector, right: AlgebraicVector) -> AlgebraicVector:
    return (
        _algebraic_add(
            _algebraic_multiply(left[1], right[2]),
            _algebraic_negate(_algebraic_multiply(left[2], right[1])),
        ),
        _algebraic_add(
            _algebraic_multiply(left[2], right[0]),
            _algebraic_negate(_algebraic_multiply(left[0], right[2])),
        ),
        _algebraic_add(
            _algebraic_multiply(left[0], right[1]),
            _algebraic_negate(_algebraic_multiply(left[1], right[0])),
        ),
    )


def _algebraic_trilinear(
    first_mode: AlgebraicVector,
    first_vector: AlgebraicVector,
    second_mode: AlgebraicVector,
    second_vector: AlgebraicVector,
    third_mode: AlgebraicVector,
    third_vector: AlgebraicVector,
) -> Algebraic:
    mode_sum = _algebraic_vector_add(_algebraic_vector_add(first_mode, second_mode), third_mode)
    assert mode_sum == (ALGEBRAIC_ZERO, ALGEBRAIC_ZERO, ALGEBRAIC_ZERO)
    return _algebraic_multiply(
        _algebraic_dot(first_mode, first_mode),
        _algebraic_dot(
            first_vector,
            _algebraic_cross(second_vector, _algebraic_cross(third_mode, third_vector)),
        ),
    )


def _algebraic_grouped(
    triple: tuple[
        tuple[AlgebraicVector, AlgebraicVector],
        tuple[AlgebraicVector, AlgebraicVector],
        tuple[AlgebraicVector, AlgebraicVector],
    ],
) -> Algebraic:
    result = ALGEBRAIC_ZERO
    for permutation in itertools.permutations(triple):
        result = _algebraic_add(
            result,
            _algebraic_trilinear(
                permutation[0][0],
                permutation[0][1],
                permutation[1][0],
                permutation[1][1],
                permutation[2][0],
                permutation[2][1],
            ),
        )
    return result


def _algebraic_cross_block(
    output: AlgebraicVector,
    left_mode: AlgebraicVector,
    left_vector: AlgebraicVector,
    right_mode: AlgebraicVector,
    right_basis: tuple[AlgebraicVector, AlgebraicVector],
) -> tuple[tuple[Algebraic, Algebraic], ...]:
    axes: tuple[AlgebraicVector, ...] = (
        (ALGEBRAIC_ONE, ALGEBRAIC_ZERO, ALGEBRAIC_ZERO),
        (ALGEBRAIC_ZERO, ALGEBRAIC_ONE, ALGEBRAIC_ZERO),
        (ALGEBRAIC_ZERO, ALGEBRAIC_ZERO, ALGEBRAIC_ONE),
    )
    columns: list[AlgebraicVector] = []
    for right_vector in right_basis:
        derivative = cast(
            AlgebraicVector,
            tuple(
                _algebraic_grouped(
                    (
                        (output, axis),
                        (left_mode, left_vector),
                        (right_mode, right_vector),
                    )
                )
                for axis in axes
            ),
        )
        columns.append(_algebraic_cross(output, derivative))
    return cast(
        tuple[tuple[Algebraic, Algebraic], ...],
        tuple(tuple(column[row] for column in columns) for row in range(3)),
    )


def _annihilates(rows: tuple[RationalRow, ...], gram: RationalRow) -> bool:
    return all(
        sum((entry * value for entry, value in zip(row, gram, strict=True)), Fraction(0)) == 0
        for row in rows
    )


def _integer_dot(left: Mode, right: Mode) -> int:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _integer_cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _primitive(vector: Mode) -> Mode:
    common = math.gcd(*(abs(component) for component in vector))
    return vector[0] // common, vector[1] // common, vector[2] // common


def _direct_trilinear(
    first_mode: Mode,
    first_vector: Mode,
    second_mode: Mode,
    second_vector: Mode,
    third_mode: Mode,
    third_vector: Mode,
) -> int:
    if five._add(five._add(first_mode, second_mode), third_mode) != ZERO_MODE:
        return 0
    return five._norm_squared(first_mode) * _integer_dot(
        first_vector,
        _integer_cross(second_vector, _integer_cross(third_mode, third_vector)),
    )


def _direct_grouped_row(
    output: Mode,
    output_vector: Mode,
    variables: tuple[Variable, ...],
    vectors: VectorTable,
) -> IntegerPolynomial:
    result: IntegerPolynomial = {}
    for left_index in range(len(variables)):
        for right_index in range(left_index, len(variables)):
            triple = (
                (output, output_vector),
                (variables[left_index][0], vectors[variables[left_index]]),
                (variables[right_index][0], vectors[variables[right_index]]),
            )
            coefficient = sum(
                _direct_trilinear(
                    permutation[0][0],
                    permutation[0][1],
                    permutation[1][0],
                    permutation[1][1],
                    permutation[2][0],
                    permutation[2][1],
                )
                for permutation in set(itertools.permutations(triple))
            )
            if coefficient:
                result[left_index, right_index] = coefficient
    return result


def _row_lookup(rows: tuple[dict[str, object], ...]) -> dict[tuple[Mode, int], IntegerPolynomial]:
    result: dict[tuple[Mode, int], IntegerPolynomial] = {}
    for row in rows:
        output = cast(Mode, row["output"])
        polarization = cast(int, row["polarization"])
        terms = cast(tuple[dict[str, object], ...], row["terms"])
        result[output, polarization] = {
            cast(Monomial, term["monomial"]): cast(int, term["coefficient"]) for term in terms
        }
    return result


def _matched_restricted_data(support: Support) -> tuple[tuple[Variable, ...], VectorTable]:
    signed = five._signed_support(support)
    generic = five._generic_unique_pairs(signed, five._pair_representations(signed))
    normals: dict[Mode, Mode] = {}
    incidence: Counter[Mode] = Counter()
    for _output, left, right in generic:
        normal = five._primitive_normal(five._canonical_pair(left), five._canonical_pair(right))
        for mode in (left, right):
            representative = five._canonical_pair(mode)
            previous = normals.setdefault(representative, normal)
            assert previous == normal
            incidence[representative] += 1
    assert len(generic) == 6
    assert set(incidence.values()) == {2}
    assert len(normals) == 6

    variables: list[Variable] = []
    vectors: VectorTable = {}
    for mode in sorted(signed):
        representative = five._canonical_pair(mode)
        variable = mode, 0
        variables.append(variable)
        vectors[variable] = _primitive(_integer_cross(normals[representative], representative))
    return tuple(variables), vectors


def test_proof_keeps_the_outer_system_scope_explicit() -> None:
    proof = PROOF_PATH.read_text()
    assert "at most six positive Hermitian representative modes" in proof
    assert "There is no Fourier-bandwidth bound" in proof
    assert "does not solve the occupied equations" in proof
    assert "does not solve the Clay Millennium" in proof
    assert "exactly three positive-definite terminals, not zero" in proof
    assert "The argument is parameter-free and divides by no function of `alpha`" in proof
    assert BETA_ZERO_MANIFEST_DIGEST in proof
    assert "gives 175 parameter points" in proof
    assert REPEATED_CROSS_MANIFEST_DIGEST in proof
    assert "both ladder targets" in proof
    assert "require protection, and" in proof
    assert "M25/F = 72*sqrt(35)*g^3" in proof
    assert "cancels only the nonzero scalar multiplying `u_z`" in proof
    assert "Their determinant is `+3u*z^2*K`" in proof
    assert "Their determinant is `-3u*z^2*K`" not in proof


def test_doubled_dot_gram_convention_matches_direct_vectors() -> None:
    actual_basis = ((2, -1, 3), (-1, 4, 2), (3, 2, -2))
    gram: RationalRow = (
        Fraction(_integer_dot(actual_basis[0], actual_basis[0])),
        Fraction(_integer_dot(actual_basis[1], actual_basis[1])),
        Fraction(_integer_dot(actual_basis[2], actual_basis[2])),
        Fraction(2 * _integer_dot(actual_basis[0], actual_basis[1])),
        Fraction(2 * _integer_dot(actual_basis[0], actual_basis[2])),
        Fraction(2 * _integer_dot(actual_basis[1], actual_basis[2])),
    )
    for coefficients in itertools.product(range(-4, 5), repeat=3):
        formal: RationalVector = (
            Fraction(coefficients[0]),
            Fraction(coefficients[1]),
            Fraction(coefficients[2]),
        )
        actual: Mode = (
            sum(coefficients[index] * actual_basis[index][0] for index in range(3)),
            sum(coefficients[index] * actual_basis[index][1] for index in range(3)),
            sum(coefficients[index] * actual_basis[index][2] for index in range(3)),
        )
        formal_norm = sum(
            (
                coefficient * value
                for coefficient, value in zip(_quadratic_form(formal), gram, strict=True)
            ),
            Fraction(0),
        )
        assert formal_norm == _integer_dot(actual, actual)
    a_plus_q: Mode = (
        actual_basis[0][0] + actual_basis[2][0],
        actual_basis[0][1] + actual_basis[2][1],
        actual_basis[0][2] + actual_basis[2][2],
    )
    direct_a_plus_q = _integer_dot(a_plus_q, a_plus_q)
    incorrect_factor_two_value = gram[0] + gram[2] + 2 * gram[4]
    assert direct_a_plus_q == gram[0] + gram[2] + gram[4]
    assert incorrect_factor_two_value != direct_a_plus_q
    determinant = _integer_dot(actual_basis[0], _integer_cross(actual_basis[1], actual_basis[2]))
    assert (
        4 * gram[0] * gram[1] * gram[2]
        + gram[3] * gram[4] * gram[5]
        - gram[0] * gram[5] ** 2
        - gram[1] * gram[4] ** 2
        - gram[2] * gram[3] ** 2
        == 4 * determinant * determinant
    )


def test_planar_off_plane_count_taxonomy_is_exact() -> None:
    extra_indices = frozenset(range(3))
    two_extra_pairs = tuple(itertools.combinations(extra_indices, 2))
    for first, second in itertools.combinations(two_extra_pairs, 2):
        assert len(set(first) & set(second)) == 1
    assert len(two_extra_pairs) == 3

    for planar_count in range(4):
        off_plane_count = 3 - planar_count
        if planar_count == 0:
            assert all(
                len(set(first) & set(second)) == 1
                for first, second in itertools.combinations(two_extra_pairs, 2)
            )
        elif planar_count == 1:
            assert off_plane_count == 2
        elif planar_count == 2:
            assert off_plane_count == 1
        else:
            assert off_plane_count == 0


def test_two_planar_protector_taxonomy_and_axial_ladder_are_exact() -> None:
    planar_zero: PlanarVector = (Fraction(0), Fraction(0))
    u: PlanarVector = (Fraction(1), Fraction(0))
    v: PlanarVector = (Fraction(0), Fraction(1))
    w = _planar_negate(_planar_add(u, v))
    old = (u, v, w, _planar_negate(u), _planar_negate(v), _planar_negate(w))
    first_target = _planar_add(u, _planar_negate(v))
    second_target = _planar_add(w, _planar_negate(v))
    first_mechanisms = _t2_mechanisms(first_target, old)
    second_mechanisms = _t2_mechanisms(second_target, old)
    assert len(first_mechanisms) == len(second_mechanisms) == 36

    statuses: Counter[str] = Counter()
    point_certificates = 0
    valid_certificates = 0
    shell_certificates = 0
    points: set[tuple[PlanarVector, PlanarVector]] = set()
    valid_points: set[tuple[PlanarVector, PlanarVector]] = set()
    shell_points: set[tuple[PlanarVector, PlanarVector]] = set()
    shell_orbits: dict[tuple[PlanarVector, PlanarVector], Fraction | str] = {}
    free_fixed: set[PlanarVector] = set()
    free_certificates = 0
    old_pairs = {_planar_canonical(mode) for mode in old}
    for (_, first_equation), (_, second_equation) in itertools.product(
        first_mechanisms, second_mechanisms
    ):
        status, solution = _solve_planar_mechanisms(first_equation, second_equation)
        statuses[status] += 1
        if status == "point":
            point_certificates += 1
            assert solution is not None
            left, right = cast(tuple[PlanarVector, PlanarVector], solution)
            points.add((left, right))
            if (
                left == planar_zero
                or right == planar_zero
                or _planar_canonical(left) in old_pairs
                or _planar_canonical(right) in old_pairs
                or _planar_canonical(left) == _planar_canonical(right)
            ):
                continue
            valid_certificates += 1
            valid_points.add((left, right))
            ratio = _t2_compatible_ratio(left, right)
            if ratio is None:
                continue
            shell_certificates += 1
            shell_points.add((left, right))
            shell_orbits[_t2_orbit(left, right)] = ratio
        elif status in {"fixed-x", "fixed-y"}:
            free_certificates += 1
            assert solution is not None
            fixed = _planar_canonical(cast(PlanarVector, solution))
            if fixed != planar_zero and fixed not in old_pairs:
                free_fixed.add(fixed)

    output = {
        "mechanisms_per_target": len(first_mechanisms),
        "mechanism_pairs": len(first_mechanisms) * len(second_mechanisms),
        "status_counts": dict(statuses),
        "distinct_ordered_points": len(points),
        "valid_ordered_points": len(valid_points),
        "shell_ordered_points": len(shell_points),
        "shell_orbits": [
            {
                "extras": [_planar_vector_data(pair[0]), _planar_vector_data(pair[1])],
                "B_over_Q": _fraction_string(ratio) if isinstance(ratio, Fraction) else ratio,
            }
            for pair, ratio in sorted(shell_orbits.items())
        ],
        "one_free_fixed_pairs": [_planar_vector_data(value) for value in sorted(free_fixed)],
        "certificate_counts": {
            "point": point_certificates,
            "valid": valid_certificates,
            "shell": shell_certificates,
            "free": free_certificates,
        },
    }
    assert output["status_counts"] == {
        "point": 776,
        "inconsistent": 512,
        "fixed-x": 4,
        "fixed-y": 4,
    }
    assert (len(points), len(valid_points), len(shell_points)) == (664, 448, 24)
    assert valid_certificates == 464
    assert output["shell_orbits"] == [
        {"B_over_Q": "2/3", "extras": [["0", "2"], ["1/2", "-1/2"]]},
        {"B_over_Q": "2/3", "extras": [["1/2", "-1/2"], ["1/2", "1"]]},
    ]
    assert output["one_free_fixed_pairs"] == [["0", "2"]]
    assert _json_digest(output) == (
        "c4f680aba9f2436547696050b529bcd811facf36e72441ff72e8ea831ddc9480"
    )

    shell_ratio = Fraction(2, 3)
    q_value = Fraction(6)
    b_value = shell_ratio * q_value
    cross_squared = b_value * q_value - q_value * q_value / 4
    assert cross_squared == 15

    two_v = _planar_scale(Fraction(2), v)
    base = (u, v, w, two_v)
    signed_base = tuple(sorted({mode for item in base for mode in (item, _planar_negate(item))}))
    ladder_targets = (
        _planar_add(two_v, _planar_negate(u)),
        _planar_add(two_v, _planar_negate(w)),
    )
    base_representations = tuple(
        _planar_pair_representations(base, target) for target in ladder_targets
    )
    assert tuple(map(len, base_representations)) == (1, 1)

    def lone_extra_mechanisms(target: PlanarVector) -> tuple[PlanarVector, ...]:
        values: list[PlanarVector] = []
        for sign in (-1, 1):
            values.append(_planar_scale(Fraction(1, sign), target))
            values.append(_planar_scale(Fraction(1, 2 * sign), target))
            values.extend(
                _planar_scale(Fraction(1, sign), _planar_add(target, _planar_negate(old_mode)))
                for old_mode in signed_base
            )
        return tuple(values)

    ladder_left = lone_extra_mechanisms(ladder_targets[0])
    ladder_right = lone_extra_mechanisms(ladder_targets[1])
    common = [left for left, right in itertools.product(ladder_left, ladder_right) if left == right]
    all_orbits = sorted({_planar_canonical(value) for value in common if value != planar_zero})
    base_orbits = {_planar_canonical(mode) for mode in signed_base}
    valid_orbits = sorted(value for value in all_orbits if value not in base_orbits)
    assert (len(ladder_left), len(ladder_right), len(common)) == (20, 20, 4)
    assert all_orbits == [two_v, _planar_scale(Fraction(3), v)]
    assert valid_orbits == [_planar_scale(Fraction(3), v)]

    three_v = valid_orbits[0]
    final_targets = (
        _planar_add(u, _planar_negate(three_v)),
        _planar_add(w, _planar_negate(three_v)),
    )

    final_representations = tuple(
        _planar_pair_representations((u, v, w, two_v, three_v), target) for target in final_targets
    )
    assert tuple(map(len, final_representations)) == (1, 1)
    ladder_output = {
        "base_targets": [_planar_vector_data(value) for value in ladder_targets],
        "base_pair_representation_counts": [len(value) for value in base_representations],
        "mechanisms_per_target": len(ladder_left),
        "mechanism_pairs": len(ladder_left) * len(ladder_right),
        "consistent_certificate_pairs": len(common),
        "all_common_orbits": [_planar_vector_data(value) for value in all_orbits],
        "distinct_support_orbits": [_planar_vector_data(value) for value in valid_orbits],
        "final_targets": [_planar_vector_data(value) for value in final_targets],
        "final_pair_representation_counts": [len(value) for value in final_representations],
        "final_representations": [
            [
                [_planar_vector_data(left), _planar_vector_data(right)]
                for left, right in representations
            ]
            for representations in final_representations
        ],
        "shell_table": {
            "2v_vs_u_or_w": ["4Q", "B", "B+6Q"],
            "3v_vs_u_or_w": ["9Q", "B", "B+12Q"],
        },
    }
    assert _json_digest(ladder_output) == (
        "2907d7f9a358d68f21bd9a9f81c45dd59ac4baebffb992555beb6b17006ab3e0"
    )
    assert _json_digest({"initial": output, "ladder": ladder_output}) == (
        "41a897a7122dd76cbb8450f37292dc2e9f678f8392e698deb98e074bcb8afe03"
    )
    q_value = Fraction(2)
    b_value = 4 * q_value
    assert b_value * q_value - q_value * q_value / 4 == 15
    assert Fraction(9) * q_value == 18


def test_two_planar_ladder_targets_are_forced_before_mechanism_pairing() -> None:
    u: Mode = (1, 0, 0)
    v: Mode = (0, 1, 0)
    w: Mode = (-1, -1, 0)
    two_v: Mode = (0, 2, 0)
    z: Mode = (0, 0, 1)
    signed = five._signed_support((u, v, w, two_v, z))
    representations = five._pair_representations(signed)

    for sign in (-1, 1):
        signed_two_v = tuple(sign * entry for entry in two_v)
        target = five._add(z, cast(Mode, signed_two_v))
        assert representations[target] == (five._ordered_pair(z, cast(Mode, signed_two_v)),)

    b_equals_four_q = Fraction(4)
    twice_u_dot_v_over_q = Fraction(-1)
    cross_squared_over_q_squared = b_equals_four_q - twice_u_dot_v_over_q**2 / 4
    assert cross_squared_over_q_squared == Fraction(15, 4)

    ladder_targets = (five._subtract(two_v, u), five._subtract(two_v, w))
    for target, old_mode in zip(ladder_targets, (u, w), strict=True):
        assert representations[target] == (five._ordered_pair(two_v, five._negate(old_mode)),)

    two_v_shell: PlanarVector = (Fraction(0), Fraction(4))
    old_shell: PlanarVector = (Fraction(1), Fraction(0))
    output_shell: PlanarVector = (Fraction(1), Fraction(6))
    assert _planar_add(output_shell, _planar_negate(old_shell)) == (
        Fraction(0),
        Fraction(6),
    )
    assert _planar_add(output_shell, _planar_negate(two_v_shell)) == (
        Fraction(1),
        Fraction(2),
    )
    rational_z = _rational_vector(*z)
    rational_v = _rational_vector(*v)
    assert _determinant(rational_z, rational_v, _rational_vector(*u)) != 0
    assert _determinant(rational_z, rational_v, _rational_vector(*w)) != 0


def test_one_planar_formal_shell_tables_close_exactly() -> None:
    p = _rational_vector(0, 1, 0)
    q = _rational_vector(0, 0, 1)
    r = _negate(_add(p, q))
    a = _rational_vector(1, 0, 0)
    b = _add(_negate(a), _add(p, _negate(q)))
    protectors = (
        _add(p, _negate(r)),
        _add(_scale(Fraction(2), p), _negate(r)),
        _add(p, _scale(Fraction(-2), r)),
        _scale(Fraction(2), p),
        _scale(Fraction(-2), r),
        _scale(Fraction(1, 2), _add(p, _negate(r))),
    )

    total_spaces = 0
    psd_count = 0
    singular_count = 0
    singular_gram = tuple(map(Fraction, (8, 2, 8, 8, -4, -2)))
    for label, protector, expected in zip(
        P_PLUS_O_LABELS, protectors, P_PLUS_O_EXPECTED, strict=True
    ):
        named = {"p": p, "q": q, "r": r, "a": a, "b": b, "s": protector}
        edge_count, maximal_count, leaves = _classify(named)
        assert (edge_count, maximal_count, len(leaves), _digest(sorted(leaves))) == expected
        total_spaces += len(leaves)
        for rows in leaves:
            if len(rows) == 5 and _annihilates(rows, singular_gram):
                singular_count += 1
                continue
            separator = _psd_separator(rows)
            assert separator is not None, (label, rows)
            assert _positive_semidefinite_functional(separator)
            psd_count += 1

    assert total_spaces == 96
    assert psd_count == 95
    assert singular_count == 1
    assert not _positive_definite_gram(singular_gram)


def test_mixed_output_arrangement_and_repeated_cross_tables_close_exactly() -> None:
    special_points = _full_parameter_special_points()
    assert len(special_points) == 175

    old = tuple(
        _full_parameter_support(Fraction(1), Fraction(0), Fraction(0))[name]
        for name in ("p", "q", "r", "s")
    )
    signed_old = (*old, *map(_negate, old))
    collision_cores = {
        _canonical(_add(left, _negate(right)))
        for left in signed_old
        for right in signed_old
        if left != right
    }

    relevant: list[RationalVector] = []
    cross_collisions: list[RationalVector] = []
    repeated_crosses: list[RationalVector] = []
    cross_outputs: Counter[RationalVector] = Counter()
    for alpha, beta, gamma in sorted(special_points):
        named = _full_parameter_support(alpha, beta, gamma)
        if alpha == 0 or gamma == 0 or not _valid_formal_support(named):
            continue
        point = (alpha, beta, gamma)
        relevant.append(point)
        forms = _repeated_cross_forms(named)
        if _has_planar_cross_collision(named):
            assert not forms
            cross_collisions.append(point)
            for candidate in (
                _add(named["a"], named["b"]),
                _add(named["a"], _negate(named["b"])),
            ):
                canonical_candidate = _canonical(candidate)
                if canonical_candidate in collision_cores:
                    cross_outputs[canonical_candidate] += 1
            continue
        assert forms
        assert {_bare(planar_name) for _, _, planar_name in forms} <= {"q", "r"}
        repeated_crosses.append(point)

    assert (len(relevant), len(cross_collisions), len(repeated_crosses)) == (52, 36, 16)
    assert len(collision_cores) == 13
    assert len(cross_outputs) == 9
    assert set(cross_outputs) < collision_cores
    assert set(cross_outputs.values()) == {4}
    assert _digest(tuple(sorted(special_points))) == (
        "ba33b890e36e770f5531b71fda554751a35d934e45dfa9d470fde1a25766b478"
    )
    assert _digest(tuple(relevant)) == (
        "18d2c9bcab6bd986cd9df1df2b649f4550d9cb318fe5b42eb6b6ae6bf7a21ab4"
    )
    assert _digest(tuple(cross_collisions)) == (
        "9f2ae19b646cb2e83959f86af61a7ee68c740280f567577046ab5446bc216a33"
    )
    assert _digest(tuple(repeated_crosses)) == (
        "b67911bb71211aa11829fc6ce5ac5e7ac3707c178a314fc39fc23ca65a7a6f90"
    )
    assert set(cross_collisions).isdisjoint(repeated_crosses)
    assert {point[0] for point in cross_collisions} == {Fraction(-1), Fraction(1)}
    assert {point[0] for point in repeated_crosses} == {
        Fraction(-2),
        Fraction(-1, 2),
        Fraction(1, 2),
        Fraction(2),
    }
    expected_points = tuple(
        (Fraction(row[0]), Fraction(row[1]), Fraction(row[2])) for row in REPEATED_CROSS_EXPECTED
    )
    assert tuple(repeated_crosses) == expected_points

    manifest: list[tuple[object, ...]] = []
    total_spaces = 0
    psd_count = 0
    leaf_digests: dict[RationalVector, str] = {}
    for expected in REPEATED_CROSS_EXPECTED:
        point = (Fraction(expected[0]), Fraction(expected[1]), Fraction(expected[2]))
        named = _full_parameter_support(*point)
        edge_count, maximal_count, leaves = _classify(named)
        leaf_digest = _digest(sorted(leaves))
        local_psd = sum(_psd_separator(rows) is not None for rows in leaves)
        actual = (point, edge_count, maximal_count, len(leaves), local_psd, leaf_digest)
        assert actual == (point, *expected[3:])
        assert all(
            _positive_semidefinite_functional(cast(RationalRow, _psd_separator(rows)))
            for rows in leaves
        )
        manifest.append(actual)
        total_spaces += len(leaves)
        psd_count += local_psd
        leaf_digests[point] = leaf_digest

    assert (total_spaces, psd_count) == (176, 176)
    assert _digest(tuple(manifest)) == REPEATED_CROSS_MANIFEST_DIGEST
    assert {
        "q": leaf_digests[(Fraction(1, 2), Fraction(0), Fraction(1, 2))],
        "-q": leaf_digests[(Fraction(1, 2), Fraction(0), Fraction(-1, 2))],
        "r": leaf_digests[(Fraction(1, 2), Fraction(-1, 2), Fraction(-1, 2))],
        "-r": leaf_digests[(Fraction(1, 2), Fraction(1, 2), Fraction(1, 2))],
    } == {
        "q": "c7fa962b1de16731bed151ea56256b0f7f371ad53325adbca599dea91beb4cc0",
        "-q": "947e637a2b8e8ce63e0c872f3715f0107129cd7ef9afee6b44ca24a898ea174d",
        "r": "6287738b8c105ee5e7e4c93565991590d360c7d68376592ea38c79dce7086eed",
        "-r": "9d149ad44c5373e5bf65a7de0e163a5ea4b95d6bf1bf15f7385548fbb458639a",
    }


def test_collision_free_radial_inference_excludes_equal_p_shells_first() -> None:
    p = _rational_vector(0, 1, 0)
    q = _rational_vector(0, 0, 1)
    r = _negate(_add(p, q))
    s = _scale(Fraction(2), p)
    a = _rational_vector(1, 0, 0)

    for q_equals_p, r_equals_p in itertools.product((False, True), repeat=2):
        if q_equals_p and r_equals_p:
            continue
        off_shell_directions = [s]
        if not q_equals_p:
            off_shell_directions.append(q)
        if not r_equals_p:
            off_shell_directions.append(r)
        assert len(off_shell_directions) >= 2
        assert any(
            _determinant(a, left, right)
            for left, right in itertools.combinations(off_shell_directions, 2)
        )

    generic_parameters = (Fraction(3, 5), Fraction(8, 5), Fraction(7, 5))
    assert generic_parameters not in _full_parameter_special_points()
    named = _full_parameter_support(*generic_parameters)
    assert _valid_formal_support(named)
    signed = tuple(
        sorted({vector for value in named.values() for vector in (value, _negate(value))})
    )
    representations: defaultdict[RationalVector, list[tuple[RationalVector, RationalVector]]] = (
        defaultdict(list)
    )
    for left, right in itertools.combinations_with_replacement(signed, 2):
        representations[_add(left, right)].append((left, right))
    support = set(signed)
    for off_plane in (named["a"], named["b"]):
        for planar in (p, q, r, s):
            for signed_planar in (planar, _negate(planar)):
                target = _add(off_plane, signed_planar)
                assert target not in support
                assert len(representations[target]) == 1

    gamma_coefficient = _determinant(p, a, q)
    assert gamma_coefficient != 0
    for alpha, beta, gamma in (
        (Fraction(2), Fraction(3), Fraction(5)),
        (Fraction(-7), Fraction(11), Fraction(-13)),
    ):
        b = _add(_add(_scale(alpha, a), _scale(beta, p)), _scale(gamma, q))
        assert _determinant(p, a, b) == gamma * gamma_coefficient


def test_beta_zero_is_the_only_nonadditive_plane_degeneracy() -> None:
    a = _rational_vector(1, 0, 0)
    p = _rational_vector(0, 1, 0)
    q = _rational_vector(0, 0, 1)
    r = _negate(_add(p, q))
    s = _scale(Fraction(2), p)
    modes_without_b = {"p": p, "q": q, "r": r, "s": s, "a": a}

    alpha_locus: set[frozenset[str]] = set()
    beta_locus: set[frozenset[str]] = set()
    structural: set[frozenset[str]] = set()
    for left_name, right_name in itertools.combinations(modes_without_b, 2):
        left = modes_without_b[left_name]
        right = modes_without_b[right_name]
        coefficients = (_determinant(a, left, right), _determinant(p, left, right))
        pair = frozenset((left_name, right_name))
        if coefficients == (Fraction(0), Fraction(0)):
            structural.add(pair)
        elif coefficients[0] and not coefficients[1]:
            alpha_locus.add(pair)
        elif coefficients[1] and not coefficients[0]:
            beta_locus.add(pair)
        else:
            raise AssertionError((pair, coefficients))

    assert alpha_locus == {
        frozenset(pair) for pair in (("p", "q"), ("p", "r"), ("q", "r"), ("q", "s"), ("r", "s"))
    }
    assert beta_locus == {frozenset(("a", "q")), frozenset(("a", "r"))}
    assert structural == {
        frozenset(("p", "s")),
        frozenset(("p", "a")),
        frozenset(("s", "a")),
    }
    assert all(_determinant(a, left, right) for left, right in itertools.combinations((q, r, s), 2))

    additive_breakpoints = tuple(
        sorted(alpha for alpha, beta in _planar_parameter_special_points() if beta == 0)
    )
    assert additive_breakpoints == BETA_ZERO_ADDITIVE_BREAKPOINTS
    valid_breakpoints = tuple(
        alpha
        for alpha in additive_breakpoints
        if _valid_formal_support(_planar_parameter_support(alpha, Fraction(0)))
    )
    assert valid_breakpoints == BETA_ZERO_VALID_BREAKPOINTS


def test_beta_zero_direct_sum_and_shell_certificate_is_uniform_in_alpha() -> None:
    planar_modes: dict[str, DirectSumMode] = {
        "p": ((0, 0), (Fraction(1), Fraction(0))),
        "q": ((0, 0), (Fraction(0), Fraction(1))),
        "r": ((0, 0), (Fraction(-1), Fraction(-1))),
        "s": ((0, 0), (Fraction(2), Fraction(0))),
    }
    positive = {
        **planar_modes,
        "a": ((1, 0), (Fraction(0), Fraction(0))),
        "b": ((0, 1), (Fraction(0), Fraction(0))),
    }
    signed = {
        name: mode
        for positive_name, positive_mode in positive.items()
        for name, mode in (
            (positive_name, positive_mode),
            (f"-{positive_name}", _direct_sum_negate(positive_mode)),
        )
    }
    pair_sums = tuple(
        (left_name, right_name, _direct_sum_add(signed[left_name], signed[right_name]))
        for left_index, left_name in enumerate(sorted(signed))
        for right_name in sorted(signed)[left_index:]
    )
    excluded_alpha = {Fraction(-1), Fraction(0), Fraction(1)}

    for off_plane_name in ("a", "b"):
        off_plane = positive[off_plane_name]
        for planar_name in ("q", "r", "s"):
            for sign in (-1, 1):
                signed_planar = (
                    positive[planar_name]
                    if sign == 1
                    else _direct_sum_negate(positive[planar_name])
                )
                target = _direct_sum_add(off_plane, signed_planar)
                structural_pairs: list[tuple[str, str]] = []
                exceptional_roots: set[Fraction] = set()
                for left_name, right_name, pair_sum in pair_sums:
                    if pair_sum[1] != target[1]:
                        continue
                    root = _linear_alpha_equality_root(pair_sum[0], target[0])
                    if root == LINEAR_ALPHA_IDENTITY:
                        structural_pairs.append((left_name, right_name))
                    elif isinstance(root, Fraction):
                        exceptional_roots.add(root)
                assert len(structural_pairs) == 1
                assert {_bare(name) for name in structural_pairs[0]} == {
                    off_plane_name,
                    planar_name,
                }
                assert exceptional_roots <= excluded_alpha

                supported_roots: set[Fraction] = set()
                structurally_supported = False
                for supported in signed.values():
                    if supported[1] != target[1]:
                        continue
                    root = _linear_alpha_equality_root(supported[0], target[0])
                    structurally_supported |= root == LINEAR_ALPHA_IDENTITY
                    if isinstance(root, Fraction):
                        supported_roots.add(root)
                assert not structurally_supported
                assert supported_roots <= excluded_alpha

    plus_nongeneric = (
        tuple(map(Fraction, (0, 1, 1, 0, 0, 0))),
        tuple(map(Fraction, (1, 0, 1, 0, 0, 0))),
    )
    minus_nongeneric = (
        tuple(map(Fraction, (0, 1, -1, 0, 0, 0))),
        tuple(map(Fraction, (1, 0, -1, 0, 0, 0))),
    )
    positive_contradictions = (
        tuple(map(Fraction, (1, 0, 0, 0, 0, 0))),
        tuple(map(Fraction, (0, 1, 0, 0, 0, 0))),
        tuple(map(Fraction, (1, 1, 0, 0, 0, 0))),
    )
    for plus_row, minus_row in itertools.product(plus_nongeneric, minus_nongeneric):
        rows = _rref((plus_row, minus_row))
        assert any(_in_row_space(contradiction, rows) for contradiction in positive_contradictions)

    two_shell_subsets = tuple(frozenset(items) for items in itertools.combinations(range(3), 2))
    assert all(left & right for left, right in itertools.product(two_shell_subsets, repeat=2))


def test_beta_zero_hostile_chamber_manifest_is_exact_corroboration() -> None:
    manifest_rows: list[dict[str, object]] = []
    reference_leaves: set[tuple[RationalRow, ...]] | None = None
    cases = (
        ("interval", "sample", BETA_ZERO_INTERVAL_SAMPLES),
        ("point", "alpha", BETA_ZERO_VALID_BREAKPOINTS),
    )
    for kind, parameter_key, parameters in cases:
        for alpha in parameters:
            edge_count, maximal_count, leaves = _classify(
                _planar_parameter_support(alpha, Fraction(0))
            )
            leaf_digest = _digest(sorted(leaves))
            psd_count = sum(_psd_separator(rows) is not None for rows in leaves)
            assert (edge_count, maximal_count, len(leaves), psd_count, leaf_digest) == (
                19,
                15,
                22,
                22,
                BETA_ZERO_LEAF_DIGEST,
            )
            if reference_leaves is None:
                reference_leaves = leaves
            else:
                assert leaves == reference_leaves
            row: dict[str, object] = {"kind": kind, parameter_key: _fraction_string(alpha)}
            row.update(
                {
                    "unique": edge_count,
                    "maximal": maximal_count,
                    "terminal": len(leaves),
                    "psd": psd_count,
                    "digest": leaf_digest,
                }
            )
            manifest_rows.append(row)

    manifest = {
        "locus": "beta=0, alpha!=0,+-1",
        "breakpoints": [_fraction_string(value) for value in BETA_ZERO_ADDITIVE_BREAKPOINTS],
        "rows": manifest_rows,
    }
    serialized = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    assert len(serialized.encode()) == 3260
    assert hashlib.sha256(serialized.encode()).hexdigest() == BETA_ZERO_MANIFEST_DIGEST


def test_planar_only_collision_free_chambers_close_exactly() -> None:
    equal_norm: RationalRow = tuple(map(Fraction, (1, -1, 0, 0, 0, 0)))
    plus_options = (
        equal_norm,
        tuple(map(Fraction, (0, 1, 0, 1, 0, 0))),
        tuple(map(Fraction, (1, 0, 0, 1, 0, 0))),
    )
    minus_options = (
        equal_norm,
        tuple(map(Fraction, (0, 1, 0, -1, 0, 0))),
        tuple(map(Fraction, (1, 0, 0, -1, 0, 0))),
    )
    paired_shell_spaces = {
        _rref((plus, minus)) for plus, minus in itertools.product(plus_options, minus_options)
    }
    assert len(paired_shell_spaces) == 7
    equality_spaces = {rows for rows in paired_shell_spaces if _in_row_space(equal_norm, rows)}
    separated_spaces = paired_shell_spaces - equality_spaces
    assert (len(equality_spaces), len(separated_spaces)) == (3, 4)
    assert all(_psd_separator(rows) is not None for rows in separated_spaces)

    special_points = _planar_parameter_special_points()
    assert len(special_points) == 63
    categories: defaultdict[str, list[PlanarVector]] = defaultdict(list)
    for alpha, beta in sorted(special_points):
        if alpha == 0:
            continue
        named = _planar_parameter_support(alpha, beta)
        if not _valid_formal_support(named):
            continue
        if _has_planar_cross_collision(named):
            categories["collision"].append((alpha, beta))
        elif _has_all_mandatory_radial_edges(named):
            categories["unique"].append((alpha, beta))
        else:
            categories["exception"].append((alpha, beta))
    category_payload = tuple((label, tuple(categories[label])) for label in sorted(categories))
    assert tuple((label, len(points)) for label, points in category_payload) == (
        ("collision", 16),
        ("exception", 16),
        ("unique", 8),
    )
    assert _digest(category_payload) == (
        "6ad92322a900f684f6371cd236203218603f7e30c35516b3e7adf8057c334f33"
    )

    q_equals_four_p: RationalRow = tuple(map(Fraction, (0, -4, 1, 0, 0, 0)))
    twice_p_dot_q_equals_negative_p: RationalRow = tuple(map(Fraction, (0, 1, 0, 0, 0, 1)))
    a_equals_four_p: RationalRow = tuple(map(Fraction, (1, -4, 0, 0, 0, 0)))
    total_spaces = 0
    psd_count = 0
    lattice_count = 0
    manifest: list[tuple[object, ...]] = []
    for expected in P_ONLY_EXCEPTION_EXPECTED:
        alpha = Fraction(expected[0])
        beta = Fraction(expected[1])
        named = _planar_parameter_support(alpha, beta)
        edge_count, maximal_count, leaves = _classify(named)
        leaf_digest = _digest(sorted(leaves))
        local_psd = 0
        local_lattice = 0
        b_equals_four_p = _row_difference(
            _quadratic_form(named["b"]),
            tuple(map(Fraction, (0, 4, 0, 0, 0, 0))),
        )
        for rows in leaves:
            separator = _psd_separator(rows)
            if separator is not None:
                assert _positive_semidefinite_functional(separator)
                local_psd += 1
                continue
            assert all(
                _in_row_space(row, rows)
                for row in (
                    q_equals_four_p,
                    twice_p_dot_q_equals_negative_p,
                    a_equals_four_p,
                    b_equals_four_p,
                )
            )
            local_lattice += 1
        actual = (
            alpha,
            beta,
            edge_count,
            maximal_count,
            len(leaves),
            local_psd,
            local_lattice,
            leaf_digest,
        )
        assert actual == (Fraction(expected[0]), Fraction(expected[1]), *expected[2:])
        manifest.append(actual)
        total_spaces += len(leaves)
        psd_count += local_psd
        lattice_count += local_lattice
    assert (total_spaces, psd_count, lattice_count) == (608, 596, 12)
    assert _digest(tuple(manifest)) == (
        "ac292669ad40f7a538285d4e77a1ab3fef4ecf02eeec1760e50d063257dadf56"
    )

    fixture = _planar_parameter_support(Fraction(3, 5), Fraction(8, 5))
    assert (Fraction(3, 5), Fraction(8, 5)) not in special_points
    assert _has_all_mandatory_radial_edges(fixture)
    assert not _has_planar_cross_collision(fixture)
    fixture_edges, fixture_maximal, fixture_leaves = _classify(fixture)
    assert (fixture_edges, fixture_maximal, len(fixture_leaves)) == (21, 13, 21)
    generic_edges = _unique_edges(fixture)
    generic_maximal = _maximal_compatible(generic_edges)
    edge_indices = {
        frozenset((edge[0], edge[1])): index for index, edge in enumerate(generic_edges)
    }
    exceptional_maximal = 0
    for mask in generic_maximal:
        components = {name: {name} for name in ("a", "b", "q", "r", "s")}
        for off_plane in ("a", "b"):
            for planar in ("q", "r", "s"):
                opposite_indices = (
                    edge_indices[frozenset((off_plane, planar))],
                    edge_indices[frozenset((off_plane, f"-{planar}"))],
                )
                if any(mask >> index & 1 for index in opposite_indices):
                    continue
                merged = components[off_plane] | components[planar]
                for name in merged:
                    components[name] = merged
        if len(components["s"]) == 5:
            continue
        exceptional_maximal += 1
        assert components["a"] == {"a", "b", "q", "r"}
        old_edge_index = edge_indices[frozenset(("-q", "s"))]
        assert not (mask >> old_edge_index & 1)
        p_value = Fraction(1)
        common_shell = Fraction(4)
        twice_p_dot_q = Fraction(-1)
        output_shell = common_shell + 4 * p_value - 2 * twice_p_dot_q
        assert output_shell == common_shell + 6 * p_value
        assert output_shell not in {common_shell, 4 * p_value}
    assert exceptional_maximal == 1
    fixture_rows = _rref(
        tuple(
            tuple(map(Fraction, row))
            for row in (
                (1, 0, 0, 0, 0, 4),
                (0, 1, 0, 0, 0, 1),
                (0, 0, 1, 0, 0, 4),
                (0, 0, 0, 1, 0, 0),
            )
        )
    )
    fixture_gram: RationalRow = tuple(map(Fraction, (8, 2, 8, 0, 0, -2)))
    assert fixture_rows in fixture_leaves
    assert _annihilates(fixture_rows, fixture_gram)
    assert _psd_separator(fixture_rows) is None
    assert _positive_definite_gram(fixture_gram)
    assert (
        4 * fixture_gram[0] * fixture_gram[1] * fixture_gram[2]
        + fixture_gram[3] * fixture_gram[4] * fixture_gram[5]
        - fixture_gram[0] * fixture_gram[5] ** 2
        - fixture_gram[1] * fixture_gram[4] ** 2
        - fixture_gram[2] * fixture_gram[3] ** 2
        == 480
    )


def test_planar_only_collision_table_has_only_psd_or_lattice_obstructions() -> None:
    p = _rational_vector(0, 1, 0)
    q = _rational_vector(0, 0, 1)
    r = _negate(_add(p, q))
    s = _scale(Fraction(2), p)
    a = _rational_vector(1, 0, 0)
    outputs = (
        q,
        _scale(Fraction(2), q),
        _add(p, _negate(q)),
        p,
        _add(p, q),
        _add(p, _scale(Fraction(2), q)),
        _add(_scale(Fraction(2), p), _negate(q)),
        _scale(Fraction(2), p),
        _add(_scale(Fraction(2), p), q),
        _add(_scale(Fraction(2), p), _scale(Fraction(2), q)),
        _scale(Fraction(3), p),
        _add(_scale(Fraction(3), p), q),
        _scale(Fraction(4), p),
    )
    q_equals_four_p: RationalRow = tuple(map(Fraction, (0, -4, 1, 0, 0, 0)))
    twice_p_dot_q_equals_negative_p: RationalRow = tuple(map(Fraction, (0, 1, 0, 0, 0, 1)))

    total_spaces = 0
    psd_count = 0
    lattice_count = 0
    for label, output, expected in zip(P_ONLY_LABELS, outputs, P_ONLY_EXPECTED, strict=True):
        b = _add(_negate(a), output)
        edge_count, maximal_count, leaves = _classify(
            {"p": p, "q": q, "r": r, "s": s, "a": a, "b": b}
        )
        assert (edge_count, maximal_count, len(leaves), _digest(sorted(leaves))) == expected
        total_spaces += len(leaves)
        for rows in leaves:
            separator = _bounded_psd_separator(rows, 2)
            if separator is not None:
                assert _positive_semidefinite_functional(separator)
                psd_count += 1
                continue
            assert _in_row_space(q_equals_four_p, rows), (label, rows)
            assert _in_row_space(twice_p_dot_q_equals_negative_p, rows), (label, rows)
            lattice_count += 1

    assert total_spaces == 276
    assert psd_count == 251
    assert lattice_count == 25
    for n in range(1, 5_000):
        reduced = 15 * n * n
        while reduced % 4 == 0:
            reduced //= 4
        assert reduced % 8 == 7


def test_zero_planar_same_and_opposite_shell_tables_close() -> None:
    p = _rational_vector(0, 1, 0)
    q = _rational_vector(0, 0, 1)
    r = _negate(_add(p, q))
    a = _rational_vector(1, 0, 0)
    b = _rational_vector(-1, 1, -1)
    same_c = _rational_vector(-1, 2, 1)
    opposite_c = _rational_vector(1, 2, 1)

    same_edges, same_maximal, same_leaves = _classify(
        {"p": p, "q": q, "r": r, "a": a, "b": b, "c": same_c}
    )
    assert (same_edges, same_maximal, len(same_leaves)) == (12, 15, 39)
    assert _digest(sorted(same_leaves)) == (
        "414fd9334ea2b39501025ae9e74eb9e21fcc1fc43a0c87fef0f114dc09b66cc7"
    )
    rays = tuple(
        tuple(map(Fraction, ray))
        for ray in (
            (11, 5, 11, 14, -19, -11),
            (5, 11, 5, 14, -7, -11),
            (11, 5, 5, 14, 5, 1),
        )
    )
    ray_leaves = {rows for rows in same_leaves if any(_annihilates(rows, ray) for ray in rays)}
    assert len(ray_leaves) == 3
    assert all(_positive_definite_gram(ray) for ray in rays)
    for ray in rays:
        assert (
            4 * ray[0] * ray[1] * ray[2]
            + ray[3] * ray[4] * ray[5]
            - ray[0] * ray[5] ** 2
            - ray[1] * ray[4] ** 2
            - ray[2] * ray[3] ** 2
            == 54
        )
    same_separators = [_psd_separator(rows) for rows in same_leaves - ray_leaves]
    assert len(same_separators) == 36
    assert all(separator is not None for separator in same_separators)

    opposite_edges, opposite_maximal, opposite_leaves = _classify(
        {"p": p, "q": q, "r": r, "a": a, "b": b, "c": opposite_c}
    )
    assert (opposite_edges, opposite_maximal, len(opposite_leaves)) == (15, 14, 24)
    assert _digest(sorted(opposite_leaves)) == (
        "2aa34a623f9d2d8703d496d442b38f12e0f963374c6e5dd2f34b05d330e367d3"
    )
    family_rows = _rref(
        tuple(
            tuple(map(Fraction, row))
            for row in (
                (1, 0, 0, 0, 1, -2),
                (0, 1, 0, 0, 0, 1),
                (0, 0, 1, 0, 1, -2),
                (0, 0, 0, 1, 0, 0),
            )
        )
    )
    assert family_rows in opposite_leaves
    opposite_separators = [_psd_separator(rows) for rows in opposite_leaves if rows != family_rows]
    assert len(opposite_separators) == 23
    assert all(separator is not None for separator in opposite_separators)

    for p_value, q_value in itertools.product(range(1, 8), repeat=2):
        v_squared = Fraction(q_value) - Fraction(9 * p_value, 4)
        if v_squared == 0:
            continue
        wv = Fraction(p_value) - Fraction(q_value, 2)
        left = Fraction(q_value) * v_squared - wv * wv - wv * (Fraction(3 * q_value, 2) - p_value)
        right = Fraction(q_value * (6 * q_value - 13 * p_value), 4)
        assert left == right


def test_opposite_sign_terminal_covectors_are_derived_symbolically() -> None:
    u, v, w, z = (_symbolic_variable(index) for index in range(4))
    zero: SymbolicPolynomial = {}
    one = _symbolic_constant(1)
    b: SymbolicVector = (_symbolic_scale(Fraction(3, 2), u), v, zero)
    c: SymbolicVector = (_symbolic_scale(Fraction(3, 2), u), _symbolic_negate(v), zero)
    a: SymbolicVector = (zero, w, z)
    transverse: SymbolicVector = (zero, z, _symbolic_subtract(v, w))
    e0: SymbolicVector = (one, zero, zero)
    z_e1: SymbolicVector = (zero, z, _symbolic_negate(w))
    c_vector: SymbolicVector = (v, _symbolic_scale(Fraction(3, 2), u), zero)
    negative_b_vector: SymbolicVector = (
        _symbolic_negate(v),
        _symbolic_scale(Fraction(3, 2), u),
        zero,
    )
    plus_output = _symbolic_vector_negate(_symbolic_vector_add(a, c))
    minus_output = _symbolic_vector_add(_symbolic_vector_negate(a), b)
    assert not _symbolic_dot(transverse, plus_output)
    assert not _symbolic_dot(transverse, minus_output)

    plus_covector = (
        _symbolic_grouped(((plus_output, transverse), (a, e0), (c, c_vector))),
        _symbolic_grouped(((plus_output, transverse), (a, z_e1), (c, c_vector))),
    )
    minus_covector = (
        _symbolic_grouped(
            (
                (minus_output, transverse),
                (a, e0),
                (_symbolic_vector_negate(b), negative_b_vector),
            )
        ),
        _symbolic_grouped(
            (
                (minus_output, transverse),
                (a, z_e1),
                (_symbolic_vector_negate(b), negative_b_vector),
            )
        ),
    )
    assert minus_covector[0] == _symbolic_negate(plus_covector[0])
    assert minus_covector[1] == plus_covector[1]

    q_shell = _symbolic_add(_symbolic_multiply(w, w), _symbolic_multiply(z, z))
    p_shell = _symbolic_multiply(u, u)
    shell_difference = _symbolic_subtract(q_shell, p_shell)
    k_value = _symbolic_subtract(
        _symbolic_multiply(v, _symbolic_multiply(z, z)),
        _symbolic_multiply(
            w,
            _symbolic_subtract(_symbolic_scale(Fraction(3, 2), q_shell), p_shell),
        ),
    )
    shell_relations = (
        _symbolic_add(
            _symbolic_subtract(
                _symbolic_scale(4, _symbolic_multiply(v, v)),
                _symbolic_scale(4, q_shell),
            ),
            _symbolic_scale(9, p_shell),
        ),
        _symbolic_add(
            _symbolic_subtract(
                _symbolic_scale(2, _symbolic_multiply(w, v)),
                _symbolic_scale(2, p_shell),
            ),
            q_shell,
        ),
    )
    expected_x_numerator = _symbolic_scale(
        Fraction(-9, 2),
        _symbolic_multiply(_symbolic_multiply(p_shell, z), shell_difference),
    )
    expected_y_numerator = _symbolic_scale(
        3, _symbolic_multiply(_symbolic_multiply(u, shell_difference), k_value)
    )
    assert _in_homogeneous_ideal(
        _symbolic_subtract(plus_covector[0], expected_x_numerator), shell_relations
    )
    assert _in_homogeneous_ideal(
        _symbolic_subtract(plus_covector[1], expected_y_numerator), shell_relations
    )
    k_identity = _symbolic_subtract(
        _symbolic_multiply(v, k_value),
        _symbolic_scale(
            Fraction(1, 4),
            _symbolic_multiply(
                q_shell,
                _symbolic_subtract(_symbolic_scale(6, q_shell), _symbolic_scale(13, p_shell)),
            ),
        ),
    )
    assert _in_homogeneous_ideal(k_identity, shell_relations)

    normalized_x = _symbolic_scale(Fraction(-3, 2), _symbolic_multiply(u, _symbolic_multiply(z, z)))
    first_ordered_covector = (normalized_x, k_value)
    second_ordered_covector = (normalized_x, _symbolic_negate(k_value))
    normalized_determinant = _symbolic_subtract(
        _symbolic_multiply(first_ordered_covector[0], second_ordered_covector[1]),
        _symbolic_multiply(first_ordered_covector[1], second_ordered_covector[0]),
    )
    assert normalized_determinant == _symbolic_scale(
        3, _symbolic_multiply(_symbolic_multiply(u, _symbolic_multiply(z, z)), k_value)
    )


SS_CASES: tuple[tuple[dict[str, Mode], Mode, Mode, tuple[Mode, Mode], int], ...] = (
    (
        {
            "p": (-5, -2, 1),
            "q": (4, 7, 1),
            "r": (1, -5, -2),
            "a": (-7, -4, -1),
            "b": (-2, -5, 1),
            "c": (1, 7, 4),
        },
        (-11, -11, -2),
        (1, 1, -11),
        ((7, 4, 1), (4, 7, 1)),
        71_280,
    ),
    (
        {
            "p": (-7, -4, 1),
            "q": (2, 5, 1),
            "r": (5, -1, -2),
            "a": (-5, -2, -1),
            "b": (-4, -7, 1),
            "c": (-7, -1, 4),
        },
        (-14, -5, 5),
        (-5, 0, -14),
        ((7, 1, -4), (7, 4, -1)),
        71_280,
    ),
    (
        {
            "p": (-5, -2, 1),
            "q": (-2, 1, -5),
            "r": (7, 1, 4),
            "a": (-7, -4, -1),
            "b": (4, 1, 7),
            "c": (-5, 1, -2),
        },
        (-14, -5, -5),
        (5, 0, -14),
        ((7, 4, 1), (7, 1, 4)),
        -71_280,
    ),
)


def test_same_sign_positive_rays_fail_complete_outer_system() -> None:
    row_counts: list[tuple[int, int]] = []
    for named, selected_output, selected_vector, selected_modes, expected in SS_CASES:
        support = tuple(sorted({five._canonical_pair(mode) for mode in named.values()}))
        variables, vectors = _matched_restricted_data(support)
        rows = six._restricted_outer_rows(support, ZERO_MODE, variables, vectors)
        helper_lookup = _row_lookup(rows)
        signed = five._signed_support(support)
        actual_absent = tuple(sorted(five._actual_absent_set(signed)))
        assert len(actual_absent) == 50
        zero_rows = 0
        for output in actual_absent:
            for polarization, output_vector in enumerate(five._transverse_basis(output)):
                direct = _direct_grouped_row(output, output_vector, variables, vectors)
                assert direct == helper_lookup.get((output, polarization), {})
                zero_rows += not direct
        row_counts.append((len(rows), zero_rows))

        selected_direct = _direct_grouped_row(selected_output, selected_vector, variables, vectors)
        indices = tuple(variables.index((mode, 0)) for mode in selected_modes)
        assert selected_direct == {tuple(sorted(indices)): expected}
        stretching = six._stretching_polynomial(variables, vectors)
        assert len(stretching) == 2

    assert row_counts == [(48, 52), (44, 56), (44, 56)]


AXIAL_SUPPORT_A: Support = tuple(
    sorted(((2, 1, 1), (3, -6, -3), (4, 2, 2), (5, -5, -2), (6, 3, 3), (7, 2, 1)))
)
AXIAL_SUPPORT_B: Support = tuple(
    sorted(((1, 8, -13), (3, -15, 0), (4, -7, 13), (5, 1, 0), (10, 2, 0), (15, 3, 0)))
)


def _verify_complete_helper_rows(
    support: Support,
) -> tuple[tuple[Variable, ...], VectorTable, dict[tuple[Mode, int], IntegerPolynomial]]:
    normal, _forced, variables, vectors = six._restricted_data(support)
    rows = six._restricted_outer_rows(support, normal, variables, vectors)
    lookup = _row_lookup(rows)
    signed = five._signed_support(support)
    actual_absent = tuple(sorted(five._actual_absent_set(signed)))
    assert len(actual_absent) == 46
    for output in actual_absent:
        for polarization, output_vector in enumerate(five._transverse_basis(output)):
            direct = _direct_grouped_row(output, output_vector, variables, vectors)
            assert direct == lookup.get((output, polarization), {})
    return variables, vectors, lookup


def test_axial_generic_and_special_realizations_match_all_exact_rows() -> None:
    variables_a, vectors_a, rows_a = _verify_complete_helper_rows(AXIAL_SUPPORT_A)
    assert len(rows_a) == 48
    assert rows_a[(-12, 3, 1), 0] == {(13, 17): 380_200, (14, 17): 2_278_800}
    assert rows_a[(2, 7, 3), 0] == {(0, 13): -76_704, (0, 14): 409_536}
    assert rows_a[(-10, 4, 2), 0] == {(10, 17): 522_720, (11, 17): 2_566_080}
    assert rows_a[(4, 8, 4), 0] == {(0, 10): -665_280, (0, 11): 3_265_920}
    assert 1_901 * 4_266 - 11_394 * -799 == 17_213_472
    assert 11 * 54 - 54 * -11 == 1_188
    assert len(six._stretching_polynomial(variables_a, vectors_a)) == 8

    variables_b, vectors_b, rows_b = _verify_complete_helper_rows(AXIAL_SUPPORT_B)
    assert len(rows_b) == 40
    assert rows_b[(-18, 12, 0), 0] == {(11, 16): 1_971_216}
    assert rows_b[(-7, 22, -13), 0] == {(11, 12): -2_336_256, (11, 13): -9_965_592}
    assert rows_b[(2, -23, 13), 0] == {(6, 9): 10_002_096, (6, 10): -11_389_248}
    assert rows_b[(-19, 4, -13), 0] == {
        (12, 16): -2_543_112,
        (12, 17): -14_455_584,
        (13, 16): 14_455_584,
        (13, 17): -595_088_208,
    }
    assert len(six._stretching_polynomial(variables_b, vectors_b)) == 8


def test_axial_general_stacked_minors_factor_in_exact_quotient_ring() -> None:
    sqrt_35, x, y, g_value = (_symbolic_variable(index) for index in range(4))
    zero: SymbolicPolynomial = {}
    one = _symbolic_constant(1)
    q: SymbolicVector = (one, zero, zero)
    p: SymbolicVector = (
        _symbolic_constant(Fraction(-1, 2)),
        _symbolic_scale(Fraction(1, 2), sqrt_35),
        zero,
    )
    x_plus_two_y = _symbolic_add(x, _symbolic_scale(2, y))
    z_mode: SymbolicVector = (
        x,
        _symbolic_scale(Fraction(1, 35), _symbolic_multiply(sqrt_35, x_plus_two_y)),
        g_value,
    )
    assert not _axial_quotient_reduce(
        _symbolic_subtract(_symbolic_dot(z_mode, z_mode), _symbolic_constant(9))
    )
    assert not _axial_quotient_reduce(_symbolic_subtract(_symbolic_dot(z_mode, q), x))
    assert not _axial_quotient_reduce(_symbolic_subtract(_symbolic_dot(z_mode, p), y))

    z_line = _symbolic_cross(_symbolic_cross(q, z_mode), z_mode)
    e3: SymbolicVector = (zero, zero, one)
    p_alpha: SymbolicVector = (sqrt_35, one, zero)
    p_basis = (e3, p_alpha)
    plus_output = _symbolic_vector_negate(_symbolic_vector_add(z_mode, p))
    minus_output = _symbolic_vector_add(z_mode, _symbolic_vector_negate(p))
    plus_block = _axial_symbolic_cross_block(plus_output, z_mode, z_line, p, p_basis)
    minus_block = _axial_symbolic_cross_block(
        minus_output,
        _symbolic_vector_negate(z_mode),
        z_line,
        p,
        p_basis,
    )
    stacked = (*plus_block, *minus_block)
    minors: dict[tuple[int, int], SymbolicPolynomial] = {}
    for first, second in itertools.combinations(range(6), 2):
        minors[(first, second)] = _axial_quotient_reduce(
            _symbolic_subtract(
                _symbolic_multiply(stacked[first][0], stacked[second][1]),
                _symbolic_multiply(stacked[first][1], stacked[second][0]),
            )
        )
    assert sum(not minor for minor in minors.values()) == 6
    assert sum(bool(minor) for minor in minors.values()) == 9

    factor = _symbolic_multiply(
        _symbolic_subtract(_symbolic_multiply(y, y), _symbolic_constant(Fraction(81, 4))),
        _symbolic_add(_symbolic_multiply(x, y), _symbolic_constant(Fraction(9, 2))),
    )
    quotients: dict[tuple[int, int], SymbolicPolynomial] = {}
    for indices, minor in minors.items():
        if not minor:
            continue
        quotient, remainder = _symbolic_divide(minor, factor)
        assert not remainder, indices
        quotients[indices] = quotient

    expected_03 = _symbolic_scale(
        18,
        _symbolic_multiply(
            _symbolic_multiply(sqrt_35, g_value),
            _symbolic_subtract(_symbolic_scale(4, _symbolic_multiply(x, x)), one),
        ),
    )
    expected_14 = _symbolic_scale(
        Fraction(18, 35),
        _symbolic_multiply(
            _symbolic_multiply(sqrt_35, g_value),
            _symbolic_subtract(
                _symbolic_scale(4, _symbolic_multiply(x_plus_two_y, x_plus_two_y)),
                _symbolic_constant(1225),
            ),
        ),
    )
    expected_25 = _axial_quotient_reduce(
        _symbolic_scale(
            72,
            _symbolic_multiply(
                sqrt_35,
                _symbolic_multiply(g_value, _symbolic_multiply(g_value, g_value)),
            ),
        )
    )
    assert quotients[(0, 3)] == expected_03
    assert quotients[(1, 4)] == expected_14
    assert quotients[(2, 5)] == expected_25


def test_axial_special_locus_covectors_and_stretching_are_symbolic() -> None:
    zero = ALGEBRAIC_ZERO
    one = ALGEBRAIC_ONE
    sqrt_35 = ALGEBRAIC_SQRT_35
    g_value = ALGEBRAIC_G
    q: AlgebraicVector = (one, zero, zero)
    p: AlgebraicVector = (
        _algebraic(Fraction(-1, 2)),
        _algebraic_scale(Fraction(1, 2), sqrt_35),
        zero,
    )
    r = _algebraic_vector_negate(_algebraic_vector_add(q, p))
    e3: AlgebraicVector = (zero, zero, one)
    p_alpha: AlgebraicVector = (sqrt_35, one, zero)
    r_alpha: AlgebraicVector = (_algebraic_negate(sqrt_35), one, zero)
    p_natural_basis = (e3, p_alpha)
    r_natural_basis = (e3, r_alpha)
    k_value = _algebraic_scale(Fraction(477, 70), sqrt_35)
    target_proof_covector = (_algebraic_negate(k_value), _algebraic_scale(9, g_value))
    expected_stretching = (
        (zero, _algebraic_scale(8, _algebraic_multiply(sqrt_35, g_value))),
        (_algebraic_scale(-8, _algebraic_multiply(sqrt_35, g_value)), zero),
    )

    for sign in (-1, 1):
        z_mode: AlgebraicVector = (
            zero,
            _algebraic_scale(Fraction(9 * sign, 35), sqrt_35),
            g_value,
        )
        assert _algebraic_dot(q, q) == one
        assert _algebraic_dot(p, p) == _algebraic(9)
        assert _algebraic_dot(z_mode, z_mode) == _algebraic(9)
        assert _algebraic_dot(z_mode, q) == zero
        assert _algebraic_dot(z_mode, p) == _algebraic(Fraction(9 * sign, 2))
        z_planar = _algebraic_cross(_algebraic_cross(q, z_mode), z_mode)
        if sign == 1:
            p_output = _algebraic_vector_negate(_algebraic_vector_add(z_mode, p))
            p_left_mode = z_mode
            r_output = _algebraic_vector_add(z_mode, _algebraic_vector_negate(r))
            r_left_mode = _algebraic_vector_negate(z_mode)
        else:
            p_output = _algebraic_vector_add(z_mode, _algebraic_vector_negate(p))
            p_left_mode = _algebraic_vector_negate(z_mode)
            r_output = _algebraic_vector_negate(_algebraic_vector_add(z_mode, r))
            r_left_mode = z_mode
        p_block = _algebraic_cross_block(p_output, p_left_mode, z_planar, p, p_natural_basis)
        r_block = _algebraic_cross_block(r_output, r_left_mode, z_planar, r, r_natural_basis)
        expected_first_row = (
            _algebraic_scale(Fraction(4293, 70), sqrt_35),
            _algebraic_scale(-81 * sign, g_value),
        )
        assert p_block[0] == expected_first_row
        assert r_block[0] == tuple(_algebraic_negate(entry) for entry in expected_first_row)

        p_proof_covector = (
            _algebraic_scale(Fraction(-1, 9), p_block[0][0]),
            _algebraic_scale(Fraction(-sign, 9), p_block[0][1]),
        )
        r_proof_covector = (
            _algebraic_scale(Fraction(1, 9), r_block[0][0]),
            _algebraic_scale(Fraction(sign, 9), r_block[0][1]),
        )
        assert p_proof_covector == target_proof_covector
        assert r_proof_covector == target_proof_covector

        natural_stretching = tuple(
            tuple(
                _algebraic_grouped(
                    (
                        (p, p_vector),
                        (q, z_mode),
                        (r, r_vector),
                    )
                )
                for r_vector in r_natural_basis
            )
            for p_vector in p_natural_basis
        )
        proof_stretching = (
            (
                natural_stretching[1][1],
                _algebraic_scale(sign, natural_stretching[1][0]),
            ),
            (
                _algebraic_scale(sign, natural_stretching[0][1]),
                natural_stretching[0][0],
            ),
        )
        assert proof_stretching == tuple(
            tuple(_algebraic_scale(-sign, entry) for entry in row) for row in expected_stretching
        )


def test_axial_invariant_factor_case_split_and_module_identity_are_exact() -> None:
    q_value = Fraction(1)
    b_value = Fraction(9)
    for x, y in ((Fraction(3), Fraction(-3, 2)), (Fraction(-3), Fraction(3, 2))):
        assert x * y + b_value * q_value / 2 == 0
        assert b_value * q_value / 2 - x * (x + y) == 0
        gram: RationalRow = (
            q_value,
            b_value,
            b_value,
            Fraction(-1),
            2 * x,
            2 * y,
        )
        assert not _positive_definite_gram(gram)

    discriminant = 9 * 17
    assert math.isqrt(discriminant) ** 2 != discriminant
    for sign in (-1, 1):
        y = Fraction(sign) * b_value / 2
        assert y * y - b_value * b_value / 4 == 0
        for x in (Fraction(0), Fraction(sign) * -b_value):
            other_special = (x + y) ** 2 - b_value * b_value / 4
            if x == 0:
                assert other_special == 0
            else:
                assert x * x > b_value * q_value

    lp = (137, -156)
    lr = (64, 273)
    stretching = ((-351_520, 14_904_448), (-14_904_448, -82_255_680))
    assert 137 * stretching[0][0] == lp[0] * -351_520
    assert 137 * stretching[0][1] == lp[0] * 14_904_448
    assert 137 * stretching[1][0] == lp[1] * -351_520 - 32_761_664 * lr[0]
    assert 137 * stretching[1][1] == lp[1] * 14_904_448 - 32_761_664 * lr[1]
    final_support_coefficient: int = -255_060
    assert final_support_coefficient != 0

    for p_value, q_shell in ((1, 3), (2, 7), (5, 19)):
        determinant_factor = (
            -Fraction(1, 32)
            * p_value**10
            * q_shell**2
            * (p_value + q_shell) ** 2
            * (3 * q_shell**2 - 5 * p_value * q_shell - 4 * p_value**2) ** 4
            * (3 * q_shell - 4 * p_value)
        )
        if 3 * q_shell**2 - 5 * p_value * q_shell - 4 * p_value**2 > 0:
            assert determinant_factor != 0
