from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import b244_primal_dual_schur_preflight as b244

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "research/runs/b244-primal-dual-schur-preflight/b244-report.json"


def test_persisted_preflight_replays_exactly() -> None:
    built = b244.build_b244_primal_dual_schur_preflight()
    persisted = b244.B244PrimalDualSchurPreflightReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == "PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED"
    assert persisted.payload_sha256 == (
        "2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd"
    )
    assert hashlib.sha256(REPORT_PATH.read_bytes()).hexdigest() == (
        "95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1"
    )


def test_exact_primal_dual_theorem_constants_are_frozen() -> None:
    payload = b244.build_b244_primal_dual_schur_preflight().payload
    theorem = payload.theorem

    assert theorem.beta.as_fraction() == Fraction(1, 10**8)
    assert theorem.high_gap.as_fraction() == Fraction(3, 2)
    assert theorem.global_inverse_bound.as_fraction() == Fraction(200_000_000, 3)
    assert theorem.exact_remainder == "F-F_pd=R_dagger_star*B_inverse*R"
    assert theorem.global_bound.startswith("norm(F-F_pd)<=2/(3*beta)")
    assert theorem.weighted_bound.startswith("norm(F-F_pd)<=1/beta")
    assert theorem.exact_theorem_proved
    assert payload.configuration.primal_coordinate_solve == (
        "B_N*Z_N=Q_N*L*P=-K_N_and_Y_hat_N=-Z_N"
    )
    assert payload.configuration.dual_response_solve == ("B_N_star*W_hat_N=(P*L*Q_N)_star=K_N")


def test_primal_dual_remainder_identity_on_independent_complex_matrices() -> None:
    generator = np.random.default_rng(244)
    low_dimension = 3
    high_dimension = 7
    raw = generator.normal(size=(high_dimension, high_dimension))
    raw = raw + 1j * generator.normal(size=(high_dimension, high_dimension))
    skew = raw - raw.conjugate().T
    diffusion = np.diag(np.arange(2.0, 9.0))
    block = diffusion - skew
    cross = generator.normal(size=(high_dimension, low_dimension))
    cross = cross + 1j * generator.normal(size=(high_dimension, low_dimension))
    low = generator.normal(size=(low_dimension, low_dimension))
    low = low + 1j * generator.normal(size=(low_dimension, low_dimension))
    primal = generator.normal(size=(high_dimension, low_dimension))
    primal = primal + 1j * generator.normal(size=(high_dimension, low_dimension))
    dual = generator.normal(size=(high_dimension, low_dimension))
    dual = dual + 1j * generator.normal(size=(high_dimension, low_dimension))

    primal_residual = cross - block @ primal
    dual_residual = cross - block.conjugate().T @ dual
    exact = low + cross.conjugate().T @ np.linalg.solve(block, cross)
    corrected = low + cross.conjugate().T @ primal + dual.conjugate().T @ primal_residual
    remainder = dual_residual.conjugate().T @ np.linalg.solve(block, primal_residual)

    assert np.allclose(exact - corrected, remainder, rtol=2e-14, atol=2e-13)


def test_weighted_remainder_bound_on_independent_accretive_block() -> None:
    generator = np.random.default_rng(245)
    beta = 0.37
    high_dimension = 6
    low_dimension = 3
    weights = np.arange(1.5, 7.5)
    diffusion = np.diag(weights)
    raw = generator.normal(size=(high_dimension, high_dimension))
    raw = raw + 1j * generator.normal(size=(high_dimension, high_dimension))
    skew = raw - raw.conjugate().T
    block = beta * diffusion - skew
    primal_residual = generator.normal(size=(high_dimension, low_dimension))
    primal_residual = primal_residual + 1j * generator.normal(size=(high_dimension, low_dimension))
    dual_residual = generator.normal(size=(high_dimension, low_dimension))
    dual_residual = dual_residual + 1j * generator.normal(size=(high_dimension, low_dimension))

    remainder = dual_residual.conjugate().T @ np.linalg.solve(block, primal_residual)
    inverse_sqrt = 1.0 / np.sqrt(weights)
    primal_weighted = inverse_sqrt[:, None] * primal_residual
    dual_weighted = inverse_sqrt[:, None] * dual_residual
    bound = np.linalg.norm(dual_weighted, ord=2) * np.linalg.norm(primal_weighted, ord=2) / beta

    assert np.linalg.norm(remainder, ord=2) <= bound * (1.0 + 1e-13)


def test_full_exterior_residuals_defeat_the_square_only_gate() -> None:
    evidence = b244.build_b244_primal_dual_schur_preflight().payload.numerical

    assert evidence.primal.interior_frobenius < 2e-15
    assert evidence.dual.interior_frobenius < 2e-15
    assert evidence.primal.exterior_operator_norm == pytest.approx(0.0053674667549776746)
    assert evidence.dual.exterior_operator_norm == pytest.approx(0.005391141934265471)
    assert evidence.primal.sampled_residual_operator_norm >= (
        evidence.primal.exterior_operator_norm
    )
    assert evidence.dual.sampled_residual_operator_norm >= evidence.dual.exterior_operator_norm
    assert evidence.primal.weighted_horizontal_operator_norm > (
        4 * evidence.primal.weighted_vertical_operator_norm
    )
    assert evidence.dual.weighted_horizontal_operator_norm > (
        4 * evidence.dual.weighted_vertical_operator_norm
    )


def test_sampled_model_product_proxies_exceed_frozen_margin() -> None:
    schur = b244.build_b244_primal_dual_schur_preflight().payload.numerical.schur

    assert schur.corrected_singular_values_descending[-1] == pytest.approx(1.890250530004722e-8)
    assert schur.correction_operator_norm < 8e-17
    assert schur.sampled_model_global_product_proxy == pytest.approx(1929.1183402357296)
    assert schur.sampled_model_weighted_product_proxy == pytest.approx(0.7412742052956819)
    assert schur.sampled_model_global_proxy_to_corrected_margin_ratio == pytest.approx(
        1.0205622533172418e11
    )
    assert schur.sampled_model_weighted_proxy_to_corrected_margin_ratio == pytest.approx(
        39_215_659.169466294
    )
    assert not schur.sampled_model_global_proxy_below_margin
    assert not schur.sampled_model_weighted_proxy_below_margin


def test_report_rejects_theorem_numerical_and_truth_cotampering() -> None:
    report = b244.build_b244_primal_dual_schur_preflight()

    theorem = report.payload.theorem.model_copy(
        update={"global_inverse_bound": report.payload.theorem.beta}
    )
    theorem_payload = report.payload.model_copy(update={"theorem": theorem})
    theorem_tampered = report.model_dump()
    theorem_tampered["payload"] = theorem_payload.model_dump()
    theorem_tampered["payload_sha256"] = hashlib.sha256(
        theorem_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="inverse constant drifted"):
        b244.B244PrimalDualSchurPreflightReport.model_validate(
            theorem_tampered,
            strict=True,
        )

    numerical = report.payload.numerical.model_copy(
        update={
            "schur": report.payload.numerical.schur.model_copy(
                update={"sampled_model_weighted_product_proxy": 1e-12}
            )
        }
    )
    numerical_payload = report.payload.model_copy(update={"numerical": numerical})
    numerical_tampered = report.model_dump()
    numerical_tampered["payload"] = numerical_payload.model_dump()
    numerical_tampered["payload_sha256"] = hashlib.sha256(
        numerical_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        b244.B244PrimalDualSchurPreflightReport.model_validate(
            numerical_tampered,
            strict=True,
        )

    truth = report.payload.truth.model_copy(update={"current_adjoint_kernel_decided": True})
    truth_payload = report.payload.model_copy(update={"truth": truth})
    truth_tampered = report.model_dump()
    truth_tampered["payload"] = truth_payload.model_dump()
    truth_tampered["payload_sha256"] = hashlib.sha256(
        truth_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        b244.B244PrimalDualSchurPreflightReport.model_validate(truth_tampered, strict=True)


def test_truth_boundary_stops_at_an_exact_method_and_failed_binary_preflight() -> None:
    truth = b244.build_b244_primal_dual_schur_preflight().payload.truth

    assert truth.primal_dual_schur_identity_proved
    assert truth.diffusion_weighted_refinement_proved
    assert truth.binary64_preflight_replayed
    assert truth.full_exterior_residuals_included_on_signed_grid
    assert not truth.square_only_residual_used_for_gate
    assert not truth.analytic_profile_residuals_directed
    assert not truth.numerical_singular_values_directed
    assert not truth.sampled_model_proxy_used_as_analytic_bound
    assert not truth.global_gate_closed
    assert not truth.weighted_gate_closed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
