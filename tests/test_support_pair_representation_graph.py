from __future__ import annotations

import itertools
from collections import defaultdict
from math import gcd
from pathlib import Path

type Mode = tuple[int, int, int]
type ModePair = tuple[Mode, Mode]
type PairFibers = dict[Mode, tuple[ModePair, ...]]
type PlaneLabels = dict[Mode, frozenset[Mode]]
type Support = tuple[Mode, ...]
type Triad = tuple[Mode, Mode, Mode]

ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = ROOT / "proofs" / "support-pair-representation-graph.md"
ZERO_MODE: Mode = (0, 0, 0)

PROTECTOR_TRIANGLE: Support = (
    (0, 1, -1),
    (-1, 1, 2),
    (1, -2, -1),
    (2, -1, -1),
    (-1, 1, -2),
    (1, 2, -1),
)

SHARP_SHIELDING_SUPPORT: Support = (
    (1, 0, 0),
    (0, 2, 0),
    (-1, -2, 0),
    (10, 0, 1),
    (-9, -2, -1),
    (20, 0, 2),
    (-19, 4, -2),
    (30, 0, 3),
    (-32, -2, -3),
)

RANK_TWO_OUTER_SUPPORT: Support = (
    (0, 0, 1),
    (0, 0, 2),
    (0, 1, -2),
    (0, 1, -1),
    (0, 1, 0),
    (0, 1, 1),
    (0, 2, -2),
    (0, 2, -1),
    (0, 2, 0),
)


def _negate(mode: Mode) -> Mode:
    return (-mode[0], -mode[1], -mode[2])


def _add(left: Mode, right: Mode) -> Mode:
    return (left[0] + right[0], left[1] + right[1], left[2] + right[2])


def _norm_squared(mode: Mode) -> int:
    return mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2


def _cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _dot(left: Mode, right: Mode) -> int:
    return left[0] * right[0] + left[1] * right[1] + left[2] * right[2]


def _determinant(first: Mode, second: Mode, third: Mode) -> int:
    return _dot(first, _cross(second, third))


def _canonical(mode: Mode) -> Mode:
    for component in mode:
        if component:
            return mode if component > 0 else _negate(mode)
    raise ValueError("the zero mode has no antipodal representative")


def _primitive_normal(left: Mode, right: Mode) -> Mode:
    normal = _cross(left, right)
    divisor = 0
    for component in normal:
        divisor = gcd(divisor, abs(component))
    if divisor == 0:
        raise ValueError("collinear modes have no pair-plane normal")
    return _canonical((normal[0] // divisor, normal[1] // divisor, normal[2] // divisor))


def _ordered_pair(left: Mode, right: Mode) -> ModePair:
    return (left, right) if left <= right else (right, left)


def _signed_support(representatives: Support) -> frozenset[Mode]:
    assert ZERO_MODE not in representatives
    signed = frozenset((*representatives, *(_negate(mode) for mode in representatives)))
    assert len(signed) == 2 * len(representatives)
    return signed


def _pair_fibers(signed: frozenset[Mode]) -> PairFibers:
    fibers: defaultdict[Mode, list[ModePair]] = defaultdict(list)
    for left, right in itertools.combinations_with_replacement(sorted(signed), 2):
        fibers[_add(left, right)].append(_ordered_pair(left, right))
    return {output: tuple(representations) for output, representations in fibers.items()}


def _actual_absent_outputs(signed: frozenset[Mode], fibers: PairFibers) -> tuple[Mode, ...]:
    return tuple(
        output
        for output in sorted(fibers)
        if output != ZERO_MODE and output not in signed and _canonical(output) == output
    )


def _directed_endpoints(output: Mode, left: Mode, right: Mode) -> tuple[Mode, ...]:
    left_shell = _norm_squared(left)
    right_shell = _norm_squared(right)
    output_shell = _norm_squared(output)
    endpoints: list[Mode] = []
    if left_shell != right_shell and left_shell != output_shell:
        endpoints.append(left)
    if right_shell != left_shell and right_shell != output_shell:
        endpoints.append(right)
    return tuple(endpoints)


def _directed_plane_labels(signed: frozenset[Mode], fibers: PairFibers) -> PlaneLabels:
    labels: defaultdict[Mode, set[Mode]] = defaultdict(set)
    for output in _actual_absent_outputs(signed, fibers):
        representations = fibers[output]
        if len(representations) != 1:
            continue
        left, right = representations[0]
        if _cross(left, right) == ZERO_MODE:
            continue
        normal = _primitive_normal(left, right)
        for endpoint in _directed_endpoints(output, left, right):
            labels[_canonical(endpoint)].add(normal)
    return {mode: frozenset(normals) for mode, normals in labels.items()}


def _two_sided_edges(signed: frozenset[Mode], fibers: PairFibers) -> tuple[ModePair, ...]:
    edges: set[ModePair] = set()
    for output in _actual_absent_outputs(signed, fibers):
        representations = fibers[output]
        if len(representations) != 1:
            continue
        left, right = representations[0]
        if _cross(left, right) == ZERO_MODE:
            continue
        if len({_norm_squared(left), _norm_squared(right), _norm_squared(output)}) != 3:
            continue
        edges.add(_ordered_pair(_canonical(left), _canonical(right)))
    return tuple(sorted(edges))


def _two_sided_components(edges: tuple[ModePair, ...]) -> tuple[frozenset[Mode], ...]:
    neighbors: defaultdict[Mode, set[Mode]] = defaultdict(set)
    for left, right in edges:
        neighbors[left].add(right)
        neighbors[right].add(left)
    unseen = set(neighbors)
    components: list[frozenset[Mode]] = []
    while unseen:
        start = min(unseen)
        component = {start}
        frontier = [start]
        unseen.remove(start)
        while frontier:
            current = frontier.pop()
            for neighbor in neighbors[current]:
                if neighbor not in unseen:
                    continue
                unseen.remove(neighbor)
                component.add(neighbor)
                frontier.append(neighbor)
        components.append(frozenset(component))
    return tuple(sorted(components, key=lambda component: tuple(sorted(component))))


def _triad_key(triad: Triad) -> Triad:
    positive_modes = sorted(triad)
    negative_modes = sorted(_negate(mode) for mode in triad)
    positive = (positive_modes[0], positive_modes[1], positive_modes[2])
    negative = (negative_modes[0], negative_modes[1], negative_modes[2])
    return min(positive, negative)


def _noncollinear_triads(signed: frozenset[Mode]) -> tuple[Triad, ...]:
    triads: set[Triad] = set()
    for first, second, third in itertools.combinations(sorted(signed), 3):
        if _add(_add(first, second), third) != ZERO_MODE:
            continue
        if _cross(first, second) == ZERO_MODE:
            continue
        triads.add(_triad_key((first, second, third)))
    return tuple(sorted(triads))


def _rank(representatives: Support) -> int:
    if any(
        _determinant(first, second, third)
        for first, second, third in itertools.combinations(representatives, 3)
    ):
        return 3
    pairs = itertools.combinations(representatives, 2)
    if any(_cross(first, second) != ZERO_MODE for first, second in pairs):
        return 2
    return 1


def _triad_is_equal_shell(triad: Triad) -> bool:
    return len({_norm_squared(mode) for mode in triad}) == 1


def _triad_coverage(triad: Triad, labels: PlaneLabels) -> int:
    normal = _primitive_normal(triad[0], triad[1])
    return sum(normal in labels.get(_canonical(mode), frozenset()) for mode in triad)


def _generic_differences(triad: Triad) -> tuple[tuple[Mode, Mode, Mode], ...]:
    first, second, third = triad
    candidates = (
        (first, _negate(second), _add(first, _negate(second))),
        (second, _negate(third), _add(second, _negate(third))),
        (third, _negate(first), _add(third, _negate(first))),
    )
    return tuple(
        candidate
        for candidate in candidates
        if len(
            {
                _norm_squared(candidate[0]),
                _norm_squared(candidate[1]),
                _norm_squared(candidate[2]),
            }
        )
        == 3
    )


def _shielding_core(representatives: Support, triad: Triad) -> frozenset[Mode]:
    signed = _signed_support(representatives)
    fibers = _pair_fibers(signed)
    core = {_canonical(mode) for mode in triad}
    for left, right, output in _generic_differences(triad):
        if output in signed:
            core.add(_canonical(output))
            continue
        base_pair = _ordered_pair(left, right)
        alternatives = tuple(pair for pair in fibers[output] if pair != base_pair)
        assert alternatives, "the triad difference is not shielded"
        chosen = alternatives[0]
        core.update(_canonical(mode) for mode in chosen)
    return frozenset(core)


def _prism_representatives() -> Support:
    planar_vertices = ((-2, 3), (-3, 2), (0, -4), (2, -3), (3, -2), (0, 4))
    top = ((x, y, 1) for x, y in planar_vertices)
    return tuple(sorted({_canonical(mode) for mode in top}))


def _bandwidth_one_representatives() -> Support:
    return tuple(
        (x, y, z)
        for x, y, z in itertools.product(range(-1, 2), repeat=3)
        if (x, y, z) != ZERO_MODE and _canonical((x, y, z)) == (x, y, z)
    )


def test_pair_fibers_are_matchings_and_hermitian() -> None:
    fixtures = (
        PROTECTOR_TRIANGLE,
        SHARP_SHIELDING_SUPPORT,
        RANK_TWO_OUTER_SUPPORT,
        _prism_representatives(),
    )
    for representatives in fixtures:
        signed = _signed_support(representatives)
        fibers = _pair_fibers(signed)
        for output, representations in fibers.items():
            for first, second in itertools.combinations(representations, 2):
                assert set(first).isdisjoint(second)
            antipodal = tuple(
                sorted(
                    _ordered_pair(_negate(left), _negate(right)) for left, right in representations
                )
            )
            assert tuple(sorted(fibers[_negate(output)])) == antipodal


def test_one_sided_label_keeps_the_equal_other_endpoint_output_branch() -> None:
    representatives = ((2, 0, 0), (-1, 1, 0))
    signed = _signed_support(representatives)
    fibers = _pair_fibers(signed)
    output = (1, 1, 0)
    assert fibers[output] == (((-1, 1, 0), (2, 0, 0)),)
    assert (
        _norm_squared((2, 0, 0)),
        _norm_squared((-1, 1, 0)),
        _norm_squared(output),
    ) == (4, 2, 2)
    assert _directed_endpoints(output, (-1, 1, 0), (2, 0, 0)) == ((2, 0, 0),)
    labels = _directed_plane_labels(signed, fibers)
    assert labels[(2, 0, 0)] == frozenset({(0, 0, 1)})


def test_prism_survives_edge_labels_but_fails_the_complete_nonedge_graph() -> None:
    representatives = _prism_representatives()
    signed = _signed_support(representatives)
    fibers = _pair_fibers(signed)
    planar_vertices = ((-2, 3), (-3, 2), (0, -4), (2, -3), (3, -2), (0, 4))
    prism_edges: set[frozenset[Mode]] = set()
    for height in (-1, 1):
        face = tuple((x, y, height) for x, y in planar_vertices)
        for index, mode in enumerate(face):
            prism_edges.add(frozenset((mode, face[(index + 1) % len(face)])))
    for x, y in planar_vertices:
        prism_edges.add(frozenset(((x, y, -1), (x, y, 1))))

    edge_labels: defaultdict[Mode, set[Mode]] = defaultdict(set)
    for edge in prism_edges:
        left, right = tuple(edge)
        output = _add(left, right)
        for endpoint, partner in ((left, right), (right, left)):
            endpoint_shell = _norm_squared(endpoint)
            if endpoint_shell not in {_norm_squared(partner), _norm_squared(output)}:
                edge_labels[_canonical(endpoint)].add(_primitive_normal(endpoint, partner))
    assert all(len(normals) <= 1 for normals in edge_labels.values())

    first_pair = ((-3, 2, 1), (0, 4, 1))
    second_pair = ((-2, 3, -1), (0, -4, -1))
    for pair in (first_pair, second_pair):
        output = _add(*pair)
        assert output not in signed
        assert fibers[output] == (_ordered_pair(*pair),)
        assert len({_norm_squared(pair[0]), _norm_squared(pair[1]), _norm_squared(output)}) == 3

    labels = _directed_plane_labels(signed, fibers)
    common_vertex = _canonical((0, 4, 1))
    assert {(2, -3, 12), (7, 2, -8)} <= labels[common_vertex]
    assert len(labels[common_vertex]) >= 2


def test_cube_and_cross_polytope_shell_boundaries() -> None:
    regular_cross: Support = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    cube: Support = ((1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1))
    for representatives in (regular_cross, cube):
        signed = _signed_support(representatives)
        assert _directed_plane_labels(signed, _pair_fibers(signed)) == {}
        assert _noncollinear_triads(signed) == ()

    anisotropic_cross: Support = ((1, 0, 0), (0, 2, 0), (0, 0, 3))
    signed = _signed_support(anisotropic_cross)
    labels = _directed_plane_labels(signed, _pair_fibers(signed))
    assert set(labels) == set(anisotropic_cross)
    assert all(len(normals) >= 2 for normals in labels.values())


def test_equal_shell_triad_uses_the_vandermonde_branch() -> None:
    representatives: Support = (
        (1, -1, 0),
        (0, 1, -1),
        (-1, 0, 1),
        (1, 1, 0),
    )
    signed = _signed_support(representatives)
    labels = _directed_plane_labels(signed, _pair_fibers(signed))
    triads = _noncollinear_triads(signed)
    assert _rank(representatives) == 3
    assert labels == {}
    assert len(triads) == 1
    assert _triad_is_equal_shell(triads[0])


def test_nonshell_triad_is_covered_by_one_two_sided_component() -> None:
    representatives: Support = ((1, 0, 0), (0, 2, 0), (-1, -2, 0))
    signed = _signed_support(representatives)
    fibers = _pair_fibers(signed)
    labels = _directed_plane_labels(signed, fibers)
    triads = _noncollinear_triads(signed)
    assert len(triads) == 1
    assert not _triad_is_equal_shell(triads[0])
    assert set(labels) == {_canonical(mode) for mode in representatives}
    assert set().union(*labels.values()) == {(0, 0, 1)}
    assert all(len(normals) == 1 for normals in labels.values())
    assert _triad_coverage(triads[0], labels) == 3
    assert _two_sided_components(_two_sided_edges(signed, fibers)) == (
        frozenset(_canonical(mode) for mode in representatives),
    )


def test_six_pair_protector_is_a_real_generic_graph_frontier() -> None:
    p, q, r, a, b, c = PROTECTOR_TRIANGLE
    signed = _signed_support(PROTECTOR_TRIANGLE)
    fibers = _pair_fibers(signed)
    first_difference = _add(p, _negate(q))
    second_difference = _add(p, _negate(r))
    third_difference = _add(q, _negate(r))
    assert fibers[first_difference] == tuple(
        sorted((_ordered_pair(p, _negate(q)), _ordered_pair(a, b)))
    )
    assert fibers[second_difference] == tuple(
        sorted((_ordered_pair(p, _negate(r)), _ordered_pair(_negate(a), c)))
    )
    assert fibers[third_difference] == (_ordered_pair(q, _negate(r)),)
    assert _norm_squared(q) == _norm_squared(r) == 6

    labels = _directed_plane_labels(signed, fibers)
    assert set(labels) == {_canonical(mode) for mode in (p, b, c)}
    assert set().union(*labels.values()) == {(1, -1, -1)}
    assert all(len(normals) == 1 for normals in labels.values())
    triads = _noncollinear_triads(signed)
    assert len(triads) == 1
    assert not _triad_is_equal_shell(triads[0])
    assert _triad_coverage(triads[0], labels) == 0

    components = _two_sided_components(_two_sided_edges(signed, fibers))
    assert components == (frozenset(_canonical(mode) for mode in (p, b, c)),)
    assert _shielding_core(PROTECTOR_TRIANGLE, (p, q, r)) == frozenset(
        _canonical(mode) for mode in PROTECTOR_TRIANGLE
    )


def test_nine_pair_shielding_bound_is_sharp() -> None:
    triad: Triad = (
        SHARP_SHIELDING_SUPPORT[0],
        SHARP_SHIELDING_SUPPORT[1],
        SHARP_SHIELDING_SUPPORT[2],
    )
    extras = SHARP_SHIELDING_SUPPORT[3:]
    signed = _signed_support(SHARP_SHIELDING_SUPPORT)
    fibers = _pair_fibers(signed)
    generic = _generic_differences(triad)
    expected_alternatives = (
        _ordered_pair(SHARP_SHIELDING_SUPPORT[3], SHARP_SHIELDING_SUPPORT[4]),
        _ordered_pair(SHARP_SHIELDING_SUPPORT[5], SHARP_SHIELDING_SUPPORT[6]),
        _ordered_pair(SHARP_SHIELDING_SUPPORT[7], SHARP_SHIELDING_SUPPORT[8]),
    )
    assert _rank(SHARP_SHIELDING_SUPPORT) == 3
    assert len(generic) == 3
    for (left, right, output), alternative in zip(generic, expected_alternatives, strict=True):
        assert output not in signed
        assert fibers[output] == tuple(sorted((_ordered_pair(left, right), alternative)))

    core = _shielding_core(SHARP_SHIELDING_SUPPORT, triad)
    assert len(core) == 9
    assert core == frozenset(_canonical(mode) for mode in SHARP_SHIELDING_SUPPORT)

    for removed in extras:
        reduced = tuple(mode for mode in SHARP_SHIELDING_SUPPORT if mode != removed)
        reduced_signed = _signed_support(reduced)
        reduced_fibers = _pair_fibers(reduced_signed)
        assert any(
            output not in reduced_signed and len(reduced_fibers[output]) == 1
            for _left, _right, output in generic
        )


def test_rank_two_outer_example_is_outside_the_graph_certificate() -> None:
    signed = _signed_support(RANK_TWO_OUTER_SUPPORT)
    fibers = _pair_fibers(signed)
    labels = _directed_plane_labels(signed, fibers)
    triads = _noncollinear_triads(signed)
    non_equal = tuple(triad for triad in triads if not _triad_is_equal_shell(triad))
    assert _rank(RANK_TWO_OUTER_SUPPORT) == 2
    assert len(signed) == 18
    assert len(_actual_absent_outputs(signed, fibers)) == 21
    assert len(labels) == 6
    assert set().union(*labels.values()) == {(1, 0, 0)}
    assert all(len(normals) == 1 for normals in labels.values())
    assert len(triads) == len(non_equal) == 12
    assert sum(_triad_coverage(triad, labels) < 2 for triad in non_equal) == 4


def test_every_bandwidth_one_rank_three_nonshell_triad_support_has_a_conflict() -> None:
    representatives = _bandwidth_one_representatives()
    counts: list[tuple[int, int]] = []
    for size in range(len(representatives) + 1):
        candidate_count = 0
        for candidate in itertools.combinations(representatives, size):
            if _rank(candidate) != 3:
                continue
            signed = _signed_support(candidate)
            triads = _noncollinear_triads(signed)
            if not any(not _triad_is_equal_shell(triad) for triad in triads):
                continue
            candidate_count += 1
            labels = _directed_plane_labels(signed, _pair_fibers(signed))
            assert any(len(normals) >= 2 for normals in labels.values())
        counts.append((size, candidate_count))
    assert tuple(counts) == (
        (0, 0),
        (1, 0),
        (2, 0),
        (3, 0),
        (4, 162),
        (5, 633),
        (6, 1_226),
        (7, 1_472),
        (8, 1_212),
        (9, 702),
        (10, 285),
        (11, 78),
        (12, 13),
        (13, 1),
    )
    assert sum(count for _size, count in counts) == 5_784


def test_proof_records_the_exact_theorem_and_boundaries() -> None:
    proof = PROOF_PATH.read_text()
    required = (
        "sum-fiber factor hypergraph",
        "directed plane-label theorem",
        "U_x",
        "support-size-independent",
        "at most nine",
        "sharp",
        "does not descend",
        "two-shell prism",
        "six-pair protector triangle",
        "-172,974,204",
        "Unproved residual peeling conjecture",
        "does not solve the Clay Millennium problem",
    )
    assert all(fragment in proof for fragment in required)
