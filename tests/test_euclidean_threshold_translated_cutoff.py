from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "euclidean-threshold-translated-cutoff.md"
)

type Vector = tuple[int, int, int]


def _cross(left: Vector, right: Vector) -> Vector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _dot(left: Vector, right: Vector) -> int:
    return sum(first * second for first, second in zip(left, right, strict=True))


def test_vector_potential_fourier_sign_recovers_the_velocity() -> None:
    wavevector = (1, 2, 3)
    velocity = (2, -1, 0)
    wavevector_squared = _dot(wavevector, wavevector)
    double_cross = _cross(wavevector, _cross(wavevector, velocity))
    recovered_numerator = tuple(-coordinate for coordinate in double_cross)

    assert _dot(wavevector, velocity) == 0
    assert recovered_numerator == tuple(wavevector_squared * coordinate for coordinate in velocity)


def test_parameter_choice_makes_every_localization_error_decay() -> None:
    eta_exponent = Fraction(-1, 2)
    transition_width_exponent = Fraction(3, 4)
    error_exponents = (
        eta_exponent / 2,
        transition_width_exponent - 1,
        -(transition_width_exponent + eta_exponent),
        -2 * (transition_width_exponent + eta_exponent),
        -transition_width_exponent,
        -2 * transition_width_exponent - eta_exponent,
        -3 * transition_width_exponent - 2 * eta_exponent,
    )

    assert error_exponents == (
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 2),
        Fraction(-3, 4),
        Fraction(-1),
        Fraction(-5, 4),
    )
    assert max(error_exponents) == Fraction(-1, 4)


def test_expanding_torus_error_becomes_the_five_eighths_cap_defect() -> None:
    expanding_side_dissipation_exponent = Fraction(1, 2)
    normalized_error_side_exponent = Fraction(-1, 4)
    normalized_error_dissipation_exponent = (
        expanding_side_dissipation_exponent * normalized_error_side_exponent
    )
    envelope_leading_exponent = Fraction(3, 4)
    envelope_defect_exponent = envelope_leading_exponent + normalized_error_dissipation_exponent

    assert normalized_error_dissipation_exponent == Fraction(-1, 8)
    assert envelope_defect_exponent == Fraction(5, 8)
    assert envelope_defect_exponent > 0


def test_almost_full_cell_cutoff_has_mass_tending_up_to_one() -> None:
    side_length = Fraction(100)
    transition_width = Fraction(10)
    interior_mass_lower_bound = (1 - 2 * transition_width / side_length) ** 3
    small_bump_mass_scale = (transition_width / side_length) ** 3

    assert interior_mass_lower_bound == Fraction(64, 125)
    assert interior_mass_lower_bound < 1
    assert small_bump_mass_scale == Fraction(1, 1000)
    assert small_bump_mass_scale < interior_mass_lower_bound


def test_proof_records_every_error_term_limit_and_scope_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "rho in C_c^infinity(R3)",
        "a sharp radial Fourier cutoff is not used",
        "uniformly in the sidelength `ell`",
        "|S(V)-S(H)| <= C eta^(1/2)",
        "curl B_h=H",
        "delta_e = (R eta)^(-1)+(R eta)^(-2)",
        "delta_D = R^(-1)+R^(-2)eta^(-1)+R^(-3)eta^(-2)",
        "delta_S = (R eta)^(-1)+(R eta)^(-2)",
        "m_3 = ell^(-3) integral_(Q_ell) chi^3 dy",
        "(1-2R/ell)^3 <= m_3 <= 1",
        "average_z integral_(Q_ell) chi(y)^3 s_h(y+z)dy = m_3 S(H)",
        "|S(V)| <= A 2^(-3/4) +C[eta^(1/2)+R/ell",
        "eta=ell^(-1/2)",
        "R=ell^(3/4)",
        "|S(V)| <= A 2^(-3/4)+C ell^(-1/4)",
        "lim_(d->infinity) Phi_T(d)=C_R3/8",
        "M_T(d) <= a d^(3/4)+C_L d^(5/8)",
        "does not give an `O(1)` defect",
        "does not prove full stationarity",
        "does not control Navier--Stokes dynamics",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "M_T(d)-a d^(3/4)=O(1)" not in proof
    assert "proves global regularity" not in proof
