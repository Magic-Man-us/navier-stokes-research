from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATE_PATH = (
    ROOT / "research" / "runs" / "b242-retained-grid-operator-enclosure" / "b242-certificate.json"
)


def test_persisted_certificate_replays_directed_profile_enclosure() -> None:
    built = b242.build_b242_retained_grid_operator_enclosure()
    persisted = b242.B242RetainedGridOperatorEnclosureReport.model_validate_json(
        CERTIFICATE_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == "RETAINED_GRID_OPERATOR_DEFECT_BELOW_1E_MINUS_8_CERTIFIED"
    assert persisted.payload_sha256 == (
        "2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5"
    )
    assert hashlib.sha256(CERTIFICATE_PATH.read_bytes()).hexdigest() == (
        "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"
    )


def test_profile_coefficient_moments_and_interval_digests_are_frozen() -> None:
    report = b242.build_b242_retained_grid_operator_enclosure()

    assert tuple(row.directed_fft_interval_sha256 for row in report.payload.profiles) == (
        "736618423358cb1b00f6a97fdfb282313f24f2b8e64c21a5a03c2842e502c75f",
        "91036fa6dfebc9c5f6baf9908f5bf397089329a15c701d18b4170deff2636810",
        "fec2b8a46816a2f4c33fdde925674b384536b1b4e324fab9b86718980bed8327",
    )
    assert tuple(
        float(row.maximum_coefficient_error.as_fraction()) for row in report.payload.profiles
    ) == pytest.approx((2.41856152086e-19, 8.132251e-24, 2.42364781653e-19))
    assert tuple(
        float(row.coefficient_error_zero_moment.as_fraction()) for row in report.payload.profiles
    ) == pytest.approx((5.3259842734333e-17, 2.472191019e-21, 5.3209077839683e-17))
    assert tuple(
        float(row.coefficient_error_first_moment.as_fraction()) for row in report.payload.profiles
    ) == pytest.approx((9.37819394699664e-14, 5.106955994301e-18, 9.363752376617612e-14))
    assert report.payload.errors.sampled_coefficient_operator_upper.as_fraction() == Fraction(
        103_142_333_124_947_813,
        24_000_000_000_000_000_000_000_000_000,
    )


def test_directed_fft_constant_sentinel_has_exact_normalization_and_sign() -> None:
    _, roots = b242._exact_profile_samples()
    constant = tuple((b242.FIXED_SCALE, b242.FIXED_SCALE) for _ in range(b242.VERTICAL_GRID))

    transformed = b242._directed_normalized_fft(constant, roots)

    assert transformed[0] == ((b242.FIXED_SCALE, b242.FIXED_SCALE), (0, 0))
    assert all(
        real[0] <= 0 <= real[1] and imaginary[0] <= 0 <= imaginary[1]
        for real, imaginary in transformed[1:]
    )


def test_signed_nyquist_wrap_and_convolution_geometry_are_exact() -> None:
    geometry = b242.build_b242_retained_grid_operator_enclosure().payload.geometry

    assert b242.signed_representative(4095) == 4095
    assert b242.signed_representative(4096) == -4096
    assert b242.signed_representative(-4096) == -4096
    assert b242.signed_representative(-4097) == 4095
    assert geometry.shift_difference_lower == -4096 - 224 == -4320
    assert geometry.shift_difference_upper == 4095 + 224 == 4319
    assert geometry.shift_difference_count == 8640
    assert geometry.shift_difference_absolute_sum == 18_662_400
    assert geometry.cyclic_representative_reuse_count == 448


def test_coefficient_moments_count_all_8640_true_shifts() -> None:
    coefficient_errors = tuple(Fraction(1) for _ in range(b242.VERTICAL_GRID))

    zero_moment, first_moment = b242._cyclic_coefficient_error_moments(coefficient_errors)

    expected_first_moment = sum(
        (
            abs(b242.signed_representative(frequency))
            for frequency in range(
                b242.SHIFT_DIFFERENCE_LOWER,
                b242.SHIFT_DIFFERENCE_UPPER + 1,
            )
        ),
        start=0,
    )
    assert zero_moment == b242.SHIFT_DIFFERENCE_COUNT == 8640
    assert first_moment == expected_first_moment


def test_exact_heat_alias_and_diffusion_bounds_close_display_caps() -> None:
    report = b242.build_b242_retained_grid_operator_enclosure()
    errors = report.payload.errors
    heat = b242.heat_truncation_operator_upper()
    alias = b242.cyclic_alias_operator_upper()
    diffusion = b242.diffusion_parameter_operator_upper()

    assert float(heat) == pytest.approx(2.6466907507854587e-41)
    assert float(alias) == pytest.approx(2.2278045302931853e-148)
    assert float(diffusion) == pytest.approx(1.0558047258903581e-20)
    assert heat < errors.heat_truncation_operator_upper.as_fraction() == Fraction(3, 10**41)
    assert alias < errors.cyclic_alias_operator_upper.as_fraction() == Fraction(3, 10**148)
    assert (
        diffusion < errors.diffusion_parameter_operator_upper.as_fraction() == Fraction(2, 10**20)
    )
    assert errors.heat_truncation_exact_bound_sha256 == b242._fraction_digest(heat)
    assert errors.cyclic_alias_exact_bound_sha256 == b242._fraction_digest(alias)
    assert errors.diffusion_parameter_exact_bound_sha256 == b242._fraction_digest(diffusion)
    assert float(errors.total_retained_operator_upper.as_fraction()) == pytest.approx(
        4.2975972335394926e-12
    )


def test_finite_geometric_closed_forms_match_independent_sums() -> None:
    ratio = b239.GEOMETRIC_RATIO_UPPER
    lower = 7
    upper = 23

    assert b242._finite_geometric_sum(lower, upper) == sum(
        (ratio**frequency for frequency in range(lower, upper + 1)),
        start=Fraction(),
    )
    assert b242._finite_geometric_first_moment(lower, upper) == sum(
        (frequency * ratio**frequency for frequency in range(lower, upper + 1)),
        start=Fraction(),
    )


def test_report_rejects_dependency_error_and_digest_cotampering() -> None:
    report = b242.build_b242_retained_grid_operator_enclosure()
    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b239_source_sha256"] = "0" * 64
    dependency_payload = report.payload.model_copy(
        update={
            "dependencies": report.payload.dependencies.model_copy(
                update={"b239_source_sha256": "0" * 64}
            )
        }
    )
    dependency_tampered["payload_sha256"] = hashlib.sha256(
        dependency_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="sealed dependencies drifted"):
        b242.B242RetainedGridOperatorEnclosureReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    error_tampered = report.model_dump()
    error_tampered["payload"]["errors"]["cyclic_alias_exact_bound_sha256"] = "0" * 64
    tampered_errors = report.payload.errors.model_copy(
        update={"cyclic_alias_exact_bound_sha256": "0" * 64}
    )
    error_payload = report.payload.model_copy(update={"errors": tampered_errors})
    error_tampered["payload_sha256"] = hashlib.sha256(
        error_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="exact cyclic-alias digest drifted"):
        b242.B242RetainedGridOperatorEnclosureReport.model_validate(
            error_tampered,
            strict=True,
        )


def test_report_rejects_profile_moment_total_and_digest_cotampering() -> None:
    report = b242.build_b242_retained_grid_operator_enclosure()
    original = report.payload.profiles[0]
    moment_delta = Fraction(1, b242.FIXED_SCALE)
    induced_delta = 2 * b242.FIXED_MAXIMUM_Z_FREQUENCY * moment_delta
    tampered_profile = original.model_copy(
        update={
            "coefficient_error_zero_moment": b227.ExactRational.from_fraction(
                original.coefficient_error_zero_moment.as_fraction() + moment_delta
            ),
            "induced_operator_upper": b227.ExactRational.from_fraction(
                original.induced_operator_upper.as_fraction() + induced_delta
            ),
        }
    )
    tampered_errors = report.payload.errors.model_copy(
        update={
            "sampled_coefficient_operator_upper": b227.ExactRational.from_fraction(
                report.payload.errors.sampled_coefficient_operator_upper.as_fraction()
                + induced_delta
            ),
            "total_retained_operator_upper": b227.ExactRational.from_fraction(
                report.payload.errors.total_retained_operator_upper.as_fraction() + induced_delta
            ),
        }
    )
    tampered_payload = report.payload.model_copy(
        update={
            "profiles": (tampered_profile, *report.payload.profiles[1:]),
            "errors": tampered_errors,
        }
    )
    tampered = report.model_dump()
    tampered["payload"] = tampered_payload.model_dump()
    tampered["payload_sha256"] = hashlib.sha256(
        tampered_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="directed profile evidence does not replay"):
        b242.B242RetainedGridOperatorEnclosureReport.model_validate(tampered, strict=True)


def test_truth_boundary_stops_before_binary_action_and_full_residual() -> None:
    payload = b242.build_b242_retained_grid_operator_enclosure().payload
    truth = payload.truth

    assert payload.operator.domain == "ell2_vectors_supported_in_abs_n_le_17_abs_m_le_224"
    assert payload.operator.codomain.endswith("vertical_frequency_in_G")
    assert payload.operator.cyclic_transport_multiplier == (
        "exact_m_minus_n_times_wrap_s_minus_m_over_ell"
    )
    assert not payload.operator.matrix_assembly_or_fft_action_included
    assert truth.infinite_heat_profile_to_96_term_profile_enclosed
    assert truth.exact_96_term_samples_to_binary_dft_coefficients_enclosed
    assert truth.cyclic_alias_on_retained_grid_enclosed
    assert truth.diffusion_parameter_rounding_enclosed
    assert truth.retained_grid_operator_difference_certified
    assert truth.exact_outside_grid_tail_from_b239_available
    assert not truth.numpy_transcendental_accuracy_assumed
    assert not truth.numpy_fft_accuracy_assumed
    assert not truth.binary_matrix_assembly_roundoff_certified
    assert not truth.binary_fft_action_roundoff_certified
    assert not truth.binary_candidate_action_roundoff_certified
    assert not truth.full_analytic_candidate_residual_certified
    assert not truth.normalized_cofinal_sequence_constructed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
