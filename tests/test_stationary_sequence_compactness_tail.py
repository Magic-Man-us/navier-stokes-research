from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "stationary-sequence-compactness-tail.md"
)

type Mode = tuple[int, int, int]
type WeightedCoefficient = tuple[int, Fraction]


def _mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_scale(mode: Mode, factor: int) -> Mode:
    return factor * mode[0], factor * mode[1], factor * mode[2]


def _weighted_square(coefficients: tuple[WeightedCoefficient, ...], order: int) -> Fraction:
    return sum(
        (Fraction(radius) ** (2 * order) * amplitude**2 for radius, amplitude in coefficients),
        start=Fraction(0),
    )


def test_full_residual_bootstrap_has_the_stated_uniform_constant() -> None:
    sobolev_constant = Fraction(2)
    dissipation_cap = Fraction(3)
    stretching_floor = Fraction(5)
    residual_cap = Fraction(7)
    stretching_functional_cap = 3 * sobolev_constant**2 * dissipation_cap
    homogeneous_h3_cap = (
        dissipation_cap / 6 * (residual_cap + 4 * stretching_functional_cap / stretching_floor + 6)
    )

    assert stretching_functional_cap == 36
    assert homogeneous_h3_cap == Fraction(209, 10)
    assert homogeneous_h3_cap == dissipation_cap / 6 * (
        residual_cap + 12 * sobolev_constant**2 * dissipation_cap / stretching_floor + 6
    )


def test_h2_tail_absorbs_the_positive_dd_square_with_exact_constants() -> None:
    dissipation = Fraction(5)
    tail_h2_squared = Fraction(1)
    direction_h2_squared = Fraction(7)
    dd_squared_bound = 4 * tail_h2_squared * direction_h2_squared
    combined_term = -6 * direction_h2_squared / dissipation + 3 * dd_squared_bound / dissipation**2
    absorbed_bound = -3 * direction_h2_squared / dissipation

    assert tail_h2_squared <= dissipation / 4
    assert combined_term == Fraction(-126, 25)
    assert absorbed_bound == Fraction(-21, 5)
    assert combined_term <= absorbed_bound


def test_uniform_tail_rates_follow_from_fourier_weights() -> None:
    cutoff = 5
    coefficients = ((5, Fraction(2, 25)), (7, Fraction(1, 49)))
    enstrophy_tail_squared = _weighted_square(coefficients, order=1)
    h2_tail_squared = _weighted_square(coefficients, order=2)
    h3_squared = _weighted_square(coefficients, order=3)

    assert enstrophy_tail_squared <= h2_tail_squared / cutoff**2
    assert h2_tail_squared <= h3_squared / cutoff**2


def test_explicit_uniform_tail_constant_is_positive_at_large_radius() -> None:
    dissipation_cap = Fraction(4)
    radius_squared = Fraction(100)
    material_cap = Fraction(3)
    stretching_floor = Fraction(2)
    tail_constant = (
        3 * radius_squared / dissipation_cap
        + 6
        - 8 * material_cap / stretching_floor
        - 12 * dissipation_cap / radius_squared
    )

    assert tail_constant == Fraction(1713, 25)
    assert tail_constant > 0


def test_separated_shell_has_no_mixed_closed_cubic_triple() -> None:
    base_representatives: tuple[Mode, ...] = ((1, 0, 0), (0, 1, 0), (-1, -1, 0))
    base_support = frozenset(
        (*base_representatives, *(_mode_scale(mode, -1) for mode in base_representatives))
    )
    shell_mode = (5, 0, 0)
    shell_support = frozenset((shell_mode, _mode_scale(shell_mode, -1)))
    mixed_closed_triples = tuple(
        (first, second, third)
        for first in base_support | shell_support
        for second in base_support | shell_support
        for third in base_support | shell_support
        if _mode_add(_mode_add(first, second), third) == (0, 0, 0)
        and bool({first, second, third} & base_support)
        and bool({first, second, third} & shell_support)
    )

    assert mixed_closed_triples == ()


def test_integer_dilation_and_enstrophy_renormalization_have_exact_scaling() -> None:
    dilation = Fraction(7)
    enstrophy_norm = Fraction(5)
    enstrophy = enstrophy_norm**2 / 2
    stretching = Fraction(11)
    dissipation = Fraction(13)
    amplitude = 1 / (dilation * enstrophy_norm)
    normalized_enstrophy = amplitude**2 * dilation**2 * enstrophy
    normalized_stretching = amplitude**3 * dilation**3 * stretching
    normalized_dissipation = amplitude**2 * dilation**4 * dissipation
    theta_ratio = (dilation**3) ** 4 / ((dilation**2) ** 3 * (dilation**4) ** 3)

    assert normalized_enstrophy == Fraction(1, 2)
    assert normalized_stretching == stretching / enstrophy_norm**3
    assert normalized_dissipation == dilation**2 * dissipation / enstrophy_norm**2
    assert theta_ratio == dilation**-6


def test_dilated_support_and_its_quadratic_gradient_stay_on_the_sublattice() -> None:
    support: frozenset[Mode] = frozenset(((1, 0, 0), (0, 1, 0), (-1, -1, 0)))
    dilation = 5
    dilated = frozenset(_mode_scale(mode, dilation) for mode in support)
    gradient_support = dilated | frozenset(
        _mode_add(left, right) for left in dilated for right in dilated
    )

    assert all(all(component % dilation == 0 for component in mode) for mode in gradient_support)
    assert (1, 0, 0) not in gradient_support


def test_normalized_dilation_preserves_the_full_residual_dual_ratio() -> None:
    dilation = Fraction(5)
    base_first_variation = Fraction(7, 11)
    base_direction_norm = Fraction(13, 17)
    dilated_first_variation = dilation * base_first_variation
    dilated_direction_norm = dilation * base_direction_norm

    assert dilated_first_variation / dilated_direction_norm == (
        base_first_variation / base_direction_norm
    )


def test_localized_critical_scaling_preserves_theta_exponent() -> None:
    enstrophy_exponent = Fraction(3) - 3
    dissipation_exponent = Fraction(5) - 3
    stretching_exponent = Fraction(9, 2) - 3
    theta_exponent = 4 * stretching_exponent - 3 * enstrophy_exponent - 3 * dissipation_exponent

    assert enstrophy_exponent == 0
    assert dissipation_exponent == 2
    assert stretching_exponent == Fraction(3, 2)
    assert theta_exponent == 0


def test_proof_records_exact_scope_topology_bridge_and_nonclaims() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "full enstrophy-dual residual",
        "||v_j||_E = 1",
        "S_j >= s_0 > 0",
        "D_j <= D_0",
        "H_* = D_0/6 [r_0 + 12 B_L^2 D_0/s_0 + 6]",
        "strongly in H2",
        "weakly in H3",
        "tau_2,j(rho) <= H_*/rho",
        "epsilon_1,j(rho) <= sqrt(D_0)/rho",
        "1 - 2 tau_2,j(rho)^2/D_j",
        "c_*(rho) = 3rho^2/D_0 + 6 - 8M_*/s_0 - 12D_0/rho^2",
        "Galerkin residual-gap bridge",
        "actual-absent `DS=0` equations are insufficient",
        "Theta(v_n) = n^(-6) Theta(v)",
        "localized critical scaling",
        "does not assert that the localized profiles are stationary",
        "The tests do not test Rellich compactness",
        "does not prove an Osgood bound",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "finite-support nonexistence proves full regularity" not in proof
    assert "actual-absent stationarity is full stationarity" not in proof
