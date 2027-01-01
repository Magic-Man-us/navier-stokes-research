from __future__ import annotations

import hashlib
from fractions import Fraction
from math import pi
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b246_energy_normalized_galerkin as b246

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "research/runs/b246-energy-normalized-galerkin/b246-report.json"


def test_persisted_certificate_reconstructs_exactly() -> None:
    built = b246.build_b246_energy_normalized_galerkin()
    persisted = b246.B246EnergyNormalizedGalerkinReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == "ENERGY_NORMALIZED_GATE_PROVED_IDEAL_SAMPLES_TAIL_UNCONTROLLED"
    assert persisted.payload_sha256 == (
        "a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5"
    )
    assert hashlib.sha256(REPORT_PATH.read_bytes()).hexdigest() == (
        "6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4"
    )


def test_every_direct_dependency_is_sealed() -> None:
    dependencies = b246.build_b246_energy_normalized_galerkin().payload.dependencies

    assert dependencies.b227_source_sha256 == (
        "752573e8b3be58e5105b30e08fb7461074fa13e063258a3c65db26593048eec0"
    )
    assert dependencies.b233_source_sha256 == (
        "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
    )
    assert dependencies.b234_source_sha256 == (
        "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
    )
    assert dependencies.b244_source_sha256 == (
        "ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07"
    )
    assert dependencies.b245_source_sha256 == (
        "cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85"
    )
    assert dependencies.b245_commit == "1c3377ce66b33cfa398e8ceb25d843b6e7b9e0aa"


def test_exact_rational_demonstrator_has_the_required_primal_dual_signs() -> None:
    demonstrator = b246.build_b246_energy_normalized_galerkin().payload.exact_demonstrator
    beta = demonstrator.beta.as_fraction()
    transport = b246._fraction_matrix(demonstrator.normalized_transport_rows)
    source = b246._fraction_vector(demonstrator.source)
    primal = b246._fraction_vector(demonstrator.primal_response)
    dual = b246._fraction_vector(demonstrator.dual_response)
    primal_matrix = b246._matrix_subtract(b246._scaled_identity(beta), transport)
    dual_matrix = b246._matrix_add(b246._scaled_identity(beta), transport)
    primal_residual = b246._vector_subtract(
        source,
        b246._matrix_vector(primal_matrix, primal),
    )
    dual_residual = b246._vector_subtract(
        source,
        b246._matrix_vector(dual_matrix, dual),
    )

    assert primal_residual == (Fraction(0), Fraction(7, 2))
    assert dual_residual == (Fraction(0), Fraction(13, 2))
    assert demonstrator.exact_schur.as_fraction() == Fraction(103, 5)
    assert demonstrator.corrected_schur.as_fraction() == Fraction(23, 2)
    assert demonstrator.exact_remainder.as_fraction() == Fraction(91, 10)
    assert (
        demonstrator.exact_schur.as_fraction() - demonstrator.corrected_schur.as_fraction()
        == demonstrator.exact_remainder.as_fraction()
    )
    assert demonstrator.exact_remainder.as_fraction() == b246._dot(
        dual_residual,
        b246._solve_two_by_two(primal_matrix, primal_residual),
    )


def test_alias_family_is_invisible_to_the_grid_but_not_the_analytic_operator() -> None:
    alias = b246.build_b246_energy_normalized_galerkin().payload.sampled_tail_no_go
    frequency = alias.alias_frequency

    assert all((frequency * grid_index) % alias.vertical_grid == 0 for grid_index in range(8192))
    assert alias.horizontal_shift_set == (-1, 1)
    assert alias.input_mode == (1, 0)
    assert alias.selected_shift == (-1, 8192)
    assert alias.output_mode == (0, 8192)
    assert alias.exact_output_coefficient_magnitude.as_fraction() == 2048
    assert alias.diffusion_weighted_magnitude_squared.as_fraction() == Fraction(
        8_388_608,
        134_217_723,
    )
    assert alias.diffusion_weighted_magnitude_squared.as_fraction() > Fraction(1, 16)
    assert alias.ideal_exact_sampled_Q_values_zero
    assert alias.ideal_exact_sample_values_and_exact_dft_unchanged
    assert not alias.b234_binary64_sample_bytes_proved_unchanged
    assert not alias.ideal_exact_samples_uniformly_control_analytic_tail


def test_alias_claim_does_not_promote_to_b234_binary64_byte_identity() -> None:
    grid = 8192
    nodes = 2.0 * pi * np.arange(grid, dtype=np.float64) / grid
    sampled = np.sin(grid * nodes)

    assert np.count_nonzero(sampled) == 8191
    assert float(np.max(np.abs(sampled))) == pytest.approx(5.6346404724990115e-12)
    truth = b246.build_b246_energy_normalized_galerkin().payload.truth
    assert not truth.b234_binary64_sample_bytes_proved_unchanged_by_alias


def test_b245_numbers_are_only_a_diagnostic_boundary_for_the_directed_gate() -> None:
    diagnostic = b246.build_b246_energy_normalized_galerkin().payload.b245_diagnostic_boundary

    assert diagnostic.beta_times_margin == pytest.approx(7.56563177597209e-16)
    assert diagnostic.balanced_residual_target == pytest.approx(2.7505693548740213e-8)
    assert diagnostic.horizontal_only_product_to_margin_ratio == pytest.approx(744.5038129792787)
    assert diagnostic.primal_vertical_to_balanced_target_ratio == pytest.approx(216.3137779288273)
    assert diagnostic.dual_vertical_to_balanced_target_ratio == pytest.approx(219.7268204896164)
    assert not diagnostic.sampled_values_used_as_analytic_bounds


def test_fixed_horizontal_cutoff_does_not_exhaust_the_high_space() -> None:
    fixed_maximum_y_frequency = 129

    for maximum_z_frequency in (224, 288, 352, 416, 1024, 8192):
        assert abs((130, 0)[0]) > fixed_maximum_y_frequency
        assert abs((130, 0)[1]) <= maximum_z_frequency

    theorem = b246.build_b246_energy_normalized_galerkin().payload.theorem
    assert theorem.fixed_ny_vertical_limit == (
        "fixed_Ny_with_Nz_to_infinity_exhausts_only_a_vertical_strip_not_H_Q"
    )
    assert theorem.source_tail_norm_domains == (
        "kappa_N_and_epsilon_N_are_operator_norms_from_the_eight_dimensional_low_space_to_H_Q"
    )
    assert theorem.coupling_norm_domain == (
        "eta_N_is_the_high_to_high_operator_norm_from_Pi_N*H_Q_to_E_N*H_Q"
    )


def test_certificate_rejects_alias_and_report_digest_cotampering() -> None:
    report = b246.build_b246_energy_normalized_galerkin()
    tampered = report.model_dump()
    tampered_alias = tampered["payload"]["sampled_tail_no_go"]
    tampered_alias["exact_output_coefficient_magnitude"] = {
        "numerator": 2049,
        "denominator": 1,
    }
    tampered["payload_sha256"] = hashlib.sha256(
        report.payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="alias output coefficient drifted"):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(tampered, strict=True)

    digest_tampered = report.model_dump()
    digest_tampered["payload_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="report digest does not reconstruct"):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(digest_tampered, strict=True)


def test_frozen_payload_identity_is_independent_of_the_report_digest() -> None:
    report = b246.build_b246_energy_normalized_galerkin()
    diagnostic = report.payload.b245_diagnostic_boundary.model_copy(
        update={
            "beta_times_margin": float(
                np.nextafter(report.payload.b245_diagnostic_boundary.beta_times_margin, np.inf)
            )
        }
    )
    changed_payload = b246.B246Payload.model_construct(
        dependencies=report.payload.dependencies,
        theorem=report.payload.theorem,
        exact_demonstrator=report.payload.exact_demonstrator,
        sampled_tail_no_go=report.payload.sampled_tail_no_go,
        b245_diagnostic_boundary=diagnostic,
        truth=report.payload.truth,
    )
    tampered = report.model_dump()
    tampered["payload"] = changed_payload.model_dump()
    tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="frozen payload identity drifted"):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(
            tampered,
            strict=True,
        )


def test_certificate_rejects_dependency_and_theorem_statement_drift() -> None:
    report = b246.build_b246_energy_normalized_galerkin().model_dump()
    report["payload"]["dependencies"]["b227_source_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed dependency identities drifted"):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(report, strict=True)

    report = b246.build_b246_energy_normalized_galerkin().model_dump()
    report["payload"]["theorem"]["coupling_norm_domain"] = (
        "eta_N_is_only_an_eight_column_synthesis_norm"
    )
    with pytest.raises(ValidationError):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(report, strict=True)


def test_strict_schema_rejects_missing_and_extra_fields() -> None:
    report = b246.build_b246_energy_normalized_galerkin().model_dump()
    missing = report.copy()
    missing.pop("verdict")
    with pytest.raises(ValidationError):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(missing, strict=True)

    extra = report.copy()
    extra["claim"] = "Clay solved"
    with pytest.raises(ValidationError):
        b246.B246EnergyNormalizedGalerkinReport.model_validate(extra, strict=True)


def test_truth_boundary_stops_before_current_profile_or_kernel_claims() -> None:
    truth = b246.build_b246_energy_normalized_galerkin().payload.truth

    assert truth.energy_normalized_compact_galerkin_theorem_proved
    assert truth.jointly_exhausting_galerkin_schur_norm_convergence_proved
    assert truth.directed_finite_invertibility_gate_proved
    assert truth.ideal_uniform_samples_only_tail_control_no_go_proved_for_b233_class
    assert not truth.b234_binary64_sample_bytes_proved_unchanged_by_alias
    assert not truth.fixed_ny_vertical_ladder_exhausts_high_space
    assert not truth.b234_intended_analytic_profile_tail_directed
    assert not truth.b245_corrected_margin_directed
    assert not truth.b246_directed_gate_closed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
