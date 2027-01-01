from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from collections.abc import Generator
from copy import deepcopy
from hashlib import sha256
from itertools import pairwise
from math import nextafter, pi
from pathlib import Path
from typing import Literal

import pytest
from pydantic import ValidationError

from ns_persistence.experiments import g2_optimizer_reconnaissance as runner
from ns_persistence.experiments.g2_optimizer_reconnaissance import (
    G2ReconnaissanceIteration,
    G2ReconnaissanceResult,
    G2ReconnaissanceTrial,
    run_g2_optimizer_reconnaissance,
)
from ns_persistence.models import FixedStepIntegrationConfig
from ns_persistence.types import (
    Enstrophy,
    FourierVelocityField,
    G2OptimizerFourierField,
    GridSize,
    Sha256Digest,
    StepIndex,
    TimeStep,
    freeze_optimizer_fourier_field,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_RESULT_SHA256 = "dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b"
FIXED_FIELD_RESULT_SHA256 = "a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db"
EXPECTED_SOURCE_FIELD_SHA256 = (
    "4d0e71c193f2df09634e0deb9538aa6908a6ce6b8014407310b681b2e308cf03",
    "83016e8493f32016211e8e1c8a95dfc354faf81f075995fbcfc05c6d350e57fa",
)
EXPECTED_TRANSFERRED_FIELD_SHA256 = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d",
    "760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99",
)


def _freeze_in_process_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        runner,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        ("1", "1", "1", "1"),
    )
    for name in runner.NUMERICAL_THREAD_ENVIRONMENT:
        monkeypatch.setenv(name, "1")


def _accepted_trial(backtrack_index: StepIndex) -> G2ReconnaissanceTrial:
    alpha_zero = 1.0
    alpha = alpha_zero * 2.0 ** (-backtrack_index)
    objective_before = 1.0
    slope = 1.0
    armijo_lower_bound = objective_before + runner.ARMIJO_COEFFICIENT * alpha * slope
    return G2ReconnaissanceTrial(
        backtrack_index=backtrack_index,
        objective_before=objective_before,
        slope=slope,
        alpha_zero=alpha_zero,
        alpha=alpha,
        armijo_coefficient=runner.ARMIJO_COEFFICIENT,
        objective=armijo_lower_bound,
        armijo_lower_bound=armijo_lower_bound,
        enstrophy_relative_error=0.0,
        armijo_passed=True,
        strict_increase_passed=True,
        accepted=True,
    )


def _signed_zero_drift(field: G2OptimizerFourierField) -> G2OptimizerFourierField:
    drifted: FourierVelocityField = field.as_array().copy()
    assert drifted[0, 0, 0, 0] == 0.0
    drifted[0, 0, 0, 0] = complex(-0.0, 0.0)
    result = freeze_optimizer_fourier_field(drifted)
    assert result.to_bytes() != field.to_bytes()
    return result


@pytest.fixture(scope="module")
def reconnaissance() -> Generator[G2ReconnaissanceResult]:
    with pytest.MonkeyPatch.context() as monkeypatch:
        _freeze_in_process_environment(monkeypatch)
        yield run_g2_optimizer_reconnaissance()


@pytest.fixture(scope="module")
def fixed_field_reevaluation() -> Generator[runner.G2FixedFieldReevaluationResult]:
    with pytest.MonkeyPatch.context() as monkeypatch:
        _freeze_in_process_environment(monkeypatch)
        yield runner.run_g2_fixed_field_reevaluation()


@pytest.fixture(scope="module")
def reconnaissance_execution() -> Generator[runner._G2ReconnaissanceExecution]:
    with pytest.MonkeyPatch.context() as monkeypatch:
        _freeze_in_process_environment(monkeypatch)
        yield runner._run_g2_optimizer_reconnaissance_execution()


@pytest.fixture(scope="module")
def fixed_field_transfers(
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
) -> tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer]:
    return runner._transfer_fixed_fields(reconnaissance_execution)


def _assert_fixed_field_preflight_stops_before_objectives(
    execution: runner._G2ReconnaissanceExecution,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    objective_calls = 0

    def forbidden_objective(*_arguments: object) -> object:
        nonlocal objective_calls
        objective_calls += 1
        raise AssertionError("fixed-field objective ran before identity preflight")

    monkeypatch.setattr(runner, "_run_g2_optimizer_reconnaissance_execution", lambda: execution)
    monkeypatch.setattr(runner, "_objective_only", forbidden_objective)
    with pytest.raises(RuntimeError, match="fixed-field"):
        runner.run_g2_fixed_field_reevaluation()
    assert objective_calls == 0


def test_reconnaissance_scope_and_frozen_configuration(
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    assert reconnaissance.run_id == "g2-nonproduction-reconnaissance-v1"
    assert reconnaissance.scope.mode == "nonproduction"
    assert reconnaissance.scope.evidence_class == "calibration"
    assert reconnaissance.scope.clay_door == "none"
    assert reconnaissance.scope.persistence == "in_memory_only"
    assert reconnaissance.scope.scientific_ceiling == "numerical_reconnaissance_only"
    assert reconnaissance.config.grid_size == 24
    assert reconnaissance.config.viscosity == 0.01
    assert reconnaissance.config.final_time == 0.015
    assert reconnaissance.config.time_step == 0.0005
    assert reconnaissance.config.step_count == 30
    assert reconnaissance.target_enstrophy == 37.0
    assert reconnaissance.h1_length_scale == 1.0 / (2.0 * pi)


def test_reconnaissance_accepts_strictly_monotone_armijo_steps(
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    assert reconnaissance.status == "iteration_cap_reached"
    assert reconnaissance.accepted_iterations == 5
    assert len(reconnaissance.objective_sequence) == 6
    assert all(after > before for before, after in pairwise(reconnaissance.objective_sequence))
    assert len(reconnaissance.accepted_alphas) == reconnaissance.accepted_iterations
    assert all(iteration.slope > 0.0 for iteration in reconnaissance.iterations)
    assert all(iteration.rho > 0.0 for iteration in reconnaissance.iterations)
    assert all(
        iteration.slope_riesz_relative_error <= 1.0e-12 for iteration in reconnaissance.iterations
    )
    assert all(iteration.trials[-1].accepted for iteration in reconnaissance.iterations)


def test_reconnaissance_preserves_fixed_enstrophy(
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    assert reconnaissance.initial_enstrophy_relative_error <= 1.0e-12
    assert len(reconnaissance.accepted_enstrophy_relative_errors) == 5
    assert max(reconnaissance.accepted_enstrophy_relative_errors) <= 1.0e-12
    assert all(
        trial.enstrophy_relative_error <= 1.0e-12
        for iteration in reconnaissance.iterations
        for trial in iteration.trials
    )


def test_reconnaissance_is_byte_deterministic(
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    replay = run_g2_optimizer_reconnaissance()
    assert replay.model_dump_json() == reconnaissance.model_dump_json()


def test_original_reconnaissance_result_json_sha256_is_unchanged(
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    payload = reconnaissance.model_dump_json()
    assert sha256(payload.encode("utf-8")).hexdigest() == ORIGINAL_RESULT_SHA256


def test_fixed_field_source_result_drift_stops_before_every_objective(
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    drifted_result = reconnaissance_execution.result.model_copy(
        update={
            "initial_enstrophy_relative_error": nextafter(
                reconnaissance_execution.result.initial_enstrophy_relative_error,
                float("inf"),
            )
        }
    )
    drifted_execution = reconnaissance_execution.model_copy(update={"result": drifted_result})

    def forbidden_transfer(
        _execution: runner._G2ReconnaissanceExecution,
    ) -> tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer]:
        raise AssertionError("resolution transfer ran before source-result preflight")

    monkeypatch.setattr(runner, "_transfer_fixed_fields", forbidden_transfer)

    _assert_fixed_field_preflight_stops_before_objectives(drifted_execution, monkeypatch)


@pytest.mark.parametrize(
    "field_name",
    ("initial_field", "accepted_iteration_5_field"),
)
def test_fixed_field_source_drift_stops_before_every_transfer_and_objective(
    field_name: Literal["initial_field", "accepted_iteration_5_field"],
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source_field = (
        reconnaissance_execution.initial_field
        if field_name == "initial_field"
        else reconnaissance_execution.accepted_iteration_5_field
    )
    drifted_execution = reconnaissance_execution.model_copy(
        update={field_name: _signed_zero_drift(source_field)}
    )

    def forbidden_transfer(
        _execution: runner._G2ReconnaissanceExecution,
    ) -> tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer]:
        raise AssertionError("resolution transfer ran before both source hashes passed")

    monkeypatch.setattr(runner, "_transfer_fixed_fields", forbidden_transfer)

    _assert_fixed_field_preflight_stops_before_objectives(drifted_execution, monkeypatch)


@pytest.mark.parametrize("field_index", (0, 1))
def test_fixed_field_target_drift_stops_before_every_objective(
    field_index: Literal[0, 1],
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
    fixed_field_transfers: tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transfers = list(fixed_field_transfers)
    transfers[field_index] = transfers[field_index].model_copy(
        update={"transferred_field": _signed_zero_drift(transfers[field_index].transferred_field)}
    )
    injected = (transfers[0], transfers[1])
    monkeypatch.setattr(runner, "_transfer_fixed_fields", lambda _execution: injected)

    _assert_fixed_field_preflight_stops_before_objectives(reconnaissance_execution, monkeypatch)


@pytest.mark.parametrize("field_index", (0, 1))
@pytest.mark.parametrize(
    "gate_name",
    (
        "common_source_sha256",
        "common_target_sha256",
        "source_nyquist_positive_zero",
        "new_modes_positive_zero",
        "target_structure_passed",
        "target_relative_error",
        "enstrophy_relative_error",
    ),
)
def test_fixed_field_transfer_gate_drift_stops_before_every_objective(
    field_index: Literal[0, 1],
    gate_name: Literal[
        "common_source_sha256",
        "common_target_sha256",
        "source_nyquist_positive_zero",
        "new_modes_positive_zero",
        "target_structure_passed",
        "target_relative_error",
        "enstrophy_relative_error",
    ],
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
    fixed_field_transfers: tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if gate_name.endswith("sha256"):
        drifted_value: object = "0" * 64
    elif gate_name == "target_relative_error":
        drifted_value = nextafter(runner.STRUCTURE_TOLERANCE, float("inf"))
    elif gate_name == "enstrophy_relative_error":
        drifted_value = nextafter(runner.TRANSFER_ENSTROPHY_TOLERANCE, float("inf"))
    else:
        drifted_value = False
    transfers = list(fixed_field_transfers)
    transfers[field_index] = transfers[field_index].model_copy(update={gate_name: drifted_value})
    injected = (transfers[0], transfers[1])
    monkeypatch.setattr(runner, "_transfer_fixed_fields", lambda _execution: injected)

    _assert_fixed_field_preflight_stops_before_objectives(reconnaissance_execution, monkeypatch)


def test_fixed_field_reevaluation_scope_configs_hashes_and_objectives(
    fixed_field_reevaluation: runner.G2FixedFieldReevaluationResult,
) -> None:
    result = fixed_field_reevaluation
    assert result.scope.mode == "nonproduction"
    assert result.scope.evidence_class == "calibration"
    assert result.scope.clay_door == "none"
    assert result.scope.persistence == "in_memory_only"
    assert result.scope.scientific_ceiling == "numerical_reconnaissance_only"
    assert result.source_reconnaissance_result_sha256 == ORIGINAL_RESULT_SHA256
    assert (
        result.coarse_config.grid_size,
        result.coarse_config.time_step,
        result.coarse_config.step_count,
    ) == (24, 0.0005, 30)
    assert (
        result.spatial_config.grid_size,
        result.spatial_config.time_step,
        result.spatial_config.step_count,
    ) == (48, 0.0005, 30)
    assert (
        result.temporal_config.grid_size,
        result.temporal_config.time_step,
        result.temporal_config.step_count,
    ) == (48, 0.00025, 60)
    assert tuple(field.role for field in result.fields) == (
        "initial_optimizer_field",
        "accepted_iteration_5_field",
    )
    assert tuple(field.source_field_sha256 for field in result.fields) == (
        EXPECTED_SOURCE_FIELD_SHA256
    )
    assert tuple(field.transferred_field_sha256 for field in result.fields) == (
        EXPECTED_TRANSFERRED_FIELD_SHA256
    )
    assert tuple(field.coarse_objective for field in result.fields) == (
        36.61406810279782,
        38.05088888010808,
    )
    assert (
        len(
            tuple(
                objective
                for field in result.fields
                for objective in (
                    field.coarse_objective,
                    field.spatial_objective,
                    field.temporal_objective,
                )
            )
        )
        == 6
    )


def test_fixed_field_reevaluation_reconstructs_transfer_and_refinement_gates(
    fixed_field_reevaluation: runner.G2FixedFieldReevaluationResult,
) -> None:
    result = fixed_field_reevaluation
    for field in result.fields:
        expected_space = abs(field.spatial_objective - field.coarse_objective) / max(
            field.spatial_objective,
            field.coarse_objective,
            1.0,
        )
        expected_time = abs(field.temporal_objective - field.spatial_objective) / max(
            field.temporal_objective,
            field.spatial_objective,
            1.0,
        )
        expected_uncertainty = abs(field.spatial_objective - field.coarse_objective) + abs(
            field.temporal_objective - field.spatial_objective
        )
        assert field.spatial_relative_difference == expected_space
        assert field.temporal_relative_difference == expected_time
        assert field.combined_refinement_uncertainty == expected_uncertainty
        assert field.spatial_relative_difference <= 0.02
        assert field.temporal_relative_difference <= 0.01
        assert field.common_source_sha256 == field.common_target_sha256
        assert field.common_source_sha256 == field.source_field_sha256
        assert field.source_nyquist_positive_zero
        assert field.new_modes_positive_zero
        assert field.target_structure_passed
        assert field.transfer_passed
        assert field.passed

    initial, fifth = result.fields
    expected_gains = (
        fifth.coarse_objective - initial.coarse_objective,
        fifth.spatial_objective - initial.spatial_objective,
        fifth.temporal_objective - initial.temporal_objective,
    )
    assert (result.coarse_gain, result.spatial_gain, result.temporal_gain) == expected_gains
    assert result.combined_refinement_uncertainty == (
        initial.combined_refinement_uncertainty + fifth.combined_refinement_uncertainty
    )
    assert result.temporal_gain > 0.0
    assert result.temporal_gain > result.combined_refinement_uncertainty
    assert result.refined_gain_positive
    assert result.refinement_separated
    assert result.passed


@pytest.mark.parametrize(
    "mutation",
    (
        "source_field_id",
        "transferred_field_id",
        "source_field_sha256",
        "transferred_field_sha256",
        "common_source_sha256",
        "common_target_sha256",
        "source_nyquist_positive_zero",
        "new_modes_positive_zero",
        "target_structure_passed",
        "transfer_target_relative_error",
        "transfer_enstrophy_relative_error",
        "transfer_passed",
        "coarse_objective",
        "spatial_objective",
        "temporal_objective",
        "spatial_relative_difference",
        "temporal_relative_difference",
        "combined_refinement_uncertainty",
        "spatial_passed",
        "temporal_passed",
        "passed",
    ),
)
def test_fixed_field_reevaluation_rejects_one_field_evidence_mutations(
    mutation: Literal[
        "source_field_id",
        "transferred_field_id",
        "source_field_sha256",
        "transferred_field_sha256",
        "common_source_sha256",
        "common_target_sha256",
        "source_nyquist_positive_zero",
        "new_modes_positive_zero",
        "target_structure_passed",
        "transfer_target_relative_error",
        "transfer_enstrophy_relative_error",
        "transfer_passed",
        "coarse_objective",
        "spatial_objective",
        "temporal_objective",
        "spatial_relative_difference",
        "temporal_relative_difference",
        "combined_refinement_uncertainty",
        "spatial_passed",
        "temporal_passed",
        "passed",
    ],
    fixed_field_reevaluation: runner.G2FixedFieldReevaluationResult,
) -> None:
    payload = deepcopy(fixed_field_reevaluation.model_dump())
    field = payload["fields"][1]
    if mutation.endswith("field_id"):
        field[mutation] = f"mutated_{field[mutation]}"
    elif mutation.endswith("sha256"):
        field[mutation] = "0" * 64
    elif mutation in {
        "source_nyquist_positive_zero",
        "new_modes_positive_zero",
        "target_structure_passed",
        "transfer_passed",
        "spatial_passed",
        "temporal_passed",
        "passed",
    }:
        field[mutation] = not field[mutation]
    elif mutation == "transfer_target_relative_error":
        field[mutation] = nextafter(runner.STRUCTURE_TOLERANCE, float("inf"))
    elif mutation == "transfer_enstrophy_relative_error":
        field[mutation] = nextafter(runner.TRANSFER_ENSTROPHY_TOLERANCE, float("inf"))
    else:
        field[mutation] = nextafter(field[mutation], float("inf"))
    with pytest.raises(ValidationError):
        runner.G2FixedFieldReevaluationResult.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    "mutation",
    (
        "source_reconnaissance_result_sha256",
        "coarse_config",
        "spatial_config",
        "temporal_config",
        "field_order",
        "coarse_gain",
        "spatial_gain",
        "temporal_gain",
        "combined_refinement_uncertainty",
        "refined_gain_positive",
        "refinement_separated",
        "passed",
    ),
)
def test_fixed_field_reevaluation_rejects_one_field_result_mutations(
    mutation: Literal[
        "source_reconnaissance_result_sha256",
        "coarse_config",
        "spatial_config",
        "temporal_config",
        "field_order",
        "coarse_gain",
        "spatial_gain",
        "temporal_gain",
        "combined_refinement_uncertainty",
        "refined_gain_positive",
        "refinement_separated",
        "passed",
    ],
    fixed_field_reevaluation: runner.G2FixedFieldReevaluationResult,
) -> None:
    payload = deepcopy(fixed_field_reevaluation.model_dump())
    if mutation == "source_reconnaissance_result_sha256":
        payload[mutation] = "0" * 64
    elif mutation in {"coarse_config", "spatial_config", "temporal_config"}:
        payload[mutation]["seed"] += 1
    elif mutation == "field_order":
        payload["fields"] = tuple(reversed(payload["fields"]))
    elif mutation in {"refined_gain_positive", "refinement_separated", "passed"}:
        payload[mutation] = not payload[mutation]
    else:
        payload[mutation] = nextafter(payload[mutation], float("inf"))
    with pytest.raises(ValidationError):
        runner.G2FixedFieldReevaluationResult.model_validate(payload, strict=True)


def test_fixed_field_reevaluation_retains_a_coherent_failed_numerical_outcome(
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
    fixed_field_transfers: tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    objective_values = iter(
        (
            runner.INITIAL_COARSE_OBJECTIVE,
            runner.INITIAL_COARSE_OBJECTIVE,
            runner.INITIAL_COARSE_OBJECTIVE,
            runner.FIFTH_COARSE_OBJECTIVE,
            runner.FIFTH_COARSE_OBJECTIVE,
            runner.INITIAL_COARSE_OBJECTIVE,
        )
    )

    def coherent_failed_objective(
        _config: FixedStepIntegrationConfig,
        _initial: FourierVelocityField,
    ) -> Enstrophy:
        return next(objective_values)

    monkeypatch.setattr(
        runner,
        "_run_g2_optimizer_reconnaissance_execution",
        lambda: reconnaissance_execution,
    )
    monkeypatch.setattr(runner, "_transfer_fixed_fields", lambda _execution: fixed_field_transfers)
    monkeypatch.setattr(runner, "_objective_only", coherent_failed_objective)

    failed = runner.run_g2_fixed_field_reevaluation()

    assert not failed.fields[1].temporal_passed
    assert not failed.refined_gain_positive
    assert not failed.refinement_separated
    assert not failed.passed
    with pytest.raises(StopIteration):
        next(objective_values)


def test_fixed_field_spatial_and_temporal_objectives_receive_identical_n48_bytes(
    reconnaissance_execution: runner._G2ReconnaissanceExecution,
    fixed_field_transfers: tuple[runner._G2FixedFieldTransfer, runner._G2FixedFieldTransfer],
    fixed_field_reevaluation: runner.G2FixedFieldReevaluationResult,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    objective_values = iter(
        objective
        for field in fixed_field_reevaluation.fields
        for objective in (
            field.coarse_objective,
            field.spatial_objective,
            field.temporal_objective,
        )
    )
    captured: list[tuple[GridSize, TimeStep, Sha256Digest]] = []

    def capture_objective(
        config: FixedStepIntegrationConfig,
        initial: FourierVelocityField,
    ) -> Enstrophy:
        captured.append(
            (
                config.grid_size,
                config.time_step,
                sha256(initial.tobytes(order="C")).hexdigest(),
            )
        )
        return next(objective_values)

    monkeypatch.setattr(
        runner,
        "_run_g2_optimizer_reconnaissance_execution",
        lambda: reconnaissance_execution,
    )
    monkeypatch.setattr(runner, "_transfer_fixed_fields", lambda _execution: fixed_field_transfers)
    monkeypatch.setattr(runner, "_objective_only", capture_objective)

    replay = runner.run_g2_fixed_field_reevaluation()

    assert replay.model_dump_json() == fixed_field_reevaluation.model_dump_json()
    assert captured == [
        (24, 0.0005, EXPECTED_SOURCE_FIELD_SHA256[0]),
        (48, 0.0005, EXPECTED_TRANSFERRED_FIELD_SHA256[0]),
        (48, 0.00025, EXPECTED_TRANSFERRED_FIELD_SHA256[0]),
        (24, 0.0005, EXPECTED_SOURCE_FIELD_SHA256[1]),
        (48, 0.0005, EXPECTED_TRANSFERRED_FIELD_SHA256[1]),
        (48, 0.00025, EXPECTED_TRANSFERRED_FIELD_SHA256[1]),
    ]
    with pytest.raises(StopIteration):
        next(objective_values)


def test_fixed_field_reevaluation_fresh_process_replay_matches_complete_json_and_sha256(
    tmp_path: Path,
) -> None:
    environment = os.environ.copy()
    for name in runner.NUMERICAL_THREAD_ENVIRONMENT:
        environment[name] = "1"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONPYCACHEPREFIX"] = str(tmp_path / "fixed-field-pycache")
    script = "\n".join(
        (
            "import sys",
            "from hashlib import sha256",
            "from ns_persistence.experiments import g2_optimizer_reconnaissance as runner",
            "payload = runner.run_g2_fixed_field_reevaluation().model_dump_json()",
            "sys.stdout.write(payload + '\\n' + sha256(payload.encode()).hexdigest())",
        )
    )
    outputs = []
    for _replay_index in range(2):
        completed = subprocess.run(
            (sys.executable, "-c", script),
            cwd=PROJECT_ROOT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
        assert completed.returncode == 0, completed.stderr
        outputs.append(completed.stdout)
    assert outputs[0] == outputs[1]
    payload, payload_sha256 = outputs[0].splitlines()
    assert sha256(payload.encode("utf-8")).hexdigest() == payload_sha256
    assert payload_sha256 == FIXED_FIELD_RESULT_SHA256


def test_reconnaissance_fresh_process_replay_matches_complete_json_and_sha256(
    tmp_path: Path,
) -> None:
    environment = os.environ.copy()
    for name in runner.NUMERICAL_THREAD_ENVIRONMENT:
        environment[name] = "1"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONPYCACHEPREFIX"] = str(tmp_path / "absent-pycache")
    script = "\n".join(
        (
            "import json",
            "import sys",
            "from hashlib import sha256",
            "from ns_persistence.experiments import g2_optimizer_reconnaissance as runner",
            "payload = runner.run_g2_optimizer_reconnaissance().model_dump_json()",
            "record = {'payload': payload, 'sha256': sha256(payload.encode('utf-8')).hexdigest()}",
            "sys.stdout.write(json.dumps(record, sort_keys=True))",
        )
    )
    outputs = []
    for _replay_index in range(2):
        completed = subprocess.run(
            (sys.executable, "-c", script),
            cwd=PROJECT_ROOT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
        assert completed.returncode == 0, completed.stderr
        outputs.append(json.loads(completed.stdout))
    assert outputs[0] == outputs[1]
    payload = outputs[0]["payload"]
    assert outputs[0]["sha256"] == sha256(payload.encode("utf-8")).hexdigest()


@pytest.mark.parametrize("source", ("bootstrap", "live"))
@pytest.mark.parametrize("malformed", (None, "", "01", "2", "one"))
def test_reconnaissance_preflight_rejects_every_malformed_thread_value_before_numerics(
    source: Literal["bootstrap", "live"],
    malformed: Literal[None, "", "01", "2", "one"],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _freeze_in_process_environment(monkeypatch)
    target_name = runner.NUMERICAL_THREAD_ENVIRONMENT[0]
    if source == "bootstrap":
        frozen = list(runner.NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY)
        frozen[0] = malformed
        monkeypatch.setattr(
            runner,
            "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
            tuple(frozen),
        )
    elif malformed is None:
        monkeypatch.delenv(target_name, raising=False)
    else:
        monkeypatch.setenv(target_name, malformed)

    def forbidden_numerical_entry(*_arguments: object) -> object:
        raise AssertionError("numerical work started before runtime preflight")

    monkeypatch.setattr(runner, "_initial_field", forbidden_numerical_entry)
    with pytest.raises(RuntimeError, match="numerical environment"):
        run_g2_optimizer_reconnaissance()


def test_reconnaissance_preflight_rejects_numpy_preimport(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _freeze_in_process_environment(monkeypatch)
    monkeypatch.setattr(runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", True)
    with pytest.raises(RuntimeError, match="numerical environment"):
        runner.require_frozen_g2_reconnaissance_environment()


def test_reconnaissance_backtrack_index_24_is_constructible_and_25_is_rejected() -> None:
    boundary_trial = _accepted_trial(runner.MAXIMUM_BACKTRACK_INDEX)
    assert boundary_trial.backtrack_index == 24

    with pytest.raises(ValidationError, match="backtrack limit"):
        _accepted_trial(runner.MAXIMUM_BACKTRACK_INDEX + 1)


def test_reconnaissance_iteration_rejects_more_than_25_trials() -> None:
    boundary_trial = _accepted_trial(runner.MAXIMUM_BACKTRACK_INDEX)
    with pytest.raises(ValidationError, match="trial limit"):
        G2ReconnaissanceIteration(
            iteration_index=0,
            objective_before=boundary_trial.objective_before,
            objective_after=boundary_trial.objective,
            accepted_alpha=boundary_trial.alpha,
            slope=boundary_trial.slope,
            slope_riesz_relative_error=0.0,
            rho=1.0,
            accepted_enstrophy_relative_error=boundary_trial.enstrophy_relative_error,
            trials=tuple(boundary_trial for _ in range(26)),
        )


@pytest.mark.parametrize(
    "mutation",
    (
        "objective_before",
        "slope",
        "alpha_zero",
        "backtrack_index",
        "alpha",
        "armijo_coefficient",
        "armijo_lower_bound",
        "armijo_passed",
        "strict_increase_passed",
        "accepted",
    ),
)
def test_reconnaissance_trial_rejects_one_field_armijo_mutations(
    mutation: Literal[
        "objective_before",
        "slope",
        "alpha_zero",
        "backtrack_index",
        "alpha",
        "armijo_coefficient",
        "armijo_lower_bound",
        "armijo_passed",
        "strict_increase_passed",
        "accepted",
    ],
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    payload = deepcopy(reconnaissance.model_dump())
    trial = payload["iterations"][3]["trials"][0]
    if mutation in {"armijo_passed", "strict_increase_passed", "accepted"}:
        trial[mutation] = not trial[mutation]
    elif mutation == "backtrack_index":
        trial[mutation] += 1
    else:
        trial[mutation] = nextafter(trial[mutation], float("inf"))
    with pytest.raises(ValidationError):
        G2ReconnaissanceResult.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    "mutation",
    (
        "iteration_index",
        "objective_chain",
        "objective_sequence",
        "initial_enstrophy_tolerance",
    ),
)
def test_reconnaissance_result_rejects_one_field_sequence_mutations(
    mutation: Literal[
        "iteration_index",
        "objective_chain",
        "objective_sequence",
        "initial_enstrophy_tolerance",
    ],
    reconnaissance: G2ReconnaissanceResult,
) -> None:
    payload = deepcopy(reconnaissance.model_dump())
    if mutation == "iteration_index":
        payload["iterations"][2]["iteration_index"] += 1
    elif mutation == "objective_chain":
        current = payload["iterations"][2]["objective_before"]
        payload["iterations"][2]["objective_before"] = nextafter(current, float("inf"))
    elif mutation == "objective_sequence":
        objective_sequence = list(payload["objective_sequence"])
        objective_sequence[2] = nextafter(objective_sequence[2], float("inf"))
        payload["objective_sequence"] = tuple(objective_sequence)
    else:
        payload["initial_enstrophy_relative_error"] = nextafter(1.0e-12, float("inf"))
    with pytest.raises(ValidationError):
        G2ReconnaissanceResult.model_validate(payload, strict=True)


def test_reconnaissance_does_not_import_packet2c_evaluator() -> None:
    source_path = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "ns_persistence"
        / "experiments"
        / "g2_optimizer_reconnaissance.py"
    )
    tree = ast.parse(source_path.read_text())
    imported_modules = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    imported_modules.update(
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    )
    assert "ns_persistence.g2_optimizer_evaluator" not in imported_modules


def test_reconnaissance_module_has_no_filesystem_io_surface() -> None:
    source_path = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "ns_persistence"
        / "experiments"
        / "g2_optimizer_reconnaissance.py"
    )
    tree = ast.parse(source_path.read_text())
    imported_roots = {
        node.module.split(".", maxsplit=1)[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    imported_roots.update(
        alias.name.split(".", maxsplit=1)[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    )
    called_names = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    called_attributes = {
        node.func.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    }
    assert imported_roots.isdisjoint({"pathlib", "pickle", "shutil", "sqlite3", "tempfile"})
    assert called_names.isdisjoint({"open"})
    assert called_attributes.isdisjoint(
        {"dump", "save", "savez", "savez_compressed", "tofile", "write_bytes", "write_text"}
    )
