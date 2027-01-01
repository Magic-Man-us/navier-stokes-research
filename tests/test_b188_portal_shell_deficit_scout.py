from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.experiments import portal_shell_deficit_scout as b188

PILOT_PATH = (
    Path(__file__).parents[1] / "research/runs/b188-portal-shell-deficit-scout/b188-pilot.json"
)
PILOT_SHA256 = "a1607d428d605b162ff70f8e3bf85adc4dff8c7bef219e71dcdcddfa7b1a7819"


def fast_config() -> b188.B188PilotConfig:
    return b188.B188PilotConfig(candidates_per_stage=2, workers=1)


def test_staged_canonical_modes_are_conjugate_representatives() -> None:
    assert b188.STAGE_SHELLS[b188.ShellStage.UNIT_124] == (1, 2, 4)
    assert b188.STAGE_SHELLS[b188.ShellStage.UP_TO_6] == tuple(range(1, 7))
    assert b188.STAGE_SHELLS[b188.ShellStage.UP_TO_12] == tuple(range(1, 13))
    for stage in b188.ShellStage:
        modes = b188.canonical_modes(stage)
        assert modes
        assert len(modes) == len(set(modes))
        assert all(mode > (-mode[0], -mode[1], -mode[2]) for mode in modes)
        assert all(b188._mode_shell(mode) in b188.STAGE_SHELLS[stage] for mode in modes)


def test_constructed_fields_cover_the_target_shell_ratio_and_invariants() -> None:
    config = fast_config()
    for stage in b188.ShellStage:
        operators = b188._operators(config, config.grid_size)
        for index in range(config.candidates_per_stage):
            field = b188.construct_shell_field(
                operators,
                stage,
                index,
                config.candidates_per_stage,
                config.seed + tuple(b188.ShellStage).index(stage) * 10_000 + index,
            )
            audit = b188._audit_field(operators, field)
            assert audit.hermitian_error == 0.0
            assert audit.divergence_error < 1.0e-14
            assert audit.zero_mode_error == 0.0
            assert audit.strict_mask_error == 0.0


def test_deterministic_report_reconstructs_scalar_diagnostics() -> None:
    first = b188.run_b188_pilot(fast_config())
    second = b188.run_b188_pilot(fast_config())

    assert first == second
    assert len(first.candidates) == len(b188.ShellStage) * fast_config().candidates_per_stage
    assert len(first.refinements) == len(first.candidates)
    assert all(
        refinement.refinement_grid_size == fast_config().refinement_grid_size
        and refinement.refinement_strict_mask_error == 0.0
        and refinement.refinement_candidate.grid_size == fast_config().refinement_grid_size
        for refinement in first.refinements
    )
    assert first.near_hit_rechecks == ()
    assert all(1.0 <= candidate.x <= b188.MAX_TARGET_X + 1.0e-12 for candidate in first.candidates)
    assert all(
        candidate.lambda_ratio < b188.UNIFORM_DEFICIT_THRESHOLD for candidate in first.candidates
    )
    assert all(candidate.direct_recomputation_error < 1.0e-11 for candidate in first.candidates)
    assert all(math.isfinite(candidate.theta_supremum_estimate) for candidate in first.candidates)


def test_report_rejects_a_forged_scalar_ratio() -> None:
    report = b188.run_b188_pilot(fast_config())
    forged_candidate = report.candidates[0].model_copy(
        update={"lambda_ratio": report.candidates[0].lambda_ratio + 1.0}
    )
    forged = report.model_copy(update={"candidates": (forged_candidate, *report.candidates[1:])})

    with pytest.raises(ValidationError) as error:
        b188.B188PilotReport.model_validate_json(forged.model_dump_json(), strict=True)

    assert error.value.errors()[0]["loc"] == ("candidates", 0)


def test_real_lambda_falsifier_is_recorded_from_reconstructed_measurements(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(b188, "UNIFORM_DEFICIT_THRESHOLD", 1.0e-5)
    report = b188.run_b188_pilot(fast_config())

    validated = b188.B188PilotReport.model_validate_json(report.model_dump_json(), strict=True)

    assert validated.summary.uniform_deficit_falsified
    assert not validated.summary.portal_theta_falsified
    assert validated.summary.best_lambda_grid_size in {
        validated.config.grid_size,
        validated.config.refinement_grid_size,
        validated.config.near_hit_grid_size,
    }
    assert b188.falsification_flags(
        b188.UNIFORM_DEFICIT_THRESHOLD + b188.LAMBDA_FALSIFICATION_MARGIN + 1.0e-5,
        b188.THETA_FALSIFICATION_THRESHOLD + 1.0e-5,
    ) == (True, True)


def test_portal_endpoint_uses_exponential_sigma_relation_not_linear_cap() -> None:
    sigma = math.nextafter(1.0 / 3.0, 0.0)
    observed_rho = b188.rho_from_reference_at_sigma(float(b188.B184_PORTAL_UPPER), sigma)
    invalid_linear_cap = float(Fraction(4, 3) * b188.B184_PORTAL_UPPER)

    assert b188.PORTAL_RHO_UPPER_EXACT == Fraction(67, 48) * b188.B184_PORTAL_UPPER
    assert observed_rho > invalid_linear_cap
    assert Fraction.from_float(b188.PORTAL_RHO_UPPER) < b188.PORTAL_RHO_UPPER_EXACT
    assert Fraction.from_float(b188.SAFE_PORTAL_RHO) < b188.PORTAL_RHO_UPPER_EXACT


def test_candidate_mutation_matrix_is_rejected() -> None:
    report = b188.run_b188_pilot(fast_config())
    original = report.candidates[0]
    mutations: tuple[tuple[str, object], ...] = (
        ("random_seed", original.random_seed + 1),
        ("target_x", original.target_x + 0.1),
        ("shape_sha256", "0" * 64),
        ("theta_optimizer_rho", original.theta_optimizer_rho + 1.0),
        ("theta_supremum_estimate", original.theta_supremum_estimate + 1.0),
        ("direct_theta_at_safe_rho", original.direct_theta_at_safe_rho + 1.0),
        ("direct_recomputation_error", original.direct_recomputation_error + 1.0),
        ("shell_fractions", original.shell_fractions[:-1]),
    )
    for field_name, value in mutations:
        forged = original.model_copy(update={field_name: value})
        with pytest.raises(ValidationError):
            b188.B188Candidate.model_validate_json(forged.model_dump_json(), strict=True)


def test_refinement_mutation_matrix_is_rejected() -> None:
    report = b188.run_b188_pilot(fast_config())
    original = report.refinements[0]
    mutations: tuple[tuple[str, object], ...] = (
        ("refinement_lambda_ratio", original.refinement_lambda_ratio + 1.0),
        ("refinement_theta_supremum_estimate", original.refinement_theta_supremum_estimate + 1.0),
        ("refinement_strict_mask_error", 1.0),
        (
            "refinement_candidate",
            original.refinement_candidate.model_copy(
                update={"random_seed": original.refinement_candidate.random_seed + 1}
            ),
        ),
    )
    for field_name, value in mutations:
        forged = original.model_copy(update={field_name: value})
        with pytest.raises(ValidationError):
            b188.B188Refinement.model_validate_json(forged.model_dump_json(), strict=True)

    coordinated = original.model_copy(
        update={
            "baseline_grid_size": original.baseline_grid_size + 2,
            "baseline_lambda_ratio": original.baseline_lambda_ratio + 1.0,
            "lambda_absolute_difference": abs(
                original.baseline_lambda_ratio + 1.0 - original.refinement_lambda_ratio
            ),
        }
    )
    forged_report = report.model_copy(
        update={"refinements": (coordinated, *report.refinements[1:])}
    )
    with pytest.raises(ValidationError, match="refinement baseline grid drifted"):
        b188.B188PilotReport.model_validate_json(forged_report.model_dump_json(), strict=True)


def test_report_mutation_matrix_rejects_endpoint_and_configuration_drift() -> None:
    report = b188.run_b188_pilot(fast_config())
    mutations: tuple[tuple[str, object], ...] = (
        ("portal_rho_upper", math.nextafter(report.portal_rho_upper, math.inf)),
        ("safe_portal_rho", math.nextafter(report.safe_portal_rho, math.inf)),
        (
            "portal_rho_upper_exact",
            b188.ExactRational.from_fraction(b188.PORTAL_RHO_UPPER_EXACT + 1),
        ),
        ("config", report.config.model_copy(update={"seed": report.config.seed + 1})),
        ("refinements", report.refinements[:-1]),
    )
    for field_name, value in mutations:
        forged = report.model_copy(update={field_name: value})
        with pytest.raises(ValidationError):
            b188.B188PilotReport.model_validate_json(forged.model_dump_json(), strict=True)


def test_checked_in_pilot_is_strict_and_fresh() -> None:
    stored_bytes = PILOT_PATH.read_bytes()
    assert hashlib.sha256(stored_bytes).hexdigest() == PILOT_SHA256
    stored = b188.B188PilotReport.model_validate_json(stored_bytes, strict=True)
    fresh = b188.run_b188_pilot()

    assert stored == fresh
    assert stored_bytes == (fresh.model_dump_json(indent=2) + "\n").encode()


def test_truth_boundary_blocks_promotion() -> None:
    truth = b188.run_b188_pilot(fast_config()).truth

    assert truth.numerical_reconnaissance_only
    assert truth.strict_dealiasing_checked
    assert truth.direct_diagnostics_recomputed
    assert not truth.finite_shell_optimization_proved
    assert not truth.tail_bound_proved
    assert not truth.portal_contradiction_proved
    assert not truth.global_regularity_proved
    assert not truth.clay_problem_solved
    with pytest.raises(ValidationError):
        truth.model_validate({**truth.model_dump(), "clay_problem_solved": True})
