from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "euclidean-profile-threshold-reduction.md"
)

type RationalTuple = tuple[Fraction, ...]


def _profile_holder_closes(radii: RationalTuple, gradients: RationalTuple) -> bool:
    profile_sum = sum(
        ((radius * gradient) ** 3 for radius, gradient in zip(radii, gradients, strict=True)),
        start=Fraction(0),
    )
    total_enstrophy = sum((radius**4 for radius in radii), start=Fraction(0))
    total_dissipation = sum((gradient**4 for gradient in gradients), start=Fraction(0))
    return profile_sum**4 <= total_enstrophy**3 * total_dissipation**3


def test_euclidean_quotient_is_scale_invariant_and_normalizes_by_one_eighth() -> None:
    amplitude_enstrophy_exponent = 2
    amplitude_dissipation_exponent = 2
    amplitude_stretching_exponent = 3
    spatial_enstrophy_exponent = Fraction(0)
    spatial_dissipation_exponent = Fraction(2)
    spatial_stretching_exponent = Fraction(3, 2)

    assert 4 * amplitude_stretching_exponent == (
        3 * amplitude_enstrophy_exponent + 3 * amplitude_dissipation_exponent
    )
    assert 4 * spatial_stretching_exponent == (
        3 * spatial_enstrophy_exponent + 3 * spatial_dissipation_exponent
    )
    assert Fraction(1, 2) ** 3 == Fraction(1, 8)

    normalized_enstrophy = Fraction(1, 2)
    dissipation = Fraction(16)
    stretching = Fraction(3)
    euclidean_quotient = stretching**4 / (normalized_enstrophy**3 * dissipation**3)
    torus_phi = stretching**4 / dissipation**3

    assert torus_phi == euclidean_quotient / 8


def test_expanding_torus_rescaling_has_the_exact_exponents() -> None:
    velocity_exponent = Fraction(-1, 2)
    curl_exponent = velocity_exponent - 1
    gradient_curl_exponent = curl_exponent - 1
    volume_exponent = 3

    enstrophy_exponent = 2 * curl_exponent + volume_exponent
    dissipation_exponent = 2 * gradient_curl_exponent + volume_exponent
    stretching_exponent = 2 * curl_exponent + (velocity_exponent - 1) + volume_exponent

    assert enstrophy_exponent == 0
    assert dissipation_exponent == -2
    assert stretching_exponent == Fraction(-3, 2)
    assert 4 * stretching_exponent == -6
    assert 3 * (-2) == -6


def test_bounded_defect_normalization_has_exact_constant_relations() -> None:
    leading_constant_fourth_power = Fraction(81)
    cap_defect_k_squared = Fraction(25)

    normalized_leading_fourth_power = leading_constant_fourth_power / 8
    periodic_lower_order_b_squared = 8 * cap_defect_k_squared
    recovered_cap_defect_squared = periodic_lower_order_b_squared / 8

    assert 8 * normalized_leading_fourth_power == leading_constant_fourth_power
    assert periodic_lower_order_b_squared == 200
    assert recovered_cap_defect_squared == cap_defect_k_squared


def test_epsilon_aubin_limit_has_exact_normalized_fourth_power() -> None:
    euclidean_leading_constant = Fraction(3)
    epsilon = Fraction(2)

    periodic_limit = (euclidean_leading_constant + epsilon) ** 4 / 8

    assert periodic_limit == Fraction(625, 8)
    assert 8 * periodic_limit == (euclidean_leading_constant + epsilon) ** 4


def test_profile_decoupling_algebra_closes_after_fourth_powering() -> None:
    fixtures: tuple[tuple[RationalTuple, RationalTuple], ...] = (
        ((Fraction(1),), (Fraction(1),)),
        ((Fraction(1), Fraction(1)), (Fraction(1), Fraction(1))),
        ((Fraction(1), Fraction(2)), (Fraction(3), Fraction(1))),
        (
            (Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)),
            (Fraction(4, 5), Fraction(5, 6), Fraction(6, 7)),
        ),
    )

    for radii, gradients in fixtures:
        assert _profile_holder_closes(radii, gradients)


def test_equal_overlap_cubic_partition_has_a_sharp_quadratic_loss() -> None:
    equal_weight_cubed = Fraction(1, 2)
    quadratic_weight_sum_cubed = 8 * equal_weight_cubed**2

    assert 2 * equal_weight_cubed == 1
    assert quadratic_weight_sum_cubed == 2
    assert quadratic_weight_sum_cubed > 1


def test_proof_records_exact_reduction_and_unproved_bridge() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "0 < C_R3 < infinity",
        "liminf_(d->infinity) Phi_T(d) >= C_R3/8",
        "a = (C_R3/8)^(1/4)",
        "sup_(d>=kappa_0^2) [M_T(d)-a d^(3/4)] < infinity",
        "supremum in (15) is at most `B_L 2^(-3/2)`",
        "B_L = 2^(3/2) K",
        "M_T(d) <= A 2^(-3/4)d^(3/4) + B_L 2^(-3/2)",
        "if and only if",
        "for every epsilon>0",
        "limsup_(d->infinity) Phi_T(d) <= [A+epsilon]^4/8",
        "V_n(y)=lambda_n^(-1/2) v_n(y/lambda_n)",
        "T_(lambda_n L)^3",
        "e(V_n)=1/2",
        "D(V_n)=1",
        "S(V_n)=d_n^(-3/4) S(v_n)",
        "Phi_T(d_n)=S(V_n)^4",
        "UNPROVED PROFILE-DECOMPOSITION BRIDGE",
        "2^(1/3)",
        "https://arxiv.org/abs/2109.08177",
        "https://arxiv.org/abs/math/0510669",
        "does not establish the bridge",
        "does not prove global regularity",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "the profile-decomposition bridge is proved" not in proof
    assert "proves global regularity" not in proof
