from __future__ import annotations

from collections import defaultdict
from itertools import combinations_with_replacement, product
from pathlib import Path

type Mode = tuple[int, int, int]
type ModePair = tuple[Mode, Mode]

ZERO_MODE: Mode = (0, 0, 0)
BANDWIDTH_ONE = 1
BANDWIDTH_TWO = 2
BANDWIDTH_THREE = 3
EXPECTED_GENERIC_ORDERED_TRIADS = 102_048
EXPECTED_ONE_PLANAR_PROTECTOR_CORES = 15_264
EXPECTED_TWO_OFF_PLANE_CORE_OCCURRENCES = 39_552
EXPECTED_OLD_DIFFERENCE_REPRESENTATION_CHECKS = 79_104
PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "arbitrary-bandwidth-five-support-obstruction.md"
)


def _add(left: Mode, right: Mode) -> Mode:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
    )


def _subtract(left: Mode, right: Mode) -> Mode:
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def _scale(factor: int, mode: Mode) -> Mode:
    return factor * mode[0], factor * mode[1], factor * mode[2]


def _negate(mode: Mode) -> Mode:
    return _scale(-1, mode)


def _dot(left: Mode, right: Mode) -> int:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _norm_squared(mode: Mode) -> int:
    return _dot(mode, mode)


def _modes(bandwidth: int) -> tuple[Mode, ...]:
    return tuple(
        (first, second, third)
        for first, second, third in product(range(-bandwidth, bandwidth + 1), repeat=3)
        if (first, second, third) != ZERO_MODE
    )


def _difference_is_generic(left: Mode, right: Mode) -> bool:
    return (
        len(
            {
                _norm_squared(left),
                _norm_squared(right),
                _norm_squared(_subtract(left, right)),
            }
        )
        == 3
    )


def _signed_support(representatives: tuple[Mode, ...]) -> frozenset[Mode]:
    return frozenset((*representatives, *(_negate(mode) for mode in representatives)))


def _ordered_pair(left: Mode, right: Mode) -> ModePair:
    return (left, right) if left <= right else (right, left)


def _pair_representations(support: frozenset[Mode]) -> dict[Mode, frozenset[ModePair]]:
    result: defaultdict[Mode, set[ModePair]] = defaultdict(set)
    for left, right in combinations_with_replacement(sorted(support), 2):
        result[_add(left, right)].add((left, right))
    return {output: frozenset(pairs) for output, pairs in result.items()}


def test_two_generic_differences_and_one_planar_taxonomy_resist_b3_search() -> None:
    generic_ordered_triads = 0
    one_planar_protector_cores = 0

    for p in _modes(BANDWIDTH_THREE):
        for q in _modes(BANDWIDTH_THREE):
            r = _negate(_add(p, q))
            if r == ZERO_MODE or _cross(p, q) == ZERO_MODE or not _difference_is_generic(p, q):
                continue

            generic_ordered_triads += 1
            assert _difference_is_generic(p, r) or _difference_is_generic(q, r)

            if _norm_squared(p) != _norm_squared(r) or _norm_squared(p) == _norm_squared(q):
                continue

            difference = _subtract(p, q)
            protectors: tuple[tuple[str, Mode], ...] = (
                ("difference", difference),
                ("two-p-minus-q", _subtract(_scale(2, p), q)),
                ("p-minus-two-q", _subtract(p, _scale(2, q))),
                ("two-p", _scale(2, p)),
                ("negative-two-q", _scale(-2, q)),
            )
            if all(component % 2 == 0 for component in difference):
                half_difference = (
                    difference[0] // 2,
                    difference[1] // 2,
                    difference[2] // 2,
                )
                protectors += (("half-difference", half_difference),)

            old_support = _signed_support((p, q, r))
            for name, protector in protectors:
                if protector in old_support:
                    continue
                one_planar_protector_cores += 1
                can_avoid_a_second_normal_at_rank_raiser = (
                    _norm_squared(protector) == _norm_squared(p)
                    or _cross(protector, q) == ZERO_MODE
                )
                if not can_avoid_a_second_normal_at_rank_raiser:
                    continue

                assert name in {"negative-two-q", "half-difference"}
                if name == "half-difference":
                    assert _norm_squared(protector) != _norm_squared(p)
                    continue

                assert _norm_squared(p) != 4 * _norm_squared(q)
                planar_support = _signed_support((p, q, r, protector))
                representations = _pair_representations(planar_support)
                for old_mode in (p, r):
                    output = _add(protector, old_mode)
                    assert output not in planar_support
                    assert representations[output] == {_ordered_pair(protector, old_mode)}
                    assert (
                        len(
                            {
                                _norm_squared(protector),
                                _norm_squared(old_mode),
                                _norm_squared(output),
                            }
                        )
                        == 3
                    )

    assert generic_ordered_triads == EXPECTED_GENERIC_ORDERED_TRIADS
    assert one_planar_protector_cores == EXPECTED_ONE_PLANAR_PROTECTOR_CORES


def test_two_off_plane_cores_retain_an_exact_generic_old_difference() -> None:
    core_occurrences = 0
    representation_checks = 0

    for p in _modes(BANDWIDTH_ONE):
        for q in _modes(BANDWIDTH_ONE):
            r = _negate(_add(p, q))
            if r == ZERO_MODE or _cross(p, q) == ZERO_MODE or not _difference_is_generic(p, q):
                continue

            difference = _subtract(p, q)
            other_differences = _subtract(p, r), _subtract(q, r)
            normal = _cross(p, q)
            for first_extra in _modes(BANDWIDTH_TWO):
                if _dot(normal, first_extra) == 0:
                    continue
                second_extra = _subtract(difference, first_extra)
                if _dot(normal, second_extra) == 0:
                    continue

                support = _signed_support((p, q, r, first_extra, second_extra))
                if len(support) != 10:
                    continue

                core_occurrences += 1
                representations = _pair_representations(support)
                for output, expected_pair in zip(
                    other_differences,
                    ((p, _negate(r)), (q, _negate(r))),
                    strict=True,
                ):
                    assert output not in support
                    assert representations[output] == {_ordered_pair(*expected_pair)}
                    representation_checks += 1

                assert _difference_is_generic(p, r) or _difference_is_generic(q, r)

    assert core_occurrences == EXPECTED_TWO_OFF_PLANE_CORE_OCCURRENCES
    assert representation_checks == EXPECTED_OLD_DIFFERENCE_REPRESENTATION_CHECKS


def test_formal_two_off_plane_pair_collision_inventory_is_complete() -> None:
    p: Mode = (0, 1, 0)
    q: Mode = (0, 0, 1)
    r = _negate(_add(p, q))
    first_extra: Mode = (1, 0, 0)
    difference = _subtract(p, q)
    second_extra = _subtract(difference, first_extra)
    support = _signed_support((p, q, r, first_extra, second_extra))
    representations = _pair_representations(support)
    collisions = {
        output: pairs
        for output, pairs in representations.items()
        if output != ZERO_MODE and len(pairs) > 1
    }

    expected_positive = {
        difference: {
            _ordered_pair(first_extra, second_extra),
            _ordered_pair(p, _negate(q)),
        },
        _add(first_extra, q): {
            _ordered_pair(first_extra, q),
            _ordered_pair(p, _negate(second_extra)),
        },
        _subtract(first_extra, p): {
            _ordered_pair(first_extra, _negate(p)),
            _ordered_pair(_negate(q), _negate(second_extra)),
        },
    }
    expected = dict(expected_positive)
    for output, pairs in expected_positive.items():
        expected[_negate(output)] = {
            _ordered_pair(_negate(left), _negate(right)) for left, right in pairs
        }

    assert collisions == {output: frozenset(pairs) for output, pairs in expected.items()}


def test_proof_records_exact_scope_counts_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text()
    for required in (
        "exactly five positive Hermitian representative modes",
        "at most five representative modes",
        "102,048 ordered generic lattice triads",
        "15,264 one-planar protector cores",
        "39,552",
        "79,104",
        "occupied equations",
        "Clay Millennium problem",
    ):
        assert required in proof
