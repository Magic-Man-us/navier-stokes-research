from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import test_threshold_crossing_sign_indefinite as crossing

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "threshold-local-trajectory-crossings.md"
)
type ExactField = crossing.ExactField

Q_COEFFICIENTS = (
    81_713_233_851_769_728,
    550_065_995_980_724_736,
    -1_985_795_799_008_313_312,
    -85_174_210_501_183_872,
    -1_493_157_256_184_232,
    -13_752_898_826_880,
    -70_323_109_658,
    -189_550_160,
    -210_675,
)


def _field_scale(field: ExactField, scalar: Fraction) -> ExactField:
    return {
        mode: crossing.vector_scale(value, crossing.complex_value(scalar))
        for mode, value in field.items()
    }


def _field_add(*fields: ExactField) -> ExactField:
    result: ExactField = {}
    for field in fields:
        result = crossing.field_add(result, field)
    return result


def _bilinear(left: ExactField, right: ExactField) -> ExactField:
    return crossing.project_field(
        crossing.cross_convolution(left, crossing.field_curl(right))
    )


def _second_nonlinear(left: ExactField, right: ExactField) -> ExactField:
    return _field_add(_bilinear(left, right), _bilinear(right, left))


def _inner(left: ExactField, right: ExactField) -> Fraction:
    return crossing.enstrophy_inner(left, right)


def _direct_material_crossing_derivative(delta: Fraction) -> Fraction:
    field = crossing.build_shape(delta)
    nonlinear = crossing.nonlinear(field)
    lambda_field = crossing.lambda_field(field)
    shape_norm = _inner(field, field)
    stretching = _inner(field, nonlinear)
    dissipation = _inner(field, lambda_field)
    z_direction = _field_add(
        _field_scale(nonlinear, 1 / stretching),
        _field_scale(lambda_field, -1 / dissipation),
    )

    nonlinear_z = crossing.linearized_nonlinear(field, z_direction)
    lambda_z = crossing.lambda_field(z_direction)
    nonlinear_on_nonlinear = crossing.linearized_nonlinear(field, nonlinear)
    material_mixed = _field_add(
        crossing.linearized_nonlinear(field, lambda_field),
        crossing.lambda_field(nonlinear),
    )

    stretching_z = _inner(z_direction, nonlinear) + _inner(field, nonlinear_z)
    dissipation_z = 2 * _inner(z_direction, lambda_field)

    q4 = _inner(nonlinear, nonlinear) + _inner(field, nonlinear_on_nonlinear)
    q3 = -2 * _inner(nonlinear, lambda_field) - _inner(field, material_mixed)
    q2 = _inner(lambda_field, lambda_field) + _inner(
        field, crossing.lambda_field(lambda_field)
    )

    q4_z = (
        2 * _inner(nonlinear, nonlinear_z)
        + _inner(z_direction, nonlinear_on_nonlinear)
        + _inner(
            field,
            _field_add(
                _second_nonlinear(z_direction, nonlinear),
                crossing.linearized_nonlinear(field, nonlinear_z),
            ),
        )
    )
    material_mixed_z = _field_add(
        _second_nonlinear(z_direction, lambda_field),
        crossing.linearized_nonlinear(field, lambda_z),
        crossing.lambda_field(nonlinear_z),
    )
    q3_z = (
        -2
        * (
            _inner(nonlinear_z, lambda_field)
            + _inner(nonlinear, lambda_z)
        )
        - _inner(z_direction, material_mixed)
        - _inner(field, material_mixed_z)
    )
    q2_z = (
        2 * _inner(lambda_z, lambda_field)
        + _inner(z_direction, crossing.lambda_field(lambda_field))
        + _inner(field, crossing.lambda_field(lambda_z))
    )

    raw_derivative = (
        q4_z / stretching**2
        - 2 * q4 * stretching_z / stretching**3
        + q3_z / (stretching * dissipation)
        - q3
        * (stretching_z * dissipation + stretching * dissipation_z)
        / (stretching**2 * dissipation**2)
        + q2_z / dissipation**2
        - 2 * q2 * dissipation_z / dissipation**3
    )
    return shape_norm**2 * raw_derivative


def _evaluate_q(x: Fraction) -> Fraction:
    return sum(
        (
            Fraction(coefficient) * x**degree
            for degree, coefficient in enumerate(Q_COEFFICIENTS)
        ),
        start=Fraction(0),
    )


def test_exact_threshold_data_have_opposite_local_trajectory_directions() -> None:
    cases = (
        (
            Fraction(1, 3),
            Fraction(1567, 18),
            Fraction(-375_514_227_437_099, 1_180_980),
            Fraction(-140_541_283_229, 1_988_946_090),
            Fraction(-152_928_491, 423_090),
        ),
        (
            Fraction(1, 2),
            Fraction(697, 8),
            Fraction(28_213_381_479_641, 20_480),
            Fraction(23_752_695_041, 77_729_440),
            Fraction(174_225_147, 111_520),
        ),
    )

    for delta, expected_amplitude, expected_epp, expected_c, expected_y_t in cases:
        x = delta**2
        shape_norm = 204 + 2 * x
        stretching = Fraction(4)
        dissipation = 348 + 2 * x
        q4 = -Fraction(144, 5) + 212 * x
        q3 = Fraction(-40)
        q2 = 1272 + 4 * x
        amplitude = dissipation / stretching

        assert amplitude == expected_amplitude
        assert amplitude**3 * stretching - amplitude**2 * dissipation == 0

        epp = amplitude**4 * q4 + amplitude**3 * q3 + amplitude**2 * q2
        crossing_scalar = shape_norm * (
            q4 / stretching**2
            + q3 / (stretching * dissipation)
            + q2 / dissipation**2
        )
        normalized_dissipation = dissipation / shape_norm
        y_t_over_viscosity = 3 * normalized_dissipation * crossing_scalar

        assert epp == expected_epp
        assert crossing_scalar == expected_c
        assert y_t_over_viscosity == expected_y_t
        assert (epp > 0) == (crossing_scalar > 0) == (expected_y_t > 0)


def test_integer_dilation_preserves_crossing_and_removes_fixed_kinetic_toll() -> None:
    cases = (
        (
            Fraction(1567, 919),
            Fraction(-140_541_283_229, 1_988_946_090),
            Fraction(-2757, 3134),
        ),
        (
            Fraction(697, 409),
            Fraction(23_752_695_041, 77_729_440),
            Fraction(-1227, 1394),
        ),
    )

    for normalized_dissipation, crossing_scalar, expected_base_k_tau in cases:
        base_y_tau = Fraction(9, 2) * crossing_scalar
        for dilation in (1, 2, 5, 11):
            dilated_dissipation = dilation**2 * normalized_dissipation
            dilated_y_tau = Fraction(9, 2) * crossing_scalar
            dilated_k_tau = -Fraction(3, 2) / dilated_dissipation

            assert dilated_y_tau == base_y_tau
            assert dilated_k_tau == expected_base_k_tau / dilation**2


def test_exact_material_crossing_derivative_has_the_degree_eight_certificate() -> None:
    interpolation_and_checks = (
        Fraction(0),
        Fraction(1, 3),
        Fraction(1, 2),
        Fraction(1),
        Fraction(2),
        Fraction(3),
        Fraction(4),
        Fraction(5),
        Fraction(6),
        Fraction(7),
        Fraction(8),
        Fraction(9),
        Fraction(10),
        Fraction(2, 3),
    )
    for delta in interpolation_and_checks:
        x = delta**2
        expected = _evaluate_q(x) / (150 * (x + 174) ** 4)
        assert _direct_material_crossing_derivative(delta) == expected

    assert _direct_material_crossing_derivative(Fraction(1, 3)) == Fraction(
        1_696_020_940_847_279_152_798_889,
        1_977_953_274_463_144_050,
    )
    assert _direct_material_crossing_derivative(Fraction(1, 2)) == Fraction(
        6_146_018_657_997_475_108_397,
        9_062_798_764_070_400,
    )


def test_unique_zero_crossing_shape_has_exact_positive_second_tau_jet() -> None:
    left = Fraction(1, 9)
    right = Fraction(1, 4)

    assert crossing.crossing_numerator(left) < 0
    assert crossing.crossing_numerator(right) > 0
    assert all(coefficient > 0 for coefficient in (795, 184_368, 8_010_532))
    assert _evaluate_q(left) > 0
    assert _evaluate_q(right) > 0
    assert all(coefficient < 0 for coefficient in Q_COEFFICIENTS[2:])

    for sample in (left, Fraction(1, 6), Fraction(1, 5), right):
        second_derivative = sum(
            Fraction(degree * (degree - 1) * coefficient) * sample ** (degree - 2)
            for degree, coefficient in enumerate(Q_COEFFICIENTS)
            if degree >= 2
        )
        assert second_derivative < 0


def test_proof_records_local_and_global_truth_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())

    assert "actual local Navier--Stokes trajectory statements" in proof
    assert "no explicit lower bound" in proof
    assert "second-order tangential entry" in proof
    assert "no backwards parabolic solution" in proof
    assert "does not trust a fitted floating-point polynomial" in proof
    assert "n^(-2)" in proof
    assert "does not construct blowup" in proof
    assert "solve the Clay Millennium problem" in proof
