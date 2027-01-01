from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import cast

import pytest
import test_bandwidth_two_eight_support_obstruction as eight
import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_seven_support_obstruction as seven
import test_bandwidth_two_six_support_obstruction as six

type Field = dict[Mode, Vector]
type FrontierRecord = dict[str, object]
type Gaussian = tuple[Fraction, Fraction]
type Mode = tuple[int, int, int]
type Support = tuple[Mode, ...]
type Variable = tuple[Mode, int]
type Vector = tuple[Gaussian, Gaussian, Gaussian]

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "proofs" / "bandwidth-two-nine-rank-three-verify.cpp"
PROOF_PATH = ROOT / "proofs" / "bandwidth-two-nine-rank-three-obstruction.md"
FRONTIER_DIGEST = "46de80f90792676ecf30ea30d8b1639df515b2d3101ac349af5c27f81ec6bbdb"
TENSOR_DIGEST = "9c4fd6240ab1d3f504fd2401ec68c83520615b9da0cd4d8b8409f12edcc367ed"
ZERO_MODE: Mode = (0, 0, 0)
ZERO: Gaussian = (Fraction(0), Fraction(0))
IMAGINARY_UNIT: Gaussian = (Fraction(0), Fraction(1))
ZERO_VECTOR: Vector = (ZERO, ZERO, ZERO)


@pytest.fixture(scope="session")
def nine_verification(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[dict[str, int | str], tuple[int, ...]]:
    compiler = shutil.which("g++")
    assert compiler is not None, "the exhaustive certificate requires GCC with OpenMP"
    output_directory = tmp_path_factory.mktemp("bandwidth-two-nine")
    executable = output_directory / "verify-nine"
    frontier = output_directory / "frontier.txt"
    compile_result = subprocess.run(
        (
            compiler,
            "-std=c++20",
            "-O3",
            "-fopenmp",
            "-Wall",
            "-Wextra",
            "-Wpedantic",
            str(SOURCE_PATH),
            "-o",
            str(executable),
        ),
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert compile_result.returncode == 0, compile_result.stderr
    assert compile_result.stderr == ""

    thread_count = min(28, os.cpu_count() or 1)
    run_result = subprocess.run(
        (str(executable), "verify", str(thread_count), str(frontier)),
        check=False,
        capture_output=True,
        text=True,
        timeout=360,
    )
    assert run_result.returncode == 0, run_result.stderr
    assert run_result.stderr == ""
    assert len(run_result.stdout.splitlines()) == 1
    summary = cast(dict[str, int | str], json.loads(run_result.stdout))
    frontier_bytes = frontier.read_bytes()
    assert hashlib.sha256(frontier_bytes).hexdigest() == FRONTIER_DIGEST
    return summary, tuple(int(line) for line in frontier_bytes.decode().splitlines())


def _representatives() -> tuple[Mode, ...]:
    result = tuple(
        (x, y, z)
        for x in range(-2, 3)
        for y in range(-2, 3)
        for z in range(-2, 3)
        if (x, y, z) != ZERO_MODE and (x, y, z) > ZERO_MODE
    )
    assert len(result) == 62
    return result


def _support_from_mask(mask: int) -> Support:
    support = tuple(mode for index, mode in enumerate(_representatives()) if mask & (1 << index))
    assert len(support) == 9
    return support


def _restriction_data(
    support: Support,
) -> tuple[tuple[Mode, ...], tuple[Variable, ...], dict[Variable, Mode]]:
    labels: dict[Mode, Mode] = {}
    for _output, left, right in seven._generic_pairs(support):
        normal = seven._primitive(seven._cross(seven._canonical(left), seven._canonical(right)))
        for endpoint in (left, right):
            representative = seven._canonical(endpoint)
            assert representative not in labels or labels[representative] == normal
            labels[representative] = normal

    variables: list[Variable] = []
    vectors: dict[Variable, Mode] = {}
    for mode in sorted(seven._signed_support(support)):
        representative = seven._canonical(mode)
        basis = (
            (seven._cross(labels[representative], representative),)
            if representative in labels
            else seven._transverse_basis(mode)
        )
        for polarization, vector in enumerate(basis):
            variable = (mode, polarization)
            variables.append(variable)
            vectors[variable] = vector
    return tuple(sorted(labels)), tuple(variables), vectors


def _outer_rows(
    support: Support,
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> tuple[dict[str, object], ...]:
    rows: list[dict[str, object]] = []
    for output in sorted(seven._absent_set(seven._signed_support(support))):
        for polarization, output_vector in enumerate(seven._transverse_basis(output)):
            polynomial = seven._derivative_polynomial(output, output_vector, variables, vectors)
            if polynomial:
                rows.append(
                    {
                        "output": output,
                        "polarization": polarization,
                        "variation_vector": output_vector,
                        "terms": seven._integer_terms(polynomial),
                    }
                )
    return tuple(rows)


def _tensor_record(orbit_index: int, mask: int) -> dict[str, object]:
    support = _support_from_mask(mask)
    forced, variables, vectors = _restriction_data(support)
    rows = _outer_rows(support, variables, vectors)
    stretching = seven._stretching_polynomial(variables, vectors)
    eight._assert_hermitian_signs(variables, rows, stretching)
    zero, steps, terminal = eight._propagate_outer_rows(variables, forced, rows)
    remaining_stretching = {
        monomial: coefficient
        for monomial, coefficient in stretching.items()
        if not set(monomial) & zero
    }
    if terminal is not None:
        outcome = "exact_support_contradiction"
    elif not stretching:
        outcome = "stretching_identically_zero"
    elif not remaining_stretching:
        outcome = "propagation_kills_stretching"
    else:
        outcome = "residual_cycle"
    return {
        "orbit_index": orbit_index,
        "mask": mask,
        "support": support,
        "support_rank": five._rank_of_support(support),
        "orbit_size": six._orbit_size(support),
        "forced_planar_modes": forced,
        "variable_table": tuple(
            {
                "index": index,
                "mode": variable[0],
                "polarization": variable[1],
                "vector": vectors[variable],
            }
            for index, variable in enumerate(variables)
        ),
        "complete_restricted_outer_rows": rows,
        "restricted_stretching_polynomial": seven._fraction_terms(stretching),
        "propagation_steps": steps,
        "terminal": terminal,
        "zero_indices": tuple(sorted(zero)),
        "remaining_stretching": seven._fraction_terms(remaining_stretching),
        "outcome": outcome,
    }


def test_complete_nine_support_census_and_frontier_are_exact(
    nine_verification: tuple[dict[str, int | str], tuple[int, ...]],
) -> None:
    summary, masks = nine_verification
    assert summary == {
        "representatives": 62,
        "ambient_triads": 534,
        "total_supports": 20_286_591_270,
        "eight_raw_supports": 45_800_223,
        "parent_orbits": 1_923_744,
        "extension_occurrences": 103_882_176,
        "parent_child_orbits": 25_573_784,
        "minimal_option_products": 818_082,
        "minimal_generated_candidates": 11_831_958,
        "minimal_orbits": 9_820,
        "raw_supports": 612_378_243,
        "raw_with_parent": 612_142_827,
        "raw_without_parent": 235_416,
        "raw_orbits": 25_583_604,
        "raw_fingerprint": "44db6883919d79979d850a781d65dfd15f249d4f9a30c31695cadf376c051d59",
        "planarity_conflict": 25_583_415,
        "all_active_triads_zero": 61,
        "unresolved": 128,
        "populated_edge_conflict": 25_543_624,
        "rank_two_conflict": 0,
        "rank_two_all_zero": 61,
        "rank_two_unresolved": 125,
        "rank_three_conflict": 25_583_415,
        "rank_three_all_zero": 0,
        "rank_three_unresolved": 3,
        "orbit_size_3": 23,
        "orbit_size_4": 22,
        "orbit_size_6": 2_183,
        "orbit_size_8": 1,
        "orbit_size_12": 132_335,
        "orbit_size_24": 25_449_040,
        "frontier_rank_two": 125,
        "frontier_rank_three": 3,
        "frontier_orbit_size_4": 3,
        "frontier_orbit_size_6": 20,
        "frontier_orbit_size_12": 105,
        "frontier_records": 128,
    }
    assert len(masks) == len(set(masks)) == 128
    assert tuple(sorted(masks)) == masks


def test_rank_three_frontier_has_exact_support_contradictions(
    nine_verification: tuple[dict[str, int | str], tuple[int, ...]],
) -> None:
    records = tuple(
        _tensor_record(orbit_index, mask) for orbit_index, mask in enumerate(nine_verification[1])
    )
    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n" for record in records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == TENSOR_DIGEST
    assert Counter(cast(str, record["outcome"]) for record in records) == {
        "stretching_identically_zero": 13,
        "propagation_kills_stretching": 65,
        "exact_support_contradiction": 3,
        "residual_cycle": 47,
    }
    assert Counter(cast(int, record["support_rank"]) for record in records) == {
        2: 125,
        3: 3,
    }
    rank_three = tuple(record for record in records if record["support_rank"] == 3)
    assert tuple(record["orbit_index"] for record in rank_three) == (124, 126, 127)
    assert all(record["outcome"] == "exact_support_contradiction" for record in rank_three)
    assert tuple(record["terminal"] for record in rank_three) == (
        "zero_supported_mode:(2, -1, -1)",
        "nonzero_outer_row:(-4, 1, 1):1",
        "zero_supported_mode:(2, 1, -1)",
    )
    assert (
        sum(
            len(cast(tuple[dict[str, object], ...], record["complete_restricted_outer_rows"]))
            for record in records
        )
        == 4_412
    )
    assert (
        sum(
            len(cast(tuple[dict[str, object], ...], record["restricted_stretching_polynomial"]))
            for record in records
        )
        == 1_260
    )


def _gadd(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def _gneg(value: Gaussian) -> Gaussian:
    return -value[0], -value[1]


def _gsub(left: Gaussian, right: Gaussian) -> Gaussian:
    return _gadd(left, _gneg(right))


def _gmul(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gscale(value: Gaussian, scalar: Fraction | int) -> Gaussian:
    return value[0] * scalar, value[1] * scalar


def _gconjugate(value: Gaussian) -> Gaussian:
    return value[0], -value[1]


def _vadd(left: Vector, right: Vector) -> Vector:
    return (
        _gadd(left[0], right[0]),
        _gadd(left[1], right[1]),
        _gadd(left[2], right[2]),
    )


def _vscale(value: Vector, scalar: Gaussian) -> Vector:
    return (
        _gmul(value[0], scalar),
        _gmul(value[1], scalar),
        _gmul(value[2], scalar),
    )


def _vconjugate(value: Vector) -> Vector:
    return (
        _gconjugate(value[0]),
        _gconjugate(value[1]),
        _gconjugate(value[2]),
    )


def _vdot(left: Vector, right: Vector) -> Gaussian:
    total = ZERO
    for first, second in zip(left, right, strict=True):
        total = _gadd(total, _gmul(first, second))
    return total


def _vcross(left: Vector, right: Vector) -> Vector:
    return (
        _gsub(_gmul(left[1], right[2]), _gmul(left[2], right[1])),
        _gsub(_gmul(left[2], right[0]), _gmul(left[0], right[2])),
        _gsub(_gmul(left[0], right[1]), _gmul(left[1], right[0])),
    )


def _mode_vector(mode: Mode) -> Vector:
    return (
        (Fraction(mode[0]), Fraction(0)),
        (Fraction(mode[1]), Fraction(0)),
        (Fraction(mode[2]), Fraction(0)),
    )


def _mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _norm_squared(mode: Mode) -> int:
    return sum(component * component for component in mode)


def _cross_mode(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _transverse_basis(mode: Mode) -> tuple[Mode, Mode]:
    representative = mode if mode > ZERO_MODE else _mode_negate(mode)
    reference = (0, 1, 0) if representative[1:] == (0, 0) else (1, 0, 0)
    first = _cross_mode(reference, representative)
    second = _cross_mode(representative, first)
    return first, second


POSITIVE_COEFFICIENTS: Field = {
    (0, 0, 1): ((Fraction(351), Fraction(0)), ZERO, ZERO),
    (0, 0, 2): (ZERO, (Fraction(0), Fraction(-702)), ZERO),
    (0, 1, -2): (ZERO, (Fraction(0), Fraction(2496)), (Fraction(0), Fraction(1248))),
    (0, 1, -1): ((Fraction(702), Fraction(0)), ZERO, ZERO),
    (0, 1, 0): ((Fraction(351), Fraction(0)), ZERO, (Fraction(0), Fraction(351))),
    (0, 1, 1): (ZERO, (Fraction(0), Fraction(-702)), (Fraction(0), Fraction(702))),
    (0, 2, -2): (ZERO, (Fraction(0), Fraction(2288)), (Fraction(0), Fraction(2288))),
    (0, 2, -1): (ZERO, (Fraction(0), Fraction(1248)), (Fraction(0), Fraction(2496))),
    (0, 2, 0): (ZERO, ZERO, (Fraction(0), Fraction(702))),
}


def _hermitian_field() -> Field:
    field = dict(POSITIVE_COEFFICIENTS)
    field.update(
        {
            _mode_negate(mode): _vconjugate(coefficient)
            for mode, coefficient in POSITIVE_COEFFICIENTS.items()
        }
    )
    return field


def _stripped_trilinear(
    first_mode: Mode,
    first: Vector,
    second: Vector,
    third_mode: Mode,
    third: Vector,
) -> Gaussian:
    nested = _vcross(second, _vcross(_mode_vector(third_mode), third))
    return _gscale(_vdot(first, nested), _norm_squared(first_mode))


def _stripped_stretching(field: Field) -> Gaussian:
    total = ZERO
    for first_mode, second_mode in product(field, repeat=2):
        third_mode = _mode_negate(_mode_add(first_mode, second_mode))
        if third_mode in field:
            total = _gadd(
                total,
                _stripped_trilinear(
                    first_mode,
                    field[first_mode],
                    field[second_mode],
                    third_mode,
                    field[third_mode],
                ),
            )
    return total


def _stripped_outer_row(
    field: Field,
    output: Mode,
    variation: Vector,
) -> Gaussian:
    modes = tuple(sorted(set(field) | {output}))
    total = ZERO
    for first_mode, second_mode in product(modes, repeat=2):
        third_mode = _mode_negate(_mode_add(first_mode, second_mode))
        if third_mode not in modes:
            continue
        first_base = field.get(first_mode, ZERO_VECTOR)
        second_base = field.get(second_mode, ZERO_VECTOR)
        third_base = field.get(third_mode, ZERO_VECTOR)
        first_linear = variation if first_mode == output else ZERO_VECTOR
        second_linear = variation if second_mode == output else ZERO_VECTOR
        third_linear = variation if third_mode == output else ZERO_VECTOR
        total = _gadd(
            total,
            _stripped_trilinear(first_mode, first_linear, second_base, third_mode, third_base),
        )
        total = _gadd(
            total,
            _stripped_trilinear(first_mode, first_base, second_linear, third_mode, third_base),
        )
        total = _gadd(
            total,
            _stripped_trilinear(first_mode, first_base, second_base, third_mode, third_linear),
        )
    return total


def _curl(field: Field) -> Field:
    return {
        mode: _vscale(_vcross(_mode_vector(mode), value), IMAGINARY_UNIT)
        for mode, value in field.items()
    }


def _leray_project(mode: Mode, value: Vector) -> Vector:
    if mode == ZERO_MODE:
        return ZERO_VECTOR
    wave = _mode_vector(mode)
    correction = _vscale(
        wave,
        _gscale(_vdot(wave, value), Fraction(1, _norm_squared(mode))),
    )
    return (
        _gsub(value[0], correction[0]),
        _gsub(value[1], correction[1]),
        _gsub(value[2], correction[2]),
    )


def _convolution_cross(left: Field, right: Field) -> Field:
    result: Field = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            output = _mode_add(left_mode, right_mode)
            result[output] = _vadd(
                result.get(output, ZERO_VECTOR),
                _vcross(left_value, right_value),
            )
    return result


def _field_add(left: Field, right: Field) -> Field:
    return {
        mode: _vadd(left.get(mode, ZERO_VECTOR), right.get(mode, ZERO_VECTOR))
        for mode in set(left) | set(right)
    }


def _nonlinear(field: Field) -> Field:
    return {
        mode: _leray_project(mode, value)
        for mode, value in _convolution_cross(field, _curl(field)).items()
    }


def _linearized_nonlinear(field: Field, direction: Field) -> Field:
    return {
        mode: _leray_project(mode, value)
        for mode, value in _field_add(
            _convolution_cross(direction, _curl(field)),
            _convolution_cross(field, _curl(direction)),
        ).items()
    }


def _real_inner(left: Field, right: Field) -> Gaussian:
    total = ZERO
    for mode in set(left) | set(right):
        total = _gadd(
            total,
            _vdot(
                _vconjugate(left.get(mode, ZERO_VECTOR)),
                right.get(mode, ZERO_VECTOR),
            ),
        )
    return total


def _physical_stretching(field: Field) -> Gaussian:
    return _real_inner(_curl(field), _curl(_nonlinear(field)))


def _physical_derivative(field: Field, direction: Field) -> Gaussian:
    return _gadd(
        _real_inner(_curl(direction), _curl(_nonlinear(field))),
        _real_inner(_curl(field), _curl(_linearized_nonlinear(field, direction))),
    )


def _hermitian_direction(mode: Mode, basis: Mode, quadrature: int) -> Field:
    positive = _mode_vector(basis)
    if quadrature == 1:
        positive = _vscale(positive, IMAGINARY_UNIT)
    return {mode: positive, _mode_negate(mode): _vconjugate(positive)}


def _actual_absent(support: frozenset[Mode]) -> tuple[Mode, ...]:
    return tuple(
        sorted(
            {_mode_negate(_mode_add(left, right)) for left in support for right in support}
            - support
            - {ZERO_MODE}
        )
    )


def _laplacian(field: Field) -> Field:
    return {
        mode: (
            _gscale(value[0], _norm_squared(mode)),
            _gscale(value[1], _norm_squared(mode)),
            _gscale(value[2], _norm_squared(mode)),
        )
        for mode, value in field.items()
    }


def test_rank_two_nine_support_outer_counterexample_is_exact() -> None:
    field = _hermitian_field()
    support = frozenset(field)
    absent = _actual_absent(support)
    assert len(POSITIVE_COEFFICIENTS) == 9
    assert len(support) == 18
    assert five._rank_of_support(tuple(POSITIVE_COEFFICIENTS)) == 2
    assert all(mode[0] == 0 for mode in support)
    assert all(value != ZERO_VECTOR for value in field.values())
    assert all(
        _vdot(_mode_vector(mode), value) == ZERO and field[_mode_negate(mode)] == _vconjugate(value)
        for mode, value in field.items()
    )
    assert len(absent) == 42

    stripped_rows = tuple(
        _stripped_outer_row(field, output, _mode_vector(basis))
        for output in absent
        for basis in _transverse_basis(output)
    )
    physical_rows = tuple(
        _physical_derivative(field, _hermitian_direction(output, basis, quadrature))
        for output in absent
        if output > ZERO_MODE
        for basis in _transverse_basis(output)
        for quadrature in range(2)
    )
    assert len(stripped_rows) == len(physical_rows) == 84
    assert all(row == ZERO for row in stripped_rows)
    assert all(row == ZERO for row in physical_rows)
    assert _stripped_stretching(field) == (Fraction(0), Fraction(172_974_204))
    assert _physical_stretching(field) == (Fraction(-172_974_204), Fraction(0))
    negated = {mode: _vscale(value, (Fraction(-1), Fraction(0))) for mode, value in field.items()}
    assert _physical_stretching(negated) == (Fraction(172_974_204), Fraction(0))

    occupied_direction = _hermitian_direction((0, 0, 1), _transverse_basis((0, 0, 1))[0], 1)
    ds = _physical_derivative(field, occupied_direction)
    de = _real_inner(_curl(field), _curl(occupied_direction))
    dd = _gscale(_real_inner(_curl(occupied_direction), _curl(_laplacian(field))), 2)
    assert (ds, de, dd) == (
        (Fraction(492_804), Fraction(0)),
        ZERO,
        ZERO,
    )


def test_nine_support_proof_records_scope_and_sharpness() -> None:
    text = PROOF_PATH.read_text()
    assert "rank three" in text.lower()
    assert "20,286,591,270" in text
    assert "25,583,604" in text
    assert "612,378,243" in text
    assert "25,583,415" in text
    assert "-172,974,204" in text
    assert "492,804" in text
    assert "actual absent set" in text.lower()
    assert "nine even plus one odd" in text.lower()
    assert "not a proof" in text.lower()
