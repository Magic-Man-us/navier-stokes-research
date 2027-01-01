from __future__ import annotations

import zipfile
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from hashlib import sha256
from math import nextafter, tau
from multiprocessing import get_context
from pathlib import Path
from sys import float_info

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.diagnostics import advective_cfl
from ns_persistence.experiments import g1_taylor_green_calibration as g1_runner
from ns_persistence.models import (
    FixedStepIntegrationConfig,
    G1ArtifactDigest,
    G1BalanceLedger,
    G1BalancePrefix,
    G1CalibrationConfig,
    G1CalibrationPayload,
    G1CalibrationReport,
    G1ComparisonRow,
    G1DiagnosticSample,
    G1FixtureEvidence,
    G1GateVerdict,
    G1IntegrationConfig,
    G1InvariantDefectEvidence,
    G1Provenance,
    G1RunLedger,
    G1Scope,
    G1StateArchiveMetadata,
    G1TemporalRefinementRow,
    G1TerminalDifferenceEvidence,
    ModeNetworkParameters,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    ArtifactPath,
    DealiasConvention,
    FinalTime,
    FourierVelocityField,
    G1Quantity,
    G1RefinementKind,
    G1RunKind,
    GatePassedFlag,
    HelicitySign,
    IntegrationStepCount,
    RunStatus,
    Sha256Digest,
    StepIndex,
    TimeStep,
    WorkerCount,
)

type TemporaryDirectory = Path

G1_RETAINED_DIVERGENCE_UPPER_BOUNDS = (
    ("g1-tg-n128-h", 5.675511825707298e-17),
    ("g1-tg-n64-h", 6.730576898714935e-17),
    ("g1-tg-n64-h2", 6.348302892218434e-17),
    ("g1-tg-n64-h4", 6.345066498112863e-17),
    ("g1-inviscid-h", 2.383457133724159e-19),
    ("g1-inviscid-h2", 2.3836589524468837e-19),
    ("g1-inviscid-h4", 2.3232117327916013e-19),
)
G1_MISSING_REPLAY_ARTIFACTS = (
    "pydantic_inventory.json",
    "research/b233-pydantic-inventory.json",
    "research/b233-python-inventory.json",
    "research/runs/g1-taylor-green-calibration/g1-inviscid-h/g1-inviscid-h-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-inviscid-h/g1-inviscid-h-retained-states.npz",
    "research/runs/g1-taylor-green-calibration/g1-inviscid-h2/g1-inviscid-h2-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-inviscid-h2/g1-inviscid-h2-retained-states.npz",
    "research/runs/g1-taylor-green-calibration/g1-inviscid-h4/g1-inviscid-h4-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-inviscid-h4/g1-inviscid-h4-retained-states.npz",
    "research/runs/g1-taylor-green-calibration/g1-tg-n128-h/g1-tg-n128-h-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-tg-n128-h/g1-tg-n128-h-retained-states.npz",
    "research/runs/g1-taylor-green-calibration/g1-tg-n64-h/g1-tg-n64-h-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-tg-n64-h/g1-tg-n64-h-retained-states.npz",
    "research/runs/g1-taylor-green-calibration/g1-tg-n64-h2/g1-tg-n64-h2-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-tg-n64-h2/g1-tg-n64-h2-retained-states.npz",
    "research/runs/g1-taylor-green-calibration/g1-tg-n64-h4/g1-tg-n64-h4-retained-states.json",
    "research/runs/g1-taylor-green-calibration/g1-tg-n64-h4/g1-tg-n64-h4-retained-states.npz",
)


def _fixture_digest(path: ArtifactPath) -> Sha256Digest:
    return sha256(path.encode("utf-8")).hexdigest()


def _viscous_config() -> G1IntegrationConfig:
    return G1IntegrationConfig(
        run_id="g1-tg-n64-h",
        run_kind=G1RunKind.TAYLOR_GREEN,
        grid_size=64,
        viscosity=0.01,
        side_length=tau,
        seed=0,
        final_time=8.0,
        time_step=0.0025,
        step_count=3200,
        saved_prefix_stride=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _fixed_step_config(
    final_time: FinalTime,
    time_step: TimeStep,
    step_count: IntegrationStepCount,
) -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=12,
        viscosity=0.01,
        side_length=1.0,
        seed=0,
        active_bandwidth=1,
        final_time=final_time,
        time_step=time_step,
        step_count=step_count,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _canonical_calibration_config() -> G1CalibrationConfig:
    taylor_green_runs = (
        G1IntegrationConfig(
            run_id="g1-tg-n128-h",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=128,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.0025,
            step_count=3200,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        _viscous_config(),
        G1IntegrationConfig(
            run_id="g1-tg-n64-h2",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=64,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.00125,
            step_count=6400,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-tg-n64-h4",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=64,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.000625,
            step_count=12800,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
    )
    inviscid_runs = (
        G1IntegrationConfig(
            run_id="g1-inviscid-h",
            run_kind=G1RunKind.INVISCID_ORACLE,
            grid_size=24,
            viscosity=0.0,
            side_length=tau,
            seed=0,
            active_bandwidth=1,
            final_time=0.2,
            time_step=0.01,
            step_count=20,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-inviscid-h2",
            run_kind=G1RunKind.INVISCID_ORACLE,
            grid_size=24,
            viscosity=0.0,
            side_length=tau,
            seed=0,
            active_bandwidth=1,
            final_time=0.2,
            time_step=0.005,
            step_count=40,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-inviscid-h4",
            run_kind=G1RunKind.INVISCID_ORACLE,
            grid_size=24,
            viscosity=0.0,
            side_length=tau,
            seed=0,
            active_bandwidth=1,
            final_time=0.2,
            time_step=0.0025,
            step_count=80,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
    )
    return G1CalibrationConfig(
        schema_version="g1-calibration-config-v2",
        taylor_green_source="taylor_green_sin_cos_v1",
        inviscid_network_parameters=ModeNetworkParameters(
            genuinely_3d_energy_fraction=0.2,
            new_mode_energy_share=0.4,
            relative_phase_radians=0.75,
            vertical_helicity=HelicitySign.POSITIVE,
            oblique_helicity=HelicitySign.NEGATIVE,
        ),
        dealias_convention=DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD,
        taylor_green_runs=taylor_green_runs,
        inviscid_runs=inviscid_runs,
        parseval_relative_tolerance=1.0e-10,
        divergence_relative_tolerance=1.0e-12,
        dimensional_floor_fraction=1.0e-14,
        denominator_floor=1.0e-30,
        kinetic_budget_residual_limit=1.0e-2,
        enstrophy_budget_residual_limit=1.0e-2,
        derivative_identity_relative_tolerance=1.0e-10,
        lu_doering_ratio_ceiling=1.0,
        cfl_ceiling=0.4,
        temporal_absolute_factor=1.0e-10,
        temporal_order_minimum=3.5,
        temporal_fine_relative_tolerance=1.0e-4,
        spatial_curve_relative_tolerance=1.0e-3,
        nonlinear_peak_ratio_minimum=1.6,
        nonlinear_derivative_margin_fraction=1.0e-6,
        nonlinear_shell_fraction_minimum=1.0e-2,
        nonlinear_peak_side_interval_count=2,
        initial_shell_squared_radius=3,
        invariant_floor_epsilon_factor=256.0,
    )


def _short_viscous_config() -> G1IntegrationConfig:
    return G1IntegrationConfig(
        run_id="g1-short",
        run_kind=G1RunKind.TAYLOR_GREEN,
        grid_size=12,
        viscosity=0.1,
        side_length=tau,
        seed=0,
        final_time=0.2,
        time_step=0.1,
        step_count=2,
        saved_prefix_stride=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _sample(step_index: StepIndex) -> G1DiagnosticSample:
    return G1DiagnosticSample(
        step_index=step_index,
        physical_time=0.1 * step_index,
        kinetic_energy=1.0,
        enstrophy=1.0,
        helicity=0.0,
        palinstrophy=1.0,
        vortex_stretching=0.0,
        kinetic_energy_derivative=-0.2,
        enstrophy_derivative_fourier=-0.1,
        enstrophy_derivative_direct=-0.1,
        divergence_relative_error=0.0,
        maximum_stage_cfl=0.01,
        outside_initial_shell_enstrophy_fraction=0.0,
        lu_doering_ratio=-0.01,
    )


def _failed_sample(config: G1IntegrationConfig) -> G1DiagnosticSample:
    inviscid = config.run_kind is G1RunKind.INVISCID_ORACLE
    derivative = 0.0 if inviscid else -config.viscosity
    return G1DiagnosticSample(
        step_index=0,
        physical_time=0.0,
        kinetic_energy=1.0,
        enstrophy=1.0,
        helicity=-0.5 if inviscid else 0.0,
        palinstrophy=1.0,
        vortex_stretching=0.0,
        kinetic_energy_derivative=-2.0 * config.viscosity,
        enstrophy_derivative_fourier=derivative,
        enstrophy_derivative_direct=derivative,
        divergence_relative_error=0.0,
        maximum_stage_cfl=0.01,
        outside_initial_shell_enstrophy_fraction=None if inviscid else 0.0,
        lu_doering_ratio=None if inviscid else -0.01,
    )


def _failed_payload() -> G1CalibrationPayload:
    config = _canonical_calibration_config()
    configured_runs = (*config.taylor_green_runs, *config.inviscid_runs)
    runs = tuple(
        G1RunLedger(
            config=run,
            execution_completed=False,
            failure_step_index=1,
            failure_reason="intentional typed-boundary fixture",
            samples=(_failed_sample(run),),
            balances=None,
            artifact_paths=tuple(
                sorted(
                    (
                        f"research/runs/g1/{run.run_id}/{run.run_id}-retained-states.json",
                        f"research/runs/g1/{run.run_id}/{run.run_id}-retained-states.npz",
                    )
                )
            ),
            archive_sha256=_fixture_digest(
                f"research/runs/g1/{run.run_id}/{run.run_id}-retained-states.npz"
            ),
            metadata_sha256=_fixture_digest(
                f"research/runs/g1/{run.run_id}/{run.run_id}-retained-states.json"
            ),
            wall_time_seconds=0.1,
        )
        for run in configured_runs
    )
    comparisons = tuple(
        G1ComparisonRow(
            run_id=run.config.run_id,
            rung="G1",
            run_kind=run.config.run_kind,
            final_time=run.config.final_time,
            viscosity=run.config.viscosity,
            grid_size=run.config.grid_size,
            time_step=run.config.time_step,
            dealias_convention=DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD,
            execution_completed=False,
            maximum_stage_cfl=0.01,
            maximum_divergence_relative_error=0.0,
            maximum_derivative_identity_relative_error=0.0,
            maximum_kinetic_budget_residual=None,
            maximum_enstrophy_budget_residual=None,
            maximum_lu_doering_ratio=(
                None if run.config.run_kind is G1RunKind.INVISCID_ORACLE else -0.01
            ),
            wall_time_seconds=0.1,
            status=RunStatus.FAILED,
        )
        for run in runs
    )
    artifact_paths = (
        *(path for run in runs for path in run.artifact_paths),
        "research/runs/g1/g1-taylor-green-calibration-config.json",
        "research/runs/g1/g1-taylor-green-calibration-ledger.md",
    )
    artifacts = tuple(
        G1ArtifactDigest(path=path, sha256=_fixture_digest(path)) for path in sorted(artifact_paths)
    )
    verdict = G1GateVerdict(
        taylor_green_parseval=True,
        taylor_green_initial_enstrophy=True,
        taylor_green_initial_helicity=True,
        strict_alias_sentinel=True,
        finite_states=False,
        cfl=False,
        projected_divergence=False,
        kinetic_energy_budget=False,
        enstrophy_budget=False,
        kinetic_derivative_identity=True,
        enstrophy_derivative_identity=False,
        lu_doering_tripwire=False,
        temporal_kinetic_energy=False,
        temporal_enstrophy=False,
        spatial_kinetic_energy=False,
        spatial_enstrophy=False,
        interior_enstrophy_peak=False,
        enstrophy_peak_growth=False,
        enstrophy_derivative_sign_change=False,
        off_initial_shell_transfer=False,
        inviscid_nonzero_helicity=True,
        inviscid_energy_conservation=False,
        inviscid_helicity_conservation=False,
        numerical_gate_margins=True,
        artifact_record_complete=True,
        passed=False,
    )
    return G1CalibrationPayload(
        scope=G1Scope(
            claim="internally calibrated periodic solver",
            evidence_level="E2",
            clay_door="none",
            classification="calibration",
            equation="unmodified incompressible Navier-Stokes",
            domain="periodic cube [0,2pi)^3",
            dimension=3,
            force="zero",
            continuum_convergence_proved=False,
            singularity_proved=False,
            clay_problem_solved=False,
        ),
        config=config,
        fixtures=G1FixtureEvidence(
            taylor_green_kinetic_energy_relative_error=0.0,
            taylor_green_enstrophy_relative_error=0.0,
            taylor_green_helicity_absolute_error=0.0,
            kinetic_derivative_fixture_relative_error=0.0,
            enstrophy_derivative_fixture_relative_error=0.0,
            adversarial_cutoff_alias_magnitude=0.0,
        ),
        runs=runs,
        refinements=(),
        comparisons=comparisons,
        verdict=verdict,
        provenance=G1Provenance(
            checkpoint_run_id="g1-taylor-green-calibration",
            checkpoint_artifact_directory="research/runs/g1",
            timestamp=datetime(2026, 9, 2, tzinfo=UTC),
            git_revision="0" * 40,
            branch_or_detached="test",
            tags=(),
            dirty_paths=(),
            python_version="3.13",
            numpy_version="2",
            pydantic_version="2",
            project_version="test",
            requested_worker_count=1,
            worker_count=1,
            commands=(
                "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "
                "NUMEXPR_NUM_THREADS=1 uv run python -m "
                "ns_persistence.experiments.g1_taylor_green_calibration "
                "--output-directory research/runs/g1 --workers 1",
            ),
            artifacts=artifacts,
        ),
    )


def test_g1_integration_config_is_a_typed_boundary() -> None:
    viscous = _viscous_config()
    inviscid_payload = viscous.model_dump()
    inviscid_payload.update(
        run_id="g1-inviscid-h",
        run_kind=G1RunKind.INVISCID_ORACLE,
        grid_size=24,
        viscosity=0.0,
        final_time=0.2,
        time_step=0.01,
        step_count=20,
    )
    inviscid = G1IntegrationConfig.model_validate(inviscid_payload, strict=True)

    assert viscous.final_time == 8.0
    assert inviscid.viscosity == 0.0
    assert inviscid.run_kind is G1RunKind.INVISCID_ORACLE


def test_fixed_step_config_rejects_nonfinite_expected_final_time() -> None:
    with pytest.raises(ValidationError, match="expected final time must be finite"):
        _fixed_step_config(
            final_time=1.0e308,
            time_step=1.0e308,
            step_count=2,
        )


def test_fixed_step_config_preserves_finite_32_ulp_schedule_boundary() -> None:
    last_accepted_time_step = nextafter(1.0, 2.0, steps=32)
    first_rejected_time_step = nextafter(last_accepted_time_step, 2.0)

    accepted = _fixed_step_config(
        final_time=1.0,
        time_step=last_accepted_time_step,
        step_count=1,
    )

    assert accepted.time_step == last_accepted_time_step
    with pytest.raises(ValidationError, match="final time must equal"):
        _fixed_step_config(
            final_time=1.0,
            time_step=first_rejected_time_step,
            step_count=1,
        )


def test_g1_integration_config_rejects_kind_viscosity_mismatch() -> None:
    invalid_cases = (
        (G1RunKind.TAYLOR_GREEN, 0.0, "positive viscosity"),
        (G1RunKind.INVISCID_ORACLE, 0.01, "zero viscosity"),
    )
    for run_kind, viscosity, message in invalid_cases:
        payload = _viscous_config().model_dump()
        payload.update(run_kind=run_kind, viscosity=viscosity)

        with pytest.raises(ValidationError, match=message):
            G1IntegrationConfig.model_validate(payload, strict=True)


def test_g1_integration_config_rejects_schedule_or_normalization_drift() -> None:
    invalid_cases = (
        ("final_time", 7.0, "final time"),
        ("step_count", 3199, "durable Simpson prefix"),
        ("saved_prefix_stride", 4, "prefix stride two"),
        ("archive_replay_relative_tolerance", 1.0e-10, "archive replay tolerance"),
        ("archive_invariant_replay_epsilon_factor", 64.0, "invariant replay epsilon"),
        ("seed", 1, "seed zero"),
        ("side_length", 1.0, "side length"),
    )
    for field_name, invalid_value, message in invalid_cases:
        payload = _viscous_config().model_dump()
        payload[field_name] = invalid_value

        with pytest.raises(ValidationError, match=message):
            G1IntegrationConfig.model_validate(payload, strict=True)


def test_g1_integration_config_rejects_unknown_and_bool_numeric_inputs() -> None:
    unknown_payload = _viscous_config().model_dump()
    unknown_payload["unknown_gate"] = True
    bool_payload = _viscous_config().model_dump()
    bool_payload["grid_size"] = True

    with pytest.raises(ValidationError, match="extra_forbidden"):
        G1IntegrationConfig.model_validate(unknown_payload, strict=True)
    with pytest.raises(ValidationError, match="int_type"):
        G1IntegrationConfig.model_validate(bool_payload, strict=True)


def test_g1_integration_config_json_round_trip_is_lossless() -> None:
    config = _viscous_config()

    assert (
        G1IntegrationConfig.model_validate_json(
            config.model_dump_json(),
            strict=True,
        )
        == config
    )


def test_g1_calibration_config_freezes_production_schedule_and_thresholds() -> None:
    config = _canonical_calibration_config()

    assert g1_runner.frozen_g1_calibration_config() == config
    assert G1CalibrationConfig.model_validate_json(config.model_dump_json(), strict=True) == config

    threshold_payload = config.model_dump()
    threshold_payload["cfl_ceiling"] = 0.5
    with pytest.raises(ValidationError, match="thresholds drifted"):
        G1CalibrationConfig.model_validate(threshold_payload, strict=True)

    schedule_payload = config.model_dump()
    changed_runs = list(schedule_payload["taylor_green_runs"])
    changed_runs[0] = {**changed_runs[0], "run_id": "g1-tg-renamed"}
    schedule_payload["taylor_green_runs"] = tuple(changed_runs)
    with pytest.raises(ValidationError, match="schedule drifted"):
        G1CalibrationConfig.model_validate(schedule_payload, strict=True)


def test_g1_run_ledger_accepts_complete_execution_and_seals_early_abort() -> None:
    config = _short_viscous_config()
    balance = G1BalanceLedger(
        run_id=config.run_id,
        prefixes=(
            G1BalancePrefix(
                step_index=2,
                physical_time=0.2,
                integrated_enstrophy=0.2,
                integrated_vortex_stretching=0.0,
                integrated_palinstrophy=0.2,
                kinetic_energy_residual=0.0,
                enstrophy_residual=0.0,
            ),
        ),
    )
    completed = G1RunLedger(
        config=config,
        execution_completed=True,
        failure_step_index=None,
        failure_reason=None,
        samples=(_sample(0), _sample(1), _sample(2)),
        balances=balance,
        artifact_paths=(
            "research/g1-short/g1-short-retained-states.json",
            "research/g1-short/g1-short-retained-states.npz",
        ),
        archive_sha256="0" * 64,
        metadata_sha256="1" * 64,
        wall_time_seconds=1.0,
    )
    aborted = G1RunLedger(
        config=config,
        execution_completed=False,
        failure_step_index=1,
        failure_reason="nonfinite stage",
        samples=(_sample(0),),
        balances=None,
        artifact_paths=(
            "research/g1-short/g1-short-retained-states.json",
            "research/g1-short/g1-short-retained-states.npz",
        ),
        archive_sha256="0" * 64,
        metadata_sha256="1" * 64,
        wall_time_seconds=0.1,
    )

    assert completed.samples[-1].step_index == config.step_count
    assert aborted.failure_step_index == 1

    invalid_payload = completed.model_dump()
    invalid_payload["samples"] = invalid_payload["samples"][:-1]
    with pytest.raises(ValidationError, match="terminal sample"):
        G1RunLedger.model_validate(invalid_payload, strict=True)


def test_g1_artifact_paths_and_gate_conjunction_are_hostile_to_drift() -> None:
    artifact = G1ArtifactDigest(
        path="research/runs/g1/state.npz",
        sha256="0" * 64,
    )
    assert artifact.path == "research/runs/g1/state.npz"

    for invalid_path in ("/tmp/state.npz", "research/../state.npz", "research\\state.npz"):
        with pytest.raises(ValidationError, match="artifact path"):
            G1ArtifactDigest(path=invalid_path, sha256="0" * 64)

    all_true = G1GateVerdict.model_validate(
        {field_name: True for field_name in G1GateVerdict.model_fields},
        strict=True,
    )
    assert all_true.passed

    drifted_payload = all_true.model_dump()
    drifted_payload["strict_alias_sentinel"] = False
    with pytest.raises(ValidationError, match="conjunction"):
        G1GateVerdict.model_validate(drifted_payload, strict=True)


def test_g1_provenance_requires_dirty_config_ledger_and_exact_invocation() -> None:
    provenance = _failed_payload().provenance
    config_path = (
        f"{provenance.checkpoint_artifact_directory}/g1-taylor-green-calibration-config.json"
    )
    omitted_config = provenance.model_dump()
    omitted_config["artifacts"] = tuple(
        artifact.model_dump() for artifact in provenance.artifacts if artifact.path != config_path
    )
    with pytest.raises(ValidationError, match="omitted"):
        G1Provenance.model_validate(omitted_config, strict=True)

    unhashed_dirty = provenance.model_dump()
    unhashed_dirty["dirty_paths"] = ("src/unhashed.py",)
    with pytest.raises(ValidationError, match="omitted"):
        G1Provenance.model_validate(unhashed_dirty, strict=True)

    false_workers = provenance.model_dump()
    false_workers.update(requested_worker_count=32, worker_count=32)
    with pytest.raises(ValidationError, match="worker count"):
        G1Provenance.model_validate(false_workers, strict=True)

    false_command = provenance.model_dump()
    false_command["commands"] = ("uv run python wrong.py",)
    with pytest.raises(ValidationError, match="replay command"):
        G1Provenance.model_validate(false_command, strict=True)


def test_g1_temporal_evidence_reconstructs_absolute_and_roundoff_floor_cases() -> None:
    terminal = G1TerminalDifferenceEvidence(
        comparison_kind="terminal_difference",
        initial_scale=1.0,
        coarse_terminal_value=1.0,
        medium_terminal_value=1.0,
        fine_terminal_value=1.0,
        coarse_medium_difference=0.0,
        medium_fine_difference=0.0,
        absolute_convergence_ceiling=1.0e-10,
        observed_order=None,
        fine_relative_difference=0.0,
        passed=True,
    )
    floor = 256.0 * float_info.epsilon
    invariant = G1InvariantDefectEvidence(
        comparison_kind="invariant_defect",
        initial_value=1.0,
        invariant_scale=1.0,
        coarse_terminal_value=1.0,
        medium_terminal_value=1.0,
        fine_terminal_value=1.0,
        coarse_defect=0.0,
        medium_defect=0.0,
        fine_defect=0.0,
        roundoff_floor=floor,
        coarse_observed_order=None,
        fine_observed_order=None,
        passed=True,
    )

    assert terminal.passed
    assert invariant.passed

    mixed_payload = terminal.model_dump()
    changed_coarse_value = 1.0 + 2.0e-10
    mixed_payload.update(
        coarse_terminal_value=changed_coarse_value,
        coarse_medium_difference=abs(changed_coarse_value - 1.0),
    )
    with pytest.raises(ValidationError, match="pass flag drifted"):
        G1TerminalDifferenceEvidence.model_validate(mixed_payload, strict=True)


def test_g1_failed_payload_replays_and_rejects_self_asserted_gate_drift() -> None:
    payload = _failed_payload()

    assert (
        g1_runner.derive_g1_verdict(
            payload.config,
            payload.fixtures,
            payload.runs,
            payload.refinements,
            payload.provenance,
        )
        == payload.verdict
    )
    assert (
        G1CalibrationPayload.model_validate_json(payload.model_dump_json(), strict=True) == payload
    )

    mutated_payload = payload.model_dump()
    mutated_verdict = payload.verdict.model_dump()
    mutated_verdict["strict_alias_sentinel"] = False
    mutated_payload["verdict"] = mutated_verdict
    with pytest.raises(ValidationError, match="verdict drifted"):
        G1CalibrationPayload.model_validate(mutated_payload, strict=True)


def test_g1_payload_rejects_terminal_refinement_scale_not_derived_from_runs() -> None:
    payload = _failed_payload()
    forged = G1TemporalRefinementRow(
        refinement_kind=G1RefinementKind.TEMPORAL,
        quantity=G1Quantity.KINETIC_ENERGY,
        coarse_run_id="g1-tg-n64-h",
        medium_run_id="g1-tg-n64-h2",
        fine_run_id="g1-tg-n64-h4",
        evidence=G1TerminalDifferenceEvidence.from_values(
            initial_scale=1.0e100,
            coarse_terminal_value=1.0,
            medium_terminal_value=1.0,
            fine_terminal_value=1.0,
        ),
    )
    mutated_payload = payload.model_dump()
    mutated_payload["refinements"] = (forged.model_dump(),)

    with pytest.raises(ValidationError, match="initial scale drifted"):
        G1CalibrationPayload.model_validate(mutated_payload, strict=True)


def test_g1_payload_rejects_invariant_scale_not_derived_from_runs() -> None:
    payload = _failed_payload()
    forged = G1TemporalRefinementRow(
        refinement_kind=G1RefinementKind.TEMPORAL,
        quantity=G1Quantity.KINETIC_ENERGY,
        coarse_run_id="g1-inviscid-h",
        medium_run_id="g1-inviscid-h2",
        fine_run_id="g1-inviscid-h4",
        evidence=G1InvariantDefectEvidence.from_values(
            initial_value=1.0,
            invariant_scale=1.0e100,
            coarse_terminal_value=1.0,
            medium_terminal_value=1.0,
            fine_terminal_value=1.0,
        ),
    )
    mutated_payload = payload.model_dump()
    mutated_payload["refinements"] = (forged.model_dump(),)

    with pytest.raises(ValidationError, match="invariant scale drifted"):
        G1CalibrationPayload.model_validate(mutated_payload, strict=True)


def test_g1_report_digest_and_status_are_reconstructed() -> None:
    payload = _failed_payload()
    digest = sha256(payload.model_dump_json().encode("utf-8")).hexdigest()
    report = G1CalibrationReport(
        schema_version="g1-taylor-green-calibration-v2",
        status=RunStatus.FAILED,
        payload=payload,
        payload_sha256=digest,
    )

    assert G1CalibrationReport.model_validate_json(report.model_dump_json(), strict=True) == report

    with pytest.raises(ValidationError, match="digest drifted"):
        G1CalibrationReport(
            schema_version="g1-taylor-green-calibration-v2",
            status=RunStatus.FAILED,
            payload=payload,
            payload_sha256="f" * 64,
        )


def test_g1_fixture_evidence_hits_every_exact_control() -> None:
    fixture = g1_runner.build_g1_fixture_evidence()

    assert fixture.taylor_green_kinetic_energy_relative_error < 1.0e-14
    assert fixture.taylor_green_enstrophy_relative_error < 1.0e-14
    assert fixture.taylor_green_helicity_absolute_error < 1.0e-14
    assert fixture.kinetic_derivative_fixture_relative_error < 1.0e-14
    assert fixture.enstrophy_derivative_fixture_relative_error < 1.0e-14
    assert fixture.adversarial_cutoff_alias_magnitude == 0.0


def test_g1_artifact_verifier_detects_one_byte_corruption(
    tmp_path: TemporaryDirectory,
) -> None:
    payload = _failed_payload()
    digests = []
    for index, artifact in enumerate(payload.provenance.artifacts):
        path = tmp_path.joinpath(*Path(artifact.path).parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"artifact-{index}".encode())
        digests.append(G1ArtifactDigest(path=artifact.path, sha256=g1_runner.sha256_file(path)))
    payload_data = payload.model_dump()
    provenance_data = payload.provenance.model_dump()
    provenance_data["artifacts"] = tuple(
        artifact.model_dump() for artifact in sorted(digests, key=lambda item: item.path)
    )
    digest_by_path = {artifact.path: artifact.sha256 for artifact in digests}
    for run_data in payload_data["runs"]:
        archive_path = next(
            path for path in run_data["artifact_paths"] if Path(path).suffix == ".npz"
        )
        metadata_path = next(
            path for path in run_data["artifact_paths"] if Path(path).suffix == ".json"
        )
        run_data["archive_sha256"] = digest_by_path[archive_path]
        run_data["metadata_sha256"] = digest_by_path[metadata_path]
    payload_data["provenance"] = provenance_data
    verified_payload = G1CalibrationPayload.model_validate(payload_data, strict=True)
    report = G1CalibrationReport(
        schema_version="g1-taylor-green-calibration-v2",
        status=RunStatus.FAILED,
        payload=verified_payload,
        payload_sha256=sha256(verified_payload.model_dump_json().encode("utf-8")).hexdigest(),
    )

    assert g1_runner.verify_g1_report_artifacts(report, tmp_path)

    corrupted_path = tmp_path.joinpath(*Path(digests[0].path).parts)
    corrupted_path.write_bytes(corrupted_path.read_bytes() + b"x")
    assert not g1_runner.verify_g1_report_artifacts(report, tmp_path)


def test_small_g1_runner_streams_exact_retained_states_and_balances(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    output_directory = tmp_path / config.run_id

    ledger = g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )
    operators = SpectralOperators(config)
    metadata_path = output_directory / f"{config.run_id}-retained-states.json"
    archive_path = output_directory / f"{config.run_id}-retained-states.npz"
    metadata = G1StateArchiveMetadata.model_validate_json(
        metadata_path.read_text(),
        strict=True,
    )
    with np.load(archive_path, allow_pickle=False) as archive:
        first_retained_state = archive["state_00000000"]
        saved_step_indices = archive["saved_step_indices"]
        retained_modes = archive["retained_modes"]
    reconstructed = np.zeros(operators.velocity_shape, dtype=np.complex128)
    reconstructed[:, operators.dealias_mask] = first_retained_state
    expected_initial = g1_runner.taylor_green_velocity_hat(operators)

    assert ledger.execution_completed
    assert len(ledger.samples) == config.step_count + 1
    assert ledger.balances is not None
    assert metadata.saved_state_count == 2
    np.testing.assert_array_equal(saved_step_indices, np.array([0, 2], dtype="<i8"))
    assert retained_modes.shape == (metadata.retained_mode_count, 3)
    np.testing.assert_array_equal(reconstructed, expected_initial)

    independent_integrator = FixedStepIntegratingFactorRK4(config)
    _, stages = independent_integrator.step_with_stages(expected_initial)
    expected_stage_cfl = max(advective_cfl(operators, stage, config.time_step) for stage in stages)
    assert ledger.samples[1].maximum_stage_cfl == expected_stage_cfl


def test_small_g1_runner_refuses_to_overwrite_published_evidence(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    output_directory = tmp_path / config.run_id
    g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )

    with pytest.raises(FileExistsError, match="already exists"):
        g1_runner.run_g1_integration(
            config,
            output_directory,
            "research/runs/g1-short",
        )


def test_small_g1_runner_archive_is_byte_deterministic(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    first_directory = tmp_path / "first"
    second_directory = tmp_path / "second"

    g1_runner.run_g1_integration(config, first_directory, "research/runs/g1-short")
    g1_runner.run_g1_integration(config, second_directory, "research/runs/g1-short")

    archive_name = f"{config.run_id}-retained-states.npz"
    metadata_name = f"{config.run_id}-retained-states.json"
    assert g1_runner.sha256_file(first_directory / archive_name) == g1_runner.sha256_file(
        second_directory / archive_name
    )
    assert g1_runner.sha256_file(first_directory / metadata_name) == g1_runner.sha256_file(
        second_directory / metadata_name
    )
    metadata = G1StateArchiveMetadata.model_validate_json(
        (first_directory / metadata_name).read_text(),
        strict=True,
    )
    assert metadata.diagnostic_replay_contract == "physical-scale-relative-v1"
    assert metadata.diagnostic_replay_relative_tolerance == 1.0e-12
    assert metadata.invariant_replay_epsilon_factor == 32.0
    assert metadata.maximum_stage_cfl_replay_status == "recorded_not_recomputed"


def test_g1_archive_diagnostic_replay_accepts_roundoff_but_not_semantic_drift(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    ledger = g1_runner.run_g1_integration(
        config,
        tmp_path / config.run_id,
        "research/runs/g1-short",
    )
    recorded = ledger.samples[0]
    roundoff_data = recorded.model_dump()
    roundoff_data.update(
        kinetic_energy=nextafter(recorded.kinetic_energy, float("inf")),
        helicity=nextafter(recorded.helicity, 1.0),
        maximum_stage_cfl=0.0,
    )
    roundoff = G1DiagnosticSample.model_validate(roundoff_data, strict=True)

    g1_runner._verify_g1_diagnostic_replay(ledger, roundoff, recorded)

    helicity_drift_data = recorded.model_dump()
    helicity_drift_data["helicity"] = 1.0e-8
    helicity_drift = G1DiagnosticSample.model_validate(helicity_drift_data, strict=True)
    with pytest.raises(RuntimeError, match="helicity replay"):
        g1_runner._verify_g1_diagnostic_replay(ledger, helicity_drift, recorded)

    energy_drift_data = recorded.model_dump()
    energy_drift_data["kinetic_energy"] *= 1.0 + 1.0e-8
    energy_drift = G1DiagnosticSample.model_validate(energy_drift_data, strict=True)
    with pytest.raises(RuntimeError, match="kinetic_energy replay"):
        g1_runner._verify_g1_diagnostic_replay(ledger, energy_drift, recorded)


def test_g1_inviscid_helicity_replay_uses_the_frozen_invariant_scale() -> None:
    ledger = _failed_payload().runs[4]
    recorded = ledger.samples[0]
    replayed_data = recorded.model_dump()
    replayed_data["helicity"] += 8.0e-15
    replayed = G1DiagnosticSample.model_validate(replayed_data, strict=True)

    with pytest.raises(RuntimeError, match="helicity replay"):
        g1_runner._verify_g1_diagnostic_replay(ledger, replayed, recorded)


def test_g1_archive_replays_across_spawned_worker_reduction_order(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _short_viscous_config()
    output_directory = tmp_path / config.run_id
    for variable_name in g1_runner.NUMERICAL_THREAD_ENVIRONMENT:
        monkeypatch.setenv(variable_name, "1")
    request = g1_runner._G1RunRequest(
        config=config,
        output_directory=output_directory,
        artifact_directory="research/runs/g1-short",
    )
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as executor:
        ledger = executor.submit(g1_runner._execute_g1_run, request).result()

    assert g1_runner.verify_g1_run_archive(ledger, output_directory)


def test_g1_archive_diagnostic_replay_fails_closed_at_gate_threshold(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    ledger = g1_runner.run_g1_integration(
        config,
        tmp_path / config.run_id,
        "research/runs/g1-short",
    )
    sample_data = ledger.samples[0].model_dump()
    sample_data["divergence_relative_error"] = 1.0e-12 - 1.0e-25
    recorded = G1DiagnosticSample.model_validate(sample_data, strict=True)
    sample_data["divergence_relative_error"] = 1.0e-12 + 1.0e-25
    replayed = G1DiagnosticSample.model_validate(sample_data, strict=True)

    with pytest.raises(RuntimeError, match="gate margin"):
        g1_runner._verify_g1_diagnostic_replay(ledger, replayed, recorded)


def test_g1_verdict_fails_closed_at_peak_growth_replay_margin() -> None:
    payload = _failed_payload()
    run_data = payload.runs[0].model_dump()
    middle_data = payload.runs[0].samples[0].model_dump()
    middle_data.update(
        step_index=1,
        physical_time=payload.runs[0].config.time_step,
        enstrophy=1.2,
    )
    terminal_data = payload.runs[0].samples[0].model_dump()
    terminal_data.update(
        step_index=2,
        physical_time=2.0 * payload.runs[0].config.time_step,
        enstrophy=1.6 + 5.0e-13,
    )
    run_data.update(
        failure_step_index=3,
        samples=(run_data["samples"][0], middle_data, terminal_data),
        balances=G1BalanceLedger(
            run_id=payload.runs[0].config.run_id,
            prefixes=(
                G1BalancePrefix(
                    step_index=2,
                    physical_time=2.0 * payload.runs[0].config.time_step,
                    integrated_enstrophy=1.0,
                    integrated_vortex_stretching=1.0,
                    integrated_palinstrophy=1.0,
                    kinetic_energy_residual=0.5,
                    enstrophy_residual=0.5,
                ),
            ),
        ).model_dump(),
    )
    near_threshold_run = G1RunLedger.model_validate(run_data, strict=True)
    runs = (near_threshold_run, *payload.runs[1:])

    assert not G1CalibrationPayload._numerical_gate_margins_are_clear(
        payload.config,
        payload.fixtures,
        runs,
        payload.refinements,
    )


def test_g1_production_requires_threads_frozen_before_numpy_import(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frozen_values = tuple("1" for _ in g1_runner.NUMERICAL_THREAD_ENVIRONMENT)
    monkeypatch.setattr(g1_runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        g1_runner,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        frozen_values,
    )
    for variable_name in g1_runner.NUMERICAL_THREAD_ENVIRONMENT:
        monkeypatch.setenv(variable_name, "1")

    assert g1_runner.require_frozen_numerical_thread_environment()

    monkeypatch.setattr(g1_runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", True)
    with pytest.raises(RuntimeError, match="before NumPy import"):
        g1_runner.require_frozen_numerical_thread_environment()

    monkeypatch.setattr(g1_runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        g1_runner,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        ("32", *frozen_values[1:]),
    )
    with pytest.raises(RuntimeError, match="before NumPy import"):
        g1_runner.require_frozen_numerical_thread_environment()


def test_small_g1_runner_archive_replay_detects_semantic_state_corruption(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    output_directory = tmp_path / config.run_id
    ledger = g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )
    archive_path = output_directory / f"{config.run_id}-retained-states.npz"
    replacement_path = output_directory / "replacement.npz"
    with np.load(archive_path, allow_pickle=False) as archive:
        arrays = {name: archive[name] for name in archive.files}
    corrupted = arrays["state_00000000"].copy()
    corrupted[0, 1] += 1.0
    arrays["state_00000000"] = corrupted
    np.savez(replacement_path, **arrays)
    replacement_path.replace(archive_path)

    with pytest.raises(RuntimeError, match="archive"):
        g1_runner.verify_g1_run_archive(ledger, output_directory)


def test_small_g1_runner_worker_digest_rejects_subtolerance_state_mutation(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    output_directory = tmp_path / config.run_id
    ledger = g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )
    archive_path = output_directory / f"{config.run_id}-retained-states.npz"
    replacement_path = output_directory / "replacement.npz"
    with np.load(archive_path, allow_pickle=False) as archive:
        arrays = {name: archive[name] for name in archive.files}
    arrays["state_00000002"] = arrays["state_00000002"] * (1.0 + 1.0e-13)
    np.savez(replacement_path, **arrays)
    replacement_path.replace(archive_path)

    with pytest.raises(RuntimeError, match="worker-close"):
        g1_runner.verify_g1_run_archive(ledger, output_directory)


def test_small_g1_runner_archive_replay_rejects_thinned_stride_relabel(
    tmp_path: TemporaryDirectory,
) -> None:
    base_config = _short_viscous_config()
    config = G1IntegrationConfig(
        **(
            base_config.model_dump()
            | {
                "final_time": 0.4,
                "step_count": 4,
            }
        )
    )
    output_directory = tmp_path / config.run_id
    ledger = g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )
    archive_path = output_directory / f"{config.run_id}-retained-states.npz"
    metadata_path = output_directory / f"{config.run_id}-retained-states.json"
    replacement_path = output_directory / "replacement.npz"
    with np.load(archive_path, allow_pickle=False) as archive:
        arrays = {name: archive[name] for name in archive.files if name != "state_00000002"}
    arrays["saved_step_indices"] = np.array([0, 4], dtype="<i8")
    np.savez(replacement_path, **arrays)
    replacement_path.replace(archive_path)
    metadata = G1StateArchiveMetadata.model_validate_json(
        metadata_path.read_text(),
        strict=True,
    )
    metadata_data = metadata.model_dump()
    metadata_data["saved_prefix_stride"] = 4
    metadata_data["saved_state_count"] = 2
    metadata_path.write_text(
        G1StateArchiveMetadata.model_validate(metadata_data, strict=True).model_dump_json(indent=2)
        + "\n"
    )
    tampered_ledger_data = ledger.model_dump()
    tampered_ledger_data.update(
        archive_sha256=g1_runner.sha256_file(archive_path),
        metadata_sha256=g1_runner.sha256_file(metadata_path),
    )
    tampered_ledger = G1RunLedger.model_validate(tampered_ledger_data, strict=True)

    with pytest.raises(RuntimeError, match="metadata"):
        g1_runner.verify_g1_run_archive(tampered_ledger, output_directory)


def test_small_g1_runner_archive_replay_rejects_artifact_role_relabel(
    tmp_path: TemporaryDirectory,
) -> None:
    config = _short_viscous_config()
    output_directory = tmp_path / config.run_id
    ledger = g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )
    metadata_path = output_directory / f"{config.run_id}-retained-states.json"
    metadata = G1StateArchiveMetadata.model_validate_json(
        metadata_path.read_text(),
        strict=True,
    )
    metadata_data = metadata.model_dump()
    metadata_data["artifact_path"] = next(
        path for path in ledger.artifact_paths if Path(path).name == metadata_path.name
    )
    metadata_path.write_text(
        G1StateArchiveMetadata.model_validate(metadata_data, strict=True).model_dump_json(indent=2)
        + "\n"
    )
    tampered_ledger_data = ledger.model_dump()
    tampered_ledger_data["metadata_sha256"] = g1_runner.sha256_file(metadata_path)
    tampered_ledger = G1RunLedger.model_validate(tampered_ledger_data, strict=True)

    with pytest.raises(RuntimeError, match="metadata"):
        g1_runner.verify_g1_run_archive(tampered_ledger, output_directory)


def test_streamed_npz_uses_zip64_when_members_cross_the_limit(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _short_viscous_config()
    monkeypatch.setattr(zipfile, "ZIP64_LIMIT", 128)

    ledger = g1_runner.run_g1_integration(
        config,
        tmp_path / config.run_id,
        "research/runs/g1-short",
    )

    assert ledger.execution_completed


def test_g1_cli_exit_codes_distinguish_scientific_and_infrastructure_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = _failed_payload()
    failed_report = G1CalibrationReport(
        schema_version="g1-taylor-green-calibration-v2",
        status=RunStatus.FAILED,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )

    assert g1_runner.report_exit_code(RunStatus.PASSED) == 0
    assert g1_runner.report_exit_code(RunStatus.FAILED) == 1

    monkeypatch.setattr(g1_runner, "run_g1_calibration", lambda output, workers: failed_report)
    assert g1_runner.main(("--output-directory", "research/runs/test", "--workers", "1")) == 1

    def infrastructure_failure(
        output: TemporaryDirectory,
        workers: WorkerCount,
    ) -> G1CalibrationReport:
        del output, workers
        raise OSError("infrastructure failure")

    monkeypatch.setattr(g1_runner, "run_g1_calibration", infrastructure_failure)
    assert g1_runner.main(("--output-directory", "research/runs/test", "--workers", "1")) == 2


@pytest.mark.parametrize("staged_verification_passes", (True, False))
def test_g1_top_level_orchestration_publishes_only_verified_staging(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
    staged_verification_passes: GatePassedFlag,
) -> None:
    template = _failed_payload()
    snapshot = g1_runner._G1SourceSnapshot(
        git_revision="0" * 40,
        branch_or_detached="test",
        tags=(),
        dirty_paths=(),
        dirty_artifacts=(),
    )

    def fake_runs(
        config: G1CalibrationConfig,
        staging_directory: TemporaryDirectory,
        artifact_directory: ArtifactPath,
        worker_count: WorkerCount,
    ) -> tuple[G1RunLedger, ...]:
        assert config == template.config
        assert worker_count == 7
        runs: list[G1RunLedger] = []
        for source in template.runs:
            run_directory = staging_directory / source.config.run_id
            run_directory.mkdir()
            archive_name = f"{source.config.run_id}-retained-states.npz"
            metadata_name = f"{source.config.run_id}-retained-states.json"
            (run_directory / archive_name).write_bytes(b"archive")
            (run_directory / metadata_name).write_bytes(b"metadata")
            run_data = source.model_dump()
            run_data["artifact_paths"] = tuple(
                sorted(
                    (
                        f"{artifact_directory}/{source.config.run_id}/{archive_name}",
                        f"{artifact_directory}/{source.config.run_id}/{metadata_name}",
                    )
                )
            )
            run_data["archive_sha256"] = g1_runner.sha256_file(run_directory / archive_name)
            run_data["metadata_sha256"] = g1_runner.sha256_file(run_directory / metadata_name)
            runs.append(G1RunLedger.model_validate(run_data, strict=True))
        return tuple(runs)

    monkeypatch.setattr(g1_runner, "PROJECT_ROOT", tmp_path)
    frozen_values = tuple("1" for _ in g1_runner.NUMERICAL_THREAD_ENVIRONMENT)
    monkeypatch.setattr(g1_runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        g1_runner,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        frozen_values,
    )
    for variable_name in g1_runner.NUMERICAL_THREAD_ENVIRONMENT:
        monkeypatch.setenv(variable_name, "1")
    monkeypatch.setattr(g1_runner, "_source_snapshot", lambda excluded: snapshot)
    monkeypatch.setattr(g1_runner, "execute_g1_runs", fake_runs)
    monkeypatch.setattr(g1_runner, "verify_g1_run_archive", lambda run, output: True)
    monkeypatch.setattr(
        g1_runner,
        "verify_staged_g1_artifacts",
        lambda artifacts, staging, checkpoint, root: staged_verification_passes,
    )
    output_directory = tmp_path / "research" / "runs" / "checkpoint"

    if staged_verification_passes:
        report = g1_runner.run_g1_calibration(
            output_directory,
            worker_count=32,
            timestamp=datetime(2026, 9, 2, tzinfo=UTC),
        )

        assert report.status is RunStatus.FAILED
        assert report.payload.provenance.requested_worker_count == 32
        assert report.payload.provenance.worker_count == 7
        assert output_directory.is_dir()
        assert (
            G1CalibrationReport.model_validate_json(
                (output_directory / g1_runner.REPORT_FILENAME).read_text(),
                strict=True,
            )
            == report
        )
        assert g1_runner.verify_g1_report_artifacts(report, tmp_path)
    else:
        with pytest.raises(RuntimeError, match="staged G1 artifact"):
            g1_runner.run_g1_calibration(
                output_directory,
                worker_count=32,
                timestamp=datetime(2026, 9, 2, tzinfo=UTC),
            )

        assert not output_directory.exists()


def test_small_g1_runner_seals_cfl_abort_without_claiming_completion(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _short_viscous_config()
    monkeypatch.setattr(g1_runner, "G1_CFL_CEILING", 0.0)

    ledger = g1_runner.run_g1_integration(
        config,
        tmp_path / "failed",
        "research/runs/g1-short",
    )

    assert not ledger.execution_completed
    assert ledger.failure_step_index == 1
    assert ledger.failure_reason == "initial advective CFL exceeds the frozen ceiling"
    assert len(ledger.samples) == 1
    assert ledger.balances is None


def test_small_g1_runner_seals_nonfinite_stage_as_scientific_abort(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _short_viscous_config()

    def nonfinite_step(
        integrator: FixedStepIntegratingFactorRK4,
        state: FourierVelocityField,
    ) -> tuple[
        FourierVelocityField,
        tuple[
            FourierVelocityField,
            FourierVelocityField,
            FourierVelocityField,
            FourierVelocityField,
        ],
    ]:
        del integrator
        nonfinite = state.copy()
        nonfinite[0, 0, 0, 0] = np.inf
        return nonfinite, (state, state, state, nonfinite)

    monkeypatch.setattr(
        FixedStepIntegratingFactorRK4,
        "step_with_stages",
        nonfinite_step,
    )
    output_directory = tmp_path / "nonfinite"

    ledger = g1_runner.run_g1_integration(
        config,
        output_directory,
        "research/runs/g1-short",
    )

    assert not ledger.execution_completed
    assert ledger.failure_step_index == 1
    assert ledger.failure_reason == "FloatingPointError: nonfinite RK stage"
    assert output_directory.is_dir()


def test_small_g1_runner_does_not_launder_programmer_value_error(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _short_viscous_config()

    def invalid_step(
        integrator: FixedStepIntegratingFactorRK4,
        state: FourierVelocityField,
    ) -> tuple[
        FourierVelocityField,
        tuple[
            FourierVelocityField,
            FourierVelocityField,
            FourierVelocityField,
            FourierVelocityField,
        ],
    ]:
        del integrator, state
        raise ValueError("programmer defect")

    monkeypatch.setattr(
        FixedStepIntegratingFactorRK4,
        "step_with_stages",
        invalid_step,
    )
    output_directory = tmp_path / "programmer-defect"

    with pytest.raises(ValueError, match="programmer defect"):
        g1_runner.run_g1_integration(
            config,
            output_directory,
            "research/runs/g1-short",
        )

    assert not output_directory.exists()


def test_retained_g1_divergence_values_are_rigorous_passing_upper_bounds() -> None:
    disposition = Path("research/g2-gate8a-v2-production-invalid.md").read_text(encoding="utf-8")

    assert len(G1_RETAINED_DIVERGENCE_UPPER_BOUNDS) == 7
    assert max(bound for _, bound in G1_RETAINED_DIVERGENCE_UPPER_BOUNDS) < 1.0e-12
    for run_id, bound in G1_RETAINED_DIVERGENCE_UPPER_BOUNDS:
        assert f"`{run_id}`" in disposition
        assert f"`{bound:.17g}`" in disposition


def test_retained_g1_record_declares_missing_exact_replay_boundary() -> None:
    disposition = Path("research/g2-gate8a-v2-production-invalid.md").read_text(encoding="utf-8")

    assert len(G1_MISSING_REPLAY_ARTIFACTS) == 17
    assert all(not Path(path).exists() for path in G1_MISSING_REPLAY_ARTIFACTS)
    normalized_disposition = " ".join(disposition.split())
    assert "Exact corrected maxima and full archive replay are therefore not available" in (
        normalized_disposition
    )
