from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "stationary-shape-regularity-tail.md"


def test_stationarity_bound_has_the_exact_riesz_constant() -> None:
    dissipation = Fraction(11)
    stretching = Fraction(5)
    enstrophy = Fraction(7)
    stretching_functional_bound = Fraction(13)
    velocity_enstrophy_norm = Fraction(17)
    expected = (
        dissipation
        / 6
        * (4 * stretching_functional_bound / stretching + 3 * velocity_enstrophy_norm / enstrophy)
    )

    assert expected == Fraction(6809, 210)


def test_infinite_support_retains_both_positive_tail_corrections() -> None:
    enstrophy = Fraction(7)
    dissipation = Fraction(11)
    tail_velocity_norm = Fraction(2, 5)
    tail_laplacian_norm = Fraction(3, 7)
    direction_norm = Fraction(13, 17)
    de_bound = tail_velocity_norm * direction_norm
    dd_bound = 2 * tail_laplacian_norm * direction_norm
    positive_correction = 3 * de_bound**2 / enstrophy**2 + 3 * dd_bound**2 / dissipation**2

    assert de_bound > 0
    assert dd_bound > 0
    assert positive_correction == Fraction(701688, 42837025)


def test_corrected_tail_constant_eventually_becomes_positive() -> None:
    enstrophy = Fraction(7)
    stretching = Fraction(2)
    dissipation = Fraction(11)
    material_bound = Fraction(3)
    tail_velocity_norm = Fraction(1, 5)
    tail_laplacian_norm = Fraction(2, 7)

    def tail_constant(radius_squared: Fraction) -> Fraction:
        return (
            6 * radius_squared / dissipation
            + 3 / enstrophy
            - 8 * material_bound / stretching
            - 3 * tail_velocity_norm**2 / enstrophy**2
            - 12 * tail_laplacian_norm**2 / dissipation**2
        )

    assert tail_constant(Fraction(4)) < 0
    assert tail_constant(Fraction(25)) > 0
    assert tail_constant(Fraction(26)) - tail_constant(Fraction(25)) == Fraction(6, 11)


def test_enlarged_low_space_is_required_when_a_gauge_has_a_tail() -> None:
    low_mode = (Fraction(1), Fraction(0), Fraction(0))
    second_mode = (Fraction(0), Fraction(1), Fraction(0))
    tail_mode = (Fraction(0), Fraction(0), Fraction(1))
    gauge = (Fraction(1), Fraction(1), Fraction(0))
    quotient_low = (Fraction(1), Fraction(-1), Fraction(0))
    quotient_tail = tail_mode
    horizontal = (Fraction(2), Fraction(-2), Fraction(3))

    def dot(left: tuple[Fraction, ...], right: tuple[Fraction, ...]) -> Fraction:
        return sum(
            (first * second for first, second in zip(left, right, strict=True)),
            start=Fraction(0),
        )

    reconstructed_quotient_low = tuple(
        2 * low - gauge_component for low, gauge_component in zip(low_mode, gauge, strict=True)
    )
    reconstructed_horizontal = tuple(
        2 * low + 3 * tail for low, tail in zip(quotient_low, quotient_tail, strict=True)
    )

    assert reconstructed_quotient_low == quotient_low
    assert dot(quotient_low, gauge) == 0
    assert dot(quotient_tail, low_mode) == 0
    assert dot(quotient_tail, gauge) == 0
    assert reconstructed_horizontal == horizontal
    assert dot(horizontal, gauge) == 0
    assert dot(low_mode, gauge) != 0
    assert dot(second_mode, gauge) != 0


def test_proof_records_general_tail_theorem_and_nonclaims() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "full weak stationary shape in `H2` automatically lies in `H3`",
        "C_S(v)",
        "||Lambda v||_E = ||v||_(homogeneous H3)",
        "epsilon_1(rho)",
        "epsilon_3(rho)",
        "c_rho^(infinity)",
        "strictly negative high-frequency Hessian tail",
        "quadratic form on `H2`",
        "K_rho = L_rho + G_v",
        "a_rho c_rho^(infinity) > beta_rho^2",
        "finite nonnegative co-index",
        "does not prove that a stationary shape or maximizer exists",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "unconditional continuation theorem is proved" not in proof
    assert "quotient coercivity is proved" not in proof
