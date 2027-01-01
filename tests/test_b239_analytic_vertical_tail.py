from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b239_analytic_vertical_tail as b239

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATE_PATH = (
    ROOT / "research" / "runs" / "b239-analytic-vertical-tail" / "b239-certificate.json"
)
B238_REPORT_PATH = ROOT / "research" / "runs" / "b238-vertical-cutoff-replay" / "b238-report.json"


def test_builds_exact_analytic_vertical_tail_certificate() -> None:
    certificate = b239.build_b239_analytic_vertical_tail_certificate()

    assert certificate.verdict == "ANALYTIC_VERTICAL_TAIL_BELOW_1E_MINUS_152_CERTIFIED"
    assert b239.normalized_vertical_tail_upper() < Fraction(5_773, 10**156)
    assert certificate.mathematics.tail.theorem_upper.as_fraction() == Fraction(1, 10**152)


def test_profile_majorants_reconstruct_from_elementary_rational_bounds() -> None:
    profile = b239.build_b239_analytic_vertical_tail_certificate().mathematics.profile

    assert profile.mass_elementary_lower.as_fraction() == Fraction(112, 27_775)
    assert profile.mass_elementary_lower.as_fraction() > profile.mass_lower.as_fraction()
    assert profile.point_response_sum_upper.as_fraction() == Fraction(
        62_639_900_652_151,
        346_058_511_799_000,
    )
    assert profile.point_response_sum_upper.as_fraction() < Fraction(3, 16)
    assert profile.q_rho_upper.as_fraction() == Fraction(1, 4)
    assert profile.f_rho_elementary_upper.as_fraction() == Fraction(29_700, 9_751)
    assert profile.f_rho_elementary_upper.as_fraction() < Fraction(31, 10)
    assert profile.c_rho_elementary_upper.as_fraction() == Fraction(155, 8) < 20
    assert profile.shift_one_coefficient_upper.as_fraction() == 350_000
    assert profile.shift_two_coefficient_upper.as_fraction() == Fraction(1, 4_000_000)
    assert profile.shift_three_coefficient_upper.as_fraction() == 350_000
    assert not profile.binary_floating_point_used


def test_signed_fft_endpoint_asymmetry_is_preserved() -> None:
    geometry = b239.build_b239_analytic_vertical_tail_certificate().mathematics.geometry

    assert geometry.signed_grid_lower == -4096
    assert geometry.signed_grid_upper == 4095
    assert geometry.positive_profile_shift_start == 4095 + 1 - 128 == 3968
    assert geometry.negative_profile_shift_start == 1 - (-4096) - 128 == 3969
    assert int(geometry.positive_profile_shift_start) != int(geometry.negative_profile_shift_start)


def test_support_bound_extends_monotonically_through_ny17() -> None:
    bounds = tuple(
        b239.normalized_vertical_tail_upper_for(maximum_y_frequency)
        for maximum_y_frequency in (13, 15, 17)
    )

    assert bounds[0] == b239.normalized_vertical_tail_upper()
    assert bounds[0] < bounds[1] < bounds[2] < Fraction(1, 10**152)


def test_support_bound_recomputes_signed_geometry_as_nz_increases() -> None:
    bounds = tuple(
        b239.normalized_vertical_tail_upper_for_support(17, maximum_z_frequency)
        for maximum_z_frequency in (128, 192, 224)
    )

    assert b239.omitted_profile_shift_starts(128) == (3968, 3969)
    assert b239.omitted_profile_shift_starts(192) == (3904, 3905)
    assert b239.omitted_profile_shift_starts(224) == (3872, 3873)
    assert bounds[0] < bounds[1] < bounds[2] < Fraction(1, 10**148)


def test_geometric_moment_formulas_are_exact() -> None:
    ratio = Fraction(2, 3)
    first_index = 4
    finite_zero_sum = sum((ratio**index for index in range(first_index, 200)), Fraction())
    finite_first_sum = sum(
        (index * ratio**index for index in range(first_index, 200)),
        Fraction(),
    )

    assert finite_zero_sum < b239.geometric_zero_moment(ratio, first_index)
    assert finite_first_sum < b239.geometric_first_moment(ratio, first_index)
    assert b239.geometric_zero_moment(ratio, first_index) == Fraction(16, 27)
    assert b239.geometric_first_moment(ratio, first_index) == Fraction(32, 9)


@pytest.mark.parametrize("ratio", (Fraction(), Fraction(1), Fraction(3, 2)))
def test_invalid_geometric_ratios_are_rejected(ratio: Fraction) -> None:
    with pytest.raises(ValueError, match="strictly between zero and one"):
        b239.geometric_zero_moment(ratio, 1)
    with pytest.raises(ValueError, match="strictly between zero and one"):
        b239.geometric_first_moment(ratio, 1)


def test_certificate_rejects_tail_and_source_cotampering() -> None:
    certificate = b239.build_b239_analytic_vertical_tail_certificate()
    source_tampered = certificate.model_dump()
    source_tampered["mathematics"]["geometry"]["source_report_sha256"] = "0" * 64
    source_tampered["mathematical_sha256"] = hashlib.sha256(
        certificate.mathematics.model_copy(
            update={
                "geometry": certificate.mathematics.geometry.model_copy(
                    update={"source_report_sha256": "0" * 64}
                )
            }
        )
        .model_dump_json()
        .encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="sealed B238 source digest"):
        b239.B239AnalyticVerticalTailCertificate.model_validate(source_tampered, strict=True)

    tail_tampered = certificate.model_dump()
    tail_tampered["mathematics"]["tail"]["exact_normalized_bound_sha256"] = "0" * 64
    tail_mathematics = certificate.mathematics.model_copy(
        update={
            "tail": certificate.mathematics.tail.model_copy(
                update={"exact_normalized_bound_sha256": "0" * 64}
            )
        }
    )
    tail_tampered["mathematical_sha256"] = hashlib.sha256(
        tail_mathematics.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="exact normalized tail digest"):
        b239.B239AnalyticVerticalTailCertificate.model_validate(tail_tampered, strict=True)


def test_persisted_certificate_and_b238_source_are_frozen() -> None:
    built = b239.build_b239_analytic_vertical_tail_certificate()
    persisted = b239.B239AnalyticVerticalTailCertificate.model_validate_json(
        CERTIFICATE_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert hashlib.sha256(B238_REPORT_PATH.read_bytes()).hexdigest() == b239.B238_REPORT_SHA256


def test_truth_boundary_separates_the_tail_theorem_from_the_open_operator_gate() -> None:
    truth = b239.build_b239_analytic_vertical_tail_certificate().mathematics.truth

    assert truth.exact_rational_arithmetic_only
    assert truth.analytic_infinite_profile_vertical_tail_certified
    assert truth.applies_to_every_nonzero_input_supported_in_b238_rectangle
    assert truth.signed_fft_endpoint_asymmetry_preserved
    assert not truth.b238_binary64_candidate_coefficients_needed_for_this_bound
    assert not truth.sampled_96_term_profile_resolved_coefficients_enclosed
    assert not truth.sampled_profile_to_analytic_infinite_profile_difference_enclosed
    assert not truth.full_analytic_operator_residual_enclosed
    assert not truth.cofinal_joint_cutoff_sequence_constructed
    assert not truth.adjoint_kernel_proved
    assert not truth.external_source_incompatibility_proved
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
