from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "fixed-ray-tangential-obstruction.md"
)

type Quadratic17 = tuple[Fraction, Fraction]


def _quadratic_add(left: Quadratic17, right: Quadratic17) -> Quadratic17:
    return left[0] + right[0], left[1] + right[1]


def _quadratic_multiply(left: Quadratic17, right: Quadratic17) -> Quadratic17:
    return left[0] * right[0] + 17 * left[1] * right[1], (
        left[0] * right[1] + left[1] * right[0]
    )


def _quadratic_scale(value: Quadratic17, scalar: Fraction) -> Quadratic17:
    return scalar * value[0], scalar * value[1]


def _quadratic_inverse(value: Quadratic17) -> Quadratic17:
    denominator = value[0] ** 2 - 17 * value[1] ** 2
    return value[0] / denominator, -value[1] / denominator


def _quadratic_divide(numerator: Quadratic17, denominator: Quadratic17) -> Quadratic17:
    return _quadratic_multiply(numerator, _quadratic_inverse(denominator))


def test_fixed_ray_saturation_optimum_is_exact() -> None:
    enstrophy_quadratic = Fraction(2)
    stretching_cubic = Fraction(3)
    dissipation_quadratic = Fraction(5)
    viscosity = Fraction(7, 11)
    cubic_constant = Fraction(13, 17)
    side_length = Fraction(19, 23)
    amplitude = 4 * viscosity * dissipation_quadratic / (3 * stretching_cubic)
    enstrophy = enstrophy_quadratic * amplitude**2
    production = stretching_cubic * amplitude**3 - viscosity * dissipation_quadratic * amplitude**2
    saturation = viscosity**3 * production / (cubic_constant * enstrophy**3)
    saturation_maximum = (
        27
        * stretching_cubic**4
        / (
            256
            * cubic_constant
            * enstrophy_quadratic**3
            * dissipation_quadratic**3
        )
    )
    efficiency = side_length * viscosity * production / enstrophy**2

    assert 4 * viscosity * dissipation_quadratic == 3 * stretching_cubic * amplitude
    assert stretching_cubic * amplitude**3 == 4 * production
    assert viscosity * dissipation_quadratic * amplitude**2 == 3 * production
    assert enstrophy == (
        16
        * enstrophy_quadratic
        * viscosity**2
        * dissipation_quadratic**2
        / (9 * stretching_cubic**2)
    )
    assert production == (
        16 * viscosity**3 * dissipation_quadratic**3 / (27 * stretching_cubic**2)
    )
    assert saturation == saturation_maximum
    assert efficiency == (
        3
        * side_length
        * stretching_cubic**2
        / (16 * enstrophy_quadratic**2 * dissipation_quadratic)
    )


def test_published_constant_gives_exact_ray_saturation_criterion() -> None:
    published_gamma_without_pi = Fraction(27, 8)
    generic_ray_coefficient = Fraction(256, 27) * published_gamma_without_pi
    palinstrophy_substitution = generic_ray_coefficient * 2**3

    assert generic_ray_coefficient == 32
    assert palinstrophy_substitution == 256


def test_ray_polynomial_and_integer_dilation_laws_are_exact() -> None:
    dilation = Fraction(3)
    viscosity = Fraction(5, 7)
    side_length = Fraction(11, 13)
    enstrophy_quadratic = Fraction(2)
    stretching_cubic = Fraction(7)
    dissipation_quadratic = Fraction(3)
    second_quartic = Fraction(5)
    second_cubic = Fraction(-2)
    second_quadratic = Fraction(11)
    amplitude = 4 * viscosity * dissipation_quadratic / (3 * stretching_cubic)

    enstrophy = enstrophy_quadratic * amplitude**2
    production = stretching_cubic * amplitude**3 - viscosity * dissipation_quadratic * amplitude**2
    second_derivative = (
        second_quartic * amplitude**4
        + viscosity * second_cubic * amplitude**3
        + viscosity**2 * second_quadratic * amplitude**2
    )
    q_value = enstrophy * second_derivative - 2 * production**2

    dilated_enstrophy_quadratic = dilation**2 * enstrophy_quadratic
    dilated_stretching_cubic = dilation**3 * stretching_cubic
    dilated_dissipation_quadratic = dilation**4 * dissipation_quadratic
    dilated_second_quartic = dilation**4 * second_quartic
    dilated_second_cubic = dilation**5 * second_cubic
    dilated_second_quadratic = dilation**6 * second_quadratic
    dilated_amplitude = dilation * amplitude
    dilated_enstrophy = dilated_enstrophy_quadratic * dilated_amplitude**2
    dilated_production = (
        dilated_stretching_cubic * dilated_amplitude**3
        - viscosity * dilated_dissipation_quadratic * dilated_amplitude**2
    )
    dilated_second_derivative = (
        dilated_second_quartic * dilated_amplitude**4
        + viscosity * dilated_second_cubic * dilated_amplitude**3
        + viscosity**2 * dilated_second_quadratic * dilated_amplitude**2
    )
    dilated_q_value = (
        dilated_enstrophy * dilated_second_derivative - 2 * dilated_production**2
    )

    assert dilated_enstrophy == dilation**4 * enstrophy
    assert dilated_production == dilation**6 * production
    assert dilated_second_derivative == dilation**8 * second_derivative
    assert dilated_q_value == dilation**12 * q_value
    assert dilated_q_value / dilated_production**2 == q_value / production**2
    assert (
        side_length * viscosity * dilated_q_value / dilated_enstrophy**3
        == side_length * viscosity * q_value / enstrophy**3
    )


def test_directional_tangent_decomposition_and_constrained_value_are_exact() -> None:
    enstrophy = Fraction(2)
    production = Fraction(3)
    radial_coefficient = production / (2 * enstrophy)
    radial_production_derivative = 6 * production
    tangential_production_derivative = Fraction(-10)
    second_derivative = (
        radial_coefficient * radial_production_derivative
        + tangential_production_derivative
    )
    q_value = enstrophy * second_derivative - 2 * production**2

    assert second_derivative == (
        3 * production**2 / enstrophy + tangential_production_derivative
    )
    assert q_value / production**2 == (
        1 + enstrophy * tangential_production_derivative / production**2
    )

    constrained_second_derivative = (
        radial_coefficient * radial_production_derivative
    )
    constrained_q = enstrophy * constrained_second_derivative - 2 * production**2

    assert constrained_q / production**2 == 1


def test_full_residual_projection_identity_is_exact() -> None:
    material_velocity = (Fraction(3), Fraction(4), Fraction(0))
    residual_gradient = (Fraction(7), Fraction(-4), Fraction(12))
    velocity_norm_squared = sum(component**2 for component in material_velocity)
    residual_norm_squared = sum(component**2 for component in residual_gradient)
    observed_slope = sum(
        gradient * velocity
        for gradient, velocity in zip(residual_gradient, material_velocity, strict=True)
    )
    parallel_coefficient = observed_slope / velocity_norm_squared
    orthogonal_residual = tuple(
        gradient - parallel_coefficient * velocity
        for gradient, velocity in zip(residual_gradient, material_velocity, strict=True)
    )
    orthogonal_norm_squared = sum(component**2 for component in orthogonal_residual)

    assert observed_slope == 5
    assert sum(
        component * velocity
        for component, velocity in zip(orthogonal_residual, material_velocity, strict=True)
    ) == 0
    assert residual_norm_squared == (
        observed_slope**2 / velocity_norm_squared + orthogonal_norm_squared
    )
    assert residual_norm_squared >= observed_slope**2 / velocity_norm_squared


def test_heterochiral_ratio_is_exact_in_quadratic_field() -> None:
    one: Quadratic17 = (Fraction(1), Fraction(0))
    two: Quadratic17 = (Fraction(2), Fraction(0))
    modal_ratio: Quadratic17 = (Fraction(-1, 8), Fraction(1, 8))
    one_plus_modal = _quadratic_add(one, modal_ratio)
    two_plus_modal = _quadratic_add(two, modal_ratio)
    one_plus_twice_modal = _quadratic_add(
        one,
        _quadratic_scale(modal_ratio, Fraction(2)),
    )
    one_plus_four_times_modal = _quadratic_add(
        one,
        _quadratic_scale(modal_ratio, Fraction(4)),
    )
    enstrophy_quadratic = _quadratic_divide(
        _quadratic_scale(one_plus_modal, Fraction(2)),
        two_plus_modal,
    )
    dissipation_quadratic = _quadratic_divide(
        _quadratic_scale(one_plus_twice_modal, Fraction(4)),
        two_plus_modal,
    )
    second_quadratic = _quadratic_divide(
        _quadratic_scale(one_plus_four_times_modal, Fraction(8)),
        two_plus_modal,
    )
    quartic_over_stretching_squared = _quadratic_divide(
        _quadratic_scale(
            _quadratic_multiply(one_plus_modal, two_plus_modal),
            Fraction(2),
        ),
        modal_ratio,
    )
    ratio = _quadratic_scale(
        _quadratic_multiply(enstrophy_quadratic, quartic_over_stretching_squared),
        Fraction(16),
    )
    ratio = _quadratic_add(
        ratio,
        _quadratic_scale(
            _quadratic_divide(enstrophy_quadratic, dissipation_quadratic),
            Fraction(-120),
        ),
    )
    ratio = _quadratic_add(
        ratio,
        _quadratic_scale(
            _quadratic_divide(
                _quadratic_multiply(enstrophy_quadratic, second_quadratic),
                _quadratic_multiply(dissipation_quadratic, dissipation_quadratic),
            ),
            Fraction(9),
        ),
    )
    ratio = _quadratic_add(ratio, (Fraction(-2), Fraction(0)))

    assert ratio == (Fraction(138), Fraction(34))
    assert ratio[1] ** 2 * 17 > (Fraction(278) - ratio[0]) ** 2


def test_logarithmic_slope_and_general_barrier_derivative_are_exact() -> None:
    enstrophy = Fraction(5)
    production = Fraction(7)
    second_derivative = Fraction(11)
    side_length = Fraction(13)
    viscosity = Fraction(17)
    barrier_derivative = Fraction(19)
    q_value = enstrophy * second_derivative - 2 * production**2
    efficiency = side_length * viscosity * production / enstrophy**2
    efficiency_derivative = side_length * viscosity * q_value / enstrophy**3
    logarithmic_enstrophy_rate = production / enstrophy

    assert q_value / production**2 == (
        (efficiency_derivative / efficiency) / logarithmic_enstrophy_rate
    )
    assert efficiency * q_value / production**2 == (
        efficiency_derivative / logarithmic_enstrophy_rate
    )
    assert efficiency_derivative - barrier_derivative * production == (
        logarithmic_enstrophy_rate
        * (efficiency * q_value / production**2 - enstrophy * barrier_derivative)
    )


def test_scalar_countermodel_has_subunit_slope_and_decreasing_saturation() -> None:
    alpha = Fraction(3, 4)
    amplitude = Fraction(2)
    viscosity = Fraction(1)
    side_length = Fraction(3)
    cubic_constant = Fraction(1)
    roots = (Fraction(2), Fraction(1), Fraction(1, 2))
    enstrophies: list[Fraction] = []
    efficiencies: list[Fraction] = []
    saturations: list[Fraction] = []

    for root in roots:
        enstrophy = amplitude / root**3
        production = alpha * amplitude / root**7
        second_derivative = alpha * (alpha + 1) * amplitude / root**11
        q_value = enstrophy * second_derivative - 2 * production**2
        efficiency = side_length * viscosity * production / enstrophy**2
        saturation = viscosity**3 * production / (cubic_constant * enstrophy**3)

        assert q_value / production**2 == (1 - alpha) / alpha == Fraction(1, 3)
        enstrophies.append(enstrophy)
        efficiencies.append(efficiency)
        saturations.append(saturation)

    assert enstrophies[1] / enstrophies[0] == 8
    assert enstrophies[2] / enstrophies[1] == 8
    assert efficiencies[1] / efficiencies[0] == 2
    assert efficiencies[2] / efficiencies[1] == 2
    assert saturations[1] / saturations[0] == Fraction(1, 4)
    assert saturations[2] / saturations[1] == Fraction(1, 4)


def test_second_material_derivative_target_is_exact_at_stationarity() -> None:
    enstrophy = Fraction(2)
    production = Fraction(3)
    second_derivative = Fraction(27, 2)
    third_derivative = Fraction(50)
    q_value = enstrophy * second_derivative - 2 * production**2
    q_derivative = enstrophy * third_derivative - 3 * production * second_derivative
    ratio_derivative = (
        q_derivative / production**2
        - 2 * q_value * second_derivative / production**3
    )
    material_curvature = production * ratio_derivative / enstrophy

    assert q_value == production**2
    assert second_derivative / production - 3 * production / enstrophy == 0
    assert material_curvature == (
        third_derivative / production - 5 * second_derivative / enstrophy
    )


def test_proof_records_required_identities_and_truth_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "c_theta = 4 nu D/(3S)",
        "theta_max(v) = 27 S^4/(256 gamma e^3 D^3)",
        "E''(c v) = q4 c^4 + nu q3 c^3 + nu^2 q2 c^2",
        "F_T = F - [R/(2E)]u",
        "DE(u)[F_T] = 0",
        "E'' = 3R^2/E + DR(u)[F_T]",
        "Q/R^2 = 1 + E DR(u)[F_T]/R^2",
        "DR(u)[h] = 0",
        "DE(u)[h] = 0",
        "radial identities alone",
        "138 + 34 sqrt(17) > 278",
        "Q/R^2 = d log A/d log E",
        "A Q/R^2 = d A/d log E",
        "A Q/R^2 <= E G'(E)",
        "Q/R^2 = 1",
        "v_dot = F_T/s",
        "D log Theta(v)[v_dot] = (R/E)[Q/R^2-1]",
        "r(v) >= |rho|/||v_dot||_E",
        "additional alignment estimate",
        "d^2 log theta/dt^2",
        "E'''",
        "does not prove an unconditional continuation theorem",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "(g,h)_E" not in proof
    assert "g_T" not in proof
    assert "gradient" not in proof
