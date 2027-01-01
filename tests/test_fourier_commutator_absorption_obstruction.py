from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import test_finite_support_clean_edge_obstruction as exact

from ns_persistence.lattice import integer_lattice_rank

type ExactField = exact.ExactField
type ExactScalar = exact.Gaussian

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "fourier-commutator-absorption-obstruction.md"
)
ZERO = Fraction(0)
REAL_PHASE: ExactScalar = (Fraction(1), ZERO)
IMAGINARY_PHASE: ExactScalar = (ZERO, Fraction(1))


def _complex(real: int, imaginary: int = 0) -> ExactScalar:
    return Fraction(real), Fraction(imaginary)


def _vector(
    first: ExactScalar,
    second: ExactScalar,
    third: ExactScalar,
) -> exact.ExactVector:
    return first, second, third


def _real(value: ExactScalar) -> Fraction:
    assert value[1] == 0
    return value[0]


def _scale(field: ExactField, value: Fraction) -> ExactField:
    scalar = (value, ZERO)
    return {mode: exact._vector_scale(coefficient, scalar) for mode, coefficient in field.items()}


def _add(*fields: ExactField) -> ExactField:
    result: ExactField = {}
    for field in fields:
        result = exact._field_add(result, field)
    return {
        mode: coefficient
        for mode, coefficient in result.items()
        if coefficient != exact.ZERO_VECTOR
    }


def _lambda(field: ExactField) -> ExactField:
    return {
        mode: exact._vector_scale(
            coefficient,
            (Fraction(exact._mode_squared(mode)), ZERO),
        )
        for mode, coefficient in field.items()
    }


def _inner(left: ExactField, right: ExactField) -> Fraction:
    return _real(exact._enstrophy_inner(left, right))


def _stretching_derivative(shape: ExactField, direction: ExactField) -> Fraction:
    return _real(exact._stretching_derivative(shape, direction))


def _stretching_second_derivative(
    shape: ExactField,
    first: ExactField,
    second: ExactField,
) -> Fraction:
    return (
        _inner(first, exact._linearized_nonlinear(shape, second))
        + _inner(second, exact._linearized_nonlinear(shape, first))
        + _inner(shape, exact._linearized_nonlinear(first, second))
    )


def _is_representative(mode: exact.Mode) -> bool:
    return mode != exact.ZERO_MODE and exact._is_representative(mode)


def _complete_modes(shape: ExactField) -> tuple[exact.Mode, ...]:
    support = set(shape)
    return tuple(
        sorted(
            mode
            for mode in support
            | {exact._add_modes(left, right) for left in support for right in support}
            if _is_representative(mode)
        )
    )


def _complete_directions(shape: ExactField) -> tuple[ExactField, ...]:
    return tuple(
        exact._direction_field(mode, basis, phase)
        for mode in _complete_modes(shape)
        for basis in exact._integer_transverse_basis(mode)
        for phase in (REAL_PHASE, IMAGINARY_PHASE)
    )


def _reconstruct_gradient(
    shape: ExactField,
    action: Callable[[ExactField], Fraction],
) -> ExactField:
    result: ExactField = {}
    for direction in _complete_directions(shape):
        result = _add(
            result,
            _scale(direction, action(direction) / _inner(direction, direction)),
        )
    return result


def _stretching_gradient(shape: ExactField) -> ExactField:
    return _reconstruct_gradient(
        shape,
        lambda direction: _stretching_derivative(shape, direction),
    )


def _stretching_commutator(shape: ExactField) -> ExactField:
    lambda_shape = _lambda(shape)
    return _reconstruct_gradient(
        shape,
        lambda direction: (
            _stretching_second_derivative(shape, direction, lambda_shape)
            - _stretching_derivative(shape, _lambda(direction))
        ),
    )


def _stretching_gradient_derivative(
    shape: ExactField,
    applied_direction: ExactField,
) -> ExactField:
    def weak_action(test_direction: ExactField) -> Fraction:
        return _stretching_second_derivative(
            shape,
            test_direction,
            applied_direction,
        )

    return _reconstruct_gradient(shape, weak_action)


def _tangent_projection(shape: ExactField, field: ExactField) -> ExactField:
    return _add(field, _scale(shape, -_inner(shape, field)))


def _gradient_and_commutator(
    shape: ExactField,
) -> tuple[ExactField, ExactField, ExactField, ExactField]:
    nonlinear = exact._nonlinear(shape)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    lambda_norm = _inner(lambda_shape, lambda_shape)
    stretching_gradient = _stretching_gradient(shape)
    stretching_commutator = _stretching_commutator(shape)
    stretching_lambda_derivative = _stretching_derivative(shape, lambda_shape)

    tangent_gradient = _add(
        _scale(stretching_gradient, 1 / stretching),
        _scale(lambda_shape, -2 / dissipation),
        _scale(shape, Fraction(-1)),
    )
    rho = lambda_norm - dissipation**2
    commutator_raw = _add(
        _scale(stretching_commutator, 1 / stretching),
        _scale(
            stretching_gradient,
            dissipation / stretching - stretching_lambda_derivative / stretching**2,
        ),
        _scale(lambda_shape, 2 + 4 * rho / dissipation**2),
    )
    tangent_commutator = _tangent_projection(shape, commutator_raw)
    return (
        stretching_gradient,
        stretching_commutator,
        tangent_gradient,
        tangent_commutator,
    )


def _tangent_gradient_derivative(
    shape: ExactField,
    stretching_gradient: ExactField,
    direction: ExactField,
) -> ExactField:
    nonlinear = exact._nonlinear(shape)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    stretching_directional_derivative = _stretching_derivative(shape, direction)
    dissipation_directional_derivative = 2 * _inner(direction, lambda_shape)
    return _add(
        _scale(_stretching_gradient_derivative(shape, direction), 1 / stretching),
        _scale(
            stretching_gradient,
            -stretching_directional_derivative / stretching**2,
        ),
        _scale(_lambda(direction), -2 / dissipation),
        _scale(
            lambda_shape,
            2 * dissipation_directional_derivative / dissipation**2,
        ),
        _scale(direction, Fraction(-1)),
    )


def _build_adverse_shape() -> ExactField:
    shape: ExactField = {}
    exact._set_hermitian_mode(
        shape,
        (1, 0, 0),
        _vector(_complex(0), _complex(-1, 1), _complex(-1, 3)),
    )
    exact._set_hermitian_mode(
        shape,
        (0, 1, 0),
        _vector(_complex(-1, -3), _complex(0), _complex(3, 1)),
    )
    exact._set_hermitian_mode(
        shape,
        (1, 1, 0),
        _vector(_complex(0), _complex(0), _complex(-1, -1)),
    )
    exact._set_hermitian_mode(
        shape,
        (0, 0, 1),
        _vector(_complex(-3, 3), _complex(3, 3), _complex(0)),
    )
    return _scale(shape, Fraction(1, 12))


def _build_positive_shape() -> ExactField:
    shape: ExactField = {}
    exact._set_hermitian_mode(
        shape,
        (1, 0, 0),
        _vector(_complex(0), _complex(1, -1), _complex(0, -1)),
    )
    exact._set_hermitian_mode(
        shape,
        (0, 1, 0),
        _vector(_complex(0, -1), _complex(0), _complex(0)),
    )
    exact._set_hermitian_mode(
        shape,
        (1, 1, 0),
        _vector(_complex(-1, -1), _complex(1, 1), _complex(0, 1)),
    )
    exact._set_hermitian_mode(
        shape,
        (1, 1, 1),
        _vector(_complex(2, 2), _complex(-1, -1), _complex(-1, -1)),
    )
    return _scale(shape, Fraction(1, 10))


def _dilate(field: ExactField, dilation: int) -> ExactField:
    return {
        (
            dilation * mode[0],
            dilation * mode[1],
            dilation * mode[2],
        ): exact._vector_scale(coefficient, (Fraction(1, dilation), ZERO))
        for mode, coefficient in field.items()
    }


def _assert_admissible_complete_shape(shape: ExactField) -> None:
    positive_support = tuple(mode for mode in shape if _is_representative(mode))
    assert len(positive_support) == 4
    assert integer_lattice_rank(positive_support) == 3
    assert all(
        exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
        for mode, coefficient in shape.items()
    )
    assert all(
        shape[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
        for mode, coefficient in shape.items()
    )
    assert len(_complete_modes(shape)) == 17
    assert len(_complete_directions(shape)) == 68


def test_complete_fraction_reconstruction_satisfies_every_weak_equation() -> None:
    for shape in (_build_adverse_shape(), _build_positive_shape()):
        _assert_admissible_complete_shape(shape)
        gradient, commutator, tangent_gradient, tangent_commutator = _gradient_and_commutator(shape)
        lambda_shape = _lambda(shape)

        assert all(
            _inner(direction, gradient) == _stretching_derivative(shape, direction)
            for direction in _complete_directions(shape)
        )
        assert all(
            _inner(direction, commutator)
            == _stretching_second_derivative(shape, direction, lambda_shape)
            - _stretching_derivative(shape, _lambda(direction))
            for direction in _complete_directions(shape)
        )
        assert _inner(shape, tangent_gradient) == 0
        assert _inner(shape, tangent_commutator) == 0


def test_adverse_rank_three_shape_reverses_the_net_viscous_sign() -> None:
    shape = _build_adverse_shape()
    gradient, commutator, tangent_gradient, tangent_commutator = _gradient_and_commutator(shape)
    lambda_shape = _lambda(shape)
    nonlinear = exact._nonlinear(shape)

    assert (
        _inner(shape, shape),
        _inner(shape, nonlinear),
        _inner(shape, lambda_shape),
        _inner(lambda_shape, lambda_shape),
        _stretching_derivative(shape, lambda_shape),
    ) == (
        Fraction(1),
        Fraction(1, 216),
        Fraction(19, 18),
        Fraction(7, 6),
        Fraction(1, 54),
    )
    assert (len(gradient), len(commutator), len(tangent_gradient), len(tangent_commutator)) == (
        24,
        8,
        26,
        26,
    )

    principal = _inner(tangent_gradient, _lambda(tangent_gradient))
    defect = _inner(tangent_gradient, tangent_commutator)
    assert _inner(tangent_gradient, commutator) == Fraction(3829, 5130)
    assert _inner(tangent_gradient, tangent_gradient) == Fraction(4_111_123, 1805)
    assert principal == Fraction(34_489_603, 6498)
    assert defect == Fraction(-4_041_913_613, 617_310)
    assert defect / principal == Fraction(-4_041_913_613, 3_276_512_285) < -1
    assert principal + defect == Fraction(-42_522_296, 34_295) < 0


def test_second_rank_three_shape_proves_the_commutator_pairing_is_sign_indefinite() -> None:
    shape = _build_positive_shape()
    gradient, commutator, tangent_gradient, tangent_commutator = _gradient_and_commutator(shape)
    lambda_shape = _lambda(shape)
    nonlinear = exact._nonlinear(shape)

    assert (
        _inner(shape, shape),
        _inner(shape, nonlinear),
        _inner(shape, lambda_shape),
        _inner(lambda_shape, lambda_shape),
        _stretching_derivative(shape, lambda_shape),
    ) == (
        Fraction(1),
        Fraction(1, 500),
        Fraction(66, 25),
        Fraction(184, 25),
        Fraction(1, 125),
    )
    assert (len(gradient), len(commutator), len(tangent_gradient), len(tangent_commutator)) == (
        24,
        20,
        26,
        26,
    )

    principal = _inner(tangent_gradient, _lambda(tangent_gradient))
    defect = _inner(tangent_gradient, tangent_commutator)
    assert _inner(tangent_gradient, commutator) == Fraction(534_272, 12_375)
    assert principal == Fraction(7_883_926, 275)
    assert defect == Fraction(6_281_395_622, 898_425) > 0
    assert defect / principal == Fraction(3_140_697_811, 12_878_393_121) > 0
    assert principal + defect == Fraction(32_038_181_864, 898_425) > 0


def test_closed_commutator_formula_equals_the_covariant_definition() -> None:
    for shape in (_build_adverse_shape(), _build_positive_shape()):
        gradient, _, tangent_gradient, tangent_commutator = _gradient_and_commutator(shape)
        lambda_shape = _lambda(shape)
        dissipation = _inner(shape, lambda_shape)
        radial_laplacian = _add(lambda_shape, _scale(shape, -dissipation))
        gradient_radial_derivative = _tangent_gradient_derivative(
            shape,
            gradient,
            radial_laplacian,
        )
        direct_commutator = _add(
            _tangent_projection(shape, gradient_radial_derivative),
            _scale(
                _tangent_projection(shape, _lambda(tangent_gradient)),
                Fraction(-1),
            ),
        )

        assert direct_commutator == tangent_commutator


def test_threshold_full_energy_and_two_direction_split_are_exact() -> None:
    shape = _build_adverse_shape()
    gradient, _, tangent_gradient, tangent_commutator = _gradient_and_commutator(shape)
    nonlinear = exact._nonlinear(shape)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    y_direction = _add(
        _scale(nonlinear, 1 / (2 * stretching)),
        _scale(shape, Fraction(-1, 2)),
    )
    z_direction = _add(
        _scale(nonlinear, 1 / stretching),
        _scale(lambda_shape, -1 / dissipation),
    )

    yy = _inner(y_direction, y_direction)
    yz = _inner(y_direction, z_direction)
    zz = _inner(z_direction, z_direction)
    hy = _inner(tangent_gradient, y_direction)
    hz = _inner(tangent_gradient, z_direction)
    determinant = yy * zz - yz**2
    y_coefficient = (zz * hy - yz * hz) / determinant
    z_coefficient = (yy * hz - yz * hy) / determinant
    observed_gradient = _add(
        _scale(y_direction, y_coefficient),
        _scale(z_direction, z_coefficient),
    )
    orthogonal_gradient = _add(tangent_gradient, _scale(observed_gradient, Fraction(-1)))

    assert (yy, yz, zz, determinant) == (
        Fraction(7415, 4),
        Fraction(70_425, 19),
        Fraction(2_675_502, 361),
        Fraction(3285, 38),
    )
    assert (hy, hz, y_coefficient, z_coefficient) == (
        Fraction(68_273, 38),
        Fraction(1_296_936, 361),
        Fraction(-51_974, 6935),
        Fraction(309, 73),
    )
    assert _inner(observed_gradient, orthogonal_gradient) == 0
    assert _inner(orthogonal_gradient, orthogonal_gradient) == Fraction(742_698, 1387)

    principal = _inner(tangent_gradient, _lambda(tangent_gradient))
    observed_principal = _inner(observed_gradient, _lambda(observed_gradient))
    orthogonal_principal = _inner(orthogonal_gradient, _lambda(orthogonal_gradient))
    cross_principal = _inner(observed_gradient, _lambda(orthogonal_gradient))
    defect = _inner(tangent_gradient, tangent_commutator)
    assert (
        observed_principal,
        orthogonal_principal,
        cross_principal,
    ) == (
        Fraction(3_589_425_981_619, 865_696_050),
        Fraction(38_963_956_068, 48_094_225),
        Fraction(8_447_226_912, 48_094_225),
    )
    assert principal == observed_principal + 2 * cross_principal + orthogonal_principal

    euler_pair = _inner(
        tangent_gradient,
        _tangent_gradient_derivative(shape, gradient, y_direction),
    )
    viscous_pair = -Fraction(3, 2) / dissipation * (principal + defect)
    threshold_total = 3 * euler_pair + viscous_pair
    direct_threshold_total = _inner(
        tangent_gradient,
        _tangent_gradient_derivative(
            shape,
            gradient,
            _scale(z_direction, Fraction(3, 2)),
        ),
    )
    assert euler_pair == Fraction(-701_937_066_006, 171_475)
    assert viscous_pair == Fraction(1_148_101_992, 651_605) > 0
    assert threshold_total == direct_threshold_total
    assert threshold_total == Fraction(-40_004_672_252_382, 3_258_025) < 0


def test_integer_dilation_preserves_the_ratio_and_transports_every_field() -> None:
    dilation = 3
    for shape in (_build_adverse_shape(), _build_positive_shape()):
        gradient, commutator, tangent_gradient, tangent_commutator = _gradient_and_commutator(shape)
        dilated_shape = _dilate(shape, dilation)
        (
            dilated_gradient,
            dilated_commutator,
            dilated_tangent_gradient,
            dilated_tangent_commutator,
        ) = _gradient_and_commutator(dilated_shape)

        assert len(_complete_modes(dilated_shape)) == 17
        assert dilated_gradient == _dilate(gradient, dilation)
        assert dilated_commutator == _scale(
            _dilate(commutator, dilation),
            Fraction(dilation**2),
        )
        assert dilated_tangent_gradient == _dilate(tangent_gradient, dilation)
        assert dilated_tangent_commutator == _scale(
            _dilate(tangent_commutator, dilation),
            Fraction(dilation**2),
        )

        principal = _inner(tangent_gradient, _lambda(tangent_gradient))
        defect = _inner(tangent_gradient, tangent_commutator)
        dilated_principal = _inner(
            dilated_tangent_gradient,
            _lambda(dilated_tangent_gradient),
        )
        dilated_defect = _inner(
            dilated_tangent_gradient,
            dilated_tangent_commutator,
        )
        assert dilated_principal == dilation**2 * principal
        assert dilated_defect == dilation**2 * defect
        assert dilated_defect / dilated_principal == defect / principal


def test_proof_records_exact_scope_and_surviving_routes() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "C_H=nabla_r h-Pi_v Lambda h",
        "-4041913613/3276512285<-1",
        "3140697811/12878393121>0",
        "both weak actions in (8) vanish outside `K+K`",
        "does not establish a `K_S`-only obstruction",
        "does not control the orthogonal component",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
