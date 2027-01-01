from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import cast

import pytest
import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_six_support_obstruction as six

type FrontierRecord = dict[str, object]
type IntegerPolynomial = dict[Monomial, int]
type Mode = tuple[int, int, int]
type Monomial = tuple[int, ...]
type RationalPolynomial = dict[Monomial, Fraction]
type Support = tuple[Mode, ...]
type Variable = tuple[Mode, int]

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "proofs" / "bandwidth-two-seven-support-verify.cpp"
PROOF_PATH = ROOT / "proofs" / "bandwidth-two-seven-support-obstruction.md"
FRONTIER_DIGEST = "65987e96cc350431355845405301c68b0a3f1174dd5c9605dd24cb378dadaafe"
CERTIFICATE_DIGEST = "2813e5c16a15cc0e80e6b772181dd276cda31521bb596e3192f789d85bd1cf18"
ZERO_MODE: Mode = (0, 0, 0)


@pytest.fixture(scope="session")
def seven_verification(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[dict[str, int], tuple[FrontierRecord, ...]]:
    compiler = shutil.which("g++")
    assert compiler is not None, "the exhaustive certificate requires GCC with OpenMP"
    output_directory = tmp_path_factory.mktemp("bandwidth-two-seven")
    executable = output_directory / "verify-seven"
    frontier = output_directory / "frontier.jsonl"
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
        timeout=300,
    )
    assert run_result.returncode == 0, run_result.stderr
    assert run_result.stderr == ""
    assert len(run_result.stdout.splitlines()) == 1
    summary = cast(dict[str, int], json.loads(run_result.stdout))
    frontier_bytes = frontier.read_bytes()
    assert hashlib.sha256(frontier_bytes).hexdigest() == FRONTIER_DIGEST
    records = tuple(
        cast(FrontierRecord, json.loads(line))
        for line in frontier_bytes.decode().splitlines()
    )
    return summary, records


def _support(record: FrontierRecord) -> Support:
    return tuple(
        cast(Mode, tuple(mode))
        for mode in cast(list[list[int]], record["support"])
    )


def _add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _dot(left: Mode, right: Mode) -> int:
    return sum(first * second for first, second in zip(left, right, strict=True))


def _cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _norm_squared(mode: Mode) -> int:
    return _dot(mode, mode)


def _positive(mode: Mode) -> bool:
    return next(component for component in mode if component) > 0


def _canonical(mode: Mode) -> Mode:
    return mode if _positive(mode) else _negate(mode)


def _signed_support(support: Support) -> frozenset[Mode]:
    return frozenset((*support, *(_negate(mode) for mode in support)))


def _absent_set(signed: frozenset[Mode]) -> frozenset[Mode]:
    return frozenset(
        _negate(_add(left, right))
        for left in signed
        for right in signed
        if _add(left, right) != ZERO_MODE and _negate(_add(left, right)) not in signed
    )


def _primitive(mode: Mode) -> Mode:
    common = math.gcd(*(abs(component) for component in mode))
    assert common
    result = tuple(component // common for component in mode)
    return cast(Mode, result if _positive(cast(Mode, result)) else _negate(cast(Mode, result)))


def _generic_pairs(support: Support) -> tuple[tuple[Mode, Mode, Mode], ...]:
    signed = _signed_support(support)
    representations: defaultdict[Mode, set[tuple[Mode, Mode]]] = defaultdict(set)
    ordered = sorted(signed)
    for left_index, left in enumerate(ordered):
        for right in ordered[left_index:]:
            pair = (left, right) if left <= right else (right, left)
            representations[_add(left, right)].add(pair)
    result: list[tuple[Mode, Mode, Mode]] = []
    for output, pairs in representations.items():
        if output == ZERO_MODE or output in signed or len(pairs) != 1:
            continue
        left, right = next(iter(pairs))
        if _cross(left, right) == ZERO_MODE:
            continue
        if len({_norm_squared(left), _norm_squared(right), _norm_squared(output)}) == 3:
            result.append((output, left, right))
    return tuple(sorted(result))


def _support_rank(support: Support) -> int:
    if all(_cross(support[0], mode) == ZERO_MODE for mode in support[1:]):
        return 1
    for first_index in range(len(support) - 2):
        for second_index in range(first_index + 1, len(support) - 1):
            for third_index in range(second_index + 1, len(support)):
                if _dot(
                    support[first_index],
                    _cross(support[second_index], support[third_index]),
                ):
                    return 3
    return 2


def _plane_normal(support: Support) -> Mode:
    for left_index, left in enumerate(support):
        for right in support[left_index + 1 :]:
            if _cross(left, right) != ZERO_MODE:
                return _primitive(_cross(left, right))
    raise AssertionError("rank-one support")


def _transverse_basis(mode: Mode) -> tuple[Mode, Mode]:
    representative = _canonical(mode)
    reference: Mode = (0, 1, 0) if representative[1:] == (0, 0) else (1, 0, 0)
    first = _cross(reference, representative)
    return first, _cross(representative, first)


def _restriction_data(
    support: Support,
) -> tuple[Mode, tuple[Mode, ...], tuple[Variable, ...], dict[Variable, Mode]]:
    pairs = _generic_pairs(support)
    forced = tuple(
        sorted({_canonical(mode) for _output, left, right in pairs for mode in (left, right)})
    )
    rank = _support_rank(support)
    if rank == 2:
        normal = _plane_normal(support)
    else:
        normals = {
            _primitive(_cross(_canonical(left), _canonical(right)))
            for _output, left, right in pairs
        }
        assert len(normals) == 1
        normal = next(iter(normals))
    variables: list[Variable] = []
    vectors: dict[Variable, Mode] = {}
    for mode in sorted(_signed_support(support)):
        representative = _canonical(mode)
        basis = (
            (_cross(normal, representative), normal)
            if rank == 2
            else _transverse_basis(mode)
        )
        count = 1 if representative in forced else 2
        for polarization in range(count):
            variable = mode, polarization
            variables.append(variable)
            vectors[variable] = (
                _cross(normal, representative)
                if representative in forced
                else basis[polarization]
            )
    return normal, forced, tuple(variables), vectors


def _trilinear(
    first_mode: Mode,
    first_vector: Mode,
    second_mode: Mode,
    second_vector: Mode,
    third_mode: Mode,
    third_vector: Mode,
) -> int:
    if _add(_add(first_mode, second_mode), third_mode) != ZERO_MODE:
        return 0
    return _norm_squared(first_mode) * _dot(
        first_vector,
        _cross(second_vector, _cross(third_mode, third_vector)),
    )


def _derivative_polynomial(
    output: Mode,
    output_vector: Mode,
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> IntegerPolynomial:
    polynomial: defaultdict[Monomial, int] = defaultdict(int)
    for left_index in range(len(variables)):
        for right_index in range(left_index, len(variables)):
            ordered_pairs = (
                ((left_index, right_index),)
                if left_index == right_index
                else ((left_index, right_index), (right_index, left_index))
            )
            coefficient = 0
            for ordered_left, ordered_right in ordered_pairs:
                left = variables[ordered_left]
                right = variables[ordered_right]
                coefficient += _trilinear(
                    output,
                    output_vector,
                    left[0],
                    vectors[left],
                    right[0],
                    vectors[right],
                )
                coefficient += _trilinear(
                    left[0],
                    vectors[left],
                    output,
                    output_vector,
                    right[0],
                    vectors[right],
                )
                coefficient += _trilinear(
                    left[0],
                    vectors[left],
                    right[0],
                    vectors[right],
                    output,
                    output_vector,
                )
            if coefficient:
                polynomial[(left_index, right_index)] += coefficient
    return {monomial: coefficient for monomial, coefficient in polynomial.items() if coefficient}


def _stretching_polynomial(
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> RationalPolynomial:
    polynomial: defaultdict[Monomial, Fraction] = defaultdict(Fraction)
    for variable_index, variable in enumerate(variables):
        row = _derivative_polynomial(variable[0], vectors[variable], variables, vectors)
        for monomial, coefficient in row.items():
            polynomial[tuple(sorted((variable_index, *monomial)))] += Fraction(
                coefficient, 3
            )
    return {monomial: coefficient for monomial, coefficient in polynomial.items() if coefficient}


def _integer_terms(polynomial: IntegerPolynomial) -> tuple[dict[str, object], ...]:
    return tuple(
        {"monomial": monomial, "coefficient": coefficient}
        for monomial, coefficient in sorted(polynomial.items())
    )


def _fraction_terms(polynomial: RationalPolynomial) -> tuple[dict[str, object], ...]:
    return tuple(
        {
            "monomial": monomial,
            "coefficient": (coefficient.numerator, coefficient.denominator),
        }
        for monomial, coefficient in sorted(polynomial.items())
    )


def _outer_rows(
    support: Support,
    normal: Mode,
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> tuple[dict[str, object], ...]:
    rows: list[dict[str, object]] = []
    rank = _support_rank(support)
    for output in sorted(_absent_set(_signed_support(support))):
        basis = (
            (_cross(normal, _canonical(output)), normal)
            if rank == 2
            else _transverse_basis(output)
        )
        for polarization, output_vector in enumerate(basis):
            polynomial = _derivative_polynomial(
                output, output_vector, variables, vectors
            )
            if polynomial:
                rows.append(
                    {
                        "output": output,
                        "polarization": polarization,
                        "variation_vector": output_vector,
                        "terms": _integer_terms(polynomial),
                    }
                )
    return tuple(rows)


def _generic_blocks(support: Support) -> tuple[dict[str, object], ...]:
    return tuple(
        {
            "output": output,
            "left": left,
            "right": right,
            "length_squares": (
                _norm_squared(left),
                _norm_squared(right),
                _norm_squared(output),
            ),
            "primitive_plane_normal": _primitive(_cross(_canonical(left), _canonical(right))),
        }
        for output, left, right in _generic_pairs(support)
    )


def _rank_two_record(
    orbit_index: int,
    frontier: FrontierRecord,
    support: Support,
) -> dict[str, object]:
    normal, forced, variables, vectors = _restriction_data(support)
    rows = _outer_rows(support, normal, variables, vectors)
    stretching = _stretching_polynomial(variables, vectors)
    forced_set = set(forced)
    selected_rows: list[dict[str, object]] = []
    killed: set[int] = set()
    for row in rows:
        terms = cast(tuple[dict[str, object], ...], row["terms"])
        if len(terms) != 1:
            continue
        monomial = cast(Monomial, terms[0]["monomial"])
        for forced_index, target_index in (monomial, tuple(reversed(monomial))):
            forced_variable = variables[forced_index]
            target_variable = variables[target_index]
            if (
                _canonical(forced_variable[0]) in forced_set
                and forced_variable[1] == 0
                and _canonical(target_variable[0]) not in forced_set
                and target_variable[1] == 1
            ):
                selected_rows.append(row)
                killed.add(target_index)
    if stretching:
        assert killed
        assert all(set(monomial) & killed for monomial in stretching)
        closure: dict[str, object] = {
            "reason": "singleton_rows_force_every_stretching_monomial_zero",
            "used_outer_rows": tuple(selected_rows),
            "killed_normal_variable_indices": tuple(sorted(killed)),
            "elimination": (
                "each selected row is a nonzero exact-support forced planar amplitude times "
                "one normal coordinate; every stretching monomial contains a killed coordinate"
            ),
        }
    else:
        closure = {
            "reason": "stretching_identically_zero_after_generic_planarity",
            "used_outer_rows": (),
            "elimination": "the exact restricted stretching polynomial is empty",
        }
    return {
        "orbit_index": orbit_index,
        "support": support,
        "support_rank": 2,
        "orbit_size": frontier["orbit_size"],
        "positive_absent_modes": frontier["positive_absent_modes"],
        "coordinate_convention": {
            "plane_normal": normal,
            "planar_vector": "cross(plane_normal, canonical_mode)",
            "normal_vector": "plane_normal",
            "negative_mode_coordinates": "Hermitian conjugates in the same canonical basis",
        },
        "generic_unique_blocks": _generic_blocks(support),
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
        "restricted_stretching_polynomial": _fraction_terms(stretching),
        "closure": closure,
        "final_conclusion": "S=0",
    }


def _conjugate_index(variables: tuple[Variable, ...], index: int) -> int:
    mode, polarization = variables[index]
    return variables.index((_negate(mode), polarization))


def _rank_three_propagation(
    variables: tuple[Variable, ...],
    forced: tuple[Mode, ...],
    rows: tuple[dict[str, object], ...],
) -> tuple[tuple[dict[str, object], ...], Mode]:
    by_representative: defaultdict[Mode, list[int]] = defaultdict(list)
    for index, variable in enumerate(variables):
        by_representative[_canonical(variable[0])].append(index)
    zero: set[int] = set()
    nonzero = {
        index
        for mode in forced
        for index in by_representative[mode]
    }
    steps: list[dict[str, object]] = []
    contradiction_mode: Mode | None = None
    changed = True
    while changed and contradiction_mode is None:
        changed = False
        for mode, indices in sorted(by_representative.items()):
            if all(index in zero for index in indices):
                contradiction_mode = mode
                break
        if contradiction_mode is not None:
            break
        for row in rows:
            polynomial = {
                cast(Monomial, term["monomial"]): cast(int, term["coefficient"])
                for term in cast(tuple[dict[str, object], ...], row["terms"])
            }
            restricted = {
                monomial: coefficient
                for monomial, coefficient in polynomial.items()
                if not set(monomial) & zero
            }
            if len(restricted) != 1:
                continue
            monomial, coefficient = next(iter(restricted.items()))
            left, right = monomial
            target: int | None = None
            known: int | None = None
            if left in nonzero:
                known, target = left, right
            elif right in nonzero:
                known, target = right, left
            elif left == right:
                known, target = left, left
            if target is None or target in zero:
                continue
            conjugate = _conjugate_index(variables, target)
            zero.update((target, conjugate))
            steps.append(
                {
                    "reason": "singleton_restricted_outer_row_forces_zero",
                    "output": row["output"],
                    "polarization": row["polarization"],
                    "full_row": row["terms"],
                    "restricted_monomial": monomial,
                    "restricted_coefficient": coefficient,
                    "known_nonzero_variable_index": known,
                    "zero_variable_index": target,
                    "zero_conjugate_index": conjugate,
                }
            )
            changed = True
    assert contradiction_mode is not None
    return tuple(steps), contradiction_mode


def _rank_three_record(
    orbit_index: int,
    frontier: FrontierRecord,
    support: Support,
) -> dict[str, object]:
    normal, forced, variables, vectors = _restriction_data(support)
    rows = _outer_rows(support, normal, variables, vectors)
    stretching = _stretching_polynomial(variables, vectors)
    steps, contradiction_mode = _rank_three_propagation(variables, forced, rows)
    return {
        "orbit_index": orbit_index,
        "support": support,
        "support_rank": 3,
        "orbit_size": frontier["orbit_size"],
        "positive_absent_modes": frontier["positive_absent_modes"],
        "coordinate_convention": {
            "constraint_normal": normal,
            "forced_mode_vector": "cross(constraint_normal, canonical_mode)",
            "unforced_mode_vectors": "standard_basis(canonical_mode)",
            "negative_mode_coordinates": "Hermitian conjugates in the same canonical basis",
        },
        "generic_unique_blocks": _generic_blocks(support),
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
        "restricted_stretching_polynomial": _fraction_terms(stretching),
        "closure": {
            "reason": "singleton_propagation_forces_supported_mode_zero",
            "steps": steps,
            "contradiction_mode": contradiction_mode,
            "elimination": (
                "generic planarity makes forced scalar coordinates nonzero; repeatedly "
                "restricting exact outer rows propagates Hermitian coordinate zeros until "
                "both coordinates of one exact-support mode vanish"
            ),
        },
        "final_conclusion": "no exact-support outer-stationary field",
    }


def _certificate_records(
    frontier_records: tuple[FrontierRecord, ...],
) -> tuple[dict[str, object], ...]:
    records: list[dict[str, object]] = []
    for orbit_index, frontier in enumerate(frontier_records):
        support = _support(frontier)
        if frontier["support_rank"] == 2:
            records.append(_rank_two_record(orbit_index, frontier, support))
        else:
            records.append(_rank_three_record(orbit_index, frontier, support))
    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == CERTIFICATE_DIGEST
    return tuple(records)


def test_complete_seven_support_census_and_frontier_are_exact(
    seven_verification: tuple[dict[str, int], tuple[FrontierRecord, ...]],
) -> None:
    summary, records = seven_verification
    assert summary == {
        "representatives": 62,
        "ambient_triads": 534,
        "total_supports": 491_796_152,
        "no_triad": 292_938_609,
        "triad_containing": 198_857_543,
        "all_even_triad": 1_603,
        "single_nonzero_parity": 0,
        "first_filter_killed": 196_201_108,
        "raw_survivors": 2_654_832,
        "orbits": 113_595,
        "orbit_size_3": 8,
        "orbit_size_6": 270,
        "orbit_size_12": 5_535,
        "orbit_size_24": 107_782,
        "rank_1": 0,
        "rank_2": 436,
        "rank_3": 113_159,
        "planarity_conflict": 113_156,
        "all_active_triads_zero": 407,
        "unresolved": 32,
        "populated_edge_conflict": 112_803,
        "frontier_records": 32,
    }
    assert len(records) == 32
    assert Counter(cast(int, record["support_rank"]) for record in records) == {2: 29, 3: 3}
    assert Counter(cast(int, record["orbit_size"]) for record in records) == {6: 10, 12: 21, 24: 1}
    assert Counter(
        cast(int, record["generic_unique_signed_block_count"])
        for record in records
    ) == {4: 4, 8: 13, 10: 5, 12: 10}
    for record in records:
        support = _support(record)
        signed = five._signed_support(support)
        absent = five._actual_absent_set(signed)
        generic_pairs = five._generic_unique_pairs(
            signed, five._pair_representations(signed)
        )
        assert five._rank_of_support(support) == record["support_rank"]
        assert six._orbit_size(support) == record["orbit_size"]
        assert len(five._noncollinear_triads(signed)) == record["active_triad_count"]
        assert len(generic_pairs) == record["generic_unique_signed_block_count"]
        stored_absent = cast(list[list[int]], record["positive_absent_modes"])
        assert set(tuple(mode) for mode in stored_absent) == {
            mode for mode in absent if five._is_representative(mode)
        }
        assert six._planarity_certificate(support)["reason"] == "unresolved"


def test_all_thirty_two_exceptional_orbits_have_exact_raw_tensor_certificates(
    seven_verification: tuple[dict[str, int], tuple[FrontierRecord, ...]],
) -> None:
    records = _certificate_records(seven_verification[1])
    assert Counter(
        cast(str, cast(dict[str, object], record["closure"])["reason"])
        for record in records
    ) == {
        "stretching_identically_zero_after_generic_planarity": 5,
        "singleton_rows_force_every_stretching_monomial_zero": 24,
        "singleton_propagation_forces_supported_mode_zero": 3,
    }
    assert sum(
        len(cast(tuple[dict[str, object], ...], record["complete_restricted_outer_rows"]))
        for record in records
    ) == 626
    assert sum(
        len(cast(tuple[dict[str, object], ...], record["restricted_stretching_polynomial"]))
        for record in records
    ) == 138
    rank_three = records[-3:]
    assert tuple(
        cast(dict[str, object], record["closure"])["contradiction_mode"]
        for record in rank_three
    ) == ((2, -1, -1), (2, -1, -1), (2, 1, -1))


def test_seven_support_proof_records_scope_and_dependencies() -> None:
    text = PROOF_PATH.read_text()
    assert "491,796,152" in text
    assert "113,156" in text
    assert "407" in text
    assert "32" in text
    assert "actual absent set" in text.lower()
    assert "bandwidth-one" in text.lower()
    assert "six-support" in text.lower()
    assert "not a proof" in text.lower()
