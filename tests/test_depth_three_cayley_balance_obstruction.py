from __future__ import annotations

import math
from collections import defaultdict, deque
from collections.abc import Callable, Iterable
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from typing import Annotated, Self, cast

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_hermitian_passive_chain_launch_leakage as b41
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type IntegerCoefficient = int
type MatrixIndex = int
type PositiveInteger = Annotated[int, Field(ge=1)]
type NegativeInteger = Annotated[int, Field(lt=0)]
type CoordinateVector = tuple[Rational, ...]
type RationalMatrix = tuple[tuple[Rational, ...], ...]
type BaseAmplitudes = tuple[exact.Gaussian, exact.Gaussian, exact.Gaussian]
type BlockDiagonal = tuple[Rational, Rational, Rational, Rational]
type ScalarAmplitudes = tuple[
    exact.Gaussian,
    exact.Gaussian,
    exact.Gaussian,
    exact.Gaussian,
]
type ExactField = exact.ExactField
type OutputSources = dict[exact.Mode, tuple[tuple[exact.Mode, exact.Mode], ...]]
type QuadraticFunctional = Callable[[CoordinateVector], tuple[Rational, Rational, Rational]]
type GeneratorOrder = tuple[MatrixIndex, ...]
type PathIntermediate = tuple[exact.Mode, IntegerCoefficient]
type ShortestPathLedger = tuple[tuple[PathIntermediate, PathIntermediate], exact.Gaussian]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "depth-three-cayley-balance-obstruction.md"
)
SCALAR_RADIUS_SQUARED = 25**6
BASE_RADIUS_SQUARED = 2 * 25**5
INWARD_COLLISION_GAP = -37_500_000
CANONICAL_AMPLITUDES: BaseAmplitudes = (
    exact.ONE_GAUSSIAN,
    exact.ONE_GAUSSIAN,
    exact.ONE_GAUSSIAN,
)
CHAIN_VERTICES = tuple((*point, 0) for point in b41._chain_vertices(3))
BASE_GENERATORS = tuple((*point, 0) for point in b41._chain_generators(b41._chain_vertices(3)))
FIRST_FORM_FACTOR = Fraction(2_803_802_490_234_375_000)
DEFECT_FORM_FACTOR = Fraction(280_380_249_023_437_500_000)
CUBIC_FORM_FACTOR = Fraction(3_319_694_353_866_577_148_437_500_000_000)
TERMINAL_THIRD_JET_MAGNITUDE = Fraction(1_399_087_414_360_046_386_718_750)

EXPECTED_FIRST_REDUCED: RationalMatrix = (
    (
        Fraction(316897),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-105800),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(316897),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-105800),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(370625),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-105800),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(370625),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-105800),
    ),
    (
        Fraction(-105800),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(370625),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(-105800),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(370625),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(-105800),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(316897),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-105800),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(316897),
    ),
)
EXPECTED_DEFECT_REDUCED: RationalMatrix = (
    (
        Fraction(587815588801),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(39675000000),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(587815588801),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(39675000000),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(306781640625),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(39675000000),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(306781640625),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(39675000000),
    ),
    (
        Fraction(39675000000),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(306781640625),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(39675000000),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(306781640625),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(39675000000),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(587815588801),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(39675000000),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(587815588801),
    ),
)
EXPECTED_CUBIC_REDUCED: RationalMatrix = (
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(1),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(-1),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(-1),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(1),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-1),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(1),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(1),
        Fraction(),
        Fraction(),
    ),
    (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-1),
        Fraction(),
        Fraction(),
        Fraction(),
    ),
)


class CayleyGraphLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    shell_mode_count: PositiveInteger
    component_sizes: tuple[PositiveInteger, ...]
    active_source_edges: PositiveInteger
    distinct_outputs: PositiveInteger
    unique_outputs: PositiveInteger
    double_outputs: PositiveInteger
    same_shell_double_outputs: PositiveInteger
    inward_double_outputs: PositiveInteger
    inward_collision_gap: NegativeInteger

    @model_validator(mode="after")
    def has_the_complete_depth_three_collision_census(self) -> Self:
        if self.shell_mode_count != 52:
            raise ValueError("the radius shell census changed")
        if self.component_sizes != (4, 4, *(1 for _ in range(44))):
            raise ValueError("the same-shell component census changed")
        if (self.active_source_edges, self.distinct_outputs) != (312, 304):
            raise ValueError("the transport edge census changed")
        if (self.unique_outputs, self.double_outputs) != (296, 8):
            raise ValueError("the output multiplicities changed")
        if (self.same_shell_double_outputs, self.inward_double_outputs) != (4, 4):
            raise ValueError("the double-collision gap classes changed")
        if self.inward_collision_gap != INWARD_COLLISION_GAP:
            raise ValueError("the inward collision gap changed")
        return self


def _gaussian_norm_squared(value: exact.Gaussian) -> Rational:
    return value[0] ** 2 + value[1] ** 2


def _determinant(left: exact.Mode, right: exact.Mode) -> IntegerCoefficient:
    return left[0] * right[1] - left[1] * right[0]


def _base_field(amplitudes: BaseAmplitudes = CANONICAL_AMPLITUDES) -> ExactField:
    field: ExactField = {}
    for generator, amplitude in zip(BASE_GENERATORS, amplitudes, strict=True):
        exact._set_hermitian_mode(
            field,
            generator,
            (
                exact._gaussian_scale(amplitude, Fraction(-generator[1])),
                exact._gaussian_scale(amplitude, Fraction(generator[0])),
                exact.ZERO_GAUSSIAN,
            ),
        )
    return field


def _scalar_amplitudes(coordinates: CoordinateVector) -> ScalarAmplitudes:
    return cast(
        ScalarAmplitudes,
        tuple((coordinates[2 * index], coordinates[2 * index + 1]) for index in range(4)),
    )


def _scalar_field(coordinates: CoordinateVector) -> ExactField:
    field: ExactField = {}
    for mode, amplitude in zip(CHAIN_VERTICES, _scalar_amplitudes(coordinates), strict=True):
        if amplitude == exact.ZERO_GAUSSIAN:
            continue
        exact._set_hermitian_mode(
            field,
            mode,
            (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, amplitude),
        )
    return field


def _operator_terms(
    coordinates: CoordinateVector,
    base_amplitudes: BaseAmplitudes = CANONICAL_AMPLITUDES,
) -> tuple[Rational, Rational, Rational]:
    base = _base_field(base_amplitudes)
    scalar = _scalar_field(coordinates)
    advected = exact._nonlinear(moving._add(base, scalar))
    advected_twice = exact._nonlinear(moving._add(base, advected))
    defect = moving._add(
        moving._lambda(advected),
        moving._scale(advected, Fraction(-SCALAR_RADIUS_SQUARED)),
    )
    return (
        jet._l2_inner(advected, defect),
        jet._l2_inner(defect, defect),
        3 * jet._l2_inner(defect, advected_twice),
    )


def _actual_first(field: ExactField) -> ExactField:
    return moving._add(
        exact._nonlinear(field),
        moving._scale(moving._lambda(field), Fraction(-1)),
    )


def _actual_second(field: ExactField, first: ExactField) -> ExactField:
    return moving._add(
        exact._linearized_nonlinear(field, first),
        moving._scale(moving._lambda(first), Fraction(-1)),
    )


def _actual_third(
    field: ExactField,
    first: ExactField,
    second: ExactField,
) -> ExactField:
    return moving._add(
        moving._add(
            exact._linearized_nonlinear(first, first),
            exact._linearized_nonlinear(field, second),
        ),
        moving._scale(moving._lambda(second), Fraction(-1)),
    )


def _basis_vector(index: MatrixIndex) -> CoordinateVector:
    return tuple(Fraction(position == index) for position in range(8))


def _add_coordinates(left: CoordinateVector, right: CoordinateVector) -> CoordinateVector:
    return tuple(
        left_value + right_value for left_value, right_value in zip(left, right, strict=True)
    )


def _operator_matrices(
    functional: QuadraticFunctional = _operator_terms,
) -> tuple[
    RationalMatrix,
    RationalMatrix,
    RationalMatrix,
]:
    basis = tuple(_basis_vector(index) for index in range(8))
    diagonal = tuple(functional(vector) for vector in basis)
    matrices = [[[Fraction() for _ in range(8)] for _ in range(8)] for _ in range(3)]
    for form_index in range(3):
        for index in range(8):
            matrices[form_index][index][index] = diagonal[index][form_index]
    for left in range(8):
        for right in range(left + 1, 8):
            mixed = functional(_add_coordinates(basis[left], basis[right]))
            for form_index in range(3):
                coefficient = (
                    mixed[form_index] - diagonal[left][form_index] - diagonal[right][form_index]
                ) / 2
                matrices[form_index][left][right] = coefficient
                matrices[form_index][right][left] = coefficient
    converted = tuple(tuple(tuple(row) for row in matrix) for matrix in matrices)
    return converted[0], converted[1], converted[2]


def _divide_matrix(matrix: RationalMatrix, factor: Rational) -> RationalMatrix:
    return tuple(tuple(value / factor for value in row) for row in matrix)


def _lattice_shell(radius_squared: PositiveInteger) -> tuple[exact.Mode, ...]:
    radius = math.isqrt(radius_squared)
    return tuple(
        sorted(
            (first, second, 0)
            for first in range(-radius, radius + 1)
            for second_squared in (radius_squared - first * first,)
            for second in {math.isqrt(second_squared), -math.isqrt(second_squared)}
            if second * second == second_squared
        )
    )


def _base_support() -> tuple[exact.Mode, ...]:
    return tuple(
        sorted(set(BASE_GENERATORS) | {(-mode[0], -mode[1], -mode[2]) for mode in BASE_GENERATORS})
    )


def _transport_outputs(shell: tuple[exact.Mode, ...]) -> OutputSources:
    base = _base_field()
    sources: dict[exact.Mode, list[tuple[exact.Mode, exact.Mode]]] = defaultdict(list)
    for scalar_mode in shell:
        for base_mode in _base_support():
            if (
                exact._vector_dot(base[base_mode], exact._mode_vector(scalar_mode))
                == exact.ZERO_GAUSSIAN
            ):
                continue
            output = exact._add_modes(scalar_mode, base_mode)
            sources[output].append((scalar_mode, base_mode))
    return {output: tuple(representations) for output, representations in sources.items()}


def _same_shell_components(shell: tuple[exact.Mode, ...]) -> tuple[tuple[exact.Mode, ...], ...]:
    shell_set = set(shell)
    adjacency: dict[exact.Mode, set[exact.Mode]] = defaultdict(set)
    for mode in shell:
        for generator in _base_support():
            neighbor = exact._add_modes(mode, generator)
            if neighbor in shell_set:
                adjacency[mode].add(neighbor)
    unseen = set(shell)
    components: list[tuple[exact.Mode, ...]] = []
    while unseen:
        start = min(unseen)
        component = {start}
        frontier = deque([start])
        while frontier:
            mode = frontier.popleft()
            for neighbor in adjacency[mode]:
                if neighbor not in component:
                    component.add(neighbor)
                    frontier.append(neighbor)
        components.append(tuple(sorted(component)))
        unseen -= component
    return tuple(sorted(components, key=lambda component: (-len(component), component)))


def _graph_ledger() -> CayleyGraphLedger:
    shell = _lattice_shell(SCALAR_RADIUS_SQUARED)
    outputs = _transport_outputs(shell)
    multiplicities = tuple(len(sources) for sources in outputs.values())
    double_gaps = tuple(
        exact._mode_squared(output) - SCALAR_RADIUS_SQUARED
        for output, sources in outputs.items()
        if len(sources) == 2
    )
    return CayleyGraphLedger(
        shell_mode_count=len(shell),
        component_sizes=tuple(len(component) for component in _same_shell_components(shell)),
        active_source_edges=sum(multiplicities),
        distinct_outputs=len(outputs),
        unique_outputs=multiplicities.count(1),
        double_outputs=multiplicities.count(2),
        same_shell_double_outputs=double_gaps.count(0),
        inward_double_outputs=double_gaps.count(INWARD_COLLISION_GAP),
        inward_collision_gap=INWARD_COLLISION_GAP,
    )


def _block_coefficients(
    amplitudes: BaseAmplitudes,
) -> tuple[BlockDiagonal, exact.Gaussian, exact.Gaussian]:
    diagonal = cast(
        BlockDiagonal,
        tuple(
            4
            * BASE_RADIUS_SQUARED
            * sum(
                (
                    _gaussian_norm_squared(amplitude) * _determinant(generator, mode) ** 2
                    for amplitude, generator in zip(amplitudes, BASE_GENERATORS, strict=True)
                ),
                start=Fraction(),
            )
            for mode in CHAIN_VERTICES
        ),
    )
    first_cross = exact._gaussian_scale(
        exact._gaussian_multiply(amplitudes[0], amplitudes[1]),
        Fraction(
            2
            * INWARD_COLLISION_GAP
            * _determinant(BASE_GENERATORS[1], CHAIN_VERTICES[0])
            * _determinant(BASE_GENERATORS[0], CHAIN_VERTICES[2])
        ),
    )
    second_cross = exact._gaussian_scale(
        exact._gaussian_multiply(amplitudes[1], amplitudes[2]),
        Fraction(
            2
            * INWARD_COLLISION_GAP
            * _determinant(BASE_GENERATORS[2], CHAIN_VERTICES[1])
            * _determinant(BASE_GENERATORS[1], CHAIN_VERTICES[3])
        ),
    )
    return diagonal, first_cross, second_cross


def _predicted_first_form(
    coordinates: CoordinateVector,
    amplitudes: BaseAmplitudes,
) -> Rational:
    scalar = _scalar_amplitudes(coordinates)
    diagonal, first_cross, second_cross = _block_coefficients(amplitudes)
    value = sum(
        (
            coefficient * _gaussian_norm_squared(seed)
            for coefficient, seed in zip(diagonal, scalar, strict=True)
        ),
        start=Fraction(),
    )
    for cross, left, right in (
        (first_cross, scalar[0], scalar[2]),
        (second_cross, scalar[1], scalar[3]),
    ):
        product = exact._gaussian_multiply(
            exact._gaussian_multiply(cross, left),
            exact._gaussian_conjugate(right),
        )
        value += 2 * product[0]
    return value


def test_depth_three_geometry_has_the_exact_complete_shell_graph() -> None:
    ledger = _graph_ledger()
    assert ledger.component_sizes[:2] == (4, 4)
    positive_chain = tuple(sorted(CHAIN_VERTICES))
    negative_chain = tuple(sorted((-mode[0], -mode[1], -mode[2]) for mode in CHAIN_VERTICES))
    components = _same_shell_components(_lattice_shell(SCALAR_RADIUS_SQUARED))
    assert positive_chain in components
    assert negative_chain in components


def test_only_double_collisions_have_the_claimed_modes_and_gap_classes() -> None:
    outputs = _transport_outputs(_lattice_shell(SCALAR_RADIUS_SQUARED))
    double_outputs = {output for output, sources in outputs.items() if len(sources) == 2}
    expected_positive = {
        CHAIN_VERTICES[1],
        CHAIN_VERTICES[2],
        (13_800, 4_025, 0),
        (12_121, 7_728, 0),
    }
    assert double_outputs == expected_positive | {
        (-mode[0], -mode[1], -mode[2]) for mode in expected_positive
    }
    assert {exact._mode_squared(mode) - SCALAR_RADIUS_SQUARED for mode in double_outputs} == {
        0,
        INWARD_COLLISION_GAP,
    }


def test_full_signed_cayley_graph_has_no_shorter_off_shell_terminal_route() -> None:
    census = b41._cayley_census(3)
    assert census.vertex_distances == (0, 1, 2, 3)
    assert census.terminal_path_count == 6
    generators = BASE_GENERATORS
    all_shell_orders: list[GeneratorOrder] = []
    for order in permutations(range(3)):
        mode = CHAIN_VERTICES[0]
        stays_on_shell = True
        for generator_index in order:
            mode = exact._add_modes(mode, generators[generator_index])
            stays_on_shell &= exact._mode_squared(mode) == SCALAR_RADIUS_SQUARED
        assert mode == CHAIN_VERTICES[-1]
        if stays_on_shell:
            all_shell_orders.append(order)
    assert all_shell_orders == [(0, 1, 2)]


def test_every_shortest_word_has_the_exact_intermediates_gaps_and_coupling() -> None:
    expected: dict[GeneratorOrder, ShortestPathLedger] = {
        (0, 1, 2): (
            (
                ((15_000, 4_375, 0), 0),
                ((13_175, 8_400, 0), 0),
            ),
            (Fraction(), Fraction(-319_443_643_093_109_130_859_375)),
        ),
        (0, 2, 1): (
            (
                ((15_000, 4_375, 0), 0),
                ((12_121, 7_728, 0), -37_500_000),
            ),
            (Fraction(), Fraction(-270_377_099_514_007_568_359_375)),
        ),
        (1, 0, 2): (
            (
                ((13_800, 4_025, 0), -37_500_000),
                ((13_175, 8_400, 0), 0),
            ),
            (Fraction(), Fraction(-270_377_099_514_007_568_359_375)),
        ),
        (1, 2, 0): (
            (
                ((13_800, 4_025, 0), -37_500_000),
                ((10_921, 7_378, 0), -70_437_500),
            ),
            (Fraction(), Fraction(-190_639_648_342_132_568_359_375)),
        ),
        (2, 0, 1): (
            (
                ((12_746, 3_353, 0), -70_437_500),
                ((12_121, 7_728, 0), -37_500_000),
            ),
            (Fraction(), Fraction(-190_639_648_342_132_568_359_375)),
        ),
        (2, 1, 0): (
            (
                ((12_746, 3_353, 0), -70_437_500),
                ((10_921, 7_378, 0), -70_437_500),
            ),
            (Fraction(), Fraction(-157_610_275_554_656_982_421_875)),
        ),
    }
    base = _base_field()
    actual: dict[GeneratorOrder, ShortestPathLedger] = {}
    total_coupling = exact.ZERO_GAUSSIAN
    negative_imaginary_unit = exact._gaussian_scale(exact.IMAGINARY_UNIT, Fraction(-1))
    terminal = CHAIN_VERTICES[-1]
    for order in permutations(range(3)):
        mode = CHAIN_VERTICES[0]
        coupling = exact.ONE_GAUSSIAN
        intermediates: list[PathIntermediate] = []
        for generator_index in order:
            generator = BASE_GENERATORS[generator_index]
            transport_coefficient = exact._gaussian_multiply(
                negative_imaginary_unit,
                exact._vector_dot(base[generator], exact._mode_vector(mode)),
            )
            coupling = exact._gaussian_multiply(coupling, transport_coefficient)
            mode = exact._add_modes(mode, generator)
            if mode != terminal:
                intermediates.append((mode, exact._mode_squared(mode) - SCALAR_RADIUS_SQUARED))
        assert mode == terminal
        assert len(intermediates) == 2
        path_ledger = (
            cast(tuple[PathIntermediate, PathIntermediate], tuple(intermediates)),
            coupling,
        )
        actual[order] = path_ledger
        assert coupling != exact.ZERO_GAUSSIAN
        total_coupling = exact._gaussian_add(total_coupling, coupling)

    assert actual == expected
    assert {gap for intermediates, _ in actual.values() for _, gap in intermediates} == {
        0,
        -37_500_000,
        -70_437_500,
    }
    canonical_scalar = _scalar_field(
        (
            Fraction(1),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
        )
    )
    canonical_field = moving._add(base, canonical_scalar)
    first = _actual_first(canonical_field)
    second = _actual_second(canonical_field, first)
    third = _actual_third(canonical_field, first, second)
    assert total_coupling == (Fraction(), -TERMINAL_THIRD_JET_MAGNITUDE)
    assert total_coupling == third[terminal][2]


def test_canonical_engine_reconstructs_all_three_exact_quadratic_forms() -> None:
    first, defect, cubic = _operator_matrices()
    assert _divide_matrix(first, FIRST_FORM_FACTOR) == EXPECTED_FIRST_REDUCED
    assert _divide_matrix(defect, DEFECT_FORM_FACTOR) == EXPECTED_DEFECT_REDUCED
    assert _divide_matrix(cubic, CUBIC_FORM_FACTOR) == EXPECTED_CUBIC_REDUCED


def test_terminal_actual_time_jet_first_appears_at_exact_order_three() -> None:
    canonical_scalar = _scalar_field(
        (
            Fraction(1),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
        )
    )
    canonical_field = moving._add(_base_field(), canonical_scalar)
    first = _actual_first(canonical_field)
    second = _actual_second(canonical_field, first)
    third = _actual_third(canonical_field, first, second)
    terminal = CHAIN_VERTICES[-1]
    assert canonical_field.get(terminal, exact.ZERO_VECTOR)[2] == exact.ZERO_GAUSSIAN
    assert first.get(terminal, exact.ZERO_VECTOR)[2] == exact.ZERO_GAUSSIAN
    assert second.get(terminal, exact.ZERO_VECTOR)[2] == exact.ZERO_GAUSSIAN
    assert third[terminal][2] == (Fraction(), -TERMINAL_THIRD_JET_MAGNITUDE)

    stream_strengths = (Fraction(2), Fraction(-3), Fraction(5))
    stream_amplitudes = cast(
        BaseAmplitudes,
        tuple(
            exact._gaussian_scale(exact.IMAGINARY_UNIT, strength) for strength in stream_strengths
        ),
    )
    stream_scalar = _scalar_field(
        (
            Fraction(7),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
            Fraction(),
        )
    )
    stream_field = moving._add(_base_field(stream_amplitudes), stream_scalar)
    stream_first = _actual_first(stream_field)
    stream_second = _actual_second(stream_field, stream_first)
    stream_third = _actual_third(stream_field, stream_first, stream_second)
    expected = -TERMINAL_THIRD_JET_MAGNITUDE * math.prod(stream_strengths) * 7
    assert stream_third[terminal][2] == (expected, Fraction())


@pytest.mark.parametrize(
    "amplitudes",
    [
        CANONICAL_AMPLITUDES,
        (
            exact.IMAGINARY_UNIT,
            (Fraction(3, 5), Fraction(4, 5)),
            (Fraction(5, 13), Fraction(-12, 13)),
        ),
        (
            (Fraction(2), Fraction(-1)),
            (Fraction(-3), Fraction(2)),
            (Fraction(1), Fraction(4)),
        ),
    ],
)
def test_arbitrary_phase_block_formula_matches_the_exact_engine(
    amplitudes: BaseAmplitudes,
) -> None:
    coordinates = tuple(Fraction(value) for value in (2, -1, 3, 4, -2, 5, 1, -3))
    assert _operator_terms(coordinates, amplitudes)[0] == _predicted_first_form(
        coordinates,
        amplitudes,
    )


@pytest.mark.parametrize(
    "amplitudes",
    [
        CANONICAL_AMPLITUDES,
        (
            exact.IMAGINARY_UNIT,
            (Fraction(3, 5), Fraction(4, 5)),
            (Fraction(5, 13), Fraction(-12, 13)),
        ),
    ],
)
def test_both_collision_blocks_have_an_exact_positive_determinant_floor(
    amplitudes: BaseAmplitudes,
) -> None:
    diagonal, first_cross, second_cross = _block_coefficients(amplitudes)
    positive_radial_constant = 4 * BASE_RADIUS_SQUARED**2 - INWARD_COLLISION_GAP**2
    assert positive_radial_constant == 119_628_906_250_000
    first_selected = (
        _gaussian_norm_squared(exact._gaussian_multiply(amplitudes[0], amplitudes[1]))
        * _determinant(BASE_GENERATORS[1], CHAIN_VERTICES[0]) ** 2
        * _determinant(BASE_GENERATORS[0], CHAIN_VERTICES[2]) ** 2
    )
    second_selected = (
        _gaussian_norm_squared(exact._gaussian_multiply(amplitudes[1], amplitudes[2]))
        * _determinant(BASE_GENERATORS[2], CHAIN_VERTICES[1]) ** 2
        * _determinant(BASE_GENERATORS[1], CHAIN_VERTICES[3]) ** 2
    )
    assert (
        diagonal[0] * diagonal[2] - _gaussian_norm_squared(first_cross)
        >= (4 * positive_radial_constant * first_selected)
        > 0
    )
    assert (
        diagonal[1] * diagonal[3] - _gaussian_norm_squared(second_cross)
        >= (4 * positive_radial_constant * second_selected)
        > 0
    )


def test_cubic_return_is_nonzero_but_cannot_reach_the_balanced_cone() -> None:
    coordinates = tuple(Fraction(value) for value in (1, 0, 0, 1, 1, 0, 1, 0))
    first, defect, cubic = _operator_terms(coordinates)
    assert first == 3_262_067_184_448_242_187_500_000
    assert defect == 523_902_960_684_288_024_902_343_750_000_000
    assert cubic == 6_639_388_707_733_154_296_875_000_000_000
    assert first > 0 and defect > 0 and cubic != 0


def test_graph_ledger_rejects_a_missing_transport_edge() -> None:
    ledger = _graph_ledger()
    payload = ledger.model_dump()
    payload["active_source_edges"] = 311
    with pytest.raises(ValueError, match="transport edge census"):
        CayleyGraphLedger.model_validate(payload)


def test_proof_freezes_the_exact_obstruction_and_scope() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases: Iterable[str] = (
        "entire 52-mode shell",
        "312 active source edges",
        "304 distinct outputs",
        "eight double collisions",
        "arbitrary nonzero complex base coefficients",
        "strictly positive definite",
        "no rational or Gaussian-rational",
        "six shortest terminal words",
        "not a centered-P1 theorem or counterexample",
        "global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
