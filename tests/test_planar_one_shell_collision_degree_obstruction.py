from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Self, cast

import pytest
import test_balanced_multiseed_second_jet_obstruction as b42
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type IntegerCoefficient = int
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(ge=1)]
type ModeCollection = tuple[exact.Mode, ...]
type SourcePair = tuple[exact.Mode, exact.Mode]
type SourceMap = dict[exact.Mode, tuple[SourcePair, ...]]
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "planar-one-shell-collision-degree-obstruction.md"
)
MAX_BASE_RADIUS_SQUARED = 40
MAX_SCALAR_RADIUS_SQUARED = 100


class FiniteCollisionCensus(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    tested_shell_pairs: PositiveInteger
    max_same_shell_degree: NonnegativeInteger
    max_first_output_multiplicity: NonnegativeInteger
    degree_two_cases: PositiveInteger
    multiplicity_two_cases: PositiveInteger

    @model_validator(mode="after")
    def records_the_two_circle_line_caps(self) -> Self:
        if self.max_same_shell_degree != 2:
            raise ValueError("the same-shell census must attain degree two")
        if self.max_first_output_multiplicity != 2:
            raise ValueError("the output census must attain multiplicity two")
        return self


def _lattice_shell(radius_squared: PositiveInteger) -> ModeCollection:
    radius = math.isqrt(radius_squared)
    return tuple(
        sorted(
            (first, second, 0)
            for first in range(-radius, radius + 1)
            for second in range(-radius, radius + 1)
            if first * first + second * second == radius_squared
        )
    )


def _determinant(left: exact.Mode, right: exact.Mode) -> IntegerCoefficient:
    return left[0] * right[1] - left[1] * right[0]


def _active_step(source: exact.Mode, target: exact.Mode, base_modes: ModeCollection) -> bool:
    step = (
        target[0] - source[0],
        target[1] - source[1],
        target[2] - source[2],
    )
    return step in base_modes and _determinant(step, source) != 0


def _same_shell_neighbors(
    seed: exact.Mode,
    base_modes: ModeCollection,
    scalar_radius_squared: PositiveInteger,
) -> ModeCollection:
    return tuple(
        sorted(
            {
                exact._add_modes(seed, base_mode)
                for base_mode in base_modes
                if _determinant(base_mode, seed) != 0
                and exact._mode_squared(exact._add_modes(seed, base_mode)) == scalar_radius_squared
            }
        )
    )


def _first_generation_sources(
    base_modes: ModeCollection,
    scalar_modes: ModeCollection,
) -> SourceMap:
    mutable_sources: defaultdict[exact.Mode, list[SourcePair]] = defaultdict(list)
    for base_mode in base_modes:
        for scalar_mode in scalar_modes:
            if _determinant(base_mode, scalar_mode) != 0:
                mutable_sources[exact._add_modes(base_mode, scalar_mode)].append(
                    (base_mode, scalar_mode)
                )
    return {output: tuple(sorted(sources)) for output, sources in sorted(mutable_sources.items())}


def _intersection_discriminant(
    output: exact.Mode,
    base_radius_squared: PositiveInteger,
    scalar_radius_squared: PositiveInteger,
) -> IntegerCoefficient:
    output_squared = exact._mode_squared(output)
    doubled_offset = output_squared + base_radius_squared - scalar_radius_squared
    return 4 * base_radius_squared * output_squared - doubled_offset**2


def _finite_exact_census() -> FiniteCollisionCensus:
    tested_shell_pairs = 0
    max_degree = 0
    max_multiplicity = 0
    degree_two_cases = 0
    multiplicity_two_cases = 0
    for base_radius_squared in range(1, MAX_BASE_RADIUS_SQUARED + 1):
        base_modes = _lattice_shell(base_radius_squared)
        if not base_modes:
            continue
        for scalar_radius_squared in range(
            base_radius_squared + 1,
            MAX_SCALAR_RADIUS_SQUARED + 1,
        ):
            scalar_modes = _lattice_shell(scalar_radius_squared)
            if not scalar_modes:
                continue
            tested_shell_pairs += 1
            degree = max(
                len(_same_shell_neighbors(seed, base_modes, scalar_radius_squared))
                for seed in scalar_modes
            )
            multiplicity = max(
                map(
                    len,
                    _first_generation_sources(base_modes, scalar_modes).values(),
                )
            )
            max_degree = max(max_degree, degree)
            max_multiplicity = max(max_multiplicity, multiplicity)
            degree_two_cases += degree == 2
            multiplicity_two_cases += multiplicity == 2
    return FiniteCollisionCensus(
        tested_shell_pairs=tested_shell_pairs,
        max_same_shell_degree=max_degree,
        max_first_output_multiplicity=max_multiplicity,
        degree_two_cases=degree_two_cases,
        multiplicity_two_cases=multiplicity_two_cases,
    )


def _real_vector(
    value: tuple[IntegerCoefficient, IntegerCoefficient, IntegerCoefficient],
) -> exact.ExactVector:
    return cast(
        exact.ExactVector,
        tuple((Fraction(component), Fraction()) for component in value),
    )


def _vertical_vector(amplitude: exact.Gaussian) -> exact.ExactVector:
    return exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, amplitude


def _gaussian_norm_squared(value: exact.Gaussian) -> Rational:
    return value[0] ** 2 + value[1] ** 2


def _collision_free_packet() -> ExactField:
    field: ExactField = {}
    exact._set_hermitian_mode(field, (1, 0, 0), _real_vector((0, 1, 0)))
    exact._set_hermitian_mode(
        field,
        (3, 4, 0),
        _vertical_vector((Fraction(3), Fraction(4))),
    )
    exact._set_hermitian_mode(
        field,
        (-3, 4, 0),
        _vertical_vector((Fraction(5), Fraction(-12))),
    )
    return field


def _actual_first(field: ExactField) -> ExactField:
    return moving._add(
        exact._nonlinear(field),
        moving._scale(moving._lambda(field), Fraction(-1)),
    )


def test_same_shell_graph_attains_but_never_exceeds_degree_two() -> None:
    base_modes = _lattice_shell(10)
    scalar_modes = _lattice_shell(25)
    seed = (-5, 0, 0)
    assert _same_shell_neighbors(seed, base_modes, 25) == (
        (-4, -3, 0),
        (-4, 3, 0),
    )
    assert all(len(_same_shell_neighbors(mode, base_modes, 25)) <= 2 for mode in scalar_modes)
    assert all(
        _active_step(seed, neighbor, base_modes) and _active_step(neighbor, seed, base_modes)
        for neighbor in _same_shell_neighbors(seed, base_modes, 25)
    )


def test_first_generation_output_multiplicity_attains_two() -> None:
    base_modes = _lattice_shell(10)
    scalar_modes = _lattice_shell(65)
    sources = _first_generation_sources(base_modes, scalar_modes)
    assert sources[(-5, 0, 0)] == (
        ((3, -1, 0), (-8, 1, 0)),
        ((3, 1, 0), (-8, -1, 0)),
    )
    assert all(len(representations) <= 2 for representations in sources.values())
    for output, representations in sources.items():
        expected_offset = exact._mode_squared(output) + 10 - 65
        assert all(
            2 * (output[0] * base_mode[0] + output[1] * base_mode[1]) == expected_offset
            for base_mode, _seed in representations
        )


def test_hermitian_collision_gives_a_nonzero_reverse_second_step() -> None:
    base_modes = ((3, -1, 0), (-3, 1, 0), (3, 1, 0), (-3, -1, 0))
    seed = (-8, 1, 0)
    output = (-5, 0, 0)
    other_seed = (-8, -1, 0)
    base_mode = (3, 1, 0)
    base_vector = (
        (Fraction(-2), Fraction(-3)),
        (Fraction(6), Fraction(9)),
        exact.ZERO_GAUSSIAN,
    )
    reverse_vector = exact._vector_conjugate(base_vector)
    forward_coupling = exact._vector_dot(base_vector, exact._mode_vector(other_seed))
    reverse_coupling = exact._vector_dot(reverse_vector, exact._mode_vector(output))
    assert exact._vector_dot(base_vector, exact._mode_vector(base_mode)) == exact.ZERO_GAUSSIAN
    assert forward_coupling != exact.ZERO_GAUSSIAN
    assert reverse_coupling == exact._gaussian_conjugate(forward_coupling)
    assert _active_step(seed, output, base_modes)
    assert _active_step(output, other_seed, base_modes)


def test_collision_free_packet_has_the_exact_positive_diagonal_form() -> None:
    field = _collision_free_packet()
    base_modes = ((-1, 0, 0), (1, 0, 0))
    scalar_modes = ((-3, -4, 0), (-3, 4, 0), (3, -4, 0), (3, 4, 0))
    sources = _first_generation_sources(base_modes, scalar_modes)
    amplitudes = ((Fraction(3), Fraction(4)), (Fraction(5), Fraction(-12)))
    diagonal_formula = 4 * sum(
        (_gaussian_norm_squared(amplitude) * 4**2 for amplitude in amplitudes),
        start=Fraction(),
    )
    assert all(len(representations) == 1 for representations in sources.values())
    assert len(sources) == 8
    assert diagonal_formula == 12416
    assert moving._stretching_derivative(field, _actual_first(field)) == diagonal_formula


def test_b42_is_an_exact_balanced_collision_positive_control() -> None:
    assert b42._stretching_first(b42.WITNESS) == 0
    base_modes = tuple(
        sorted(
            {
                mode
                for mode, _coefficient in b42.BASE_MODES
                for mode in (mode, exact._negate_mode(mode))
            }
        )
    )
    scalar_modes = tuple(
        sorted(
            {
                mode
                for positive_mode in b42.SCALAR_MODES
                for mode in (positive_mode, exact._negate_mode(positive_mode))
            }
        )
    )
    sources = _first_generation_sources(base_modes, scalar_modes)
    colliding_outputs = {
        output: representations
        for output, representations in sources.items()
        if len(representations) == 2
    }
    assert {output: exact._mode_squared(output) - 65 for output in colliding_outputs} == {
        (-11, 0, 0): 56,
        (-5, 0, 0): -40,
        (5, 0, 0): -40,
        (11, 0, 0): 56,
    }
    inward_output = (-5, 0, 0)
    first_seed = (-8, -1, 0)
    second_seed = (-8, 1, 0)
    assert _active_step(first_seed, inward_output, base_modes)
    assert _active_step(inward_output, second_seed, base_modes)


def test_strict_radius_order_excludes_the_zero_output_degeneracy() -> None:
    for base_radius_squared in range(1, 20):
        base_modes = _lattice_shell(base_radius_squared)
        if not base_modes:
            continue
        same_radius_sources = _first_generation_sources(base_modes, base_modes)
        assert (0, 0, 0) not in same_radius_sources
        for scalar_radius_squared in range(base_radius_squared + 1, 30):
            scalar_modes = _lattice_shell(scalar_radius_squared)
            if scalar_modes:
                sources = _first_generation_sources(
                    base_modes,
                    scalar_modes,
                )
                assert (0, 0, 0) not in sources
                assert all(
                    not (
                        len(representations) == 2
                        and representations[0][1] == exact._negate_mode(representations[1][1])
                    )
                    for representations in sources.values()
                )


@pytest.mark.parametrize(
    ("output", "scalar_radius_squared", "expected_sign"),
    [
        ((4, 0, 0), 4, -1),
        ((3, 0, 0), 4, 0),
        ((2, 2, 0), 5, 1),
    ],
)
def test_circle_line_miss_tangent_and_secant_boundaries(
    output: exact.Mode,
    scalar_radius_squared: PositiveInteger,
    expected_sign: IntegerCoefficient,
) -> None:
    discriminant = _intersection_discriminant(output, 1, scalar_radius_squared)
    assert (discriminant > 0) - (discriminant < 0) == expected_sign
    if expected_sign == 0:
        tangent_base_mode = (1, 0, 0)
        tangent_seed = (2, 0, 0)
        assert exact._add_modes(tangent_base_mode, tangent_seed) == output
        assert _determinant(tangent_base_mode, tangent_seed) == 0


def test_iterated_off_shell_graph_can_branch_after_the_first_generation() -> None:
    base_modes = _lattice_shell(1)
    seed = (1, 1, 0)
    off_shell_child = (2, 1, 0)
    outgoing = tuple(
        exact._add_modes(off_shell_child, base_mode)
        for base_mode in base_modes
        if _determinant(base_mode, off_shell_child) != 0
    )
    assert _active_step(seed, off_shell_child, base_modes)
    assert len(set(outgoing)) == 4
    assert set(outgoing) == {(1, 1, 0), (2, 0, 0), (2, 2, 0), (3, 1, 0)}


def test_finite_exact_shell_census_is_a_falsifier_not_a_proof() -> None:
    census = _finite_exact_census()
    assert census.tested_shell_pairs == 650
    assert census.max_same_shell_degree == 2
    assert census.max_first_output_multiplicity == 2
    assert census.degree_two_cases == 5
    assert census.multiplicity_two_cases == 312


def test_census_contract_rejects_a_branching_same_shell_graph() -> None:
    with pytest.raises(ValueError, match="same-shell census"):
        FiniteCollisionCensus(
            tested_shell_pairs=1,
            max_same_shell_degree=3,
            max_first_output_multiplicity=2,
            degree_two_cases=1,
            multiplicity_two_cases=1,
        )


def test_proof_preserves_the_exact_local_scope_and_open_loophole() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases: Iterable[str] = (
        "degree at most two",
        "source multiplicity at most two",
        "nonzero two-step route",
        "no distinct active seed pair collides",
        "Q>0 whenever Ab!=0",
        "Q=0, C!=0",
        "nonzero-gap first output",
        "separate terminal",
        "longer path or cycle",
        "full off-shell iterated graph can branch",
        "not a centered-P1 theorem or counterexample",
        "global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
