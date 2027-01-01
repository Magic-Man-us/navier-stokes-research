from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path
from typing import cast

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b259_rayleigh_current_balance as b259

type JsonObject = dict[str, object]

EXPECTED_SOURCE_SHA256 = "d2221a5e3cecde698d2a79a75fbe17be3a4e2cc03e5dda61ad46634437c8b8e2"
EXPECTED_REPORT_SHA256 = "87b500f2247d9961be6dbbd8d73df77f72a6384d9a3aea839099947f83e5e217"


def _mapping(value: object) -> JsonObject:
    assert isinstance(value, dict)
    return cast(JsonObject, value)


def _coefficient(
    polynomial: b259.FourierPolynomialEvidence,
    mode: int,
) -> b259.ExactComplex:
    return polynomial.as_exact().get(mode, b259.ZERO_COMPLEX)


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b259.B259RayleighCurrentBalanceReport.model_validate_json(
        b259.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b259.build_b259_rayleigh_current_balance()

    assert persisted == rebuilt
    assert b259.REPORT_PATH.read_text(encoding="utf-8") == (
        rebuilt.model_dump_json(indent=2) + "\n"
    )
    assert persisted.payload_sha256 == b259.PAYLOAD_SHA256
    assert hashlib.sha256(Path(b259.__file__).read_bytes()).hexdigest() == EXPECTED_SOURCE_SHA256
    assert hashlib.sha256(b259.REPORT_PATH.read_bytes()).hexdigest() == EXPECTED_REPORT_SHA256


def test_dependency_hashes_are_final_and_current() -> None:
    report = b259.build_b259_rayleigh_current_balance()

    assert report.payload.dependencies.plan_sha256 == b259.PLAN_SHA256
    assert report.payload.dependencies.proof_sha256 == b259.PROOF_SHA256
    assert hashlib.sha256(b259.PLAN_PATH.read_bytes()).hexdigest() == b259.PLAN_SHA256
    assert hashlib.sha256(b259.PROOF_PATH.read_bytes()).hexdigest() == b259.PROOF_SHA256


def test_l_minus_delta_block_sign_and_curl_equivalence_are_exact() -> None:
    block = b259.build_b259_rayleigh_current_balance().payload.block_sign

    assert block.stokes_operator == "L=-Delta"
    assert block.sample_determinant_magnitude == 5
    assert block.ansatz_subspace == "y_independent_zero_e2_poloidal"
    assert block.scalar_curl_equivalent_to_velocity_block_within_poloidal_subspace
    assert not block.general_y_independent_solenoidal_equivalence_claimed
    assert _coefficient(block.sample_q, 0) == (Fraction(-1), Fraction())
    assert _coefficient(block.sample_q, 1) == (Fraction(-2), Fraction())
    assert _coefficient(block.sample_v, 0) == (Fraction(-3, 2), Fraction())
    assert _coefficient(block.sample_curl_l_minus_lambda, 0) == (
        Fraction(3, 2),
        Fraction(),
    )
    assert _coefficient(block.sample_curl_dn, -2) == (Fraction(), Fraction(-3, 2))


def test_state_dependent_lambda_is_real_and_has_zero_linear_cross_term() -> None:
    routing = b259.build_b259_rayleigh_current_balance().payload.spectral_routing

    assert routing.lambda_is_real
    assert routing.support_intersection_empty
    assert routing.mass_cross_term.as_exact() == b259.ZERO_COMPLEX
    assert routing.stokes_cross_term.as_exact() == b259.ZERO_COMPLEX
    assert routing.first_variation.as_fraction() == 0
    assert routing.nonlinear_delta_lambda_stays_in_active_blocks


def test_current_identity_and_factor_four_normalization_are_computed() -> None:
    stress = b259.build_b259_rayleigh_current_balance().payload.stress

    assert _coefficient(stress.sample_current, 0) == (Fraction(1), Fraction())
    assert _coefficient(stress.sample_current, 1) == (Fraction(1, 2), Fraction())
    assert _coefficient(stress.sample_hermitian_stress, 0) == (Fraction(-2), Fraction())
    assert _coefficient(stress.sample_real_part_stress, 0) == (Fraction(-1, 2), Fraction())
    assert stress.sample_imaginary_rayleigh_quadratic.as_exact()
    assert (
        stress.sample_imaginary_rayleigh_quadratic.as_exact()
        == stress.sample_f_times_current_derivative.as_exact()
    )


def test_translated_base_pointwise_constraint_and_integrated_tautology_are_exact() -> None:
    payload = b259.build_b259_rayleigh_current_balance().payload
    translated = payload.translated_base
    constraint = payload.pointwise_constraint
    integrated = payload.integrated_tautology

    assert translated.mass.as_fraction() == 1
    assert translated.stokes_mass.as_fraction() == Fraction(5, 2)
    assert translated.lambda_zero.as_fraction() == Fraction(5, 2)
    assert _coefficient(translated.g_zero, 1) == (Fraction(3, 4), Fraction())
    assert _coefficient(translated.g_zero, 2) == (Fraction(3, 4), Fraction())
    assert (
        constraint.direct_translated_rhs.as_exact()
        == constraint.decomposed_translated_rhs.as_exact()
    )
    assert integrated.sample_a == 2
    assert integrated.sample_lambda.as_fraction() == Fraction(169, 38)
    assert integrated.sample_e_phi.as_fraction() == 9
    assert integrated.sample_a_phi.as_fraction() == 41
    assert integrated.sample_integrated_left.as_fraction() == Fraction(37, 19)
    assert integrated.sample_integrated_right.as_fraction() == Fraction(37, 19)
    assert integrated.state_dependent_constraint_is_tautological
    assert not integrated.frozen_lambda_a_two_exclusion_claimed
    assert not integrated.low_mode_energy_fraction_bound_claimed


def test_diameter_two_obstruction_uses_exact_high_frequency_coefficients() -> None:
    obstruction = b259.build_b259_rayleigh_current_balance().payload.diameter_two_obstruction

    assert _coefficient(obstruction.f_squared, 0) == (Fraction(1), Fraction())
    assert _coefficient(obstruction.f_squared, 3) == (Fraction(-1, 2), Fraction())
    assert _coefficient(obstruction.f_squared, 4) == (Fraction(1, 4), Fraction())
    assert _coefficient(obstruction.base_rhs_at_delta_zero, 4) == (
        Fraction(-3, 8),
        Fraction(),
    )
    assert obstruction.resulting_frequency_four_cosine_coefficient.as_fraction() == Fraction(-3, 4)
    assert obstruction.beta_hypothesis == "beta!=0"
    assert obstruction.isolated_pair_diameter_two_root_excluded_for_nonzero_a_and_beta
    assert not obstruction.beta_zero_case_claimed
    assert obstruction.b257_consecutive_three_level_support_included
    assert not obstruction.compensating_horizontal_blocks_included


def test_doubled_block_wronskian_sign_is_nontrivial_and_exact() -> None:
    doubled = b259.build_b259_rayleigh_current_balance().payload.doubled_block

    assert _coefficient(doubled.sample_wronskian, 1) == (Fraction(), Fraction(1))
    assert _coefficient(doubled.sample_doubled_vorticity, 1) == (
        Fraction(1),
        Fraction(),
    )
    assert doubled.separate_equation_required


def test_endogenous_kolmogorov_control_passes_and_external_lambda_fails() -> None:
    payload = b259.build_b259_rayleigh_current_balance().payload
    control = payload.kolmogorov_control
    sentinel = payload.external_lambda_sentinel

    assert control.endogenous_lambda.as_fraction() == 1
    assert control.rayleigh.as_exact() == {}
    assert control.viscous_vorticity.as_exact() == {}
    assert control.current.as_exact() == {}
    assert control.mean_source.as_exact() == {}
    assert control.doubled_wronskian.as_exact() == {}
    assert b259._nonlinear_field(b259._kolmogorov_field()) == {}
    assert b259._field_spectral_defect(b259._kolmogorov_field(), Fraction(1)) == {}
    assert control.stationary_for_every_beta
    assert sentinel.external_lambda.as_fraction() == 2
    assert sentinel.rayleigh.as_exact() == {}
    assert _coefficient(sentinel.viscous_vorticity, 0) == (Fraction(-1), Fraction())
    assert sentinel.mean_source.as_exact()
    assert sentinel.block_equation_fails
    assert sentinel.mean_equation_fails
    assert not sentinel.counterexample_to_endogenous_control


def test_terminal_truth_boundary_is_conservative() -> None:
    report = b259.build_b259_rayleigh_current_balance()
    truth = report.payload.truth

    assert report.status == "PROVEN_ANSATZ_SCOPED"
    assert report.applies_to_clay_case == "NONE"
    assert truth.proven_ansatz_scoped
    assert truth.applies_to_clay_case_none
    assert truth.modified_stationary_equation_not_ns
    assert truth.y_independent_2d
    assert truth.zero_e2_poloidal_subspace
    assert not truth.vortex_stretching_present
    assert truth.scalar_curl_block_equivalence_proved_only_in_poloidal_subspace
    assert not truth.general_y_independent_solenoidal_curl_equivalence_claimed
    assert truth.isolated_pair_vertical_support_diameter_at_most_two_excluded_for_beta_nonzero
    assert not truth.beta_zero_diameter_two_exclusion_claimed
    assert truth.b_series_terminal
    assert truth.no_b260_planned
    assert truth.stated_sobolev_and_piecewise_kernel_regularity_boundary_frozen
    assert not truth.unspecified_lower_regularity_product_claimed
    assert not truth.cross_block_fields_included
    assert not truth.isolated_pair_equations_solved
    assert not truth.near_kernel_bound_proved
    assert not truth.coercivity_proved
    assert not truth.general_stationary_root_constructed
    assert not truth.general_stationary_root_excluded
    assert not truth.trajectory_controlled
    assert not truth.three_dimensional_result_claimed
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


def test_dependency_math_and_truth_tampering_fail_closed() -> None:
    report = b259.build_b259_rayleigh_current_balance()

    dependency_tampered = report.model_dump()
    dependencies = _mapping(_mapping(dependency_tampered["payload"])["dependencies"])
    dependencies["proof_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependency ledger drifted"):
        b259.B259RayleighCurrentBalanceReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    determinant_tampered = report.model_dump()
    block = _mapping(_mapping(determinant_tampered["payload"])["block_sign"])
    block["sample_determinant_magnitude"] = 6
    with pytest.raises(ValidationError):
        b259.B259RayleighCurrentBalanceReport.model_validate(
            determinant_tampered,
            strict=True,
        )

    truth_tampered = report.model_dump()
    truth = _mapping(_mapping(truth_tampered["payload"])["truth"])
    truth["clay_problem_solved"] = True
    with pytest.raises(ValidationError):
        b259.B259RayleighCurrentBalanceReport.model_validate(
            truth_tampered,
            strict=True,
        )


def test_source_uses_exact_dependency_free_arithmetic() -> None:
    source = Path(b259.__file__).read_text(encoding="utf-8")

    assert "sympy" not in source.lower()
    assert "numpy" not in source.lower()
    assert "float(" not in source
    assert "complex(" not in source
    assert "BOOTSTRAP" not in source
