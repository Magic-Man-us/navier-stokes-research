from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "log-enstrophy-autonomous-shape-ray.md"
)


def test_normalized_shape_ray_coefficients_are_exact() -> None:
    stretching = Fraction(5)
    dissipation = Fraction(7)
    viscosity = Fraction(11)
    ray_coordinate = Fraction(2)
    amplitude = (
        4 * viscosity * dissipation * ray_coordinate / (3 * stretching)
    )
    production_per_amplitude_squared = amplitude * stretching - viscosity * dissipation
    sigma_rate = 2 * production_per_amplitude_squared

    assert ray_coordinate > Fraction(3, 4)
    assert amplitude / (2 * production_per_amplitude_squared) == (
        2 * ray_coordinate / (stretching * (4 * ray_coordinate - 3))
    )
    assert viscosity / (2 * production_per_amplitude_squared) == (
        3 / (2 * dissipation * (4 * ray_coordinate - 3))
    )
    assert sigma_rate == 2 * viscosity * dissipation * (4 * ray_coordinate - 3) / 3


def test_euler_mismatch_decomposition_matches_the_shape_system() -> None:
    stretching = Fraction(5)
    dissipation = Fraction(7)
    ray_coordinate = Fraction(2)
    threshold = 4 * ray_coordinate - 3
    euler_nonlinear_coefficient = Fraction(1, 2) / stretching
    mismatch_factor = Fraction(3, 2) / threshold

    nonlinear_coefficient = (
        euler_nonlinear_coefficient + mismatch_factor / stretching
    )
    viscous_coefficient = -mismatch_factor / dissipation

    assert nonlinear_coefficient == 2 * ray_coordinate / (stretching * threshold)
    assert viscous_coefficient == -3 / (2 * dissipation * threshold)
    assert threshold * mismatch_factor == Fraction(3, 2)


def test_shape_and_ray_equations_are_tangent_and_autonomous() -> None:
    stretching = Fraction(5)
    dissipation = Fraction(7)
    ray_coordinate = Fraction(2)
    threshold = 4 * ray_coordinate - 3
    nonlinear_coefficient = 2 * ray_coordinate / (stretching * threshold)
    viscous_coefficient = -3 / (2 * dissipation * threshold)
    radial_coefficient = Fraction(-1, 2)
    shape_inner_nonlinear = stretching
    shape_inner_viscous = dissipation
    shape_inner_shape = Fraction(1)

    tangent_defect = (
        nonlinear_coefficient * shape_inner_nonlinear
        + viscous_coefficient * shape_inner_viscous
        + radial_coefficient * shape_inner_shape
    )
    stretching_directional_ratio = Fraction(11, 13)
    dissipation_directional_ratio = Fraction(17, 19)
    ray_logarithmic_rate = (
        Fraction(1, 2)
        + stretching_directional_ratio
        - dissipation_directional_ratio
    )

    assert tangent_defect == 0
    assert ray_logarithmic_rate == Fraction(1, 2) + Fraction(11, 13) - Fraction(17, 19)


def test_efficiency_and_saturation_have_distinct_exact_ray_factors() -> None:
    side_length = Fraction(13)
    stretching = Fraction(5)
    dissipation = Fraction(7)
    ray_coordinate = Fraction(2)
    efficiency_shape = 3 * side_length * stretching**2 / (4 * dissipation)
    efficiency_ray = (4 * ray_coordinate - 3) / ray_coordinate**2
    saturation_ray = (4 * ray_coordinate - 3) / ray_coordinate**4

    assert efficiency_shape * efficiency_ray == Fraction(4_875, 112)
    assert efficiency_ray == Fraction(5, 4)
    assert saturation_ray == Fraction(5, 16)
    assert efficiency_ray / saturation_ray == ray_coordinate**2


def test_kinetic_lyapunov_identity_has_the_exact_threshold_cost() -> None:
    kinetic_energy = Fraction(5, 11)
    dissipation = Fraction(7)
    ray_coordinate = Fraction(2)
    threshold = 4 * ray_coordinate - 3
    kinetic_pair_with_euler = -kinetic_energy
    kinetic_pair_with_mismatch = -1 / dissipation
    mismatch_factor = Fraction(3, 2) / threshold
    kinetic_derivative = (
        kinetic_pair_with_euler + mismatch_factor * kinetic_pair_with_mismatch
    )

    assert kinetic_derivative == -kinetic_energy - 3 / (2 * dissipation * threshold)
    assert kinetic_derivative < -kinetic_energy


def test_palinstrophy_clock_desingularizes_the_threshold_exactly() -> None:
    ray_threshold = Fraction(5, 7)
    stretching_log_derivative_on_euler = Fraction(-2, 11)
    stretching_log_derivative_on_mismatch = Fraction(3, 13)
    dissipation = Fraction(17, 5)
    kinetic_energy = Fraction(7, 19)
    ray_coordinate = (ray_threshold + 3) / 4
    shape_logarithmic_rate = (
        Fraction(1, 2)
        + stretching_log_derivative_on_euler
        + Fraction(3, 2)
        * stretching_log_derivative_on_mismatch
        / ray_threshold
    )
    threshold_rate = (
        (ray_threshold + 3)
        * ray_threshold
        * shape_logarithmic_rate
    )
    desingularized_rate = (ray_threshold + 3) * (
        ray_threshold
        * (Fraction(1, 2) + stretching_log_derivative_on_euler)
        + Fraction(3, 2) * stretching_log_derivative_on_mismatch
    )
    kinetic_rate = -ray_threshold * kinetic_energy - Fraction(3, 2) / dissipation

    assert 4 * ray_coordinate - 3 == ray_threshold
    assert threshold_rate == desingularized_rate
    assert kinetic_rate == -ray_threshold * kinetic_energy - Fraction(3, 2) / dissipation


def test_physical_time_derivation_remains_valid_at_zero_production() -> None:
    threshold = Fraction(0)
    viscosity = Fraction(5, 7)
    dissipation = Fraction(11, 3)
    stretching = Fraction(13, 2)
    amplitude = viscosity * dissipation * (threshold + 3) / (3 * stretching)
    amplitude_logarithmic_rate = viscosity * dissipation * threshold / 3
    palinstrophy_clock_rate = 2 * viscosity * dissipation / 3
    amplitude_logarithmic_rate_in_clock = (
        amplitude_logarithmic_rate / palinstrophy_clock_rate
    )

    assert 3 * amplitude * stretching / (viscosity * dissipation) == threshold + 3
    assert amplitude_logarithmic_rate == 0
    assert palinstrophy_clock_rate > 0
    assert amplitude_logarithmic_rate_in_clock == threshold / 2 == 0


def test_threshold_crossing_scalar_is_normalized_enstrophy_curvature() -> None:
    viscosity = Fraction(5, 3)
    amplitude = Fraction(7, 2)
    dissipation = Fraction(11, 5)
    crossing_scalar = Fraction(-13, 17)
    enstrophy_curvature = (
        viscosity**2 * amplitude**2 * dissipation**2 * crossing_scalar
    )
    threshold_clock_rate = Fraction(9, 2) * crossing_scalar
    physical_clock_rate = 2 * viscosity * dissipation / 3
    physical_threshold_rate = threshold_clock_rate * physical_clock_rate
    production_scale = viscosity * amplitude**2 * dissipation / 3

    assert physical_threshold_rate == 3 * viscosity * dissipation * crossing_scalar
    assert production_scale * physical_threshold_rate == enstrophy_curvature
    assert enstrophy_curvature < 0


def test_uniform_negative_crossing_scalar_forces_threshold_exit() -> None:
    crossing_floor = Fraction(4, 7)
    transport_bound = Fraction(3, 5)
    band_width = Fraction(5, 14)
    worst_bracket = band_width * transport_bound - Fraction(3, 2) * crossing_floor
    threshold_rate_bound = (band_width + 3) * worst_bracket
    claimed_rate_bound = -Fraction(9, 4) * crossing_floor
    claimed_clock_duration = 4 * band_width / (9 * crossing_floor)
    claimed_log_enstrophy_duration = band_width * claimed_clock_duration

    assert band_width * transport_bound <= Fraction(3, 4) * crossing_floor
    assert threshold_rate_bound <= claimed_rate_bound < 0
    assert claimed_clock_duration == Fraction(5, 18)
    assert claimed_log_enstrophy_duration == Fraction(25, 252)


def test_reciprocal_ray_coordinate_compactifies_the_euler_endpoint() -> None:
    reciprocal_ray = Fraction(2, 9)
    stretching_log_derivative_on_euler = Fraction(1, 7)
    stretching_log_derivative_on_mismatch = Fraction(-3, 11)
    mismatch_factor = 3 * reciprocal_ray / (2 * (4 - 3 * reciprocal_ray))
    reciprocal_rate = -reciprocal_ray * (
        Fraction(1, 2)
        + stretching_log_derivative_on_euler
        + mismatch_factor * stretching_log_derivative_on_mismatch
    )

    assert mismatch_factor > 0
    assert reciprocal_rate / reciprocal_ray == -(
        Fraction(1, 2)
        + stretching_log_derivative_on_euler
        + mismatch_factor * stretching_log_derivative_on_mismatch
    )
    assert Fraction(3) * 0 / (2 * (4 - 3 * 0)) == 0


def test_integrating_factor_budget_and_spectral_escape_are_exact() -> None:
    initial_shape_kinetic = Fraction(3, 5)
    sigma_length = Fraction(2)
    final_weighted_shape_kinetic = Fraction(1, 5)
    weighted_threshold_integral = (
        Fraction(2, 3) * (initial_shape_kinetic - final_weighted_shape_kinetic)
    )
    mode_squared = (Fraction(1), Fraction(4), Fraction(9))
    mode_energy = (Fraction(1, 10), Fraction(1, 20), Fraction(7, 90))
    kinetic_norm_squared = sum(mode_energy)
    enstrophy_norm_squared = sum(
        wave_number * energy
        for wave_number, energy in zip(mode_squared, mode_energy, strict=True)
    )
    dissipation = sum(
        wave_number**2 * energy
        for wave_number, energy in zip(mode_squared, mode_energy, strict=True)
    )

    assert sigma_length > 0
    assert weighted_threshold_integral == Fraction(4, 15)
    assert final_weighted_shape_kinetic + Fraction(3, 2) * weighted_threshold_integral == (
        initial_shape_kinetic
    )
    assert enstrophy_norm_squared == 1
    assert enstrophy_norm_squared**2 <= kinetic_norm_squared * dissipation
    assert dissipation >= 1 / kinetic_norm_squared


def test_proof_records_the_pde_scope_and_missing_bridge() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "v_sigma=Y(v)+[3/(2(4x-3))]Z(v)",
        "x_sigma/x =1/2+DS(v)[v_sigma]/S-DD(v)[v_sigma]/D",
        "A(v,x)=[3L S(v)^2/(4D(v))][(4x-3)/x^2]",
        "<v,Z(v)>_L2=-1/D",
        "K(v)_sigma =-K(v)-3/[2D(v)(4x-3)]",
        "d tau/dt=2nu D(v)/3",
        "without division by `R`",
        "y_tau=(y+3){y[1/2+B(v)]+(3/2)C(v)}",
        "E''=nu^2 c^2D^2 C(v)",
        "r_sigma=-r{1/2+B(v)+[3r/(2(4-3r))]C(v)}",
        "either smooth existence or one of the hypotheses",
        "D(v(t)) >=1/[2K(v(t))] >=E(t)/K(u(t_0))",
        "maximal periodic strong solution with finite terminal time",
        "pointwise algebraic extension",
        "actual smooth Navier--Stokes solution",
        "does not bound the full sharp-quotient residual",
        "or solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
