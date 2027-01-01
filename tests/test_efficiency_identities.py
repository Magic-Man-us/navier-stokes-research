from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification.local_persistence import (
    VISCOSITY as CERTIFIED_VISCOSITY,
)
from ns_persistence.certification.local_persistence import certify_local_persistence
from ns_persistence.diagnostics import (
    CriticalEfficiencyArithmeticError,
    cumulative_critical_efficiency,
    enstrophy_weighted_critical_efficiency,
    monotone_efficiency_crossing_time,
)

INITIAL_ENSTROPHY = 2.0
FINAL_ENSTROPHY = 8.0
SIDE_LENGTH = 2.0 * math.pi
VISCOSITY = 0.1
INITIAL_EFFICIENCY = 0.25
OSGOOD_PROOF = (
    Path(__file__).resolve().parents[1] / "proofs" / "critical-efficiency-osgood-criterion.md"
)


def test_endpoint_enstrophy_determines_both_efficiency_integrals() -> None:
    cumulative = cumulative_critical_efficiency(
        INITIAL_ENSTROPHY,
        FINAL_ENSTROPHY,
        SIDE_LENGTH,
        VISCOSITY,
    )
    weighted = enstrophy_weighted_critical_efficiency(
        INITIAL_ENSTROPHY,
        FINAL_ENSTROPHY,
        SIDE_LENGTH,
        VISCOSITY,
    )

    assert cumulative == pytest.approx(
        SIDE_LENGTH * VISCOSITY * (1.0 / INITIAL_ENSTROPHY - 1.0 / FINAL_ENSTROPHY)
    )
    assert weighted == pytest.approx(
        SIDE_LENGTH * VISCOSITY * math.log(FINAL_ENSTROPHY / INITIAL_ENSTROPHY)
    )


def test_efficiency_integrals_reverse_sign_when_enstrophy_decreases() -> None:
    cumulative = cumulative_critical_efficiency(
        FINAL_ENSTROPHY,
        INITIAL_ENSTROPHY,
        SIDE_LENGTH,
        VISCOSITY,
    )
    weighted = enstrophy_weighted_critical_efficiency(
        FINAL_ENSTROPHY,
        INITIAL_ENSTROPHY,
        SIDE_LENGTH,
        VISCOSITY,
    )

    assert cumulative < 0.0
    assert weighted < 0.0


def test_monotone_efficiency_crossing_time_consumes_reciprocal_budget() -> None:
    crossing_time = monotone_efficiency_crossing_time(
        INITIAL_ENSTROPHY,
        INITIAL_EFFICIENCY,
        SIDE_LENGTH,
        VISCOSITY,
    )

    assert INITIAL_EFFICIENCY * crossing_time == pytest.approx(
        SIDE_LENGTH * VISCOSITY / INITIAL_ENSTROPHY
    )


@pytest.mark.parametrize("enstrophy", [0.0, -1.0])
def test_efficiency_integrals_require_positive_enstrophy(enstrophy: float) -> None:
    with pytest.raises(ValidationError):
        cumulative_critical_efficiency(
            enstrophy,
            FINAL_ENSTROPHY,
            SIDE_LENGTH,
            VISCOSITY,
        )


def test_crossing_time_requires_positive_initial_efficiency() -> None:
    with pytest.raises(ValidationError):
        monotone_efficiency_crossing_time(
            INITIAL_ENSTROPHY,
            0.0,
            SIDE_LENGTH,
            VISCOSITY,
        )


def test_endpoint_helpers_reject_unrepresentable_float_results() -> None:
    smallest_positive_float = float.fromhex("0x0.0000000000001p-1022")

    with pytest.raises(CriticalEfficiencyArithmeticError):
        cumulative_critical_efficiency(
            smallest_positive_float,
            FINAL_ENSTROPHY,
            SIDE_LENGTH,
            VISCOSITY,
        )
    with pytest.raises(CriticalEfficiencyArithmeticError):
        enstrophy_weighted_critical_efficiency(
            INITIAL_ENSTROPHY,
            FINAL_ENSTROPHY,
            sys.float_info.max,
            sys.float_info.max,
        )
    with pytest.raises(CriticalEfficiencyArithmeticError):
        monotone_efficiency_crossing_time(
            smallest_positive_float,
            smallest_positive_float,
            SIDE_LENGTH,
            VISCOSITY,
        )


def test_endpoint_helpers_avoid_representable_intermediate_underflow() -> None:
    cumulative = cumulative_critical_efficiency(
        1.0e-200,
        2.0e-200,
        1.0e-200,
        1.0e-200,
    )
    weighted = enstrophy_weighted_critical_efficiency(
        1.0e-300,
        1.0,
        1.0e-162,
        1.0e-162,
    )
    crossing_time = monotone_efficiency_crossing_time(
        1.0e-200,
        1.0e-200,
        1.0e-200,
        1.0e-200,
    )

    assert cumulative == pytest.approx(5.0e-201)
    assert weighted > 0.0
    assert crossing_time == pytest.approx(1.0)


def test_certified_datum_must_exit_increasing_efficiency_before_time_40() -> None:
    certificate = certify_local_persistence()
    side_length_upper = 2 * certificate.pi.upper
    initial_enstrophy_lower = certificate.u1.squared_lower / 2
    exit_time_upper = (
        side_length_upper
        * CERTIFIED_VISCOSITY
        / (certificate.initial_efficiency_lower * initial_enstrophy_lower)
    )

    assert type(exit_time_upper) is Fraction
    assert exit_time_upper < 40


def test_osgood_differential_bound_has_exact_kinetic_loss_constant() -> None:
    side_length = Fraction(2)
    viscosity = Fraction(3)
    enstrophy = Fraction(5)
    growth_control = Fraction(7)
    enstrophy_derivative = growth_control * enstrophy**2 / (side_length * viscosity)
    kinetic_energy_derivative = -2 * viscosity * enstrophy
    critical_efficiency = side_length * viscosity * enstrophy_derivative / enstrophy**2
    osgood_derivative = enstrophy_derivative / (enstrophy * growth_control)
    kinetic_loss_density = -kinetic_energy_derivative / (2 * side_length * viscosity**2)

    assert critical_efficiency == growth_control
    assert osgood_derivative == kinetic_loss_density == Fraction(5, 6)


@pytest.mark.parametrize(
    "kinetic_energy_loss",
    (0.0, 0.125, 0.5),
)
def test_logarithmic_osgood_bound_has_exact_double_exponential_form(
    kinetic_energy_loss: float,
) -> None:
    initial_enstrophy = 2.0
    coefficient = 3.0
    side_length = 5.0
    viscosity = 0.25
    exponent = coefficient * kinetic_energy_loss / (2.0 * side_length * viscosity**2)
    enstrophy_bound = initial_enstrophy * math.exp(math.exp(exponent) - 1.0)

    assert math.log(
        1.0 + math.log(enstrophy_bound / initial_enstrophy)
    ) / coefficient == pytest.approx(kinetic_energy_loss / (2.0 * side_length * viscosity**2))


def test_barrier_hypothesis_cancels_the_boundary_derivative_exactly() -> None:
    side_length = Fraction(2)
    viscosity = Fraction(3)
    enstrophy = Fraction(5)
    enstrophy_derivative = Fraction(7)
    barrier_coefficient = Fraction(11)
    critical_efficiency = side_length * viscosity * enstrophy_derivative / enstrophy**2
    q_boundary = barrier_coefficient * enstrophy_derivative**2 / critical_efficiency
    efficiency_derivative = side_length * viscosity * q_boundary / enstrophy**3
    barrier_derivative = barrier_coefficient * enstrophy_derivative / enstrophy

    assert critical_efficiency * q_boundary == (barrier_coefficient * enstrophy_derivative**2)
    assert efficiency_derivative == barrier_derivative


def test_cubic_enstrophy_bound_initializes_the_log_barrier_exactly() -> None:
    growth_constant = Fraction(2)
    side_length = Fraction(3)
    viscosity = Fraction(2)
    initial_enstrophy = Fraction(5)
    derivative_upper = growth_constant * viscosity**-3 * initial_enstrophy**3
    initial_efficiency_upper = side_length * viscosity * derivative_upper / initial_enstrophy**2
    barrier_coefficient = growth_constant * side_length * initial_enstrophy / viscosity**2

    assert initial_efficiency_upper == barrier_coefficient


def test_scalar_countermodel_satisfies_every_claimed_exact_identity() -> None:
    alpha = Fraction(3, 4)
    terminal_time = Fraction(16)
    amplitude = Fraction(2)
    viscosity = Fraction(1)
    side_length = Fraction(3)
    growth_constant = Fraction(1)
    terminal_kinetic_energy = Fraction(1)
    terminal_root = Fraction(2)
    roots = (Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2))

    total_enstrophy_integral = amplitude * terminal_root / (1 - alpha)
    assert total_enstrophy_integral == 16
    assert amplitude**2 >= (alpha * viscosity**3 * terminal_root**2 / growth_constant)

    for root in roots:
        time_to_blowup = root**4
        enstrophy = amplitude / root**3
        enstrophy_derivative = alpha * amplitude / root**7
        second_enstrophy_derivative = alpha * (alpha + 1) * amplitude / root**11
        kinetic_energy = terminal_kinetic_energy + 2 * viscosity * amplitude * root / (1 - alpha)
        root_derivative = -Fraction(1, 4 * root**3)
        kinetic_energy_derivative = 2 * viscosity * amplitude * root_derivative / (1 - alpha)
        q_value = enstrophy * second_enstrophy_derivative - 2 * enstrophy_derivative**2
        critical_efficiency = side_length * viscosity * enstrophy_derivative / enstrophy**2
        efficiency_derivative = side_length * viscosity * q_value / enstrophy**3

        assert 0 < time_to_blowup <= terminal_time
        assert kinetic_energy >= terminal_kinetic_energy
        assert kinetic_energy_derivative == -2 * viscosity * enstrophy
        assert enstrophy_derivative <= (growth_constant * viscosity**-3 * enstrophy**3)
        assert q_value == alpha * (1 - alpha) * amplitude**2 / root**14
        assert critical_efficiency == side_length * viscosity * alpha / (amplitude * root)
        assert efficiency_derivative == (
            side_length * viscosity * alpha * (1 - alpha) / (amplitude * root**5)
        )
        assert critical_efficiency > 0
        assert efficiency_derivative > 0
        assert q_value > 0

    blowup_roots = (Fraction(1), Fraction(1, 2), Fraction(1, 4))
    enstrophy_samples = tuple(amplitude / root**3 for root in blowup_roots)
    assert enstrophy_samples == (Fraction(2), Fraction(16), Fraction(128))


@pytest.mark.parametrize(
    "alpha",
    (Fraction(3, 5), Fraction(2, 3), Fraction(3, 4), Fraction(4, 5)),
)
def test_scalar_countermodel_positive_quantities_hold_across_admissible_alpha(
    alpha: Fraction,
) -> None:
    amplitude = Fraction(2)
    viscosity = Fraction(1)
    side_length = Fraction(3)
    enstrophy = amplitude
    enstrophy_derivative = alpha * amplitude
    second_enstrophy_derivative = alpha * (alpha + 1) * amplitude
    q_value = enstrophy * second_enstrophy_derivative - 2 * enstrophy_derivative**2
    critical_efficiency = side_length * viscosity * enstrophy_derivative / enstrophy**2
    efficiency_derivative = side_length * viscosity * q_value / enstrophy**3

    assert Fraction(1, 2) < alpha < 1
    assert q_value == alpha * (1 - alpha) * amplitude**2
    assert critical_efficiency == side_length * viscosity * alpha / amplitude
    assert efficiency_derivative == (side_length * viscosity * alpha * (1 - alpha) / amplitude)
    assert q_value > 0
    assert critical_efficiency > 0
    assert efficiency_derivative > 0


def test_osgood_proof_records_hypotheses_exact_constants_and_nonclaims() -> None:
    proof = " ".join(OSGOOD_PROOF.read_text().split())
    required_statements = (
        "F_g(r)",
        "K(s)-K(t)",
        "2 L nu^2",
        "exp(exp(C K(0)/(2 L nu^2))-1)",
        "A Q <= C0 (E')^2",
        "UNPROVED HYPOTHESIS",
        "27 / (8 pi^4)",
        "C0 = 27 L E0/(8 pi^4 nu^2)",
        "27 E0 K(0)/(16 pi^4 nu^4)",
        "source lines 456--499",
        "1/2 < alpha < 1",
        "does not prove the Navier--Stokes regularity problem",
        "critical-efficiency-barrier.md",
        "research/evidence-levels.md",
    )

    for statement in required_statements:
        assert statement in proof
