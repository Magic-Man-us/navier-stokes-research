from __future__ import annotations

import math
from collections.abc import Iterable
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type IntegerCoefficient = int
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(ge=1)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type LatticePoint = tuple[IntegerCoefficient, IntegerCoefficient]
type LatticePath = tuple[LatticePoint, ...]
type Gaussian = exact.Gaussian
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "hermitian-passive-chain-launch-leakage.md"
)


class CayleyCensus(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    depth: PositiveInteger
    high_radius_squared: PositiveInteger
    base_radius_squared: PositiveInteger
    vertex_distances: tuple[NonnegativeInteger, ...]
    terminal_path_count: PositiveInteger
    sphere_sizes: tuple[PositiveInteger, ...]

    @model_validator(mode="after")
    def has_the_exact_free_abelian_ball(self) -> Self:
        if self.vertex_distances != tuple(range(self.depth + 1)):
            raise ValueError("the intended chain lost its exact word depths")
        if self.terminal_path_count != math.factorial(self.depth):
            raise ValueError("the terminal shortest paths are not all positive permutations")
        if len(self.sphere_sizes) != self.depth:
            raise ValueError("the Cayley sphere census has the wrong depth")
        return self


class HermitianLeakageLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    base_radius_squared: PositiveInteger
    scalar_amplitude_squared: PositiveRational
    coupling_squares: tuple[PositiveRational, ...]
    stretching: Rational
    stretching_derivative: PositiveRational

    @model_validator(mode="after")
    def has_the_positive_hermitian_launch_jet(self) -> Self:
        if self.stretching != 0:
            raise ValueError("the single-shell scalar launch should have zero stretching")
        expected = (
            4
            * self.base_radius_squared
            * self.scalar_amplitude_squared
            * sum(self.coupling_squares, start=Fraction())
        )
        if self.stretching_derivative != expected:
            raise ValueError("the Hermitian sideband sum has the wrong coefficient")
        return self


def _add_point(left: LatticePoint, right: LatticePoint) -> LatticePoint:
    return left[0] + right[0], left[1] + right[1]


def _subtract_point(left: LatticePoint, right: LatticePoint) -> LatticePoint:
    return left[0] - right[0], left[1] - right[1]


def _scale_point(value: IntegerCoefficient, point: LatticePoint) -> LatticePoint:
    return value * point[0], value * point[1]


def _point_squared(point: LatticePoint) -> PositiveInteger:
    return point[0] ** 2 + point[1] ** 2


def _complex_product(left: LatticePoint, right: LatticePoint) -> LatticePoint:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _chain_vertices(depth: PositiveInteger) -> LatticePath:
    rotation = (24, 7)
    power = (1, 0)
    vertices: list[LatticePoint] = []
    for index in range(depth + 1):
        vertices.append(_scale_point(25 ** (depth - index), power))
        power = _complex_product(power, rotation)
    return tuple(vertices)


def _chain_generators(vertices: LatticePath) -> LatticePath:
    return tuple(
        _subtract_point(vertices[index], vertices[index - 1]) for index in range(1, len(vertices))
    )


def _signed_generators(generators: LatticePath) -> LatticePath:
    return tuple(
        point for generator in generators for point in (generator, _scale_point(-1, generator))
    )


def _bounded_integer_vectors(
    width: NonnegativeInteger,
    budget: NonnegativeInteger,
) -> Iterable[tuple[IntegerCoefficient, ...]]:
    if width == 0:
        yield ()
        return
    for value in range(-budget, budget + 1):
        for tail in _bounded_integer_vectors(width - 1, budget - abs(value)):
            yield (value, *tail)


def _cayley_census(depth: PositiveInteger) -> CayleyCensus:
    vertices = _chain_vertices(depth)
    generators = _chain_generators(vertices)
    signed = _signed_generators(generators)
    target = _subtract_point(vertices[-1], vertices[0])
    distances: dict[LatticePoint, NonnegativeInteger] = {(0, 0): 0}
    path_counts: dict[LatticePoint, PositiveInteger] = {(0, 0): 1}
    frontier = {(0, 0)}
    sphere_sizes: list[int] = []
    for step in range(1, depth + 1):
        next_frontier: set[LatticePoint] = set()
        for point in frontier:
            for generator in signed:
                child = _add_point(point, generator)
                previous_distance = distances.get(child)
                if previous_distance is None:
                    distances[child] = step
                    path_counts[child] = path_counts[point]
                    next_frontier.add(child)
                elif previous_distance == step:
                    path_counts[child] += path_counts[point]
        sphere_sizes.append(len(next_frontier))
        frontier = next_frontier
    return CayleyCensus(
        depth=depth,
        high_radius_squared=_point_squared(vertices[0]),
        base_radius_squared=_point_squared(generators[0]),
        vertex_distances=tuple(
            distances[_subtract_point(vertex, vertices[0])] for vertex in vertices
        ),
        terminal_path_count=path_counts[target],
        sphere_sizes=tuple(sphere_sizes),
    )


def _two_base_scalar_launch(
    first_phase: Gaussian = exact.ONE_GAUSSIAN,
    second_phase: Gaussian = exact.ONE_GAUSSIAN,
    scalar_phase: Gaussian = exact.ONE_GAUSSIAN,
) -> tuple[ExactField, ExactField, tuple[Rational, ...]]:
    field: ExactField = {}
    exact._set_hermitian_mode(
        field,
        (1, 1, 0),
        (
            exact._gaussian_scale(first_phase, Fraction(-1)),
            first_phase,
            exact.ZERO_GAUSSIAN,
        ),
    )
    exact._set_hermitian_mode(
        field,
        (1, -1, 0),
        (second_phase, second_phase, exact.ZERO_GAUSSIAN),
    )
    exact._set_hermitian_mode(
        field,
        (5, -6, 0),
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, scalar_phase),
    )
    base = b37._sharp_low(field, 2)
    return field, base, (Fraction(121), Fraction(1))


def _actual_direction(field: ExactField) -> ExactField:
    return moving._add(
        exact._nonlinear(field),
        moving._scale(moving._lambda(field), Fraction(-1)),
    )


def _flux_derivative(
    field: ExactField,
    direction: ExactField,
    cutoff: PositiveInteger,
) -> Rational:
    nonlinear = exact._nonlinear(field)
    low_field = b37._sharp_low(field, cutoff)
    low_direction = b37._sharp_low(direction, cutoff)
    nonlinear_direction = exact._linearized_nonlinear(field, direction)
    return jet._l2_inner(low_direction, nonlinear) + jet._l2_inner(
        low_field,
        nonlinear_direction,
    )


@pytest.mark.parametrize(
    "depth,expected_spheres",
    [
        (3, (6, 18, 38)),
        (4, (8, 32, 88, 192)),
        (5, (10, 50, 170, 450, 1002)),
    ],
)
def test_exact_same_shell_chain_has_depth_without_shortcuts(
    depth: PositiveInteger,
    expected_spheres: tuple[PositiveInteger, ...],
) -> None:
    packet = _cayley_census(depth)
    assert packet.high_radius_squared == 25 ** (2 * depth)
    assert packet.base_radius_squared == 2 * 25 ** (2 * depth - 1)
    assert packet.sphere_sizes == expected_spheres


@pytest.mark.parametrize("depth", [3, 4, 5])
def test_every_vertex_and_generator_has_its_claimed_shell(
    depth: PositiveInteger,
) -> None:
    vertices = _chain_vertices(depth)
    generators = _chain_generators(vertices)
    assert {_point_squared(vertex) for vertex in vertices} == {25 ** (2 * depth)}
    assert {_point_squared(generator) for generator in generators} == {2 * 25 ** (2 * depth - 1)}


@pytest.mark.parametrize("depth", [3, 4, 5])
def test_no_generator_relation_has_l1_norm_at_most_ten(
    depth: PositiveInteger,
) -> None:
    generators = _chain_generators(_chain_vertices(depth))
    for coefficients in _bounded_integer_vectors(depth, 10):
        if not any(coefficients):
            continue
        displacement = (0, 0)
        for coefficient, generator in zip(coefficients, generators, strict=True):
            displacement = _add_point(
                displacement,
                _scale_point(coefficient, generator),
            )
        assert displacement != (0, 0)


@pytest.mark.parametrize("depth", [3, 4, 5])
def test_only_the_ordered_shortest_word_stays_on_the_high_shell(
    depth: PositiveInteger,
) -> None:
    vertices = _chain_vertices(depth)
    generators = _chain_generators(vertices)
    high_radius_squared = _point_squared(vertices[0])
    shell_preserving_orders: list[tuple[IntegerCoefficient, ...]] = []
    for order in permutations(range(depth)):
        point = vertices[0]
        stays_on_shell = True
        for generator_index in order:
            point = _add_point(point, generators[generator_index])
            stays_on_shell &= _point_squared(point) == high_radius_squared
        if stays_on_shell:
            shell_preserving_orders.append(order)
    assert shell_preserving_orders == [tuple(range(depth))]


@pytest.mark.parametrize("depth", [3, 4, 5])
def test_rotation_recurrence_and_hermitian_shell_gap_are_exact(
    depth: PositiveInteger,
) -> None:
    vertices = _chain_vertices(depth)
    generators = _chain_generators(vertices)
    for left, middle, right in zip(
        generators,
        generators[1:],
        generators[2:],
        strict=False,
    ):
        assert _add_point(
            _add_point(_scale_point(25, left), _scale_point(-48, middle)),
            _scale_point(25, right),
        ) == (0, 0)
    intended_gap = _point_squared(vertices[1]) - _point_squared(vertices[0])
    backward = _subtract_point(vertices[0], generators[0])
    backward_gap = _point_squared(backward) - _point_squared(vertices[0])
    assert intended_gap == 0
    assert backward_gap == 2 * _point_squared(generators[0])


def test_repository_fourier_engine_reconstructs_the_positive_launch_jet() -> None:
    field, base, coupling_squares = _two_base_scalar_launch()
    nonlinear = exact._nonlinear(field)
    direction = _actual_direction(field)
    assert exact._nonlinear(base) == {}
    assert nonlinear
    assert all(coefficient[:2] == exact.ZERO_VECTOR[:2] for coefficient in nonlinear.values())
    packet = HermitianLeakageLedger(
        base_radius_squared=2,
        scalar_amplitude_squared=Fraction(1),
        coupling_squares=coupling_squares,
        stretching=moving._inner(field, nonlinear),
        stretching_derivative=moving._stretching_derivative(field, direction),
    )
    assert packet.stretching_derivative == 976


def test_clean_low_cutoff_passes_the_first_stretching_jet_into_j() -> None:
    field, base, _ = _two_base_scalar_launch()
    cutoff = 2
    nonlinear = exact._nonlinear(field)
    direction = _actual_direction(field)
    low_nonlinear = b37._sharp_low(nonlinear, cutoff)
    assert low_nonlinear == {}
    assert _flux_derivative(field, direction, cutoff) == 0
    low_energy = Fraction(1, 2) * jet._l2_inner(base, base)
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching_derivative = moving._stretching_derivative(field, direction)
    bracket_derivative = 2 * low_energy * stretching_derivative / enstrophy
    signal_derivative_fourth = palinstrophy * bracket_derivative**4 / enstrophy**5
    assert low_energy == 4
    assert enstrophy == 138
    assert palinstrophy == 7474
    assert stretching_derivative == 976
    assert bracket_derivative == Fraction(3904, 69)
    assert signal_derivative_fourth == Fraction(
        54255322731118592,
        35452087835576229,
    )


@pytest.mark.parametrize(
    "phases",
    [
        (
            exact.IMAGINARY_UNIT,
            (Fraction(), Fraction(-1)),
            exact.IMAGINARY_UNIT,
        ),
        (
            (Fraction(3, 5), Fraction(4, 5)),
            (Fraction(5, 13), Fraction(12, 13)),
            (Fraction(8, 17), Fraction(15, 17)),
        ),
    ],
)
def test_exact_engine_retains_the_launch_jet_under_complex_hermitian_phases(
    phases: tuple[Gaussian, Gaussian, Gaussian],
) -> None:
    field, _, _ = _two_base_scalar_launch(*phases)
    direction = _actual_direction(field)
    assert moving._inner(field, exact._nonlinear(field)) == 0
    assert moving._stretching_derivative(field, direction) == 976


def test_leakage_ledger_rejects_an_incorrect_positive_square_sum() -> None:
    with pytest.raises(ValueError, match="wrong coefficient"):
        HermitianLeakageLedger(
            base_radius_squared=2,
            scalar_amplitude_squared=Fraction(1),
            coupling_squares=(Fraction(121), Fraction(1)),
            stretching=Fraction(),
            stretching_derivative=Fraction(975),
        )


def test_depth_five_vertices_match_the_human_certificate() -> None:
    assert _chain_vertices(5) == (
        (9765625, 0),
        (9375000, 2734375),
        (8234375, 5250000),
        (6435000, 7345625),
        (4120825, 8853600),
        (1476984, 9653287),
    )


def test_proof_keeps_the_exact_no_go_scope() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases: Iterable[str] = (
        "single real scalar seed",
        "strictly positive first stretching derivative",
        "F_q'(0)=0",
        "spatial shortcuts do not",
        "cannot isolate the terminal",
        "does not rule out carefully designed multi-seed cancellation",
        "No universal centered-P1 estimate",
        "Clay solution",
    )
    assert all(phrase in proof for phrase in required_phrases)
