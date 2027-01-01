from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import cast

import test_bandwidth_two_five_support_obstruction as five

type IntegerPolynomial = dict[Monomial, int]
type Mode = tuple[int, int, int]
type ModePair = tuple[Mode, Mode]
type Monomial = tuple[int, ...]
type RationalPolynomial = dict[Monomial, Fraction]
type Support = tuple[Mode, ...]
type Triad = tuple[Mode, Mode, Mode]
type Variable = tuple[Mode, int]
type VectorTable = dict[Variable, Mode]

ZERO_MODE: Mode = (0, 0, 0)
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "bandwidth-two-six-support-obstruction.md"
)
ORBIT_DIGEST = "d7cc918c5bd4bb3417cf003c989395b726b248db732634e56adf687d6df8f0e1"
CERTIFICATE_DIGEST = "d38a57ed861ab6d99113fbd2b28448e55f8060c45b360cd10c5aabd1c733195e"
FIRST_CYCLE_SUPPORT: Support = (
    (0, 0, 1),
    (0, 0, 2),
    (1, -1, -1),
    (1, -1, 0),
    (1, -1, 1),
    (2, -2, 0),
)
SECOND_CYCLE_SUPPORT: Support = (
    (0, 1, -2),
    (1, -1, 1),
    (1, 0, -1),
    (2, -2, 2),
    (2, -1, 0),
    (2, 0, -2),
)

CYCLE_ELIMINATIONS: dict[Support, dict[str, object]] = {
    FIRST_CYCLE_SUPPORT: {
        "positive_amplitudes": {
            "A": ((0, 0, 2), "planar"),
            "B": ((1, -1, -1), "planar"),
            "C": ((1, -1, 1), "planar"),
            "D": ((2, -2, 0), "planar"),
            "e": ((0, 0, 1), "normal"),
            "f": ((1, -1, 0), "normal"),
        },
        "used_equations": (
            "16*e*D=7*f*C",
            "16*conj(e)*D=7*B*f",
            "5*e*C=8*A*f",
            "8*conj(A)*f=-5*conj(e)*B",
        ),
        "stretching_identity": "S/4=e*Z-conj(e*Z), Z=conj(C)*f+conj(f)*B",
        "elimination": (
            "if f=0 then e=0; otherwise the first two equations give |B|=|C|, "
            "and the last two give Z=5*e*(|C|^2-|B|^2)/(8*A)=0"
        ),
    },
    SECOND_CYCLE_SUPPORT: {
        "positive_amplitudes": {
            "P": ((0, 1, -2), "planar"),
            "D": ((2, -2, 2), "planar"),
            "W": ((2, -1, 0), "planar"),
            "X": ((2, 0, -2), "planar"),
            "e": ((1, -1, 1), "normal"),
            "f": ((1, 0, -1), "normal"),
        },
        "used_equations": (
            "16*e*X=9*f*W",
            "16*conj(e)*X=9*P*f",
            "11*e*W=24*f*D",
            "24*conj(f)*D=-11*conj(P)*e",
        ),
        "stretching_identity": "-S/36=e*Z-conj(e*Z), Z=conj(W)*f+conj(f)*P",
        "elimination": (
            "if f=0 then e=0; otherwise the first two equations give |P|=|W|, "
            "and the last two give Z=11*e*(|W|^2-|P|^2)/(24*D)=0"
        ),
    },
}


def _mask_indices(mask: int) -> tuple[int, ...]:
    indices: list[int] = []
    while mask:
        bit = mask & -mask
        indices.append(bit.bit_length() - 1)
        mask ^= bit
    return tuple(indices)


def _support_mask(indices: tuple[int, ...]) -> int:
    mask = 0
    for index in indices:
        mask |= 1 << index
    return mask


def _triad_index(
    representatives: tuple[Mode, ...],
) -> tuple[dict[tuple[int, int, int], Triad], tuple[tuple[int, Triad], ...]]:
    representative_index = {mode: index for index, mode in enumerate(representatives)}
    rows: list[tuple[int, Triad]] = []
    by_indices: dict[tuple[int, int, int], Triad] = {}
    for triad in five._noncollinear_triads(five._signed_support(representatives)):
        sorted_indices = sorted(
            representative_index[five._canonical_pair(mode)] for mode in triad
        )
        indices = sorted_indices[0], sorted_indices[1], sorted_indices[2]
        assert len(set(indices)) == 3
        assert indices not in by_indices
        by_indices[indices] = triad
        rows.append((_support_mask(indices), triad))
    return by_indices, tuple(rows)


def _representation_requirements(
    representatives: tuple[Mode, ...],
) -> dict[Mode, tuple[int, ...]]:
    representative_index = {mode: index for index, mode in enumerate(representatives)}
    signed = tuple(sorted(five._signed_support(representatives)))
    requirements: defaultdict[Mode, list[int]] = defaultdict(list)
    for left_index, left in enumerate(signed):
        for right in signed[left_index:]:
            left_representative = representative_index[five._canonical_pair(left)]
            right_representative = representative_index[five._canonical_pair(right)]
            requirements[five._add(left, right)].append(
                (1 << left_representative) | (1 << right_representative)
            )
    return {mode: tuple(masks) for mode, masks in requirements.items()}


def _representation_count(
    output: Mode,
    mask: int,
    requirements: dict[Mode, tuple[int, ...]],
) -> int:
    return sum(
        (required & mask) == required for required in requirements.get(output, ())
    )


def _triad_survives_fast(
    triad: Triad,
    mask: int,
    signed: frozenset[Mode],
    requirements: dict[Mode, tuple[int, ...]],
) -> bool:
    if len({five._norm_squared(mode) for mode in triad}) == 1:
        return False
    for left, right in (
        (triad[0], triad[1]),
        (triad[1], triad[2]),
        (triad[2], triad[0]),
    ):
        difference = five._subtract(left, right)
        if difference in signed:
            continue
        lengths = (
            five._norm_squared(left),
            five._norm_squared(right),
            five._norm_squared(difference),
        )
        if len(set(lengths)) == 3 and _representation_count(
            difference, mask, requirements
        ) == 1:
            return False
    return True


def _primitive_vector(mode: Mode, *, preserve_sign: bool = False) -> Mode:
    common = math.gcd(*(abs(component) for component in mode))
    primitive = (
        mode[0] // common,
        mode[1] // common,
        mode[2] // common,
    )
    if not preserve_sign and next(component for component in primitive if component) < 0:
        return five._negate(primitive)
    return primitive


def _supporting_planes(signed: frozenset[Mode]) -> tuple[tuple[Mode, int], ...]:
    points = tuple(sorted(signed))
    planes: set[tuple[Mode, int]] = set()
    for first, second, third in itertools.combinations(points, 3):
        normal = five._cross(five._subtract(second, first), five._subtract(third, first))
        if normal == ZERO_MODE:
            continue
        level = five._dot(normal, first)
        offsets = tuple(five._dot(normal, point) - level for point in points)
        if max(offsets) <= 0:
            oriented_normal, oriented_level = normal, level
        elif min(offsets) >= 0:
            oriented_normal, oriented_level = five._negate(normal), -level
        else:
            continue
        common = math.gcd(
            *(abs(component) for component in oriented_normal),
            abs(oriented_level),
        )
        primitive_normal = (
            oriented_normal[0] // common,
            oriented_normal[1] // common,
            oriented_normal[2] // common,
        )
        planes.add((primitive_normal, oriented_level // common))
    return tuple(sorted(planes))


def _populated_edge_certificate(
    support: Support,
    generic_pairs: tuple[tuple[Mode, Mode, Mode], ...],
) -> dict[str, object] | None:
    if five._rank_of_support(support) != 3:
        return None
    signed = five._signed_support(support)
    planes = _supporting_planes(signed)
    generic_endpoint_pairs = {
        five._ordered_pair(left, right) for _output, left, right in generic_pairs
    }
    nearest_edges: defaultdict[Mode, dict[Mode, Mode]] = defaultdict(dict)
    for left, right in itertools.combinations(sorted(signed), 2):
        common_normals = [
            normal
            for normal, level in planes
            if five._dot(normal, left) == level and five._dot(normal, right) == level
        ]
        if not any(
            five._cross(first, second) != ZERO_MODE
            for first, second in itertools.combinations(common_normals, 2)
        ):
            continue
        for start, end in ((left, right), (right, left)):
            direction = _primitive_vector(five._subtract(end, start), preserve_sign=True)
            current = nearest_edges[start].get(direction)
            if current is None or five._norm_squared(
                five._subtract(end, start)
            ) < five._norm_squared(five._subtract(current, start)):
                nearest_edges[start][direction] = end

    for vertex, by_direction in sorted(nearest_edges.items()):
        eligible = tuple(
            sorted(
                endpoint
                for endpoint in by_direction.values()
                if five._ordered_pair(vertex, endpoint) in generic_endpoint_pairs
            )
        )
        for first, second in itertools.combinations(eligible, 2):
            determinant = five._determinant((vertex, first, second))
            if determinant:
                return {
                    "vertex": vertex,
                    "nearest_edge_modes": (first, second),
                    "radial_determinant": determinant,
                }
    return None


def _planarity_certificate(support: Support) -> dict[str, object]:
    signed = five._signed_support(support)
    representations = five._pair_representations(signed)
    generic_pairs = five._generic_unique_pairs(signed, representations)
    planes: defaultdict[Mode, set[Mode]] = defaultdict(set)
    for _output, left, right in generic_pairs:
        normal = five._primitive_normal(
            five._canonical_pair(left), five._canonical_pair(right)
        )
        planes[five._canonical_pair(left)].add(normal)
        planes[five._canonical_pair(right)].add(normal)

    conflicts = tuple(
        (mode, tuple(sorted(normals)))
        for mode, normals in sorted(planes.items())
        if len(normals) >= 2
    )
    edge_certificate = _populated_edge_certificate(support, generic_pairs)
    if conflicts:
        return {
            "reason": "distinct_pair_planes_force_zero_mode",
            "conflicts": conflicts,
            "populated_edge_certificate": edge_certificate,
        }

    unresolved_triads: list[dict[str, object]] = []
    killed_triads: list[dict[str, object]] = []
    for triad in five._noncollinear_triads(signed):
        lengths = tuple(five._norm_squared(mode) for mode in triad)
        if len(set(lengths)) == 1:
            killed_triads.append(
                {
                    "triad": triad,
                    "length_squares": lengths,
                    "reason": "equal_shell_vandermonde_zero",
                }
            )
            continue
        normal = five._primitive_normal(triad[0], triad[1])
        forced = tuple(
            mode
            for mode in triad
            if normal in planes.get(five._canonical_pair(mode), set())
        )
        row: dict[str, object] = {
            "triad": triad,
            "length_squares": lengths,
            "forced_modes": forced,
            "plane_normal": normal,
        }
        if len(forced) >= 2:
            row["reason"] = "two_triad_coefficients_forced_planar"
            killed_triads.append(row)
        else:
            row["reason"] = "unresolved_by_planarity_incidence"
            unresolved_triads.append(row)

    if not unresolved_triads:
        return {
            "reason": "all_active_triads_zero",
            "killed_triads": killed_triads,
            "populated_edge_certificate": edge_certificate,
        }
    return {
        "reason": "unresolved",
        "killed_triads": killed_triads,
        "unresolved_triads": unresolved_triads,
        "populated_edge_certificate": edge_certificate,
    }


def _generate_candidates(
    representative_count: int,
    triad_rows: tuple[tuple[int, Triad], ...],
) -> set[int]:
    candidates: set[int] = set()
    all_indices = tuple(range(representative_count))
    for triad_mask, _triad in triad_rows:
        remaining = tuple(index for index in all_indices if not triad_mask & (1 << index))
        for extra in itertools.combinations(remaining, 3):
            candidates.add(triad_mask | _support_mask(extra))
    return candidates


@cache
def _six_support_records() -> tuple[
    tuple[dict[str, object], ...],
    Counter[str],
    Counter[int],
    int,
    int,
    int,
    int,
    int,
]:
    representatives = five._representatives(2)
    triads_by_indices, triad_rows = _triad_index(representatives)
    requirements = _representation_requirements(representatives)
    candidates = _generate_candidates(len(representatives), triad_rows)
    parity_rejected = 0
    triad_filter_rejected = 0
    raw_survivors = 0
    orbit_members: Counter[Support] = Counter()

    for mask in candidates:
        indices = _mask_indices(mask)
        support = tuple(representatives[index] for index in indices)
        if not five._mixed_parity(support):
            assert all(five._parity(mode) == ZERO_MODE for mode in support)
            parity_rejected += 1
            continue
        signed = five._signed_support(support)
        active_triads = tuple(
            triads_by_indices[triple]
            for triple in itertools.combinations(indices, 3)
            if triple in triads_by_indices
        )
        assert active_triads
        if not any(
            _triad_survives_fast(triad, mask, signed, requirements)
            for triad in active_triads
        ):
            triad_filter_rejected += 1
            continue
        raw_survivors += 1
        orbit_members[five._orbit_key(support)] += 1

    records: list[dict[str, object]] = []
    reasons: Counter[str] = Counter()
    orbit_sizes: Counter[int] = Counter()
    populated_edge_count = 0
    for support, member_count in sorted(orbit_members.items()):
        signed = five._signed_support(support)
        representations = five._pair_representations(signed)
        generic_pairs = five._generic_unique_pairs(signed, representations)
        absent = five._actual_absent_set(signed)
        certificate = _planarity_certificate(support)
        reason = cast(str, certificate["reason"])
        reasons[reason] += 1
        if certificate["populated_edge_certificate"] is not None:
            populated_edge_count += 1
        orbit_sizes[member_count] += 1
        records.append(
            {
                "support": support,
                "orbit_member_count": member_count,
                "support_rank": five._rank_of_support(support),
                "active_triad_count": len(five._noncollinear_triads(signed)),
                "positive_absent_mode_count": len(absent) // 2,
                "positive_absent_modes": tuple(
                    sorted(mode for mode in absent if five._is_representative(mode))
                ),
                "generic_unique_signed_block_count": len(generic_pairs),
                "certificate": certificate,
            }
        )

    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == ORBIT_DIGEST
    return (
        tuple(records),
        reasons,
        orbit_sizes,
        populated_edge_count,
        len(candidates),
        parity_rejected,
        triad_filter_rejected,
        raw_survivors,
    )


def _standard_basis(mode: Mode) -> tuple[Mode, Mode]:
    return five._transverse_basis(mode)


def _restricted_data(
    support: Support,
) -> tuple[Mode, tuple[Mode, ...], tuple[Variable, ...], VectorTable]:
    generic_pairs = five._generic_unique_pairs(
        five._signed_support(support),
        five._pair_representations(five._signed_support(support)),
    )
    forced = tuple(
        sorted(
            {
                five._canonical_pair(mode)
                for _output, left, right in generic_pairs
                for mode in (left, right)
            }
        )
    )
    support_rank = five._rank_of_support(support)
    if support_rank == 2:
        normal = next(
            five._primitive_normal(left, right)
            for left, right in itertools.combinations(support, 2)
            if five._cross(left, right) != ZERO_MODE
        )
    else:
        normals = {
            five._primitive_normal(
                five._canonical_pair(left), five._canonical_pair(right)
            )
            for _output, left, right in generic_pairs
        }
        assert len(normals) == 1
        normal = next(iter(normals))

    variables: list[Variable] = []
    vectors: VectorTable = {}
    for mode in sorted(five._signed_support(support)):
        representative = five._canonical_pair(mode)
        if representative in forced:
            variable = (mode, 0)
            variables.append(variable)
            vectors[variable] = five._cross(normal, representative)
        elif support_rank == 2:
            for polarization, vector in enumerate(
                (five._cross(normal, representative), normal)
            ):
                variable = mode, polarization
                variables.append(variable)
                vectors[variable] = vector
        else:
            for polarization, vector in enumerate(_standard_basis(mode)):
                variable = mode, polarization
                variables.append(variable)
                vectors[variable] = vector
    return normal, forced, tuple(variables), vectors


def _trilinear_vectors(
    first_mode: Mode,
    first_vector: Mode,
    second_mode: Mode,
    second_vector: Mode,
    third_mode: Mode,
    third_vector: Mode,
) -> int:
    if five._add(five._add(first_mode, second_mode), third_mode) != ZERO_MODE:
        return 0
    return five._norm_squared(first_mode) * five._dot(
        first_vector,
        five._cross(second_vector, five._cross(third_mode, third_vector)),
    )


def _derivative_polynomial(
    output: Mode,
    output_vector: Mode,
    variables: tuple[Variable, ...],
    vectors: VectorTable,
) -> IntegerPolynomial:
    polynomial: defaultdict[Monomial, int] = defaultdict(int)
    for left_index in range(len(variables)):
        for right_index in range(left_index, len(variables)):
            orderings = (
                ((left_index, right_index),)
                if left_index == right_index
                else ((left_index, right_index), (right_index, left_index))
            )
            coefficient = 0
            for ordered_left, ordered_right in orderings:
                left = variables[ordered_left]
                right = variables[ordered_right]
                coefficient += _trilinear_vectors(
                    output,
                    output_vector,
                    left[0],
                    vectors[left],
                    right[0],
                    vectors[right],
                )
                coefficient += _trilinear_vectors(
                    left[0],
                    vectors[left],
                    output,
                    output_vector,
                    right[0],
                    vectors[right],
                )
                coefficient += _trilinear_vectors(
                    left[0],
                    vectors[left],
                    right[0],
                    vectors[right],
                    output,
                    output_vector,
                )
            if coefficient:
                polynomial[(left_index, right_index)] += coefficient
    return dict(polynomial)


def _stretching_polynomial(
    variables: tuple[Variable, ...],
    vectors: VectorTable,
) -> RationalPolynomial:
    polynomial: defaultdict[Monomial, Fraction] = defaultdict(Fraction)
    for variation_index, variation in enumerate(variables):
        row = _derivative_polynomial(
            variation[0], vectors[variation], variables, vectors
        )
        for monomial, coefficient in row.items():
            ordered_monomial = tuple(sorted((variation_index, *monomial)))
            polynomial[ordered_monomial] += Fraction(coefficient, 3)
    return {
        monomial: coefficient
        for monomial, coefficient in polynomial.items()
        if coefficient
    }


def _restricted_outer_rows(
    support: Support,
    normal: Mode,
    variables: tuple[Variable, ...],
    vectors: VectorTable,
) -> tuple[dict[str, object], ...]:
    rows: list[dict[str, object]] = []
    support_rank = five._rank_of_support(support)
    for output in sorted(five._actual_absent_set(five._signed_support(support))):
        variation_basis = (
            (five._cross(normal, five._canonical_pair(output)), normal)
            if support_rank == 2
            else _standard_basis(output)
        )
        for polarization, output_vector in enumerate(variation_basis):
            polynomial = _derivative_polynomial(
                output, output_vector, variables, vectors
            )
            if polynomial:
                rows.append(
                    {
                        "output": output,
                        "polarization": polarization,
                        "variation_vector": output_vector,
                        "terms": _integer_row(polynomial),
                    }
                )
    return tuple(rows)


def _integer_row(polynomial: IntegerPolynomial) -> tuple[dict[str, object], ...]:
    return tuple(
        {"monomial": monomial, "coefficient": coefficient}
        for monomial, coefficient in sorted(polynomial.items())
    )


def _fraction_row(polynomial: RationalPolynomial) -> tuple[dict[str, object], ...]:
    return tuple(
        {
            "monomial": monomial,
            "coefficient": (coefficient.numerator, coefficient.denominator),
        }
        for monomial, coefficient in sorted(polynomial.items())
    )


def _generic_blocks(support: Support) -> tuple[dict[str, object], ...]:
    signed = five._signed_support(support)
    representations = five._pair_representations(signed)
    return tuple(
        {
            "output": output,
            "left": left,
            "right": right,
            "length_squares": (
                five._norm_squared(left),
                five._norm_squared(right),
                five._norm_squared(output),
            ),
            "primitive_plane_normal": five._primitive_normal(
                five._canonical_pair(left), five._canonical_pair(right)
            ),
        }
        for output, left, right in five._generic_unique_pairs(signed, representations)
    )


def _rank_two_record(
    orbit_index: int,
    main_record: dict[str, object],
    support: Support,
) -> dict[str, object]:
    normal, forced, variables, vectors = _restricted_data(support)
    labeled_rows = _restricted_outer_rows(support, normal, variables, vectors)
    stretching = _stretching_polynomial(variables, vectors)
    variable_table = tuple(
        {
            "index": index,
            "mode": variable[0],
            "polarization": variable[1],
            "vector": vectors[variable],
        }
        for index, variable in enumerate(variables)
    )
    forced_set = set(forced)
    singleton_rows: list[dict[str, object]] = []
    killed_normal_indices: set[int] = set()
    for row in labeled_rows:
        terms = cast(tuple[dict[str, object], ...], row["terms"])
        if len(terms) != 1:
            continue
        monomial = cast(Monomial, terms[0]["monomial"])
        if len(monomial) != 2:
            continue
        for forced_index, other_index in (monomial, tuple(reversed(monomial))):
            forced_variable = variables[forced_index]
            other_variable = variables[other_index]
            if (
                five._canonical_pair(forced_variable[0]) in forced_set
                and forced_variable[1] == 0
                and five._canonical_pair(other_variable[0]) not in forced_set
                and other_variable[1] == 1
            ):
                singleton_rows.append(row)
                killed_normal_indices.add(other_index)

    if not stretching:
        closure: dict[str, object] = {
            "reason": "stretching_identically_zero_after_generic_planarity",
            "used_outer_rows": (),
            "elimination": "the restricted exact stretching polynomial is empty",
        }
    elif killed_normal_indices and all(
        set(monomial) & killed_normal_indices for monomial in stretching
    ):
        closure = {
            "reason": "singleton_rows_force_remaining_normal_coordinates_zero",
            "used_outer_rows": tuple(singleton_rows),
            "killed_variable_indices": tuple(sorted(killed_normal_indices)),
            "elimination": (
                "each selected monomial row is a nonzero forced planar amplitude times "
                "one normal coordinate; every stretching monomial contains a killed coordinate"
            ),
        }
    else:
        assert support in CYCLE_ELIMINATIONS
        closure = {
            "reason": "hermitian_magnitude_cycle_cancels_stretching",
            "used_outer_rows": labeled_rows,
            **CYCLE_ELIMINATIONS[support],
        }

    return {
        "orbit_index": orbit_index,
        "support": support,
        "support_rank": 2,
        "positive_absent_modes": main_record["positive_absent_modes"],
        "coordinate_convention": {
            "plane_normal": normal,
            "planar_vector": "cross(plane_normal, canonical_mode)",
            "normal_vector": "plane_normal",
            "negative_mode_coordinates": "Hermitian conjugates in the same canonical basis",
        },
        "generic_unique_blocks": _generic_blocks(support),
        "forced_planar_modes": forced,
        "variable_table": variable_table,
        "complete_restricted_outer_rows": labeled_rows,
        "restricted_stretching_polynomial": _fraction_row(stretching),
        "closure": closure,
        "final_conclusion": "S=0",
    }


def _rank_three_record(
    orbit_index: int,
    main_record: dict[str, object],
    support: Support,
) -> dict[str, object]:
    normal, forced, variables, vectors = _restricted_data(support)
    labeled_rows = _restricted_outer_rows(support, normal, variables, vectors)
    stretching = _stretching_polynomial(variables, vectors)
    selected = tuple(
        row
        for row in labeled_rows
        if (row["output"], row["polarization"])
        in (((-2, 0, 2), 0), ((2, -2, 0), 0))
    )
    assert len(selected) == 2
    assert selected[0]["terms"] == (
        {"monomial": (9, 16), "coefficient": -32},
        {"monomial": (9, 17), "coefficient": -80},
    )
    assert selected[1]["terms"] == (
        {"monomial": (0, 9), "coefficient": 32},
        {"monomial": (1, 9), "coefficient": -80},
    )
    variable_table = tuple(
        {
            "index": index,
            "mode": variable[0],
            "polarization": variable[1],
            "vector": vectors[variable],
        }
        for index, variable in enumerate(variables)
    )
    return {
        "orbit_index": orbit_index,
        "support": support,
        "support_rank": 3,
        "positive_absent_modes": main_record["positive_absent_modes"],
        "coordinate_convention": {
            "constraint_normal": normal,
            "forced_mode_vector": "cross(constraint_normal, canonical_mode)",
            "unforced_mode_vectors": "standard_basis(canonical_mode)",
            "negative_mode_coordinates": "Hermitian conjugates in the same canonical basis",
        },
        "generic_unique_blocks": _generic_blocks(support),
        "forced_planar_modes": forced,
        "variable_table": variable_table,
        "complete_restricted_outer_row_count": len(labeled_rows),
        "used_outer_rows": selected,
        "restricted_stretching_polynomial": _fraction_row(stretching),
        "closure": {
            "reason": "hermitian_incompatible_rows_force_supported_mode_zero",
            "positive_forced_amplitude_index": 9,
            "target_mode_coordinate_indices": (16, 17),
            "equations": (
                "A*(2*F0+5*F1)=0",
                "A*(2*conj(F0)-5*conj(F1))=0",
            ),
            "elimination": (
                "exact support gives A!=0; conjugating the second equation and combining "
                "with the first gives F0=F1=0, contradicting exact support at (2,-1,-1)"
            ),
        },
        "final_conclusion": "no exact-support outer-stationary field",
    }


def _final_certificate_records(
    main_records: tuple[dict[str, object], ...],
) -> tuple[dict[str, object], ...]:
    unresolved = tuple(
        record
        for record in main_records
        if cast(dict[str, object], record["certificate"])["reason"] == "unresolved"
    )
    records: list[dict[str, object]] = []
    for orbit_index, main_record in enumerate(unresolved):
        support = cast(Support, main_record["support"])
        if main_record["support_rank"] == 2:
            records.append(_rank_two_record(orbit_index, main_record, support))
        else:
            records.append(_rank_three_record(orbit_index, main_record, support))
    assert len(records) == 10
    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == CERTIFICATE_DIGEST
    return tuple(records)


def _orbit_size(support: Support) -> int:
    return len(
        {
            tuple(
                sorted(
                    five._canonical_pair(five._rotate(rotation, mode))
                    for mode in support
                )
            )
            for rotation in five._proper_cube_rotations()
        }
    )


def _row_lookup(record: dict[str, object]) -> dict[tuple[Mode, int], IntegerPolynomial]:
    rows = cast(tuple[dict[str, object], ...], record["complete_restricted_outer_rows"])
    return {
        (cast(Mode, row["output"]), cast(int, row["polarization"])): {
            cast(Monomial, term["monomial"]): cast(int, term["coefficient"])
            for term in cast(tuple[dict[str, object], ...], row["terms"])
        }
        for row in rows
    }


def _stored_stretching(record: dict[str, object]) -> RationalPolynomial:
    rows = cast(tuple[dict[str, object], ...], record["restricted_stretching_polynomial"])
    return {
        cast(Monomial, row["monomial"]): Fraction(
            *cast(tuple[int, int], row["coefficient"])
        )
        for row in rows
    }


def test_complete_six_support_universe_and_orbit_certificates_are_exact() -> None:
    (
        records,
        reasons,
        orbit_sizes,
        populated_edge_count,
        candidate_count,
        parity_rejected,
        triad_filter_rejected,
        raw_survivors,
    ) = _six_support_records()

    assert len(five._representatives(2)) == 62
    assert len(_triad_index(five._representatives(2))[1]) == 534
    assert math.comb(62, 6) == 61_474_519
    assert candidate_count == 15_678_039
    assert math.comb(62, 6) - candidate_count == 45_796_480
    assert parity_rejected == 1_417
    assert triad_filter_rejected == 15_563_102
    assert raw_survivors == 113_520
    assert parity_rejected + triad_filter_rejected + raw_survivors == candidate_count
    assert len(records) == 5_191
    assert orbit_sizes == {3: 4, 6: 76, 12: 801, 24: 4_310}
    assert sum(cast(int, record["orbit_member_count"]) for record in records) == 113_520
    assert Counter(
        (
            cast(int, record["orbit_member_count"]),
            24 // cast(int, record["orbit_member_count"]),
        )
        for record in records
    ) == {(3, 8): 4, (6, 4): 76, (12, 2): 801, (24, 1): 4_310}
    assert reasons == {
        "distinct_pair_planes_force_zero_mode": 4_959,
        "all_active_triads_zero": 222,
        "unresolved": 10,
    }
    assert populated_edge_count == 4_939

    unresolved_ranks: Counter[int] = Counter()
    has_interior_hole = False
    for record in records:
        support = cast(Support, record["support"])
        member_count = cast(int, record["orbit_member_count"])
        assert _orbit_size(support) == member_count
        absent = five._actual_absent_set(five._signed_support(support))
        stored_absent = cast(tuple[Mode, ...], record["positive_absent_modes"])
        assert set(stored_absent) == {
            mode for mode in absent if five._is_representative(mode)
        }
        assert len(stored_absent) == record["positive_absent_mode_count"]
        has_interior_hole |= any(max(map(abs, mode)) <= 2 for mode in absent)
        certificate = cast(dict[str, object], record["certificate"])
        if certificate["reason"] == "unresolved":
            unresolved_ranks[cast(int, record["support_rank"])] += 1
    assert has_interior_hole
    assert unresolved_ranks == {2: 9, 3: 1}


def test_all_ten_exceptional_orbits_have_raw_tensor_certificates() -> None:
    main_records = _six_support_records()[0]
    records = _final_certificate_records(main_records)
    assert Counter(
        cast(str, cast(dict[str, object], record["closure"])["reason"])
        for record in records
    ) == {
        "stretching_identically_zero_after_generic_planarity": 4,
        "singleton_rows_force_remaining_normal_coordinates_zero": 3,
        "hermitian_magnitude_cycle_cancels_stretching": 2,
        "hermitian_incompatible_rows_force_supported_mode_zero": 1,
    }

    first_cycle = records[3]
    assert first_cycle["support"] == FIRST_CYCLE_SUPPORT
    first_rows = _row_lookup(first_cycle)
    assert first_rows[(-2, 2, -1), 1] == {(9, 15): 64, (13, 14): -28}
    assert first_rows[(-2, 2, 1), 1] == {(7, 15): -64, (11, 13): 28}
    assert first_rows[(-1, 1, -2), 1] == {(9, 14): 20, (10, 13): -32}
    assert first_rows[(-1, 1, 2), 1] == {(5, 13): -32, (7, 11): -20}
    assert _stored_stretching(first_cycle) == {
        (1, 9, 13): Fraction(4),
        (3, 7, 14): Fraction(-4),
        (3, 9, 11): Fraction(4),
        (4, 7, 13): Fraction(-4),
    }

    second_cycle = records[7]
    assert second_cycle["support"] == SECOND_CYCLE_SUPPORT
    second_rows = _row_lookup(second_cycle)
    assert second_rows[(-3, 1, 1), 1] == {(10, 15): 576, (12, 14): -324}
    assert second_rows[(-1, -1, 3), 1] == {(6, 15): -576, (8, 12): 324}
    assert second_rows[(-3, 2, -1), 1] == {(10, 14): 396, (12, 13): -864}
    assert second_rows[(-1, 2, -3), 1] == {(4, 13): 864, (7, 10): 396}
    assert _stored_stretching(second_cycle) == {
        (1, 10, 12): Fraction(-36),
        (4, 6, 14): Fraction(36),
        (4, 8, 10): Fraction(-36),
        (6, 7, 12): Fraction(36),
    }

    rank_three = records[9]
    assert rank_three["support"] == (
        (0, 1, -1),
        (1, -2, -1),
        (1, -1, -2),
        (1, -1, 2),
        (1, 2, -1),
        (2, -1, -1),
    )
    assert cast(dict[str, object], rank_three["coordinate_convention"])[
        "constraint_normal"
    ] == (1, -1, -1)
    assert rank_three["used_outer_rows"] == (
        {
            "output": (-2, 0, 2),
            "polarization": 0,
            "variation_vector": (0, 2, 0),
            "terms": (
                {"monomial": (9, 16), "coefficient": -32},
                {"monomial": (9, 17), "coefficient": -80},
            ),
        },
        {
            "output": (2, -2, 0),
            "polarization": 0,
            "variation_vector": (0, 0, -2),
            "terms": (
                {"monomial": (0, 9), "coefficient": 32},
                {"monomial": (1, 9), "coefficient": -80},
            ),
        },
    )


def test_proof_binds_dependencies_actual_support_logic_and_strict_scope() -> None:
    proof = PROOF_PATH.read_text()
    normalized = " ".join(proof.split())
    proof_directory = PROOF_PATH.parent

    assert "A(K)=(-(K+K)) minus (K union {0})" in proof
    assert "holes inside `B_2`" in proof
    assert "61,474,519" in proof
    assert "113,520" in proof
    assert "5,191" in proof
    assert "4,959" in proof and "222" in proof and "10" in proof
    assert "1,417 all-even" in normalized
    assert "actual support has at most five" in normalized
    assert "seven positive representatives" in normalized
    assert "does not solve the Clay Millennium problem" in normalized
    assert "bcfb2cec5c58c566b530081e5084e4695ae379ba3b64e5edbf92fce981e9cd20" in proof
    assert "c9560365ee09285aba80e89cca0cbd8d0f825ea8ccac25c5a8eb3790e0096940" in proof
    assert hashlib.sha256(
        (proof_directory / "bandwidth-one-outer-system-reduction.md").read_bytes()
    ).hexdigest() == "4d7d9fc734ff30ef42dd12da12bc61d728b9d6a577a958fd3de19f05b071a030"
    assert hashlib.sha256(
        (proof_directory / "bandwidth-two-five-support-obstruction.md").read_bytes()
    ).hexdigest() == "a677e6093e55e78d1d907dce37c6603e04912fb1e400751461bd7f901c8d8ff9"
    assert hashlib.sha256(
        (proof_directory / "finite-support-clean-edge-obstruction.md").read_bytes()
    ).hexdigest() == "4084d29a590f329e71dad82b59510f253f15e3d4e0b27b8b29f5ee6bca8e9cfe"
