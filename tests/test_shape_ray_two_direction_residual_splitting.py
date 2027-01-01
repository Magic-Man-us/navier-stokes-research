from __future__ import annotations

from fractions import Fraction
from pathlib import Path

Vector3 = tuple[Fraction, Fraction, Fraction]
Vector4 = tuple[Fraction, Fraction, Fraction, Fraction]
Matrix2 = tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]
Matrix4 = tuple[Vector4, Vector4, Vector4, Vector4]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "shape-ray-two-direction-residual-splitting.md"
)


def dot3(left: Vector3, right: Vector3) -> Fraction:
    return sum((a * b for a, b in zip(left, right, strict=True)), start=Fraction(0))


def dot4(left: Vector4, right: Vector4) -> Fraction:
    return sum((a * b for a, b in zip(left, right, strict=True)), start=Fraction(0))


def matvec(matrix: Matrix4, vector: Vector4) -> Vector4:
    return (
        dot4(matrix[0], vector),
        dot4(matrix[1], vector),
        dot4(matrix[2], vector),
        dot4(matrix[3], vector),
    )


def add_scaled(point: Vector4, direction: Vector4, scale: Fraction) -> Vector4:
    return (
        point[0] + scale * direction[0],
        point[1] + scale * direction[1],
        point[2] + scale * direction[2],
        point[3] + scale * direction[3],
    )


def linear_combination3(
    left_scale: Fraction,
    left: Vector3,
    right_scale: Fraction,
    right: Vector3,
) -> Vector3:
    return (
        left_scale * left[0] + right_scale * right[0],
        left_scale * left[1] + right_scale * right[1],
        left_scale * left[2] + right_scale * right[2],
    )


def linear_combination4(
    left_scale: Fraction,
    left: Vector4,
    right_scale: Fraction,
    right: Vector4,
) -> Vector4:
    return (
        left_scale * left[0] + right_scale * right[0],
        left_scale * left[1] + right_scale * right[1],
        left_scale * left[2] + right_scale * right[2],
        left_scale * left[3] + right_scale * right[3],
    )


def matmul2(left: Matrix2, right: Matrix2) -> Matrix2:
    return (
        (
            left[0][0] * right[0][0] + left[0][1] * right[1][0],
            left[0][0] * right[0][1] + left[0][1] * right[1][1],
        ),
        (
            left[1][0] * right[0][0] + left[1][1] * right[1][0],
            left[1][0] * right[0][1] + left[1][1] * right[1][1],
        ),
    )


def nonlinear_value(point: Vector4, parameter: Fraction) -> Vector4:
    x_0, x_1, x_2, x_3 = point
    return (
        x_0**2 + x_0 * x_1 - Fraction(3, 2) * x_0 * x_2 + parameter * x_0 * x_3,
        2 * x_0**2,
        Fraction(0),
        Fraction(0),
    )


def stretching(point: Vector4, parameter: Fraction) -> Fraction:
    return dot4(point, nonlinear_value(point, parameter))


def dissipation(point: Vector4, operator: Matrix4) -> Fraction:
    return dot4(point, matvec(operator, point))


def centered_derivative(
    functional_value_at_positive_step: Fraction,
    functional_value_at_negative_step: Fraction,
    step: Fraction,
) -> Fraction:
    return (
        functional_value_at_positive_step - functional_value_at_negative_step
    ) / (2 * step)


def test_positive_determinant_gram_reconstructs_projection_and_exact_norm_split() -> None:
    direction_y: Vector3 = (Fraction(1), Fraction(1), Fraction(0))
    direction_z: Vector3 = (Fraction(0), Fraction(1), Fraction(1))
    gradient_h: Vector3 = (Fraction(2), Fraction(-1), Fraction(5))
    known_gradient = linear_combination3(Fraction(4), direction_y, Fraction(-2), direction_z)
    gradient_f = linear_combination3(Fraction(4), gradient_h, Fraction(1), known_gradient)

    a = dot3(direction_y, direction_y)
    b = dot3(direction_y, direction_z)
    c = dot3(direction_z, direction_z)
    determinant = a * c - b**2
    observation_b = dot3(gradient_h, direction_y)
    observation_c = dot3(gradient_h, direction_z)
    coefficient_y = (c * observation_b - b * observation_c) / determinant
    coefficient_z = (a * observation_c - b * observation_b) / determinant
    projected_h = linear_combination3(
        coefficient_y,
        direction_y,
        coefficient_z,
        direction_z,
    )
    orthogonal_h = linear_combination3(
        Fraction(1),
        gradient_h,
        Fraction(-1),
        projected_h,
    )

    residual_measurements = (
        4 * observation_b + 4 * a - 2 * b,
        4 * observation_c + 4 * b - 2 * c,
    )
    observed_residual_squared = (
        c * residual_measurements[0] ** 2
        - 2 * b * residual_measurements[0] * residual_measurements[1]
        + a * residual_measurements[1] ** 2
    ) / determinant
    full_residual_squared = dot3(gradient_f, gradient_f)

    assert (a, b, c, determinant) == tuple(map(Fraction, (2, 1, 2, 3)))
    assert (observation_b, observation_c) == (Fraction(1), Fraction(4))
    assert (coefficient_y, coefficient_z) == (Fraction(-2, 3), Fraction(7, 3))
    assert dot3(orthogonal_h, direction_y) == 0
    assert dot3(orthogonal_h, direction_z) == 0
    assert residual_measurements == (Fraction(10), Fraction(16))
    assert full_residual_squared == observed_residual_squared + 16 * dot3(
        orthogonal_h, orthogonal_h
    )
    assert full_residual_squared > observed_residual_squared


def test_moore_penrose_formula_handles_dependent_directions_exactly() -> None:
    direction_y: Vector3 = (Fraction(1), Fraction(0), Fraction(0))
    direction_z: Vector3 = (Fraction(2), Fraction(0), Fraction(0))
    gradient_h: Vector3 = (Fraction(3), Fraction(4), Fraction(5))
    gram: Matrix2 = (
        (Fraction(1), Fraction(2)),
        (Fraction(2), Fraction(4)),
    )
    gram_pseudoinverse: Matrix2 = (
        (Fraction(1, 25), Fraction(2, 25)),
        (Fraction(2, 25), Fraction(4, 25)),
    )
    observations = (
        dot3(gradient_h, direction_y),
        dot3(gradient_h, direction_z),
    )
    coefficients = (
        gram_pseudoinverse[0][0] * observations[0]
        + gram_pseudoinverse[0][1] * observations[1],
        gram_pseudoinverse[1][0] * observations[0]
        + gram_pseudoinverse[1][1] * observations[1],
    )
    projected_h = linear_combination3(
        coefficients[0],
        direction_y,
        coefficients[1],
        direction_z,
    )
    known_gradient = linear_combination3(Fraction(4), direction_y, Fraction(-2), direction_z)
    gradient_f = linear_combination3(Fraction(4), gradient_h, Fraction(1), known_gradient)
    residual_measurements = (
        dot3(gradient_f, direction_y),
        dot3(gradient_f, direction_z),
    )
    observed_residual_squared = sum(
        residual_measurements[row]
        * gram_pseudoinverse[row][column]
        * residual_measurements[column]
        for row in range(2)
        for column in range(2)
    )
    orthogonal_h = linear_combination3(
        Fraction(1),
        gradient_h,
        Fraction(-1),
        projected_h,
    )

    assert observations == (Fraction(3), Fraction(6))
    assert matmul2(matmul2(gram, gram_pseudoinverse), gram) == gram
    assert matmul2(matmul2(gram_pseudoinverse, gram), gram_pseudoinverse) == (
        gram_pseudoinverse
    )
    assert coefficients == (Fraction(3, 5), Fraction(6, 5))
    assert projected_h == (Fraction(3), Fraction(0), Fraction(0))
    assert known_gradient == (Fraction(0), Fraction(0), Fraction(0))
    assert residual_measurements == (Fraction(12), Fraction(24))
    assert dot3(gradient_f, gradient_f) == (
        observed_residual_squared + 16 * dot3(orthogonal_h, orthogonal_h)
    )


def test_algebraic_sphere_model_reconstructs_every_gradient_and_residual_claim() -> None:
    operator: Matrix4 = (
        (Fraction(1), Fraction(2), Fraction(-1), Fraction(0)),
        (Fraction(2), Fraction(8), Fraction(0), Fraction(0)),
        (Fraction(-1), Fraction(0), Fraction(4), Fraction(0)),
        (Fraction(0), Fraction(0), Fraction(0), Fraction(1)),
    )
    base: Vector4 = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    tangent_basis: tuple[Vector4, Vector4, Vector4] = (
        (Fraction(0), Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(0), Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(0), Fraction(0), Fraction(1)),
    )
    parameter = Fraction(7)
    step = Fraction(2, 9)

    minor_1 = operator[0][0]
    minor_2 = operator[0][0] * operator[1][1] - operator[0][1] * operator[1][0]
    minor_3 = (
        operator[0][0]
        * (operator[1][1] * operator[2][2] - operator[1][2] * operator[2][1])
        - operator[0][1]
        * (operator[1][0] * operator[2][2] - operator[1][2] * operator[2][0])
        + operator[0][2]
        * (operator[1][0] * operator[2][1] - operator[1][1] * operator[2][0])
    )
    minor_4 = minor_3 * operator[3][3]
    leading_principal_minors = (minor_1, minor_2, minor_3, minor_4)
    assert leading_principal_minors == tuple(map(Fraction, (1, 4, 8, 8)))

    sample: Vector4 = (Fraction(3), Fraction(-2), Fraction(5), Fraction(7))
    completed_square = (
        8 * (sample[1] + sample[0] / 4) ** 2
        + 4 * (sample[2] - sample[0] / 4) ** 2
        + sample[0] ** 2 / 4
        + sample[3] ** 2
    )
    assert dissipation(sample, operator) == completed_square > 0

    nonlinear_at_base = nonlinear_value(base, parameter)
    lambda_at_base = matvec(operator, base)
    assert nonlinear_at_base == tuple(map(Fraction, (1, 2, 0, 0)))
    assert lambda_at_base == tuple(map(Fraction, (1, 2, -1, 0)))
    assert stretching(base, parameter) == dissipation(base, operator) == 1

    direction_y = linear_combination4(
        Fraction(1, 2),
        nonlinear_at_base,
        Fraction(-1, 2),
        base,
    )
    direction_z = linear_combination4(
        Fraction(1),
        nonlinear_at_base,
        Fraction(-1),
        lambda_at_base,
    )
    assert direction_y == tangent_basis[0]
    assert direction_z == tangent_basis[1]

    stretching_gradient: Vector3 = (
        centered_derivative(
            stretching(add_scaled(base, tangent_basis[0], step), parameter),
            stretching(add_scaled(base, tangent_basis[0], -step), parameter),
            step,
        ),
        centered_derivative(
            stretching(add_scaled(base, tangent_basis[1], step), parameter),
            stretching(add_scaled(base, tangent_basis[1], -step), parameter),
            step,
        ),
        centered_derivative(
            stretching(add_scaled(base, tangent_basis[2], step), parameter),
            stretching(add_scaled(base, tangent_basis[2], -step), parameter),
            step,
        ),
    )
    dissipation_gradient: Vector3 = (
        centered_derivative(
            dissipation(add_scaled(base, tangent_basis[0], step), operator),
            dissipation(add_scaled(base, tangent_basis[0], -step), operator),
            step,
        ),
        centered_derivative(
            dissipation(add_scaled(base, tangent_basis[1], step), operator),
            dissipation(add_scaled(base, tangent_basis[1], -step), operator),
            step,
        ),
        centered_derivative(
            dissipation(add_scaled(base, tangent_basis[2], step), operator),
            dissipation(add_scaled(base, tangent_basis[2], -step), operator),
            step,
        ),
    )
    gradient_h = linear_combination3(
        Fraction(1),
        stretching_gradient,
        Fraction(-1),
        dissipation_gradient,
    )
    known_gradient: Vector3 = (
        4 * direction_y[1] - 2 * direction_z[1],
        4 * direction_y[2] - 2 * direction_z[2],
        4 * direction_y[3] - 2 * direction_z[3],
    )
    gradient_f = linear_combination3(Fraction(4), gradient_h, Fraction(1), known_gradient)

    assert stretching_gradient == (Fraction(3), Fraction(-3, 2), parameter)
    assert dissipation_gradient == (Fraction(4), Fraction(-2), Fraction(0))
    assert known_gradient == dissipation_gradient
    assert gradient_h == (Fraction(-1), Fraction(1, 2), parameter)
    assert dot3(gradient_h, (Fraction(1), Fraction(0), Fraction(0))) == -1
    assert dot3(gradient_h, (Fraction(0), Fraction(1), Fraction(0))) == Fraction(1, 2)
    assert gradient_f == (Fraction(0), Fraction(0), 4 * parameter)
    assert dot3(gradient_f, (Fraction(1), Fraction(0), Fraction(0))) == 0
    assert dot3(gradient_f, (Fraction(0), Fraction(1), Fraction(0))) == 0
    assert dot3(gradient_f, gradient_f) == 16 * parameter**2


def test_invisible_residual_is_unbounded_with_fixed_observations_and_gram() -> None:
    for parameter in (Fraction(1), Fraction(7), Fraction(101)):
        gradient_h: Vector3 = (Fraction(-1), Fraction(1, 2), parameter)
        known_gradient: Vector3 = (Fraction(4), Fraction(-2), Fraction(0))
        gradient_f = linear_combination3(
            Fraction(4),
            gradient_h,
            Fraction(1),
            known_gradient,
        )

        assert (gradient_h[0], gradient_h[1]) == (Fraction(-1), Fraction(1, 2))
        assert gradient_f == (Fraction(0), Fraction(0), 4 * parameter)


def test_proof_records_domain_pseudoinverse_and_non_pde_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required = (
        "grad_E^T log D=4Y-2Z",
        "grad_E^T f=4 grad_E^T H+4Y-2Z",
        "P_W h=L G^dagger p",
        "P_W g=L G^dagger m",
        "||g||_E^2=m^T G^dagger m+16||P_(W perp)h||_E^2",
        "P_W h=[(cB-bC)/Delta]Y+[(aC-bB)/Delta]Z",
        "no upper bound for the full residual",
        "not continuous on the bare `H1`-type enstrophy sphere",
        "Lambda = [[ 1, 2,-1,0]",
        "x^T Lambda x",
        "G=I_2",
        "g=grad^T f=4M e_3",
        "not an incompressible Navier--Stokes nonlinearity",
        "does not define a Navier--Stokes trajectory",
    )

    for statement in required:
        assert statement in proof
