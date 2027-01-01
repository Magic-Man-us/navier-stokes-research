from __future__ import annotations

from fractions import Fraction
from pathlib import Path

Vector = tuple[Fraction, Fraction, Fraction, Fraction]
Matrix = tuple[Vector, Vector, Vector, Vector]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "moving-shape-gradient-evolution.md"
)

BASE: Vector = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
FIXED_RESIDUAL = Fraction(2, 3)
LAMBDA: Matrix = (
    (Fraction(1), Fraction(2), Fraction(-1), Fraction(0)),
    (Fraction(2), Fraction(8), Fraction(0), Fraction(0)),
    (Fraction(-1), Fraction(0), Fraction(4), Fraction(0)),
    (Fraction(0), Fraction(0), Fraction(0), Fraction(1)),
)


def dot(left: Vector, right: Vector) -> Fraction:
    return sum(
        (left_value * right_value for left_value, right_value in zip(left, right, strict=True)),
        start=Fraction(0),
    )


def add(*vectors: Vector) -> Vector:
    return tuple(
        sum((vector[index] for vector in vectors), start=Fraction(0))
        for index in range(4)
    )  # type: ignore[return-value]


def scale(coefficient: Fraction, vector: Vector) -> Vector:
    return tuple(coefficient * value for value in vector)  # type: ignore[return-value]


def matvec(matrix: Matrix, vector: Vector) -> Vector:
    return tuple(dot(row, vector) for row in matrix)  # type: ignore[return-value]


def project_tangent(vector: Vector) -> Vector:
    return add(vector, scale(-dot(BASE, vector), BASE))


def nonlinear_value(point: Vector, parameter: Fraction) -> Vector:
    x_0, x_1, x_2, x_3 = point
    return (
        x_0**2
        + x_0 * x_1
        - Fraction(3, 2) * x_0 * x_2
        + FIXED_RESIDUAL * x_0 * x_3
        + parameter * x_2 * x_3,
        2 * x_0**2,
        Fraction(0),
        Fraction(0),
    )


def nonlinear_derivative_at_base(direction: Vector) -> Vector:
    d_0, d_1, d_2, d_3 = direction
    return (
        2 * d_0 + d_1 - Fraction(3, 2) * d_2 + FIXED_RESIDUAL * d_3,
        4 * d_0,
        Fraction(0),
        Fraction(0),
    )


def stretching_gradient() -> Vector:
    return (Fraction(3), Fraction(3), Fraction(-3, 2), FIXED_RESIDUAL)


def stretching_hessian(parameter: Fraction) -> Matrix:
    return (
        (Fraction(6), Fraction(6), Fraction(-3), 2 * FIXED_RESIDUAL),
        (Fraction(6), Fraction(0), Fraction(0), Fraction(0)),
        (Fraction(-3), Fraction(0), Fraction(0), parameter),
        (2 * FIXED_RESIDUAL, Fraction(0), parameter, Fraction(0)),
    )


def dissipation_derivative(direction: Vector) -> Fraction:
    return 2 * dot(matvec(LAMBDA, BASE), direction)


def gradient_h() -> Vector:
    gradient_s = stretching_gradient()
    lambda_base = matvec(LAMBDA, BASE)
    return add(gradient_s, scale(Fraction(-2), lambda_base), scale(Fraction(-1), BASE))


def gradient_q() -> Vector:
    return add(scale(Fraction(2), matvec(LAMBDA, BASE)), scale(Fraction(-2), BASE))


def covariant_hessian(direction: Vector, parameter: Fraction) -> Vector:
    gradient_s = stretching_gradient()
    lambda_base = matvec(LAMBDA, BASE)
    hessian_s_direction = matvec(stretching_hessian(parameter), direction)
    derivative_s = dot(gradient_s, direction)
    derivative_d = dissipation_derivative(direction)
    ambient = add(
        hessian_s_direction,
        scale(-derivative_s, gradient_s),
        scale(Fraction(-2), matvec(LAMBDA, direction)),
        scale(2 * derivative_d, lambda_base),
        scale(Fraction(-1), direction),
    )
    return project_tangent(ambient)


def covariant_q_derivative(direction: Vector) -> Vector:
    lambda_base = matvec(LAMBDA, BASE)
    derivative_d = dissipation_derivative(direction)
    return project_tangent(
        add(
            scale(Fraction(2), matvec(LAMBDA, direction)),
            scale(-2 * derivative_d, lambda_base),
            scale(Fraction(-2), direction),
        )
    )


def commutator(parameter: Fraction) -> Vector:
    lambda_base = matvec(LAMBDA, BASE)
    return add(
        matvec(stretching_hessian(parameter), lambda_base),
        scale(Fraction(-1), matvec(LAMBDA, stretching_gradient())),
    )


def direction_y() -> Vector:
    nonlinear = nonlinear_value(BASE, Fraction(0))
    return add(scale(Fraction(1, 2), nonlinear), scale(Fraction(-1, 2), BASE))


def direction_z() -> Vector:
    nonlinear = nonlinear_value(BASE, Fraction(0))
    return add(nonlinear, scale(Fraction(-1), matvec(LAMBDA, BASE)))


def frame_derivative_y(direction: Vector) -> Vector:
    nonlinear = nonlinear_value(BASE, Fraction(0))
    derivative_s = dot(stretching_gradient(), direction)
    ambient = add(
        scale(Fraction(1, 2), nonlinear_derivative_at_base(direction)),
        scale(-derivative_s / 2, nonlinear),
        scale(Fraction(-1, 2), direction),
    )
    return project_tangent(ambient)


def frame_derivative_z(direction: Vector) -> Vector:
    nonlinear = nonlinear_value(BASE, Fraction(0))
    lambda_base = matvec(LAMBDA, BASE)
    derivative_s = dot(stretching_gradient(), direction)
    derivative_d = dissipation_derivative(direction)
    ambient = add(
        nonlinear_derivative_at_base(direction),
        scale(-derivative_s, nonlinear),
        scale(Fraction(-1), matvec(LAMBDA, direction)),
        scale(derivative_d, lambda_base),
    )
    return project_tangent(ambient)


def test_exact_gradients_and_both_clock_evolutions_agree() -> None:
    parameter = Fraction(7)
    nonlinear = nonlinear_value(BASE, parameter)
    lambda_base = matvec(LAMBDA, BASE)
    h = gradient_h()
    q = gradient_q()
    g = add(scale(Fraction(4), h), q)
    y_direction = direction_y()
    z_direction = direction_z()
    velocity_tau = scale(Fraction(3, 2), z_direction)
    viscosity = Fraction(2)
    amplitude = Fraction(2)
    velocity_time = add(scale(amplitude, nonlinear), scale(-viscosity, lambda_base))

    assert nonlinear == (Fraction(1), Fraction(2), Fraction(0), Fraction(0))
    assert y_direction == (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
    assert z_direction == (Fraction(0), Fraction(0), Fraction(1), Fraction(0))
    assert h == (Fraction(0), Fraction(-1), Fraction(1, 2), FIXED_RESIDUAL)
    assert q == (Fraction(0), Fraction(4), Fraction(-2), Fraction(0))
    assert g == (Fraction(0), Fraction(0), Fraction(0), 4 * FIXED_RESIDUAL)
    assert velocity_tau == (Fraction(0), Fraction(0), Fraction(3, 2), Fraction(0))
    assert velocity_time == (Fraction(0), Fraction(0), Fraction(2), Fraction(0))

    evolution_tau = covariant_hessian(velocity_tau, parameter)
    evolution_time = covariant_hessian(velocity_time, parameter)

    assert evolution_tau == (
        Fraction(0),
        Fraction(-21, 4),
        Fraction(-87, 8),
        Fraction(12),
    )
    assert evolution_time == scale(Fraction(4, 3), evolution_tau)

    nonlinear_packet = covariant_hessian(nonlinear, parameter)
    projected_lambda_h = project_tangent(matvec(LAMBDA, h))
    projected_s = project_tangent(stretching_gradient())
    projected_lambda_base = project_tangent(lambda_base)
    derivative_s_lambda = dot(stretching_gradient(), lambda_base)
    derivative_d_lambda = dissipation_derivative(lambda_base)
    expanded_physical = add(
        scale(-viscosity, projected_lambda_h),
        scale(amplitude, nonlinear_packet),
        scale(-viscosity, project_tangent(commutator(parameter))),
        scale(viscosity * derivative_s_lambda, projected_s),
        scale(-2 * viscosity * derivative_d_lambda, projected_lambda_base),
    )
    assert expanded_physical == evolution_time


def test_compact_tau_commutator_identity_and_full_energy_pairing_are_exact() -> None:
    parameter = Fraction(11)
    h = gradient_h()
    lambda_base = matvec(LAMBDA, BASE)
    ell = add(lambda_base, scale(Fraction(-1), BASE))
    y_direction = direction_y()
    velocity_tau = scale(Fraction(3, 2), direction_z())
    kappa = Fraction(3, 2)
    evolution_tau = covariant_hessian(velocity_tau, parameter)
    projected_lambda_h = project_tangent(matvec(LAMBDA, h))
    defect = add(
        covariant_hessian(ell, parameter),
        scale(Fraction(-1), projected_lambda_h),
    )
    compact_left = add(evolution_tau, scale(kappa, projected_lambda_h))
    compact_right = add(
        scale(Fraction(3), covariant_hessian(y_direction, parameter)),
        scale(-kappa, defect),
    )

    assert compact_left == compact_right

    direct_energy_rate = dot(h, evolution_tau)
    nonlinear_packet = covariant_hessian(
        nonlinear_value(BASE, parameter), parameter
    )
    scalar_energy_rate = (
        -Fraction(3, 2) * dot(h, matvec(LAMBDA, h))
        + Fraction(3, 2) * dot(h, nonlinear_packet)
        - Fraction(3, 2) * dot(h, commutator(parameter))
        + Fraction(3, 2)
        * dot(stretching_gradient(), lambda_base)
        * dot(stretching_gradient(), h)
        - Fraction(3, 2)
        * dissipation_derivative(lambda_base)
        * dissipation_derivative(h)
    )
    assert direct_energy_rate == scalar_energy_rate

    q_evolution = covariant_q_derivative(velocity_tau)
    g_evolution = add(scale(Fraction(4), evolution_tau), q_evolution)
    assert g_evolution == add(
        scale(Fraction(4), covariant_hessian(velocity_tau, parameter)),
        covariant_q_derivative(velocity_tau),
    )


def test_moving_frame_energy_identity_keeps_rotation_term() -> None:
    frame_y: Vector = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    frame_z: Vector = (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
    frame_y_rate: Vector = (Fraction(0), Fraction(0), Fraction(3), Fraction(0))
    frame_z_rate: Vector = (Fraction(0), Fraction(0), Fraction(-2), Fraction(0))
    gradient: Vector = (Fraction(5), Fraction(-7), Fraction(11), Fraction(0))
    gradient_rate: Vector = (Fraction(13), Fraction(17), Fraction(19), Fraction(0))
    coefficients = (dot(gradient, frame_y), dot(gradient, frame_z))
    orthogonal = add(
        gradient,
        scale(-coefficients[0], frame_y),
        scale(-coefficients[1], frame_z),
    )
    frame_rotation = add(
        scale(coefficients[0], frame_y_rate),
        scale(coefficients[1], frame_z_rate),
    )
    half_norm_derivative = dot(
        orthogonal,
        add(gradient_rate, scale(Fraction(-1), frame_rotation)),
    )
    right_side = dot(orthogonal, gradient_rate) - dot(orthogonal, frame_rotation)

    assert coefficients == (Fraction(5), Fraction(-7))
    assert orthogonal == (Fraction(0), Fraction(0), Fraction(11), Fraction(0))
    assert frame_rotation == (Fraction(0), Fraction(0), Fraction(29), Fraction(0))
    assert half_norm_derivative == right_side == Fraction(-110)
    assert half_norm_derivative != dot(orthogonal, gradient_rate)


def test_translation_quotient_connection_has_the_recorded_sign() -> None:
    vertical: Vector = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    vertical_rate: Vector = (Fraction(0), Fraction(0), Fraction(0), Fraction(1))
    endpoint: Vector = (Fraction(1), Fraction(1), Fraction(0), Fraction(0))
    endpoint_rate: Vector = (Fraction(0), Fraction(0), Fraction(5), Fraction(0))

    def vertical_projection(vector: Vector) -> Vector:
        return scale(dot(vertical, vector), vertical)

    def horizontal_projection(vector: Vector) -> Vector:
        return add(vector, scale(Fraction(-1), vertical_projection(vector)))

    def projector_rate(vector: Vector) -> Vector:
        return add(
            scale(dot(vertical_rate, vector), vertical),
            scale(dot(vertical, vector), vertical_rate),
        )

    direct_horizontal_frame_rate = horizontal_projection(
        add(endpoint_rate, scale(Fraction(-1), projector_rate(endpoint)))
    )
    quotient_connection_formula = add(
        horizontal_projection(endpoint_rate),
        scale(
            Fraction(-1),
            horizontal_projection(projector_rate(vertical_projection(endpoint))),
        ),
    )

    assert vertical_projection(endpoint) == vertical
    assert direct_horizontal_frame_rate == (
        Fraction(0),
        Fraction(0),
        Fraction(5),
        Fraction(-1),
    )
    assert quotient_connection_formula == direct_horizontal_frame_rate


def test_dilation_ledger_keeps_diffusion_and_commutator_at_equal_tau_weight() -> None:
    dilation = Fraction(7)
    dissipation = Fraction(13, 5)
    stretching = Fraction(11, 3)
    laplacian_gradient: Vector = (
        Fraction(0),
        Fraction(2),
        Fraction(-5),
        Fraction(7),
    )
    cubic_commutator: Vector = (
        Fraction(0),
        Fraction(-3),
        Fraction(4),
        Fraction(9),
    )
    scaled_dissipation = dilation**2 * dissipation
    scaled_laplacian_gradient = scale(dilation**2, laplacian_gradient)
    scaled_cubic_commutator = scale(dilation**2, cubic_commutator)

    assert scale(Fraction(1, 1) / scaled_dissipation, scaled_laplacian_gradient) == scale(
        Fraction(1, 1) / dissipation, laplacian_gradient
    )
    assert scale(
        Fraction(1, 1) / (scaled_dissipation * stretching),
        scaled_cubic_commutator,
    ) == scale(Fraction(1, 1) / (dissipation * stretching), cubic_commutator)


def test_exact_first_jet_family_isolates_only_the_stretching_hessian() -> None:
    expected_value = (Fraction(1), Fraction(2), Fraction(0), Fraction(0))
    sample_direction: Vector = (
        Fraction(2),
        Fraction(-3),
        Fraction(5),
        Fraction(7),
    )
    expected_derivative = nonlinear_derivative_at_base(sample_direction)
    velocity_tau = scale(Fraction(3, 2), direction_z())
    expected_frame_y_rate = frame_derivative_y(velocity_tau)
    expected_frame_z_rate = frame_derivative_z(velocity_tau)

    for parameter in (Fraction(-13), Fraction(0), Fraction(7), Fraction(101)):
        assert nonlinear_value(BASE, parameter) == expected_value
        assert nonlinear_derivative_at_base(sample_direction) == expected_derivative
        assert frame_derivative_y(velocity_tau) == expected_frame_y_rate
        assert frame_derivative_z(velocity_tau) == expected_frame_z_rate
        assert commutator(parameter) == (
            Fraction(21, 2),
            Fraction(-24),
            Fraction(6),
            FIXED_RESIDUAL - parameter,
        )
        assert covariant_hessian(velocity_tau, parameter) == (
            Fraction(0),
            Fraction(-21, 4),
            Fraction(-87, 8),
            Fraction(9, 4) * FIXED_RESIDUAL + Fraction(3, 2) * parameter,
        )

    assert dot(gradient_h(), velocity_tau) == Fraction(3, 4)

    frame_rotation = add(
        scale(Fraction(-1), expected_frame_y_rate),
        scale(Fraction(1, 2), expected_frame_z_rate),
    )
    orthogonal_residual: Vector = (
        Fraction(0),
        Fraction(0),
        Fraction(0),
        FIXED_RESIDUAL,
    )
    assert dot(orthogonal_residual, frame_rotation) == 0
    for parameter in (Fraction(-13), Fraction(0), Fraction(7), Fraction(101)):
        half_residual_energy_rate = dot(
            orthogonal_residual,
            covariant_hessian(velocity_tau, parameter),
        )
        assert half_residual_energy_rate == FIXED_RESIDUAL * (
            Fraction(9, 4) * FIXED_RESIDUAL + Fraction(3, 2) * parameter
        )


def test_proof_records_every_domain_connection_scaling_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required = (
        "not claimed on the bare `H1` enstrophy sphere",
        "A_v[xi]=nabla_xi h",
        "K_S=H_S[Lambda v]-Lambda s",
        "nabla_tau h+kappa P_v Lambda h",
        "||Lambda h||_L2^2",
        "(h_perp,(nabla_s L)alpha)_E",
        "R_v(nabla_(V_s)Pi_v)Pi_vF_i",
        "K_S(U_n v)=n^2U_nK_S(v)",
        "same ultraviolet weight",
        "`N_(R,M)(e_0)`, `DN_(R,M)(e_0)`",
        "A_v[V_tau]",
        "algebraic no-go, not a Navier--Stokes counterexample",
        "no such estimate is proved here",
        "Clay Millennium problem",
    )

    for statement in required:
        assert statement in proof
