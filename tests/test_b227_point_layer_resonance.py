from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b227_point_layer_resonance as b227

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATE = ROOT / "research/runs/b227-point-layer-resonance/b227-certificate.json"


def test_both_stress_zero_phases_have_positive_interval_certified_r4() -> None:
    certificate = b227.build_b227_point_layer_resonance_certificate()

    assert tuple(phase.phase for phase in certificate.phases) == (
        "theta0=+pi/4",
        "theta0=-pi/4",
    )
    for phase in certificate.phases:
        assert phase.left_phase_residual.lower.as_fraction() > 0
        assert phase.right_phase_residual.upper.as_fraction() < 0
        assert phase.theta_prime.upper.as_fraction() < 0
        assert phase.r4_at_b_equals_one.lower.as_fraction() > 0

    plus, minus = certificate.phases
    assert plus.root.as_interval() == (
        Fraction(22_810_110_266, 100_000_000_000),
        Fraction(22_810_110_267, 100_000_000_000),
    )
    assert minus.root.as_interval() == (
        Fraction(34_872_505_512, 100_000_000_000),
        Fraction(34_872_505_513, 100_000_000_000),
    )
    assert plus.r4_at_b_equals_one.lower.as_fraction() > Fraction(2, 1_000)
    assert minus.r4_at_b_equals_one.lower.as_fraction() > Fraction(2, 10_000)


def test_transcendental_inputs_and_directed_rounding_are_exact_rational_enclosures() -> None:
    certificate = b227.build_b227_point_layer_resonance_certificate()
    arithmetic = certificate.mathematics.arithmetic

    assert arithmetic.pi.as_interval() == b227.PI_ENCLOSURE
    assert arithmetic.sqrt_three_halves.as_interval() == b227.SQRT_THREE_HALVES_ENCLOSURE
    assert Fraction(3) < b227.PI_ENCLOSURE[0] < b227.PI_ENCLOSURE[1] < Fraction(22, 7)
    assert b227.SQRT_THREE_HALVES_ENCLOSURE[0] ** 2 < Fraction(3, 2)
    assert b227.SQRT_THREE_HALVES_ENCLOSURE[1] ** 2 > Fraction(3, 2)
    assert not arithmetic.binary_floating_point_used
    assert "10^-45" in arithmetic.directed_rounding


def test_persisted_certificate_strictly_replays_and_build_is_deterministic() -> None:
    first = b227.build_b227_point_layer_resonance_certificate()
    second = b227.build_b227_point_layer_resonance_certificate()
    persisted = b227.B227PointLayerResonanceCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )

    assert first == second == persisted
    assert first.mathematical_sha256 == (
        "69a549d81b2ed40874493d7e8d991026c32c4b8cabb29e85d4ecee698d67fb30"
    )


def test_phase_sign_mutation_is_rejected() -> None:
    phase = b227.build_b227_point_layer_resonance_certificate().phases[0]
    payload = phase.model_dump()
    payload["r4_at_b_equals_one"] = b227.RationalIntervalEvidence.from_interval(
        (Fraction(-1), Fraction(-1))
    )

    with pytest.raises(ValidationError, match="r4 is not certified strictly positive"):
        b227.PhaseResonanceEvidence.model_validate(payload, strict=True)


def test_finite_width_and_sobolev_truth_boundaries_remain_narrow() -> None:
    mathematics = b227.build_b227_point_layer_resonance_certificate().mathematics

    assert mathematics.finite_width.explicit_uniform_width_threshold_proved is False
    assert "for_each_fixed_admissible_rho" in mathematics.finite_width.conclusion
    assert mathematics.truth.finite_width_profilewise_persistence_proved
    assert not mathematics.truth.finite_width_uniform_numeric_threshold_proved
    assert mathematics.truth.x_exclusion_scope.startswith("only_s>=5/2")
    assert not mathematics.truth.lower_regularities_excluded
    assert not mathematics.truth.simultaneous_larger_system_excluded
    assert not mathematics.truth.stationary_root_constructed
    assert not mathematics.truth.continuation_proved
    assert not mathematics.truth.global_regularity_proved
    assert not mathematics.truth.clay_problem_solved
