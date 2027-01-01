from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import fixed_shape_launch_gap_optimizer as b186

PILOT_PATH = (
    Path(__file__).parents[1]
    / "research/runs/b186-fixed-shape-launch-gap-optimizer/b186-pilot.json"
)
PILOT_SHA256 = "7d61dd24cdefdedb38b5249aaca63047e2fd379898c0301fbf81e4d7caebd664"


def test_nonpositive_stretching_has_only_an_unattained_negative_boundary_supremum() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(-1),
        dissipation=Fraction(1),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )

    assert certificate.optimizer_case is b186.OptimizerCase.NONPOSITIVE_STRETCHING
    assert certificate.rho_theta is None
    assert certificate.rho_theta_relation is b186.UpperRelation.NOT_APPLICABLE
    assert not certificate.supremum_attained
    assert certificate.boundary_gap_sign is b186.ExactSign.NEGATIVE
    assert certificate.all_admissible_launch_gaps_strictly_negative
    assert not certificate.admissible_launch_contact_exists

    zero = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(0),
        dissipation=Fraction(1),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )
    assert zero.optimizer_case is b186.OptimizerCase.NONPOSITIVE_STRETCHING
    assert zero.rho_theta is None


def test_positive_stretching_interior_optimizer_is_exact() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(1),
        dissipation=Fraction(1),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )

    assert certificate.optimizer_case is b186.OptimizerCase.INTERIOR
    assert certificate.rho_theta is not None
    assert certificate.rho_theta.as_fraction() == Fraction(16, 9)
    assert certificate.rho_theta_relation is b186.UpperRelation.LESS
    assert certificate.supremum_attained
    assert certificate.attaining_rho == certificate.rho_theta
    assert certificate.exact_interior_gap is not None
    assert certificate.exact_interior_gap.as_fraction() == Fraction(27, 256) - 1
    assert certificate.boundary_gap_sign is None
    assert certificate.all_admissible_launch_gaps_strictly_negative


def test_strict_upper_boundary_reports_a_supremum_not_a_maximum() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(1, 2),
        dissipation=Fraction(1),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )

    assert certificate.optimizer_case is b186.OptimizerCase.STRICT_UPPER_BOUNDARY
    assert certificate.rho_theta is not None
    assert certificate.rho_theta.as_fraction() == Fraction(64, 9)
    assert certificate.rho_theta_relation is b186.UpperRelation.GREATER
    assert not certificate.supremum_attained
    assert certificate.attaining_rho is None
    assert certificate.boundary_gap_sign is b186.ExactSign.NEGATIVE
    assert certificate.all_admissible_launch_gaps_strictly_negative


def test_rho_theta_equal_to_upper_is_unattained_and_zero_boundary_is_not_a_contact() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(4),
        dissipation=Fraction(3),
        gamma=Fraction(1),
        upper_ratio=Fraction(1),
    )

    assert certificate.rho_theta is not None
    assert certificate.rho_theta.as_fraction() == 1
    assert certificate.rho_theta_relation is b186.UpperRelation.EQUAL
    assert certificate.optimizer_case is b186.OptimizerCase.STRICT_UPPER_BOUNDARY
    assert not certificate.supremum_attained
    assert certificate.boundary_gap_sign is b186.ExactSign.ZERO
    assert certificate.all_admissible_launch_gaps_strictly_negative
    assert not certificate.admissible_launch_contact_exists


def test_boundary_positive_supremum_implies_an_admissible_contact() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(2, 3),
        dissipation=Fraction(1),
        gamma=Fraction(1, 100),
        upper_ratio=Fraction(4),
    )

    assert certificate.rho_theta_relation is b186.UpperRelation.EQUAL
    assert certificate.boundary_gap_sign is b186.ExactSign.POSITIVE
    assert certificate.admissible_launch_contact_exists
    assert not certificate.all_admissible_launch_gaps_strictly_negative


def test_strictly_beyond_upper_zero_supremum_remains_contact_free() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(29, 50),
        dissipation=Fraction(1),
        gamma=Fraction(1, 100),
        upper_ratio=Fraction(4),
    )

    assert certificate.rho_theta_relation is b186.UpperRelation.GREATER
    assert certificate.boundary_gap_sign is b186.ExactSign.ZERO
    assert certificate.all_admissible_launch_gaps_strictly_negative
    assert not certificate.admissible_launch_contact_exists


def test_strictly_beyond_upper_positive_supremum_has_a_contact() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(3, 5),
        dissipation=Fraction(1),
        gamma=Fraction(1, 100),
        upper_ratio=Fraction(4),
    )

    assert certificate.rho_theta_relation is b186.UpperRelation.GREATER
    assert certificate.boundary_gap_sign is b186.ExactSign.POSITIVE
    assert certificate.admissible_launch_contact_exists


def test_interior_zero_is_an_attained_tangential_contact() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(2),
        dissipation=Fraction(1),
        gamma=Fraction(27, 16),
        upper_ratio=Fraction(4),
    )

    assert certificate.optimizer_case is b186.OptimizerCase.INTERIOR
    assert certificate.exact_interior_gap is not None
    assert certificate.exact_interior_gap.as_fraction() == 0
    assert certificate.supremum_attained
    assert certificate.admissible_launch_contact_exists


def test_shape_amplitude_rescaling_preserves_optimizer_and_gap() -> None:
    base = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(1),
        dissipation=Fraction(1),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )
    scaled = b186.certify_exact_optimizer(
        enstrophy=Fraction(9),
        stretching=Fraction(27),
        dissipation=Fraction(9),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )

    assert scaled.rho_theta == base.rho_theta
    assert scaled.exact_interior_gap == base.exact_interior_gap


def test_sign_flip_selects_the_positive_stretching_orientation() -> None:
    assert b186.preferred_orientation(-3.0) == -1
    assert b186.preferred_orientation(3.0) == 1
    assert b186.preferred_orientation(0.0) == 1


def test_exact_model_rejects_a_self_certified_false_branch() -> None:
    certificate = b186.certify_exact_optimizer(
        enstrophy=Fraction(1),
        stretching=Fraction(1),
        dissipation=Fraction(1),
        gamma=Fraction(1),
        upper_ratio=Fraction(4),
    )

    with pytest.raises(ValidationError) as error:
        b186.ExactLaunchGapCertificate.model_validate(
            {
                **certificate.model_dump(),
                "optimizer_case": b186.OptimizerCase.STRICT_UPPER_BOUNDARY,
            }
        )

    assert error.value.errors()[0]["loc"] == ()


def test_observational_replay_decouples_rho_and_matches_direct_diagnostics() -> None:
    report = b186.build_b186_observational_report()

    assert report.schema_version == "b186-fixed-shape-launch-gap-optimizer-v1"
    assert len(report.rays) == b186.OBSERVATIONAL_CANDIDATE_COUNT
    assert tuple(ray.candidate_index for ray in report.rays) == tuple(
        range(b186.OBSERVATIONAL_CANDIDATE_COUNT)
    )
    assert report.summary.raw_positive_stretching_count == 33
    assert report.summary.strict_upper_boundary_count == 64
    assert report.summary.interior_count == 0
    assert report.summary.best_candidate_index == 24
    assert report.summary.best_boundary_gap == pytest.approx(-12.52287522181031)
    assert report.summary.maximum_analytic_direct_gap_error < 1.0e-10
    assert report.summary.maximum_viscosity_gap_difference < 1.0e-10
    assert all(ray.oriented_stretching >= 0.0 for ray in report.rays)
    assert all(
        ray.optimizer_case is b186.OptimizerCase.STRICT_UPPER_BOUNDARY for ray in report.rays
    )
    assert all(
        ray.exact_binary64_boundary_gap_sign is b186.ExactSign.NEGATIVE for ray in report.rays
    )
    assert all(
        ray.safe_endpoint_ratio < report.exact_upper_ratio.as_fraction() for ray in report.rays
    )
    assert all(ray.safe_endpoint_analytic_gap < 0.0 for ray in report.rays)
    assert all(
        Fraction.from_float(ray.direct_ratio_at_viscosity_0_01)
        < report.exact_upper_ratio.as_fraction()
        for ray in report.rays
    )
    assert all(
        Fraction.from_float(ray.direct_ratio_at_viscosity_1)
        < report.exact_upper_ratio.as_fraction()
        for ray in report.rays
    )
    assert all(math.isfinite(ray.rho_theta) for ray in report.rays)


def test_checked_in_pilot_strictly_validates_and_is_the_fresh_byte_replay() -> None:
    stored_bytes = PILOT_PATH.read_bytes()
    assert hashlib.sha256(stored_bytes).hexdigest() == PILOT_SHA256

    stored = b186.B186ObservationalReport.model_validate_json(stored_bytes, strict=True)
    fresh = b186.build_b186_observational_report()

    assert stored == fresh
    assert stored_bytes == (fresh.model_dump_json(indent=2) + "\n").encode()


def test_observational_ray_rejects_coordinated_gap_forgery_with_stale_errors() -> None:
    stored = b186.B186ObservationalReport.model_validate_json(PILOT_PATH.read_bytes(), strict=True)
    original = stored.rays[0]
    forged_ray = original.model_copy(
        update={
            "safe_endpoint_analytic_gap": original.safe_endpoint_analytic_gap + 1.0,
            "direct_gap_at_viscosity_0_01": original.direct_gap_at_viscosity_0_01 + 1.0,
            "direct_gap_at_viscosity_1": original.direct_gap_at_viscosity_1 + 1.0,
        }
    )
    forged = stored.model_copy(update={"rays": (forged_ray, *stored.rays[1:])})

    with pytest.raises(ValidationError) as error:
        b186.B186ObservationalReport.model_validate_json(forged.model_dump_json(), strict=True)

    assert error.value.errors()[0]["loc"] == ("rays", 0)


def test_observational_ray_reconstructs_every_derived_evidence_field() -> None:
    stored = b186.B186ObservationalReport.model_validate_json(PILOT_PATH.read_bytes(), strict=True)
    original = stored.rays[0]
    mutations: tuple[tuple[str, object], ...] = (
        ("selected_orientation", -1),
        ("oriented_stretching", original.oriented_stretching + 1.0),
        ("optimizer_case", b186.OptimizerCase.INTERIOR),
        ("rho_theta", original.rho_theta + 1.0),
        ("exact_binary64_boundary_gap_sign", b186.ExactSign.POSITIVE),
        ("safe_endpoint_ratio", math.nextafter(original.safe_endpoint_ratio, 0.0)),
        (
            "boundary_supremum_float_estimate",
            original.boundary_supremum_float_estimate + 1.0,
        ),
        ("safe_endpoint_analytic_gap", original.safe_endpoint_analytic_gap + 1.0),
        (
            "analytic_direct_error_at_viscosity_0_01",
            original.analytic_direct_error_at_viscosity_0_01 + 1.0,
        ),
        (
            "analytic_direct_error_at_viscosity_1",
            original.analytic_direct_error_at_viscosity_1 + 1.0,
        ),
        ("viscosity_gap_difference", original.viscosity_gap_difference + 1.0),
    )

    for field_name, forged_value in mutations:
        forged_ray = original.model_copy(update={field_name: forged_value})
        forged = stored.model_copy(update={"rays": (forged_ray, *stored.rays[1:])})
        with pytest.raises(ValidationError) as error:
            b186.B186ObservationalReport.model_validate_json(forged.model_dump_json(), strict=True)
        assert error.value.errors()[0]["loc"] == ("rays", 0), field_name


def test_observational_report_reconstructs_shared_schedule_configuration() -> None:
    stored = b186.B186ObservationalReport.model_validate_json(PILOT_PATH.read_bytes(), strict=True)
    first = stored.rays[0]
    forged_seed = first.model_copy(update={"random_seed": first.random_seed + 1})
    mutations: tuple[tuple[str, object], ...] = (
        (
            "exact_upper_ratio",
            b186.ExactRational.from_fraction(b186.B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER + 1),
        ),
        (
            "safe_binary64_endpoint_ratio",
            math.nextafter(stored.safe_binary64_endpoint_ratio, 0.0),
        ),
        ("viscosities", (0.02, 1.0)),
        ("rays", stored.rays[:-1]),
        ("rays", (forged_seed, *stored.rays[1:])),
    )

    for field_name, forged_value in mutations:
        forged = stored.model_copy(update={field_name: forged_value})
        with pytest.raises(ValidationError) as error:
            b186.B186ObservationalReport.model_validate_json(forged.model_dump_json(), strict=True)
        assert error.value.errors()[0]["loc"] == (), field_name


def test_truth_boundary_cannot_promote_launch_reconnaissance() -> None:
    truth = b186.build_b186_observational_report().truth

    assert truth.symbolic_fixed_shape_calculus_exact
    assert truth.binary64_branch_classification_exact_for_recorded_coefficients
    assert truth.observational_replay_only
    assert not truth.fourier_coefficients_rigorously_enclosed
    assert not truth.finite_family_launch_theorem_proved
    assert not truth.dynamics_evaluated
    assert not truth.trajectory_reachability_proved
    assert not truth.first_contact_proved
    assert not truth.continuation_proved
    assert not truth.global_regularity_proved
    assert not truth.clay_problem_solved
    with pytest.raises(ValidationError):
        truth.model_validate({**truth.model_dump(), "clay_problem_solved": True})
