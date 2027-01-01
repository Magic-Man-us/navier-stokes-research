from __future__ import annotations

from collections import defaultdict
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path

type Mode = tuple[int, int, int]
type Triad = tuple[Mode, Mode, Mode]
type ModePair = tuple[Mode, Mode]

ZERO_MODE: Mode = (0, 0, 0)
BANDWIDTH_TWO = 2
BANDWIDTH_THREE = 3
EXPECTED_BANDWIDTH_TWO_TRIADS = 534
EXPECTED_HOSTILE_SUPPORTS = 83_130
EXPECTED_OUTSIDE_BANDWIDTH_TWO_SUPPORTS = 54_402
EXPECTED_PROTECTION_SIGNED_CANDIDATE_OCCURRENCES = 22_992
EXPECTED_EXISTING_OLD_SIGNED_CANDIDATE_OCCURRENCES = 6_408
EXPECTED_NEW_SIGNED_CANDIDATE_OCCURRENCES = 16_584
EXPECTED_NEW_ANTIPODAL_PAIR_OCCURRENCES = 8_292
EXPECTED_NEW_BANDWIDTH_THREE_SIGNED_CANDIDATE_OCCURRENCES = 5_940
EXPECTED_NEW_BANDWIDTH_THREE_ANTIPODAL_PAIR_OCCURRENCES = 2_970
EXPECTED_MAX_PROTECTION_CANDIDATE_BANDWIDTH = 6
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "arbitrary-bandwidth-four-support-obstruction.md"
)


def _add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _subtract(left: Mode, right: Mode) -> Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _dot(left: Mode, right: Mode) -> int:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _determinant(first: Mode, second: Mode, third: Mode) -> int:
    return _dot(_cross(first, second), third)


def _norm_squared(mode: Mode) -> int:
    return _dot(mode, mode)


def _canonical(mode: Mode) -> Mode:
    return mode if mode > ZERO_MODE else _negate(mode)


def _representatives(bandwidth: int) -> tuple[Mode, ...]:
    return tuple(
        (x, y, z)
        for x, y, z in product(range(-bandwidth, bandwidth + 1), repeat=3)
        for mode in ((x, y, z),)
        if mode != ZERO_MODE and mode > ZERO_MODE
    )


def _signed_support(support: tuple[Mode, ...]) -> frozenset[Mode]:
    return frozenset((*support, *(_negate(mode) for mode in support)))


def _pair_representations(signed: frozenset[Mode]) -> dict[Mode, tuple[ModePair, ...]]:
    pairs: defaultdict[Mode, list[ModePair]] = defaultdict(list)
    for left, right in combinations_with_replacement(sorted(signed), 2):
        pairs[_add(left, right)].append((left, right))
    return {output: tuple(representations) for output, representations in pairs.items()}


def _noncollinear_triads(signed: frozenset[Mode]) -> tuple[Triad, ...]:
    return tuple(
        triad
        for triad in combinations(sorted(signed), 3)
        if _add(_add(triad[0], triad[1]), triad[2]) == ZERO_MODE
        and _cross(triad[0], triad[1]) != ZERO_MODE
    )


def _canonical_triad_support(triad: Triad) -> tuple[Mode, ...]:
    return tuple(sorted({_canonical(mode) for mode in triad}))


def _bandwidth_two_triads() -> tuple[tuple[Mode, ...], ...]:
    signed = _signed_support(_representatives(BANDWIDTH_TWO))
    triads = {
        _canonical_triad_support((left, right, _negate(_add(left, right))))
        for left, right in combinations(sorted(signed), 2)
        if _negate(_add(left, right)) in signed and _cross(left, right) != ZERO_MODE
    }
    assert all(len(triad) == 3 for triad in triads)
    return tuple(sorted(triads))


def _oriented_triad(support: tuple[Mode, ...]) -> Triad:
    triads = _noncollinear_triads(_signed_support(support))
    assert len(triads) == 2
    return triads[-1]


def _generic_difference_pairs(triad: Triad) -> tuple[ModePair, ...]:
    result: list[ModePair] = []
    for left, right in combinations(triad, 2):
        output = _subtract(left, right)
        if len({_norm_squared(left), _norm_squared(right), _norm_squared(output)}) == 3:
            result.append((left, right))
    return tuple(result)


def _symmetrized_contraction(records: Triad, vectors: Triad) -> int:
    result = 0
    for order in permutations(range(3)):
        first, second, third = order
        result += _norm_squared(records[first]) * _dot(
            vectors[first],
            _cross(vectors[second], _cross(records[third], vectors[third])),
        )
    return result


def test_fourth_off_plane_pair_cannot_change_the_triad_additive_structure() -> None:
    base_triads = _bandwidth_two_triads()
    assert len(base_triads) == EXPECTED_BANDWIDTH_TWO_TRIADS
    fourth_representatives = _representatives(BANDWIDTH_THREE)
    checked_supports: set[tuple[Mode, ...]] = set()
    outside_bandwidth_two = 0

    for base_support in base_triads:
        triad = _oriented_triad(base_support)
        first, second, _third = triad
        assert _generic_difference_pairs(triad) or len({_norm_squared(mode) for mode in triad}) == 1
        for fourth in fourth_representatives:
            if fourth in base_support or _determinant(first, second, fourth) == 0:
                continue
            support = tuple(sorted((*base_support, fourth)))
            if support in checked_supports:
                continue
            checked_supports.add(support)
            if max(map(abs, fourth)) > BANDWIDTH_TWO:
                outside_bandwidth_two += 1

            signed = _signed_support(support)
            active_supports = {
                _canonical_triad_support(active) for active in _noncollinear_triads(signed)
            }
            assert active_supports == {base_support}

            representations = _pair_representations(signed)
            for left, right in combinations(triad, 2):
                output = _subtract(left, right)
                assert output not in signed
                assert representations[output] == (tuple(sorted((left, _negate(right)))),)

    assert len(checked_supports) == EXPECTED_HOSTILE_SUPPORTS
    assert outside_bandwidth_two == EXPECTED_OUTSIDE_BANDWIDTH_TWO_SUPPORTS


def test_protection_candidate_superset_is_planar_and_has_exact_inventory() -> None:
    signed_candidate_occurrences = 0
    existing_old_signed_occurrences = 0
    new_signed_occurrences = 0
    new_antipodal_pair_occurrences = 0
    new_bandwidth_three_signed_occurrences = 0
    new_bandwidth_three_antipodal_pair_occurrences = 0
    maximum_candidate_bandwidth = 0
    for support in _bandwidth_two_triads():
        triad = _oriented_triad(support)
        signed_triad = _signed_support(support)
        first, second, _third = triad
        for left, right in combinations(triad, 2):
            output = _subtract(left, right)
            candidates = {output, _negate(output)}
            for old_mode in signed_triad:
                candidate = _subtract(output, old_mode)
                candidates.update((candidate, _negate(candidate)))
            if all(component % 2 == 0 for component in output):
                half = output[0] // 2, output[1] // 2, output[2] // 2
                candidates.update((half, _negate(half)))

            nonzero_candidates = candidates - {ZERO_MODE}
            new_candidates = nonzero_candidates - signed_triad
            signed_candidate_occurrences += len(nonzero_candidates)
            existing_old_signed_occurrences += len(nonzero_candidates & signed_triad)
            new_signed_occurrences += len(new_candidates)
            new_antipodal_pair_occurrences += len({_canonical(mode) for mode in new_candidates})
            new_bandwidth_three = {
                mode for mode in new_candidates if max(map(abs, mode)) <= BANDWIDTH_THREE
            }
            new_bandwidth_three_signed_occurrences += len(new_bandwidth_three)
            new_bandwidth_three_antipodal_pair_occurrences += len(
                {_canonical(mode) for mode in new_bandwidth_three}
            )
            maximum_candidate_bandwidth = max(
                maximum_candidate_bandwidth,
                *(max(map(abs, mode)) for mode in nonzero_candidates),
            )

            for candidate in nonzero_candidates:
                assert _determinant(first, second, candidate) == 0

    assert signed_candidate_occurrences == EXPECTED_PROTECTION_SIGNED_CANDIDATE_OCCURRENCES
    assert existing_old_signed_occurrences == EXPECTED_EXISTING_OLD_SIGNED_CANDIDATE_OCCURRENCES
    assert new_signed_occurrences == EXPECTED_NEW_SIGNED_CANDIDATE_OCCURRENCES
    assert new_antipodal_pair_occurrences == EXPECTED_NEW_ANTIPODAL_PAIR_OCCURRENCES
    assert (
        new_bandwidth_three_signed_occurrences
        == EXPECTED_NEW_BANDWIDTH_THREE_SIGNED_CANDIDATE_OCCURRENCES
    )
    assert (
        new_bandwidth_three_antipodal_pair_occurrences
        == EXPECTED_NEW_BANDWIDTH_THREE_ANTIPODAL_PAIR_OCCURRENCES
    )
    assert maximum_candidate_bandwidth == EXPECTED_MAX_PROTECTION_CANDIDATE_BANDWIDTH


def test_equal_shell_and_two_planar_endpoint_cancellations_are_exact() -> None:
    equal_shell_triads = 0
    generic_triads = 0
    for support in _bandwidth_two_triads():
        triad = _oriented_triad(support)
        shells = {_norm_squared(mode) for mode in triad}
        if len(shells) == 1:
            equal_shell_triads += 1
            for helicities in product((-1, 1), repeat=3):
                first_sign, second_sign, third_sign = helicities
                assert (first_sign - second_sign) * (second_sign - third_sign) * (
                    third_sign - first_sign
                ) == 0
            continue

        generic_pairs = _generic_difference_pairs(triad)
        assert generic_pairs
        generic_triads += 1
        first, second = generic_pairs[0]
        third = next(mode for mode in triad if mode not in (first, second))
        normal = _cross(first, second)
        planar_first = _cross(normal, first)
        planar_second = _cross(normal, second)
        for third_vector in (_cross(normal, third), normal):
            assert (
                _symmetrized_contraction(
                    (first, second, third),
                    (planar_first, planar_second, third_vector),
                )
                == 0
            )

    assert equal_shell_triads > 0
    assert generic_triads > 0


def test_no_triad_rank_three_support_has_no_stretching_character() -> None:
    support = ((0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 1))
    assert _determinant(support[0], support[1], support[2]) != 0
    assert _noncollinear_triads(_signed_support(support)) == ()


def test_noncospherical_prism_survives_edges_but_not_actual_nonedge_pairs() -> None:
    planar_vertices = ((-2, 3), (-3, 2), (0, -4), (2, -3), (3, -2), (0, 4))
    top = tuple((x, y, 1) for x, y in planar_vertices)
    representatives = tuple(sorted({_canonical(mode) for mode in top}))
    signed = _signed_support(representatives)
    assert {_norm_squared(mode) for mode in signed} == {14, 17}

    prism_edges: set[frozenset[Mode]] = set()
    for height in (-1, 1):
        face = tuple((x, y, height) for x, y in planar_vertices)
        for index, mode in enumerate(face):
            prism_edges.add(frozenset((mode, face[(index + 1) % len(face)])))
    for x, y in planar_vertices:
        prism_edges.add(frozenset(((x, y, -1), (x, y, 1))))

    generic_edge_normals: defaultdict[Mode, set[Mode]] = defaultdict(set)
    for edge in prism_edges:
        left, right = tuple(edge)
        for endpoint, partner in ((left, right), (right, left)):
            if _norm_squared(endpoint) not in {
                _norm_squared(partner),
                _norm_squared(_add(endpoint, partner)),
            }:
                generic_edge_normals[endpoint].add(_cross(endpoint, partner))
    assert all(len(normals) <= 1 for normals in generic_edge_normals.values())

    representations = _pair_representations(signed)
    first_pair = ((-3, 2, 1), (0, 4, 1))
    second_pair = ((-2, 3, -1), (0, -4, -1))
    for pair in (first_pair, second_pair):
        output = _add(*pair)
        assert output not in signed
        assert representations[output] == (tuple(sorted(pair)),)
        assert len({_norm_squared(pair[0]), _norm_squared(pair[1]), _norm_squared(output)}) == 3
    first_normal = _cross(*first_pair)
    second_normal = _cross(*second_pair)
    assert _cross(first_normal, second_normal) != ZERO_MODE


def test_proof_states_the_new_scope_and_every_branch() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required = (
        "at most four positive Hermitian representative modes",
        "arbitrary Fourier bandwidth",
        "actual-absent",
        "the fourth representative lies outside the triad plane",
        "occupied difference",
        "multiply represented",
        "repeated-input pair",
        "equal-shell",
        "no noncollinear triad",
        "two planar endpoints",
        "does not address five representative modes",
        "does not solve the Clay Millennium problem",
    )
    for statement in required:
        assert statement in proof
