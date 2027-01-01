from __future__ import annotations

from fractions import Fraction
from math import comb
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "material-jet-observability-no-go.md"
)


def test_material_jet_hierarchy_has_exact_pascal_coefficients() -> None:
    expected = {
        1: (1,),
        2: (1, 1),
        3: (1, 2, 1),
        4: (1, 3, 3, 1),
        5: (1, 4, 6, 4, 1),
        6: (1, 5, 10, 10, 5, 1),
    }

    for order, coefficients in expected.items():
        assert tuple(comb(order - 1, index) for index in range(order)) == coefficients


def test_corrected_measurements_observe_a_framed_residual() -> None:
    material_vectors = (
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(2)),
    )
    residual = (Fraction(3), Fraction(5))
    corrected = tuple(
        sum(
            residual_entry * vector_entry
            for residual_entry, vector_entry in zip(residual, vector, strict=True)
        )
        for vector in material_vectors
    )
    residual_squared = sum(entry**2 for entry in residual)
    corrected_squared = sum(entry**2 for entry in corrected)
    frame_lower_bound = Fraction(1)

    assert corrected == (Fraction(3), Fraction(10))
    assert corrected_squared >= frame_lower_bound * residual_squared


def test_raw_jet_bound_follows_only_after_correction_control() -> None:
    frame_lower_bound = Fraction(4)
    eta = Fraction(1, 4)
    correction_remainder = Fraction(3)
    raw_jet_norm = Fraction(9)
    frame_scale = Fraction(2)
    residual_upper = (raw_jet_norm + correction_remainder) / (
        (1 - eta) * frame_scale
    )

    assert frame_scale**2 == frame_lower_bound
    assert residual_upper == Fraction(8)


def test_framed_sphere_curve_has_exact_hessian_residual_cancellation() -> None:
    b = Fraction(3, 2)
    delta = Fraction(5)
    base_point = (Fraction(1), Fraction(0), Fraction(0))
    first_material_vector = (Fraction(0), Fraction(1), Fraction(0))
    ordinary_second_derivative = (Fraction(-1), Fraction(0), 2 * b)
    radial_coefficient = sum(
        base_entry * derivative_entry
        for base_entry, derivative_entry in zip(
            base_point, ordinary_second_derivative, strict=True
        )
    )
    second_material_vector = tuple(
        derivative_entry - radial_coefficient * base_entry
        for derivative_entry, base_entry in zip(
            ordinary_second_derivative, base_point, strict=True
        )
    )
    residual_gradient = (Fraction(0), Fraction(0), delta)
    hessian_on_velocity = -2 * b * delta
    residual_on_acceleration = sum(
        residual_entry * acceleration_entry
        for residual_entry, acceleration_entry in zip(
            residual_gradient, second_material_vector, strict=True
        )
    )
    frame_lower_bound = min(Fraction(1), 4 * b**2)

    assert first_material_vector == (Fraction(0), Fraction(1), Fraction(0))
    assert ordinary_second_derivative == (Fraction(-1), Fraction(0), Fraction(3))
    assert radial_coefficient == -1
    assert second_material_vector == (Fraction(0), Fraction(0), Fraction(3))
    assert frame_lower_bound == 1
    assert residual_on_acceleration == 2 * b * delta
    assert hessian_on_velocity + residual_on_acceleration == 0
    assert sum(entry**2 for entry in residual_gradient) == delta**2 > 0


def test_countermodel_hessian_is_reconstructed_from_the_function() -> None:
    b = Fraction(3, 2)
    delta = Fraction(5)
    step = Fraction(2, 7)

    def countermodel_value(z_1: Fraction, z_2: Fraction, z_3: Fraction) -> Fraction:
        return delta * (z_3 - b * z_2**2 / z_1)

    base_value = countermodel_value(Fraction(1), Fraction(0), Fraction(0))
    positive_value = countermodel_value(Fraction(1), step, Fraction(0))
    negative_value = countermodel_value(Fraction(1), -step, Fraction(0))
    reconstructed_hessian = (
        positive_value + negative_value - 2 * base_value
    ) / step**2

    assert reconstructed_hessian == -2 * b * delta


def test_conic_extension_exponent_is_amplitude_invariant() -> None:
    b = Fraction(3, 2)
    delta = Fraction(5)
    direction = (Fraction(2), Fraction(3), Fraction(7))
    amplitude = Fraction(11, 5)
    direction_norm_symbol = Fraction(13, 4)

    def conic_exponent(
        point: tuple[Fraction, Fraction, Fraction],
        norm_symbol: Fraction,
    ) -> Fraction:
        z_1, z_2, z_3 = point
        return delta * (z_3 - b * z_2**2 / z_1) / norm_symbol

    scaled_direction = (
        amplitude * direction[0],
        amplitude * direction[1],
        amplitude * direction[2],
    )
    exponent = conic_exponent(direction, direction_norm_symbol)
    scaled_exponent = conic_exponent(
        scaled_direction,
        amplitude * direction_norm_symbol,
    )

    assert exponent == scaled_exponent


def test_countermodel_function_vanishes_identically_on_the_normalized_curve() -> None:
    sigma = Fraction(2, 5)
    b = Fraction(3, 2)
    norm_symbol = Fraction(17, 7)
    first_coordinate = 1 / norm_symbol
    second_coordinate = sigma / norm_symbol
    third_coordinate = b * sigma**2 / norm_symbol
    countermodel_value = third_coordinate - b * second_coordinate**2 / first_coordinate

    assert countermodel_value == 0


def test_proof_records_the_hierarchy_observability_and_no_go_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "V_1=v_sigma",
        "V_(j+1)=nabla_sigma V_j",
        "mathcal R_(k+1)=nabla_sigma mathcal R_k",
        "sum_(k=0)^(n-1) binom(n-1,k) mathcal R_k[V_(n-k)]",
        "f''' =mathcal R_0[V_3]+2mathcal R_1[V_2]+mathcal R_2[V_1]",
        "Y_j",
        "=mathcal R_0[V_j]",
        "for every w in X",
        "Condition (12) is the missing covector-jet control",
        "any `C^m` scalar functional",
        "not continuous, let alone `C^m`, on the bare `H1`-type enstrophy sphere",
        "extend continuously to the enstrophy dual",
        "v(sigma)=w(sigma)/|w(sigma)|",
        "V_1=e_2",
        "V_2=2b e_3",
        "f(v(sigma))=0",
        "||df||=delta>0",
        "H_f[V_1,V_1]=-2b delta",
        "df[V_2]=2b delta",
        "all scalar time derivatives are known",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
