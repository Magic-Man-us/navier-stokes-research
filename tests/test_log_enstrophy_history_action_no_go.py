from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "log-enstrophy-history-action-no-go.md"
)


def test_log_enstrophy_clock_and_energy_cost_are_exact() -> None:
    enstrophy = Fraction(5)
    production = Fraction(7)
    side_length = Fraction(11)
    viscosity = Fraction(13)
    efficiency = side_length * viscosity * production / enstrophy**2
    sigma_rate = production / enstrophy
    dissipation_per_sigma = 2 * viscosity * enstrophy / sigma_rate

    assert sigma_rate == efficiency * enstrophy / (side_length * viscosity)
    assert dissipation_per_sigma == 2 * side_length * viscosity**2 / efficiency


def test_scalar_history_satisfies_the_energy_cubic_and_mass_exponents() -> None:
    alpha = Fraction(2, 3)
    p = (1 - alpha) / alpha
    enstrophy_tau_exponent = -alpha
    efficiency_tau_exponent = alpha - 1
    saturation_tau_exponent = 2 * alpha - 1
    weighted_efficiency_tau_exponent = efficiency_tau_exponent + enstrophy_tau_exponent
    kinetic_tail_tau_exponent = 1 - alpha

    assert 0 < p < 1
    assert enstrophy_tau_exponent > -1
    assert efficiency_tau_exponent > -1
    assert saturation_tau_exponent > 0
    assert weighted_efficiency_tau_exponent == -1
    assert kinetic_tail_tau_exponent > 0
    assert p - 1 == Fraction(-1, 2)


def test_scalar_coefficients_obey_the_cubic_bound_after_amplitude_choice() -> None:
    alpha = Fraction(2, 3)
    viscosity = Fraction(1)
    cubic_constant = Fraction(1)
    amplitude = Fraction(2)
    initial_tau_factor = Fraction(1)
    maximum_saturation = (
        viscosity**3
        * alpha
        * initial_tau_factor
        / (cubic_constant * amplitude**2)
    )

    assert maximum_saturation == Fraction(1, 6)
    assert maximum_saturation <= 1


def test_scalar_logarithmic_slope_matches_the_ray_material_identity() -> None:
    alpha = Fraction(2, 3)
    amplitude = Fraction(2)
    p = (1 - alpha) / alpha
    production = alpha * amplitude
    q_observable = alpha * (1 - alpha) * amplitude**2
    ray_coordinate = Fraction(2)
    ray_logarithmic_derivative = (
        Fraction(4, 4 * ray_coordinate - 3) - Fraction(4, ray_coordinate)
    )
    ray_coordinate_sigma_derivative = (p - 1) / ray_logarithmic_derivative

    assert q_observable / production**2 == p
    assert ray_logarithmic_derivative * ray_coordinate_sigma_derivative == p - 1


def test_material_projection_can_miss_an_arbitrary_orthogonal_residual() -> None:
    shape_velocity = (Fraction(3), Fraction(4), Fraction(0))
    residual_gradient = (Fraction(1), Fraction(2), Fraction(7))
    observed = sum(
        velocity * gradient
        for velocity, gradient in zip(shape_velocity, residual_gradient, strict=True)
    )
    speed_squared = sum(component**2 for component in shape_velocity)
    residual_squared = sum(component**2 for component in residual_gradient)
    projected = tuple(
        observed * component / speed_squared for component in shape_velocity
    )
    orthogonal_squared = sum(
        (gradient - projection) ** 2
        for gradient, projection in zip(residual_gradient, projected, strict=True)
    )

    assert observed == 11
    assert speed_squared == 25
    assert residual_squared == 54
    assert residual_squared == observed**2 / speed_squared + orthogonal_squared
    assert orthogonal_squared > 0


def test_late_tail_ray_inversion_and_action_cost_separate_exactly() -> None:
    ray_coordinate = Fraction(2)
    ray_factor = (4 * ray_coordinate - 3) / ray_coordinate**4
    ray_derivative_numerator = 12 * (1 - ray_coordinate)
    saturation = Fraction(5, 32)
    shape_maximum = Fraction(1, 2)
    residual_floor = Fraction(7)
    first_sigma_length = Fraction(10)
    second_sigma_length = Fraction(20)
    efficiency_prefactor = Fraction(3)
    efficiency_exponent = Fraction(1, 2)
    side_length = Fraction(1)
    viscosity = Fraction(1)
    total_kinetic_cost = (
        2 * side_length * viscosity**2
        / (efficiency_exponent * efficiency_prefactor)
    )

    assert ray_factor == Fraction(5, 16)
    assert saturation / shape_maximum == ray_factor
    assert ray_derivative_numerator < 0
    assert residual_floor * second_sigma_length > residual_floor * first_sigma_length
    assert total_kinetic_cost == Fraction(4, 3)


def test_disjoint_two_copy_shape_has_a_fixed_sharp_quotient_gap() -> None:
    stretching_factor = Fraction(9)
    quadratic_factor = Fraction(5)
    squared_relative_quotient = stretching_factor**2 / quadratic_factor**3

    assert squared_relative_quotient == Fraction(81, 125)
    assert squared_relative_quotient < 1


def test_proof_records_the_exact_limitation_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "sigma(t)=log(E(t)/E(t_0))",
        "d sigma/dt = R/E = A E/(L nu)",
        "-dK/d sigma = 2nu E^2/R = 2L nu^2/A",
        "partial_sigma log Theta(v)=R_v[v_sigma]",
        "partial_sigma log[A/G(E)] =Q/R^2-E G'(E)/G(E)",
        "integral_0^T A dt = L nu/E(0) < infinity",
        "integral_0^T A E dt = infinity",
        "A=A_0 exp(p sigma)",
        "A/G_log(E)->infinity",
        "r_H(v)=delta",
        "integral_0^infinity r_H(v)||v_sigma||_H d sigma",
        "J(W)=[9/5^(3/2)]J(W_0)",
        "81<125",
        "different initial data, not one history",
        "spacetime modulation statement",
        "uniform overshoot bound",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
