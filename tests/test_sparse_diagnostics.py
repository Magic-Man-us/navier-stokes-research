from __future__ import annotations

from fractions import Fraction

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification.intervals import (
    RationalIntervalError,
    add_intervals,
    divide_intervals,
    multiply_intervals,
    point_interval,
    sqrt_interval,
    square_interval,
    subtract_intervals,
    zero_complex_interval,
)
from ns_persistence.models import SparseFieldEvaluation
from ns_persistence.sparse_diagnostics import (
    SparseDiagnosticVerificationError,
    evaluate_sparse_diagnostics,
    homogeneous_sobolev_squared,
    sparse_rhs,
    verify_sparse_rhs,
)
from ns_persistence.types import (
    ExactComplexInterval,
    ExactSparseFourierField,
    ExactVectorInterval,
    RationalIntervalBounds,
)

VISCOSITY = Fraction(1, 100)
RATIONAL_INTERVAL_ADAPTER: TypeAdapter[RationalIntervalBounds] = TypeAdapter(
    RationalIntervalBounds
)


def real_complex(value: Fraction) -> ExactComplexInterval:
    return point_interval(value), point_interval(Fraction(0))


def shear_field() -> ExactSparseFourierField:
    zero = zero_complex_interval()
    positive: ExactVectorInterval = (zero, real_complex(Fraction(1)), zero)
    return {
        (-1, 0, 0): positive,
        (1, 0, 0): positive,
    }


def test_fraction_intervals_are_outward_and_exact_on_hand_computable_cases() -> None:
    left = (Fraction(-2), Fraction(3))
    right = (Fraction(4), Fraction(5))

    assert add_intervals(left, right) == (Fraction(2), Fraction(8))
    assert subtract_intervals(left, right) == (Fraction(-7), Fraction(-1))
    assert multiply_intervals(left, right) == (Fraction(-10), Fraction(15))
    assert divide_intervals(right, (Fraction(2), Fraction(4))) == (
        Fraction(1),
        Fraction(5, 2),
    )
    assert square_interval(left) == (Fraction(0), Fraction(9))

    square_root_two = sqrt_interval(point_interval(Fraction(2)))
    assert square_root_two[0] ** 2 <= 2 <= square_root_two[1] ** 2
    assert square_root_two[1] - square_root_two[0] < Fraction(1, 10**30)


def test_rational_interval_boundary_rejects_reversed_python_and_json_bounds() -> None:
    reversed_bounds = (Fraction(2), Fraction(1))

    with pytest.raises(ValidationError, match="ordered"):
        RATIONAL_INTERVAL_ADAPTER.validate_python(reversed_bounds)
    with pytest.raises(ValidationError, match="ordered"):
        RATIONAL_INTERVAL_ADAPTER.validate_json('["2", "1"]')
    with pytest.raises(ValidationError, match="ordered"):
        add_intervals(reversed_bounds, point_interval(Fraction(1)))


def test_interval_division_and_square_root_cover_exact_edge_cases() -> None:
    assert divide_intervals(
        point_interval(Fraction(1)),
        (Fraction(-4), Fraction(-2)),
    ) == (Fraction(-1, 2), Fraction(-1, 4))
    with pytest.raises(RationalIntervalError, match="exclude zero"):
        divide_intervals(
            point_interval(Fraction(1)),
            (Fraction(-1), Fraction(1)),
        )
    with pytest.raises(RationalIntervalError, match="exclude zero"):
        divide_intervals(
            point_interval(Fraction(1)),
            point_interval(Fraction(0)),
        )

    assert sqrt_interval(point_interval(Fraction(0))) == point_interval(Fraction(0))
    for radicand in (Fraction(10**100), Fraction(1, 10**100)):
        enclosure = sqrt_interval(point_interval(radicand))
        assert enclosure[0] ** 2 <= radicand <= enclosure[1] ** 2


def test_sparse_shear_replays_laplacian_and_sobolev_norms() -> None:
    velocity = shear_field()
    residual = sparse_rhs(velocity, point_interval(Fraction(1)), VISCOSITY)
    diagnostics = evaluate_sparse_diagnostics(
        velocity,
        point_interval(Fraction(1)),
        point_interval(Fraction(2)),
        VISCOSITY,
    )

    assert residual.ordered_pair_count == 4
    assert residual.generated_support == (
        (-2, 0, 0),
        (-1, 0, 0),
        (0, 0, 0),
        (1, 0, 0),
        (2, 0, 0),
    )
    assert residual.field[(1, 0, 0)][1] == real_complex(-VISCOSITY)
    assert residual.field[(-1, 0, 0)][1] == real_complex(-VISCOSITY)
    assert homogeneous_sobolev_squared(velocity, 0) == point_interval(Fraction(2))
    assert diagnostics.kinetic_energy == point_interval(Fraction(1))
    assert diagnostics.h1_squared == point_interval(Fraction(2))
    assert diagnostics.residual_h3_squared == point_interval(2 * VISCOSITY**2)


def test_sparse_evaluation_is_deeply_immutable_and_json_roundtrippable() -> None:
    evaluation = sparse_rhs(shear_field(), point_interval(Fraction(1)), VISCOSITY)
    roundtripped = SparseFieldEvaluation.model_validate_json(evaluation.model_dump_json())

    assert roundtripped == evaluation
    assert evaluation.generated_support == tuple(entry.mode for entry in evaluation.entries)
    assert all(isinstance(entry.coefficient, tuple) for entry in evaluation.entries)
    assert all(
        isinstance(component, tuple)
        for entry in evaluation.entries
        for component in entry.coefficient
    )
    field_view = evaluation.field
    field_view[(1, 0, 0)] = field_view[(2, 0, 0)]
    assert evaluation.field[(1, 0, 0)] != field_view[(1, 0, 0)]


def test_sparse_residual_verifier_rejects_omitted_or_mutated_generated_modes() -> None:
    velocity = shear_field()
    evaluation = sparse_rhs(velocity, point_interval(Fraction(1)), VISCOSITY)
    omitted = dict(evaluation.field)
    del omitted[(2, 0, 0)]
    mutated = dict(evaluation.field)
    mutated[(1, 0, 0)] = (
        mutated[(1, 0, 0)][0],
        real_complex(Fraction(-2, 100)),
        mutated[(1, 0, 0)][2],
    )

    with pytest.raises(SparseDiagnosticVerificationError, match="support"):
        verify_sparse_rhs(
            velocity,
            omitted,
            point_interval(Fraction(1)),
            VISCOSITY,
        )
    with pytest.raises(SparseDiagnosticVerificationError, match="coefficient"):
        verify_sparse_rhs(
            velocity,
            mutated,
            point_interval(Fraction(1)),
            VISCOSITY,
        )
