from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "dynamical-alignment-state-no-go.md"
)


def test_cap_kkt_residual_factorization_is_exact() -> None:
    stretching = Fraction(5)
    dissipation = Fraction(7)
    multiplier = Fraction(11)
    enstrophy_variation = Fraction(13)
    dissipation_variation = Fraction(17)
    alpha = 3 * stretching - 2 * multiplier * dissipation
    stretching_variation = (
        alpha * enstrophy_variation + multiplier * dissipation_variation
    )
    residual = (
        4 * stretching_variation / stretching
        - 6 * enstrophy_variation
        - 3 * dissipation_variation / dissipation
    )

    assert stretching * residual / 4 == (
        multiplier - 3 * stretching / (4 * dissipation)
    ) * (dissipation_variation - 2 * dissipation * enstrophy_variation)


def test_logarithmic_envelope_derivative_matches_the_multiplier_factor() -> None:
    stretching = Fraction(5)
    dissipation = Fraction(7)
    multiplier = Fraction(11)
    logarithmic_phi_derivative = 4 * multiplier / stretching - 3 / dissipation

    assert 2 * logarithmic_phi_derivative == (
        8 * (multiplier - 3 * stretching / (4 * dissipation)) / stretching
    )


def test_zero_multiplier_mismatch_annihilates_the_residual_covector() -> None:
    stretching = Fraction(20)
    dissipation = Fraction(3)
    multiplier = 3 * stretching / (4 * dissipation)
    enstrophy_variation = Fraction(7)
    dissipation_variation = Fraction(11)

    assert (multiplier - 3 * stretching / (4 * dissipation)) * (
        dissipation_variation - 2 * dissipation * enstrophy_variation
    ) == 0


def test_bounded_oscillatory_defect_does_not_pin_the_normalized_slope() -> None:
    leading_constant = Fraction(5)
    oscillation = Fraction(2)
    sine = Fraction(0)
    cosine = Fraction(1)
    inverse_scale = Fraction(1, 7)
    normalized_value = leading_constant + oscillation * inverse_scale * sine
    normalized_slope = Fraction(3, 4) * (
        leading_constant + oscillation * cosine
    )

    assert normalized_slope - 3 * normalized_value / 4 == 3 * oscillation / 4


def test_disjoint_two_copy_shape_has_exact_nonzero_full_residual_direction() -> None:
    first_amplitude = Fraction(1)
    second_amplitude = Fraction(2)
    stretching = first_amplitude**3 + second_amplitude**3
    enstrophy = first_amplitude**2 + second_amplitude**2
    dissipation = enstrophy
    stretching_variation = 3 * first_amplitude**2
    enstrophy_variation = 2 * first_amplitude
    dissipation_variation = 2 * first_amplitude
    logarithmic_residual = (
        4 * stretching_variation / stretching
        - 3 * enstrophy_variation / enstrophy
        - 3 * dissipation_variation / dissipation
    )

    assert logarithmic_residual == Fraction(-16, 15)


def test_concentrated_state_exponents_are_in_the_required_ranges() -> None:
    beta = Fraction(1)
    nonlinear_efficiency_exponent = Fraction(3, 2) - beta
    dissipative_efficiency_exponent = 2 - 2 * beta
    saturation_exponent = Fraction(3, 2) - 3 * beta
    ray_coordinate_exponent = beta - Fraction(1, 2)
    enstrophy_power = (Fraction(3, 2) - beta) / (2 * beta)

    assert nonlinear_efficiency_exponent > dissipative_efficiency_exponent
    assert nonlinear_efficiency_exponent > 0
    assert saturation_exponent < 0
    assert ray_coordinate_exponent > 0
    assert enstrophy_power == Fraction(1, 4) > 0


def test_ray_factor_is_stationary_only_at_the_optimal_coordinate() -> None:
    ray_coordinate = Fraction(1)
    ray_factor = (4 * ray_coordinate - 3) / ray_coordinate**4
    ray_factor_derivative = 12 * (1 - ray_coordinate) / ray_coordinate**5

    assert ray_factor == 1
    assert ray_factor_derivative == 0


def test_proof_records_exact_no_go_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "(s/4)R_v =(mu-3s/(4d))(DD-2d De)",
        "r(v)=0 if kappa=0",
        "r(v)=(8/s)|kappa| ||Lambda v-dv||_E",
        "zero-mismatch branch is zero",
        "r(v)=2|Phi'(d)/Phi(d)| ||Lambda v-dv||_E",
        "M(d)<=a d^(3/4)+b",
        "mu_bar-3sigma/4",
        "R_v[v_t]+[g'(x)/g(x)]x_t =(R/E)[Q/R^2-1]",
        "R_v[v_t]=(Q-R^2)/(ER)",
        "D log Theta(W)[h] =12/9-6/5-6/5=-16/15 !=0",
        "r(v_lambda)>=delta",
        "1/2<beta<3/2",
        "theta_lambda",
        "limsup_(lambda->infinity) A_lambda/g(E_lambda)=infinity",
        "It rules out a state-only implication",
        "not one trajectory",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
