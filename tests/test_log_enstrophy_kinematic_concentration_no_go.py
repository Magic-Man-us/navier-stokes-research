from fractions import Fraction
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPO_ROOT / "proofs" / "log-enstrophy-kinematic-concentration-no-go.md"


def test_concentrating_history_satisfies_exact_scalar_identities() -> None:
    L = Fraction(2)
    nu = Fraction(3)
    c0 = Fraction(5)
    s0 = Fraction(7)
    d0 = Fraction(11)
    k0 = Fraction(13)
    gamma = Fraction(17)

    z = Fraction(10)
    q = Fraction(2)
    y = q**2
    exp_sigma = z**4
    c = c0 * z**2
    enstrophy = c**2 / 2
    scale = y * z**2

    s = s0 * q**3 * z**3
    d = d0 * scale**2
    k = k0 / scale**2

    a1 = 4 * L * nu * s0 / c0
    a2 = 4 * L * nu**2 * d0 / c0**2
    efficiency = a1 * z * q**3 - a2 * q**4
    assert efficiency > 0
    assert efficiency == 4 * L * nu * (s / c - nu * d / c**2)

    kinetic_coefficient = c0**2 * k0
    y_sigma = L * nu**2 * y**3 / (kinetic_coefficient * efficiency)
    q_sigma = y_sigma / (2 * q)

    kinetic = kinetic_coefficient / q**4
    kinetic_sigma = -4 * kinetic_coefficient * q_sigma / q**5
    assert kinetic == c**2 * k
    assert kinetic_sigma == -2 * L * nu**2 / efficiency

    normalized_kinetic_sigma = k * (-4 * q_sigma / q - 1)
    assert normalized_kinetic_sigma == -k - L * nu**2 / (efficiency * enstrophy)

    production = efficiency * enstrophy**2 / (L * nu)
    sigma_t = efficiency * enstrophy / (L * nu)
    assert sigma_t == production / enstrophy
    assert kinetic_sigma * sigma_t == -2 * nu * enstrophy

    x = 3 * c * s / (4 * nu * d)
    theta = nu**2 * efficiency / (gamma * L * enstrophy)
    theta_profile = 27 * s0**4 / (32 * gamma * d0**3)
    phi = (4 * x - 3) / x**4
    assert theta == theta_profile * phi

    scale_log_rate = Fraction(1, 2) + y_sigma / y
    assert scale_log_rate > Fraction(1, 2)
    assert exp_sigma == z**4


def test_bootstrap_and_action_bounds_are_scale_uniform() -> None:
    q0 = Fraction(1)
    z0 = Fraction(8)
    residual_floor = Fraction(3, 5)
    generator_norm = Fraction(7, 11)

    assert z0 >= 4 * q0
    assert 4 * q0**2 / z0 <= q0

    def action_lower_bound(sigma_length: Fraction) -> Fraction:
        return residual_floor * generator_norm * sigma_length / 2

    assert action_lower_bound(Fraction(20)) == 2 * action_lower_bound(Fraction(10))
    assert action_lower_bound(Fraction(1000)) > 100


def test_proof_records_the_full_vector_boundary_and_no_global_claim() -> None:
    proof = PROOF_PATH.read_text()

    required = (
        "v_\\sigma=\\frac{cP-\\nu Z}{2a}",
        "k_\\sigma=-k-\\frac{L\\nu^2}{AE}",
        "c(P,Z)_{\\mathcal E}",
        "A\\asymp E^{1/4}",
        "D\\log\\Theta(v)[v_\\sigma]=0",
        "not** satisfy the full vector identity",
        "not a Navier--Stokes counterexample",
        "No global regularity conclusion is claimed",
        "component orthogonal to \\(v_\\sigma\\)",
    )
    for statement in required:
        assert statement in proof
