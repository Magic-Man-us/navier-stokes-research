from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATE = (
    ROOT / "research" / "runs" / "b233-periodic-adjoint-feshbach" / "b233-certificate.json"
)


def test_builds_periodic_adjoint_feshbach_certificate() -> None:
    certificate = b233.build_b233_periodic_adjoint_feshbach_certificate()

    assert certificate.verdict == "PERIODIC_ADJOINT_INFINITE_TO_FINITE_REDUCTION_CERTIFIED"


def test_canonical_scaling_is_exact_and_singularly_perturbed() -> None:
    scaling = b233.build_b233_periodic_adjoint_feshbach_certificate().mathematics.scaling

    assert scaling.delta.as_fraction() == Fraction(1, 100)
    assert scaling.planar_amplitude.as_fraction() == Fraction(1, 10_000)
    assert scaling.low_response_amplitude.as_fraction() == Fraction(1, 1_000_000)
    assert scaling.beta.as_fraction() == Fraction(1, 100_000_000)
    assert scaling.spectral_value.as_fraction() == Fraction(5, 2)
    assert scaling.leading_advection_order == "delta^2"
    assert scaling.elliptic_order == "delta^4"
    assert not scaling.beta_dominant_neumann_series_available


def test_zero_delta_cannot_validate_a_tail_inverse_theorem() -> None:
    scaling = b233.build_b233_periodic_adjoint_feshbach_certificate().mathematics.scaling
    zero_delta = scaling.model_dump_json().replace(
        '"delta":{"numerator":1,"denominator":100}',
        '"delta":{"numerator":0,"denominator":1}',
        1,
    )

    with pytest.raises(ValidationError, match="canonical positive delta"):
        b233.CanonicalScalingLedger.model_validate_json(zero_delta)


def test_operator_hypotheses_and_reflection_boundary_are_fail_closed() -> None:
    operator = b233.build_b233_periodic_adjoint_feshbach_certificate().mathematics.operator

    assert operator.theorem_hypothesis_status == (
        "assumed_hypotheses_for_the_abstract_operator_theorem_not_verified_current_profile_data"
    )
    assert operator.assumed_coefficient_hypotheses == (
        "q_is_real_C_infinity_periodic_and_divergence_free"
    )
    assert operator.divergence_free_hypothesis == "partial_y_V+partial_z_Q=0"
    assert "Q_-p=Q_p_real" in operator.assumed_reflection_block_hypothesis
    assert operator.reflection_block_conclusion == (
        "L_beta_preserves_the_cosine_even_y_and_sine_odd_y_blocks"
    )


def test_low_mode_census_and_real_symmetry_dimensions_are_complete() -> None:
    coercivity = b233.build_b233_periodic_adjoint_feshbach_certificate().mathematics.coercivity
    modes = tuple((row.y_frequency, row.z_frequency) for row in coercivity.low_modes)

    assert modes == b233.LOW_MODES
    assert tuple(row.laplace_eigenvalue for row in coercivity.low_modes) == (
        1,
        1,
        1,
        1,
        2,
        2,
        2,
        2,
    )
    assert coercivity.low_complex_dimension == 8
    assert coercivity.low_physical_real_dimension == 8
    assert coercivity.cosine_block_real_dimension == 5
    assert coercivity.sine_block_real_dimension == 3
    assert coercivity.cosine_block_includes_y_mean_shell


def test_high_block_coercivity_and_inverse_bound_are_exact() -> None:
    coercivity = b233.build_b233_periodic_adjoint_feshbach_certificate().mathematics.coercivity

    assert coercivity.next_laplace_eigenvalue.as_fraction() == 4
    assert coercivity.high_gap.as_fraction() == Fraction(3, 2)
    assert coercivity.inverse_factor_before_beta.as_fraction() == Fraction(2, 3)
    assert b233.high_block_inverse_bound(Fraction(1, 10**8), Fraction(3, 2)) == Fraction(
        200_000_000,
        3,
    )


def test_exact_fourier_entry_has_the_adjoint_sign_and_skew_reverse() -> None:
    coefficient = (Fraction(7, 11), Fraction(5, 13))
    entry = b233.adjoint_advection_fourier_entry(
        2,
        -3,
        -2,
        5,
        coefficient,
    )
    reverse_entry = b233.adjoint_advection_fourier_entry(
        0,
        2,
        2,
        -5,
        (coefficient[0], -coefficient[1]),
    )

    assert entry == (Fraction(10, 13), Fraction(-14, 11))
    assert reverse_entry == (-entry[0], entry[1])


def test_zero_planar_shift_is_outside_the_displayed_block_formula() -> None:
    with pytest.raises(ValueError, match="requires a nonzero y shift"):
        b233.adjoint_advection_fourier_entry(
            1,
            2,
            0,
            3,
            (Fraction(5, 7), Fraction(11, 13)),
        )


def test_exact_feshbach_residual_gate_has_strict_rational_margin() -> None:
    defect = b233.feshbach_defect_upper_bound(
        Fraction(3),
        Fraction(1, 100),
        Fraction(1, 10),
        Fraction(3, 2),
    )
    lower = b233.certified_feshbach_lower_bound(
        Fraction(1, 2),
        Fraction(3),
        Fraction(1, 100),
        Fraction(1, 10),
        Fraction(3, 2),
    )

    assert defect == Fraction(1, 5)
    assert lower == Fraction(3, 10)


@pytest.mark.parametrize(
    ("beta", "gap", "message"),
    (
        (Fraction(0), Fraction(3, 2), "beta must be strictly positive"),
        (Fraction(1), Fraction(0), "spectral gap must be strictly positive"),
    ),
)
def test_nonpositive_tail_coercivity_input_is_rejected(
    beta: Fraction,
    gap: Fraction,
    message: str,
) -> None:
    with pytest.raises(b233.FeshbachGateError, match=message):
        b233.high_block_inverse_bound(beta, gap)


def test_nonstrict_or_negative_feshbach_inputs_are_rejected() -> None:
    with pytest.raises(b233.FeshbachGateError, match="norm bounds must be nonnegative"):
        b233.feshbach_defect_upper_bound(
            Fraction(-1),
            Fraction(0),
            Fraction(1),
            Fraction(1),
        )
    with pytest.raises(b233.FeshbachGateError, match=r"strict.*gate did not close"):
        b233.certified_feshbach_lower_bound(
            Fraction(1, 5),
            Fraction(3),
            Fraction(1, 100),
            Fraction(1, 10),
            Fraction(3, 2),
        )


def test_digest_replays_and_rejects_tampering() -> None:
    certificate = b233.build_b233_periodic_adjoint_feshbach_certificate()

    assert (
        b233.B233PeriodicAdjointFeshbachCertificate.model_validate_json(
            certificate.model_dump_json()
        )
        == certificate
    )
    tampered = certificate.model_dump_json().replace(
        certificate.mathematical_sha256,
        "0" * 64,
    )
    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b233.B233PeriodicAdjointFeshbachCertificate.model_validate_json(tampered)


def test_persisted_certificate_is_deterministic_and_scope_is_narrow() -> None:
    built = b233.build_b233_periodic_adjoint_feshbach_certificate()
    persisted = b233.B233PeriodicAdjointFeshbachCertificate.model_validate_json(
        CERTIFICATE.read_text(encoding="utf-8"),
        strict=True,
    )
    truth = built.mathematics.truth

    assert built == persisted
    assert truth.adjoint_sign_and_domain_proved
    assert truth.exact_low_mode_census_proved
    assert truth.compressed_infinite_tail_inverse_proved
    assert truth.exact_feshbach_equivalence_proved
    assert truth.rigorous_galerkin_residual_gate_proved
    assert not truth.current_profile_operator_hypotheses_verified
    assert not truth.explicit_smooth_finite_width_profile_selected
    assert not truth.current_profile_fourier_tail_enclosed
    assert not truth.current_profile_feshbach_matrix_enclosed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.planar_equations_closed
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
