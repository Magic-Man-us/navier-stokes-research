from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from pathlib import Path

from ns_persistence.certification.genuinely_3d import (
    G3,
    K3,
    certify_genuinely_3d_persistence,
)
from ns_persistence.types import FourierMode, FourierSupport

PROOF = Path(__file__).resolve().parents[1] / "proofs" / "open-rank-three-neighborhood.md"
DELTA = Fraction(1, 1_000_000)
VISCOSITY = Fraction(1, 100)
AMPLITUDE = Fraction(39, 10)
EMBEDDING = Fraction(335, 1_000)
H3_RADIUS = Fraction(10)
RESIDUAL_LIMIT = Fraction(43, 10)
CONTROL_SLOPE = Fraction(6)
REPRESENTATIVE_SUPPORT: FourierSupport = (
    (1, 0, 0),
    (0, 1, 0),
    (1, 1, 0),
    (0, 0, 1),
    (1, 0, 1),
)


def determinant(first: FourierMode, second: FourierMode, third: FourierMode) -> int:
    return (
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


def test_claimed_l2_distance_to_every_planar_support_subspace_is_exact() -> None:
    certificate = certify_genuinely_3d_persistence()
    rank_two_triples = {
        frozenset(triple)
        for triple in combinations(REPRESENTATIVE_SUPPORT, 3)
        if determinant(*triple) == 0
    }

    assert rank_two_triples == {
        frozenset(((1, 0, 0), (0, 1, 0), (1, 1, 0))),
        frozenset(((1, 0, 0), (0, 0, 1), (1, 0, 1))),
    }

    modal_ratio_lower, modal_ratio_upper = certificate.modal_ratio
    planar_pair_share_lower = Fraction(19, 20) / (2 + modal_ratio_upper)
    planar_pair_share_upper = Fraction(19, 20) / (2 + modal_ratio_lower)
    assert Fraction(3, 8) < modal_ratio_lower <= modal_ratio_upper < Fraction(1, 2)
    assert planar_pair_share_lower > Fraction(1, 25)
    assert 2 * planar_pair_share_upper < Fraction(19, 20)
    assert planar_pair_share_upper + Fraction(1, 20) < Fraction(19, 20)

    closest_planar_energy_share = Fraction(19, 20)
    distance_squared = 2 * AMPLITUDE**2 * (1 - closest_planar_energy_share)
    assert distance_squared == Fraction(1_521, 1_000)
    assert distance_squared == (Fraction(39, 10) ** 2) / 10
    assert distance_squared > 1
    assert 1 - DELTA == Fraction(999_999, 1_000_000)


def test_delta_preserves_norm_and_constant_approximant_residual_bounds() -> None:
    certificate = certify_genuinely_3d_persistence()
    diagnostics = certificate.diagnostics

    assert diagnostics.h1_squared[0] > 35
    assert diagnostics.h3_squared[1] < 66
    assert diagnostics.h4_squared[1] < 106
    assert diagnostics.h5_squared[1] < 187
    assert diagnostics.residual_h3_squared[1] < Fraction(18_373_252, 1_000_000)

    h1_squared_margin = Fraction(35) - (5 + DELTA) ** 2
    h3_squared_margin = (9 - DELTA) ** 2 - 66
    h4_squared_margin = (11 - DELTA) ** 2 - 106
    h5_squared_margin = (14 - DELTA) ** 2 - 187
    rhs_lipschitz = VISCOSITY + K3 * (11 + 9)
    residual_allowance = RESIDUAL_LIMIT - rhs_lipschitz * DELTA
    residual_squared_margin = residual_allowance**2 - Fraction(18_373_252, 1_000_000)

    assert h1_squared_margin == Fraction(9_999_989_999_999, 1_000_000_000_000)
    assert h3_squared_margin == Fraction(14_999_982_000_001, 1_000_000_000_000)
    assert h4_squared_margin == Fraction(14_999_978_000_001, 1_000_000_000_000)
    assert h5_squared_margin == Fraction(8_999_972_000_001, 1_000_000_000_000)
    assert rhs_lipschitz == Fraction(647, 100)
    assert residual_allowance == Fraction(429_999_353, 100_000_000)
    assert residual_squared_margin == Fraction(
        1_166_923_580_418_609,
        10_000_000_000_000_000,
    )
    assert (
        min(
            h1_squared_margin,
            h3_squared_margin,
            h4_squared_margin,
            h5_squared_margin,
            residual_squared_margin,
        )
        > 0
    )


def test_every_sobolev_lipschitz_constant_replays_in_exact_arithmetic() -> None:
    vorticity_time_derivative_bound = VISCOSITY * H3_RADIUS + 2 * EMBEDDING * H3_RADIUS**2
    vorticity_time_derivative_lipschitz = VISCOSITY + 4 * EMBEDDING * H3_RADIUS
    enstrophy_bound = H3_RADIUS**2 / 2
    enstrophy_lipschitz = H3_RADIUS
    enstrophy_production_bound = EMBEDDING * H3_RADIUS**3 + VISCOSITY * H3_RADIUS**2
    enstrophy_production_lipschitz = 3 * EMBEDDING * H3_RADIUS**2 + 2 * VISCOSITY * H3_RADIUS
    second_enstrophy_derivative_bound = (
        vorticity_time_derivative_bound * enstrophy_production_lipschitz
    )
    second_enstrophy_derivative_lipschitz = (
        3 * EMBEDDING * vorticity_time_derivative_lipschitz * H3_RADIUS**2
        + 6 * EMBEDDING * H3_RADIUS * vorticity_time_derivative_bound
        + 2 * VISCOSITY * vorticity_time_derivative_bound
        + 2 * VISCOSITY * H3_RADIUS * vorticity_time_derivative_lipschitz
    )
    q_lipschitz = (
        enstrophy_lipschitz * second_enstrophy_derivative_bound
        + enstrophy_bound * second_enstrophy_derivative_lipschitz
        + 4 * enstrophy_production_bound * enstrophy_production_lipschitz
    )

    assert vorticity_time_derivative_bound == Fraction(671, 10)
    assert vorticity_time_derivative_lipschitz == Fraction(1_341, 100)
    assert enstrophy_bound == 50
    assert enstrophy_lipschitz == 10
    assert enstrophy_production_bound == 336
    assert enstrophy_production_lipschitz == Fraction(1_007, 10)
    assert second_enstrophy_derivative_bound == Fraction(675_697, 100)
    assert second_enstrophy_derivative_lipschitz == Fraction(2_700_439, 1_000)
    assert q_lipschitz == Fraction(6_758_649, 20)
    assert q_lipschitz == certify_genuinely_3d_persistence().q_lipschitz_upper


def test_delta_preserves_initial_signs_and_full_time_control_margins() -> None:
    certificate = certify_genuinely_3d_persistence()
    diagnostics = certificate.diagnostics
    enstrophy_production_lipschitz = Fraction(1_007, 10)
    q_lipschitz = Fraction(6_758_649, 20)
    enstrophy_production_base_lower = Fraction(446_057, 1_000_000)
    q_base_lower = Fraction(14_611_747, 1_000_000)

    assert diagnostics.enstrophy_production[0] > enstrophy_production_base_lower
    assert diagnostics.q[0] > q_base_lower

    enstrophy_production_neighborhood_lower = (
        enstrophy_production_base_lower - enstrophy_production_lipschitz * DELTA
    )
    q_neighborhood_lower = q_base_lower - q_lipschitz * DELTA
    control_error = CONTROL_SLOPE * certificate.target_time
    q_time_lower = q_base_lower - q_lipschitz * (DELTA + control_error)
    q_time_margin = q_time_lower - 10

    assert enstrophy_production_neighborhood_lower == Fraction(4_459_563, 10_000_000)
    assert q_neighborhood_lower == Fraction(285_476_291, 20_000_000)
    assert control_error == Fraction(3, 500_000)
    assert q_time_lower == Fraction(244_924_397, 20_000_000)
    assert q_time_margin == Fraction(44_924_397, 20_000_000)
    assert (
        min(
            enstrophy_production_neighborhood_lower,
            q_neighborhood_lower - 14,
            q_time_margin,
        )
        > 0
    )

    linear_coefficient = -VISCOSITY + G3 * 9 + K3 * 11
    extended_control = CONTROL_SLOPE * certificate.control_theorem_time
    control_rhs = RESIDUAL_LIMIT + linear_coefficient * extended_control + G3 * extended_control**2
    control_margin = CONTROL_SLOPE - control_rhs
    assert linear_coefficient == Fraction(1_497, 200)
    assert extended_control == Fraction(1, 150_000)
    assert control_margin == Fraction(6_374_812_874_927, 3_750_000_000_000)
    assert control_margin == certificate.control_supersolution_margin
    assert H3_RADIUS - (9 + control_error) == Fraction(499_997, 500_000)
    assert certificate.target_time < certificate.control_theorem_time


def test_open_neighborhood_proof_records_the_exact_scope_and_nonclaims() -> None:
    proof = " ".join(PROOF.read_text().split())
    required_statements = (
        "delta = 1/1000000",
        "39/(10 sqrt(10))",
        "1521/1000",
        "999999/1000000",
        "L_F = 647/100",
        "L_Ep = 1007/10",
        "L_Q = 6758649/20",
        "429999353/100000000",
        "244924397/20000000",
        "44924397/20000000",
        "Rbar(t)=6t",
        "0 <= t <= 1e-6",
        "Every real mean-zero divergence-free",
        "does not prove global regularity",
        "does not prove blowup",
        "does not solve the Clay problem",
    )

    for statement in required_statements:
        assert statement in proof
