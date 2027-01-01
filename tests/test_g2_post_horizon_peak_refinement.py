from __future__ import annotations

import shutil
import subprocess
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import g2_optimizer_reconnaissance as reconnaissance
from ns_persistence.experiments import g2_post_horizon_peak_refinement as post_horizon
from ns_persistence.experiments import g2_trajectory_depletion_diagnostics as sealed_diagnostic
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    FourierVelocityField,
    IntegrationStepFields,
    freeze_optimizer_fourier_field,
)


def _resources() -> post_horizon.G2RunResourceMeasurements:
    return post_horizon.G2RunResourceMeasurements(
        process_id=1,
        started_monotonic=1.0,
        ended_monotonic=2.0,
        maximum_rss_bytes=1,
    )


def _source_authorization() -> post_horizon.G2SourceAuthorization:
    paths: tuple[post_horizon.G2AuthorizedSourcePath, ...] = (
        "pyproject.toml",
        "research/g2-post-horizon-frozen-config.json",
        "research/g2-post-horizon-independent-seal-amendment.md",
        "research/g2-post-horizon-peak-refinement-plan.md",
        "research/g2-post-horizon-python-design.md",
        "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
        "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
        "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py",
        "tests/test_g2_post_horizon_independent_verifier.py",
        "tests/test_g2_post_horizon_peak_refinement.py",
        "tests/test_g2_post_horizon_e2_seal.py",
        "uv.lock",
    )
    return post_horizon.G2SourceAuthorization(
        head_commit="a" * 40,
        git_status_porcelain="",
        files=tuple(
            post_horizon.G2AuthorizedSourceFile(path=path, sha256="b" * 64) for path in paths
        ),
    )


def _campaign_resources() -> post_horizon.G2CampaignResourceMeasurements:
    return post_horizon.G2CampaignResourceMeasurements(
        requested_workers=1,
        effective_workers=1,
        process_ids=(1,),
        started_monotonic=1.0,
        ended_monotonic=2.0,
        maximum_per_worker_rss_bytes=1,
        maximum_aggregate_rss_bytes=1,
        address_space_guard_supported=True,
    )


def _attempt_marker_for_tests() -> post_horizon.G2AttemptMarker:
    preflight = post_horizon.resource_preflight_from_measurements(
        64 * 2**30,
        64 * 2**30,
        1,
        1,
        1,
    )
    return post_horizon.G2AttemptMarker(
        schema_version="g2-post-horizon-attempt-v1",
        mode="run",
        plan_sha256=post_horizon.PLAN_SHA256,
        frozen_config_sha256=post_horizon.FROZEN_CONFIG_SHA256,
        source_reconnaissance_result_sha256=(post_horizon.SOURCE_RECONNAISSANCE_RESULT_SHA256),
        source_fixed_field_result_sha256=post_horizon.SOURCE_FIXED_FIELD_RESULT_SHA256,
        source_trajectory_diagnostic_sha256=(post_horizon.SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256),
        initial_integrated_state_sha256=post_horizon.INITIAL_INTEGRATED_STATE_SHA256,
        fifth_integrated_state_sha256=post_horizon.FIFTH_INTEGRATED_STATE_SHA256,
        protocol=post_horizon.frozen_g2_post_horizon_protocol(),
        initial_n48_sha256=post_horizon.INITIAL_INTEGRATED_STATE_SHA256,
        fifth_n48_sha256=post_horizon.FIFTH_INTEGRATED_STATE_SHA256,
        initial_n96_sha256="3" * 64,
        fifth_n96_sha256="4" * 64,
        numerical_thread_environment=tuple(
            (name, "1") for name in post_horizon.NUMERICAL_THREAD_ENVIRONMENT
        ),
        resource_preflight=preflight,
        source_authorization=_source_authorization(),
        command=("post-horizon", "run"),
    )


def _rewrite_run_manifest_digest(run_directory: Path, child_name: str) -> None:
    manifest_path = run_directory / post_horizon.RUN_MANIFEST_NAME
    manifest = post_horizon.G2RunManifest.model_validate_json(
        manifest_path.read_bytes(), strict=True
    )
    child = run_directory / child_name
    files = tuple(
        item.model_copy(
            update={"byte_count": child.stat().st_size, "sha256": post_horizon._sha256_file(child)}
        )
        if item.path == child_name
        else item
        for item in manifest.payload.files
    )
    payload = manifest.payload.model_copy(update={"files": files})
    replacement = post_horizon.G2RunManifest(
        payload=payload,
        run_digest=post_horizon.run_digest_from_payload(payload),
    )
    manifest_path.write_bytes(replacement.model_dump_json().encode("utf-8") + b"\n")


def _constant_refinement_row(
    observable: str,
    kind: post_horizon.G2ObservableKind,
    value: float,
) -> post_horizon.G2RefinementRow:
    values = post_horizon.G2RefinementValues(
        n48_h0=value,
        n48_h1=value,
        n48_h2=value,
        n96_h0=value,
        n96_h1=value,
        n96_h2=value,
    )
    return post_horizon.build_refinement_row(observable, kind, values)


def _successful_aggregate() -> post_horizon.G2ScientificAggregate:
    protocol = post_horizon.frozen_g2_post_horizon_protocol()
    anchor = 0.04
    decay = anchor + post_horizon.DECAY_INTERVAL
    peak_interiority = tuple(
        post_horizon.G2PeakInteriority(
            configuration_id=configuration.configuration_id,
            earliest_global_maximum_index=160,
            event_bracket_contains_global_maximum=True,
            every_competing_sample_separated=True,
            passed=True,
        )
        for configuration in protocol.configurations
    )
    decompositions = tuple(
        post_horizon.G2BetweenFieldDecomposition(
            configuration_id=configuration.configuration_id,
            physical_time=physical_time,
            enstrophy_difference=0.75,
            initial_enstrophy_difference=0.0,
            integrated_stretching_difference=1.0,
            integrated_viscous_difference=-0.25,
            relative_residual=0.0,
            passed=True,
        )
        for configuration in protocol.configurations
        for physical_time in (post_horizon.EVENT_SEARCH_START, anchor, decay, post_horizon.T_POST)
    )
    chi_summaries = tuple(
        post_horizon.G2ChiConfigurationSummary(
            configuration_id=configuration.configuration_id,
            cancellation_contrast_at_fixed=0.3,
            cancellation_contrast_at_anchor=0.3,
            cancellation_contrast_at_decay=0.3,
            magnitude_contrast_at_fixed=0.1,
            magnitude_contrast_at_anchor=0.1,
            magnitude_contrast_at_decay=0.1,
            mean_cancellation_contrast=0.3,
            mean_magnitude_contrast=0.1,
            mean_difference=0.19999999999999998,
        )
        for configuration in protocol.configurations
    )
    values_by_name = {
        "peak-time": 0.04,
        "peak-enstrophy": 2.0,
        "peak-amplification": 1.5,
        "postpeak-decay": 0.5,
        "anchor-enstrophy-advantage": 0.5,
        "terminal-enstrophy-advantage": 0.5,
    }
    rows: list[post_horizon.G2RefinementRow] = []
    for name, kind in post_horizon._expected_observable_kinds(True).items():
        if name.startswith("decomposition-viscous-"):
            value = -0.25
        elif name.startswith("decomposition-enstrophy-"):
            value = 0.75
        elif name.startswith("decomposition-stretching-"):
            value = 1.0
        elif name.startswith("chi-cancel-"):
            value = 0.3
        elif name.startswith("chi-magnitude-"):
            value = 0.1
        elif name == "chi-mean-difference":
            value = 0.19999999999999998
        else:
            value = values_by_name.get(name, 1.0)
        rows.append(_constant_refinement_row(name, kind, value))
    comparison = post_horizon.G2SharedStateComparison(
        spatial_core_relative_error=0.0,
        temporal_core_relative_error=0.0,
        spatial_enstrophy_relative_error=0.0,
        temporal_enstrophy_relative_error=0.0,
        passed=True,
    )
    shared_states = tuple(
        post_horizon.G2SharedStateAtTime(
            role=role,
            common_index=common_index,
            physical_time=common_index * post_horizon.COMMON_ANALYSIS_STEP,
            comparison=comparison,
        )
        for role in protocol.roles
        for common_index in range(post_horizon.COMMON_STATE_COUNT)
    )
    return post_horizon.G2ScientificAggregate(
        reference_anchor=anchor,
        reference_decay_time=decay,
        peak_interiority=peak_interiority,
        decompositions=decompositions,
        chi_summaries=chi_summaries,
        chi_failure=None,
        refinement_rows=tuple(rows),
        shared_states=shared_states,
        peak_interiority_passed=True,
        amplification_passed=True,
        decay_passed=True,
        scientific_signs_passed=True,
    )


MECHANISM_SIGN_ROWS = (
    "anchor-enstrophy-advantage",
    "terminal-enstrophy-advantage",
    *(
        f"decomposition-{term}-{label}"
        for label in ("fixed", "anchor", "decay", "terminal")
        for term in ("stretching", "viscous", "enstrophy")
    ),
    *(
        f"chi-{kind}-{label}"
        for kind in ("cancel", "magnitude")
        for label in ("fixed", "anchor", "decay")
    ),
    "chi-cancel-mean",
    "chi-magnitude-mean",
    "chi-mean-difference",
)


def test_frozen_protocol_contains_the_complete_ordered_hierarchy() -> None:
    protocol = post_horizon.frozen_g2_post_horizon_protocol()

    assert protocol.run_count == 12
    assert len(protocol.configurations) == 6
    assert tuple(item.configuration_id for item in protocol.configurations) == (
        "n48-h0",
        "n48-h1",
        "n48-h2",
        "n96-h0",
        "n96-h1",
        "n96-h2",
    )
    assert tuple(item.step_count for item in protocol.configurations) == (
        480,
        960,
        1920,
        480,
        960,
        1920,
    )


@pytest.mark.parametrize(
    ("event_time", "expected"),
    ((0.03725, 0.0375), (0.0375, 0.0375)),
)
def test_common_anchor_uses_exact_ceiling_with_equality_retained(
    event_time: float,
    expected: float,
) -> None:
    assert post_horizon.analysis_anchor(event_time) == expected


def test_linear_hermite_peak_uses_the_exact_interior_root() -> None:
    solution = post_horizon.solve_hermite_peak(0.75, 0.75, 1.0, -1.0, 1.0, 1.0e-8)

    assert solution.root == 0.5
    assert solution.peak_enstrophy == 1.0
    assert solution.second_derivative == -2.0


def test_quadratic_hermite_peak_uses_the_stable_two_root_formula() -> None:
    solution = post_horizon.solve_hermite_peak(1.0, 13.0 / 12.0, 1.0, -0.5, 1.0, 1.0e-8)

    assert solution.root == pytest.approx(0.5)
    assert solution.peak_enstrophy == pytest.approx(59.0 / 48.0)


def test_hermite_peak_rejects_a_zero_discriminant() -> None:
    with pytest.raises(ValueError, match="discriminant"):
        post_horizon.solve_hermite_peak(
            -1.0 / 24.0,
            1.0 / 24.0,
            0.25,
            0.25,
            1.0,
            1.0e-8,
        )


def test_temporal_order_gate_accepts_fourth_order_and_rejects_third_order() -> None:
    assert post_horizon.temporal_order_or_floor(
        (17.0 / 16.0, 257.0 / 256.0, 4097.0 / 4096.0),
        1.0e-15,
    )
    assert not post_horizon.temporal_order_or_floor(
        (9.0 / 8.0, 65.0 / 64.0, 513.0 / 512.0),
        1.0e-15,
    )


def test_refinement_row_reconstructs_and_rejects_a_forged_pass() -> None:
    values = post_horizon.G2RefinementValues(
        n48_h0=1.0,
        n48_h1=1.0,
        n48_h2=1.0,
        n96_h0=1.0,
        n96_h1=1.0,
        n96_h2=1.0,
    )
    row = post_horizon.build_refinement_row("terminal-enstrophy", "smooth", values)
    assert row.passed

    payload = row.model_dump()
    payload["passed"] = False
    with pytest.raises(ValidationError, match="does not reconstruct"):
        post_horizon.G2RefinementRow.model_validate(payload)


def test_peak_time_refinement_adds_one_finest_step_to_uncertainty() -> None:
    values = post_horizon.G2RefinementValues(
        n48_h0=0.04,
        n48_h1=0.04,
        n48_h2=0.04,
        n96_h0=0.04,
        n96_h1=0.04,
        n96_h2=0.04,
    )
    row = post_horizon.build_refinement_row("peak-time", "peak_time", values)

    assert row.uncertainty > post_horizon.configuration_by_id("n96-h2").time_step
    assert row.uncertainty <= 0.0005
    assert row.passed


def _sparse_modal_arrays(
    modes: tuple[tuple[int, int, int], ...],
    enstrophy: tuple[float, ...],
    palinstrophy: tuple[float, ...],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mode_numbers = np.zeros((3, len(modes), 1, 1), dtype=np.float64)
    enstrophy_density = np.zeros((len(modes), 1, 1), dtype=np.float64)
    palinstrophy_density = np.zeros((len(modes), 1, 1), dtype=np.float64)
    for index, mode in enumerate(modes):
        mode_numbers[:, index, 0, 0] = mode
        enstrophy_density[index, 0, 0] = enstrophy[index]
        palinstrophy_density[index, 0, 0] = palinstrophy[index]
    return mode_numbers, enstrophy_density, palinstrophy_density


def test_n48_buffer_boundary_and_palinstrophy_weight_are_exact() -> None:
    arrays = _sparse_modal_arrays(
        ((1, 0, 0), (12, 0, 0)),
        (3.0, 1.0),
        (3.0, 144.0),
    )
    summary = post_horizon.modal_tail_summary_from_density(48, *arrays)

    assert summary.radial_tail_enstrophy_fraction == 0.25
    assert summary.buffer_enstrophy_fraction == 0.25
    assert summary.buffer_palinstrophy_fraction == pytest.approx(48.0 / 49.0)


def test_n96_radial_boundary_uses_the_full_squared_radius() -> None:
    arrays = _sparse_modal_arrays(
        ((1, 0, 0), (24, 6, 2)),
        (3.0, 1.0),
        (3.0, 616.0),
    )
    summary = post_horizon.modal_tail_summary_from_density(96, *arrays)

    assert summary.radial_tail_enstrophy_fraction == 0.25
    assert summary.buffer_enstrophy_fraction == 0.0
    assert summary.common_outer_enstrophy_fraction == 0.25


def test_transfer_preserves_every_embedded_coefficient_and_new_modes_are_positive_zero() -> None:
    source = np.zeros((3, 48, 48, 48), dtype=np.dtype("<c16"))
    source[0, 1, 2, 3] = complex(1.25, -0.5)
    source[1, -1, -2, -3] = complex(1.25, 0.5)
    frozen = freeze_optimizer_fourier_field(source)

    transferred = post_horizon.transfer_projected_n48_to_n96(frozen)
    target = transferred.as_array()
    assert target[0, 1, 2, 3] == source[0, 1, 2, 3]
    assert target[1, -1, -2, -3] == source[1, -1, -2, -3]
    assert sha256(transferred.to_bytes()).hexdigest() == post_horizon.authoritative_field_hash(
        transferred
    )
    assert np.signbit(target.real[target == 0.0]).sum() == 0
    assert np.signbit(target.imag[target == 0.0]).sum() == 0


def test_nested_envelope_discriminator_and_status_precedence_are_fail_closed() -> None:
    prefix = post_horizon.G2_RUN_ENVELOPE_ADAPTER.validate_python(
        {
            "kind": "failed_prefix",
            "run_id": "g2-post-n48-h0-initial",
            "configuration_id": "n48-h0",
            "role": "initial_optimizer_field",
            "last_valid_index": 2,
            "attempted_index": 3,
            "failure": {
                "phase": "rk_stage",
                "failure_kind": "nonfinite",
                "last_valid_index": 2,
                "attempted_index": 3,
                "rk_stage_cfl_values": None,
                "terminal_cfl": None,
                "offending_value": None,
                "ceiling": None,
            },
            "resources": _resources().model_dump(),
        }
    )
    assert isinstance(prefix, post_horizon.G2FailedPrefixRun)
    decision = post_horizon.G2CheckpointDecision(
        all_runs_completed=False,
        resolution_passed=True,
        event_passed=True,
        scientific_signs_passed=True,
        public_reintegration_passed=False,
        status="candidate_resolution_inconclusive",
    )
    assert decision.status == "candidate_resolution_inconclusive"
    with pytest.raises(ValidationError):
        post_horizon.G2CheckpointDecision.model_validate(
            {
                "all_runs_completed": False,
                "resolution_passed": True,
                "event_passed": True,
                "scientific_signs_passed": True,
                "public_reintegration_passed": False,
                "status": "scientific_passed",
            }
        )


def _smooth_single_mode_field(grid_size: int) -> np.ndarray:
    configuration = post_horizon.configuration_by_id(f"n{grid_size}-h0")
    operators = SpectralOperators(configuration.integration_config())
    axis = np.linspace(0.0, 1.0, grid_size, endpoint=False)
    velocity = np.zeros((3, grid_size, grid_size, grid_size), dtype=np.float64)
    velocity[1] = np.sin(2.0 * np.pi * axis)[:, None, None]
    projected = operators.project(operators.forward(velocity))
    projected[:, ~operators.dealias_mask] = 0.0j
    return projected


def test_generic_endpoint_diagnostic_reconstructs_every_primitive_gate() -> None:
    configuration = post_horizon.configuration_by_id("n48-h0")
    state = _smooth_single_mode_field(48)
    frozen = freeze_optimizer_fourier_field(state)
    request = post_horizon.G2TrajectoryExecutionRequest(
        run_id="g2-post-n48-h0-initial_optimizer_field",
        configuration=configuration,
        role="initial_optimizer_field",
        initial_state=frozen,
    )
    operators = SpectralOperators(configuration.integration_config())

    sample, retained = post_horizon.compute_post_horizon_diagnostic(
        request,
        operators,
        state,
        0,
        None,
        None,
    )

    assert retained is not None
    assert retained.step_index == 0
    assert sample.retained_state_sha256 == retained.sha256
    assert sample.kinetic_derivative_direct == -0.02 * sample.enstrophy
    assert sample.enstrophy_derivative_direct == (
        sample.signed_stretching - 0.01 * sample.palinstrophy
    )
    assert sample.structure_passed
    assert sample.pointwise_identities_passed
    assert sample.tail.modal_interiority_passed


def test_native_cfl_evidence_is_exact_for_initial_and_completed_endpoints() -> None:
    configuration = post_horizon.configuration_by_id("n48-h0")
    state = _smooth_single_mode_field(48)
    request = post_horizon.G2TrajectoryExecutionRequest(
        run_id="g2-post-n48-h0-initial_optimizer_field",
        configuration=configuration,
        role="initial_optimizer_field",
        initial_state=freeze_optimizer_fourier_field(state),
    )
    operators = SpectralOperators(configuration.integration_config())
    initial, _retained = post_horizon.compute_post_horizon_diagnostic(
        request, operators, state, 0, None, None
    )
    assert initial.rk_stage_cfl_values is None
    assert initial.terminal_cfl is None
    assert initial.maximum_stage_cfl == 0.0

    cfl_values: post_horizon.G2RkStageCflValues = (0.1, 0.2, 0.3, 0.4)
    endpoint, _retained = post_horizon.compute_post_horizon_diagnostic(
        request, operators, state, 1, cfl_values, 0.25
    )
    assert endpoint.maximum_stage_cfl == 0.4
    payload = endpoint.model_dump()
    payload["maximum_stage_cfl"] = 0.3
    with pytest.raises(ValidationError, match="diagnostic does not reconstruct"):
        post_horizon.G2PostHorizonDiagnosticSample.model_validate(payload)


@pytest.mark.parametrize(
    ("phase", "failure_kind", "stage_values", "terminal_cfl"),
    (
        ("terminal", "nonfinite", None, None),
        ("terminal", "structural", (0.1, 0.1, 0.1, 0.1), 0.1),
        ("rk_stage", "structural", None, None),
        ("rk_stage", "nonfinite", (0.1, 0.1, 0.1, 0.1), None),
        ("endpoint_diagnostic", "nonfinite", None, None),
    ),
)
def test_failure_phase_kind_and_cfl_matrix_rejects_impossible_evidence(
    phase: post_horizon.G2FailurePhase,
    failure_kind: post_horizon.G2FailureKind,
    stage_values: post_horizon.G2RkStageCflValues | None,
    terminal_cfl: float | None,
) -> None:
    with pytest.raises(ValidationError, match="CFL evidence"):
        post_horizon.G2FailureMetadata(
            phase=phase,
            failure_kind=failure_kind,
            last_valid_index=0,
            attempted_index=1,
            rk_stage_cfl_values=stage_values,
            terminal_cfl=terminal_cfl,
            offending_value=None,
            ceiling=None,
        )


def test_typed_chi_failure_uses_configuration_role_step_quantity_order() -> None:
    protocol = post_horizon.frozen_g2_post_horizon_protocol()
    state = _smooth_single_mode_field(48)
    configuration = post_horizon.configuration_by_id("n48-h0")
    request = post_horizon.G2TrajectoryExecutionRequest(
        run_id="g2-post-n48-h0-initial_optimizer_field",
        configuration=configuration,
        role="initial_optimizer_field",
        initial_state=freeze_optimizer_fourier_field(state),
    )
    base, _retained = post_horizon.compute_post_horizon_diagnostic(
        request,
        SpectralOperators(configuration.integration_config()),
        state,
        0,
        None,
        None,
    )
    defined = base.model_copy(update={"chi_cancellation": 0.1, "chi_magnitude": 0.2})
    samples: post_horizon.G2SampleMap = {
        (configuration.configuration_id, role): tuple(
            defined for _index in range(configuration.step_count + 1)
        )
        for configuration in protocol.configurations
        for role in protocol.roles
    }
    samples[("n48-h0", "initial_optimizer_field")] = tuple(
        defined.model_copy(update={"chi_magnitude": None}) if index == 160 else defined
        for index in range(configuration.step_count + 1)
    )
    samples[("n48-h0", "accepted_iteration_5_field")] = tuple(
        defined.model_copy(update={"chi_cancellation": None}) if index == 60 else defined
        for index in range(configuration.step_count + 1)
    )
    failure = post_horizon._first_chi_failure(samples, 0.04, 0.055)

    assert failure == post_horizon.G2ChiFailure(
        configuration_id="n48-h0",
        role="initial_optimizer_field",
        step_index=160,
        quantity="chi_magnitude",
    )


def test_canonical_hierarchy_replay_and_independent_interfaces_use_exact_run_sets() -> None:
    protocol = post_horizon.frozen_g2_post_horizon_protocol()
    n48 = freeze_optimizer_fourier_field(np.zeros((3, 48, 48, 48), dtype=np.dtype("<c16")))
    n96 = freeze_optimizer_fourier_field(np.zeros((3, 96, 96, 96), dtype=np.dtype("<c16")))
    requests = tuple(
        post_horizon.G2TrajectoryExecutionRequest(
            run_id=f"g2-post-{configuration.configuration_id}-{role}",
            configuration=configuration,
            role=role,
            initial_state=n48 if configuration.grid_size == 48 else n96,
        )
        for configuration in protocol.configurations
        for role in protocol.roles
    )

    def fake_executor(
        request: post_horizon.G2TrajectoryExecutionRequest,
    ) -> post_horizon.G2RunEnvelope:
        return post_horizon.G2CompletedRun(
            kind="completed",
            run_id=request.run_id,
            configuration_id=request.configuration.configuration_id,
            role=request.role,
            sample_count=request.configuration.step_count + 1,
            state_count=241,
            balance_prefix_count=request.configuration.step_count // 2,
            terminal_index=request.configuration.step_count,
            terminal_time=0.12,
            resources=_resources(),
            resolution_passed=True,
        )

    envelopes = post_horizon.execute_hierarchy_with(requests, fake_executor)
    assert len(envelopes) == 12
    assert post_horizon.replay_hierarchy_with(envelopes, requests, fake_executor)
    references = post_horizon.independently_recompute_references_with(requests, fake_executor)
    assert tuple(reference.run_id for reference in references) == (
        "g2-post-n96-h2-initial_optimizer_field",
        "g2-post-n96-h2-accepted_iteration_5_field",
    )

    with pytest.raises(ValueError, match="missing or reordered"):
        post_horizon.execute_hierarchy_with(tuple(reversed(requests)), fake_executor)


def test_generic_integrator_seals_exact_prefix_on_first_nonfinite_attempt(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    configuration = post_horizon.configuration_by_id("n48-h0")
    state = _smooth_single_mode_field(48)
    request = post_horizon.G2TrajectoryExecutionRequest(
        run_id="g2-post-n48-h0-initial_optimizer_field",
        configuration=configuration,
        role="initial_optimizer_field",
        initial_state=freeze_optimizer_fourier_field(state),
    )

    def nonfinite_first_step(
        self: FixedStepIntegratingFactorRK4,
        velocity_hat: FourierVelocityField,
    ) -> IntegrationStepFields:
        del self
        terminal = velocity_hat.copy()
        terminal[0, 0, 0, 0] = complex(float("nan"), 0.0)
        return terminal, (velocity_hat, velocity_hat, velocity_hat, velocity_hat)

    monkeypatch.setattr(
        FixedStepIntegratingFactorRK4,
        "step_with_stages",
        nonfinite_first_step,
    )
    boundary = post_horizon.G2InMemoryArtifactBoundary()
    previous_steps = post_horizon.new_hierarchy_step_count()

    execution = post_horizon.execute_post_horizon_trajectory(request, boundary)

    assert isinstance(execution.envelope, post_horizon.G2FailedPrefixRun)
    assert execution.envelope.last_valid_index == 0
    assert execution.envelope.attempted_index == 1
    assert execution.envelope.failure.phase == "terminal"
    assert execution.envelope.failure.failure_kind == "nonfinite"
    assert len(execution.samples) == 1
    assert post_horizon.new_hierarchy_step_count() == previous_steps + 1
    assert boundary.runs[request.run_id].execution == execution


def test_authority_hash_failure_precedes_fixed_field_recovery_and_new_steps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixed_recovery_calls = 0

    def forbidden_fixed_recovery() -> None:
        nonlocal fixed_recovery_calls
        fixed_recovery_calls += 1
        raise AssertionError("fixed fields were recovered before the old authority passed")

    monkeypatch.setattr(post_horizon, "require_frozen_post_horizon_environment", lambda: True)
    monkeypatch.setattr(
        sealed_diagnostic,
        "run_g2_trajectory_depletion_diagnostics",
        post_horizon.frozen_g2_post_horizon_protocol,
    )
    monkeypatch.setattr(
        reconnaissance,
        "_run_g2_fixed_field_reevaluation_execution",
        forbidden_fixed_recovery,
    )
    previous_steps = post_horizon.new_hierarchy_step_count()

    with pytest.raises(RuntimeError, match="sealed trajectory diagnostic identity"):
        post_horizon.require_authoritative_states()

    assert fixed_recovery_calls == 0
    assert post_horizon.new_hierarchy_step_count() == previous_steps


def test_artifact_layout_and_resource_preflight_are_exact_and_fail_closed() -> None:
    assert post_horizon.artifact_layout("n48-h0").completed_state_bytes == 344_622_288
    assert post_horizon.artifact_layout("n96-h2").completed_state_bytes == 2_892_543_696
    passing = post_horizon.resource_preflight_from_measurements(
        64 * 2**30,
        64 * 2**30,
        16 * 2**30,
        6,
        6,
    )
    assert passing.passed
    failing = post_horizon.resource_preflight_from_measurements(
        64 * 2**30 - 1,
        64 * 2**30,
        16 * 2**30,
        6,
        6,
    )
    assert not failing.passed

    payload = passing.model_dump()
    payload["passed"] = False
    with pytest.raises(ValidationError, match="does not reconstruct"):
        post_horizon.G2ResourcePreflight.model_validate(payload)


def test_filesystem_boundary_streams_validates_and_atomically_publishes(
    tmp_path: Path,
) -> None:
    configuration = post_horizon.configuration_by_id("n48-h0")
    state = _smooth_single_mode_field(48)
    request = post_horizon.G2TrajectoryExecutionRequest(
        run_id="g2-post-n48-h0-initial_optimizer_field",
        configuration=configuration,
        role="initial_optimizer_field",
        initial_state=freeze_optimizer_fourier_field(state),
    )
    operators = SpectralOperators(configuration.integration_config())
    sample, retained = post_horizon.compute_post_horizon_diagnostic(
        request, operators, state, 0, None, None
    )
    assert retained is not None
    failure = post_horizon.G2FailureMetadata(
        phase="terminal",
        failure_kind="nonfinite",
        last_valid_index=0,
        attempted_index=1,
        rk_stage_cfl_values=(0.0, 0.0, 0.0, 0.0),
        terminal_cfl=None,
        offending_value=None,
        ceiling=None,
    )
    envelope = post_horizon.G2FailedPrefixRun(
        kind="failed_prefix",
        run_id=request.run_id,
        configuration_id=configuration.configuration_id,
        role=request.role,
        last_valid_index=0,
        attempted_index=1,
        failure=failure,
        resources=_resources(),
    )
    execution = post_horizon.G2TrajectoryExecution(
        envelope=envelope,
        samples=(sample,),
        balance_prefixes=(),
    )
    preflight = post_horizon.resource_preflight_from_measurements(64 * 2**30, 64 * 2**30, 1, 1, 1)
    boundary = post_horizon.G2FilesystemArtifactBoundary(
        tmp_path, preflight, "3" * 64, _source_authorization()
    )
    sink = boundary.open_run(request)

    sink.write_sample(sample)
    sink.write_state(retained)
    sink.seal(execution)

    final = tmp_path / request.run_id
    assert final.is_dir()
    assert not (tmp_path / f"{request.run_id}.partial").exists()
    manifest = post_horizon.validate_run_artifact_directory(final)
    assert manifest == boundary.manifests[request.run_id]
    assert (final / "states.bin").stat().st_size == post_horizon.artifact_layout(
        "n48-h0"
    ).bytes_per_state
    with pytest.raises(FileExistsError, match="already exists"):
        boundary.open_run(request)

    diagnostic_tamper = tmp_path / "diagnostic-tamper"
    shutil.copytree(final, diagnostic_tamper)
    ledger_path = diagnostic_tamper / post_horizon.NATIVE_LEDGER_NAME
    stored_sample = post_horizon.G2PostHorizonDiagnosticSample.model_validate_json(
        ledger_path.read_bytes(), strict=True
    )
    tampered_sample = post_horizon.G2PostHorizonDiagnosticSample.model_validate(
        {**stored_sample.model_dump(), "helicity": stored_sample.helicity + 1.0}
    )
    ledger_path.write_bytes(tampered_sample.model_dump_json().encode("utf-8") + b"\n")
    _rewrite_run_manifest_digest(diagnostic_tamper, post_horizon.NATIVE_LEDGER_NAME)
    with pytest.raises(RuntimeError, match="retained-state diagnostics"):
        post_horizon.validate_run_artifact_directory(diagnostic_tamper)

    prefix_tamper = tmp_path / "prefix-tamper"
    shutil.copytree(final, prefix_tamper)
    prefix = post_horizon.G2BalancePrefix(
        configuration_id="n48-h0",
        step_index=2,
        physical_time=0.0005,
        initial_kinetic_energy=1.0,
        initial_enstrophy=1.0,
        kinetic_energy_change=-1.0,
        integrated_kinetic_dissipation=1.0,
        enstrophy_change=0.0,
        integrated_enstrophy=50.0,
        integrated_stretching=0.0,
        integrated_palinstrophy=0.0,
        kinetic_relative_residual=0.0,
        enstrophy_relative_residual=0.0,
        passed=True,
    )
    prefix_path = prefix_tamper / post_horizon.BALANCE_PREFIX_NAME
    prefix_path.write_bytes(prefix.model_dump_json().encode("utf-8") + b"\n")
    _rewrite_run_manifest_digest(prefix_tamper, post_horizon.BALANCE_PREFIX_NAME)
    with pytest.raises(RuntimeError, match="Simpson prefixes"):
        post_horizon.validate_run_artifact_directory(prefix_tamper)

    initial_authority_tamper = tmp_path / "initial-authority-tamper"
    shutil.copytree(final, initial_authority_tamper)
    manifest_path = initial_authority_tamper / post_horizon.RUN_MANIFEST_NAME
    stored_manifest = post_horizon.G2RunManifest.model_validate_json(
        manifest_path.read_bytes(), strict=True
    )
    tampered_payload = stored_manifest.payload.model_copy(update={"initial_state_sha256": "f" * 64})
    tampered_manifest = post_horizon.G2RunManifest(
        payload=tampered_payload,
        run_digest=post_horizon.run_digest_from_payload(tampered_payload),
    )
    manifest_path.write_bytes(tampered_manifest.model_dump_json().encode("utf-8") + b"\n")
    with pytest.raises(RuntimeError, match="retained initial state"):
        post_horizon.validate_run_artifact_directory(initial_authority_tamper)

    state_path = final / "states.bin"
    with state_path.open("r+b") as handle:
        first_byte = handle.read(1)
        handle.seek(0)
        handle.write(bytes((first_byte[0] ^ 1,)))
    with pytest.raises(RuntimeError, match="size or digest"):
        post_horizon.validate_run_artifact_directory(final)


def test_public_cli_exposes_run_replay_and_narrow_independent_commands(
    tmp_path: Path,
) -> None:
    output = (tmp_path / "run").absolute()
    checkpoint = (tmp_path / "checkpoint").absolute()

    run = post_horizon.parse_post_horizon_cli_arguments(("run", str(output)))
    replay = post_horizon.parse_post_horizon_cli_arguments(
        ("replay", str(checkpoint), str(tmp_path / "replay"), "--workers", "2")
    )
    independent = post_horizon.parse_post_horizon_cli_arguments(
        ("independent", str(checkpoint), str(tmp_path / "independent"))
    )

    assert run.mode == "run" and run.checkpoint_directory is None
    assert replay.mode == "replay" and replay.requested_workers == 2
    assert independent.mode == "independent"
    assert (
        post_horizon.G2CampaignReport.model_json_schema()["properties"][
            "independent_implementation"
        ]["const"]
        is False
    )


def test_aggregate_component_models_reject_forged_derived_passes() -> None:
    interiority = post_horizon.G2PeakInteriority(
        configuration_id="n48-h0",
        earliest_global_maximum_index=10,
        event_bracket_contains_global_maximum=True,
        every_competing_sample_separated=False,
        passed=False,
    )
    payload = interiority.model_dump()
    payload["passed"] = True
    with pytest.raises(ValidationError, match="interiority does not reconstruct"):
        post_horizon.G2PeakInteriority.model_validate(payload)

    decomposition = post_horizon.G2BetweenFieldDecomposition(
        configuration_id="n48-h0",
        physical_time=0.015,
        enstrophy_difference=2.5,
        initial_enstrophy_difference=1.0,
        integrated_stretching_difference=2.0,
        integrated_viscous_difference=-0.5,
        relative_residual=0.0,
        passed=True,
    )
    payload = decomposition.model_dump()
    payload["relative_residual"] = 0.1
    with pytest.raises(ValidationError, match="decomposition does not reconstruct"):
        post_horizon.G2BetweenFieldDecomposition.model_validate(payload)

    chi = post_horizon.G2ChiConfigurationSummary(
        configuration_id="n48-h0",
        cancellation_contrast_at_fixed=0.1,
        cancellation_contrast_at_anchor=0.1,
        cancellation_contrast_at_decay=0.1,
        magnitude_contrast_at_fixed=0.05,
        magnitude_contrast_at_anchor=0.05,
        magnitude_contrast_at_decay=0.05,
        mean_cancellation_contrast=0.1,
        mean_magnitude_contrast=0.05,
        mean_difference=0.05,
    )
    payload = chi.model_dump()
    payload["mean_difference"] = 0.06
    with pytest.raises(ValidationError, match="mean difference does not reconstruct"):
        post_horizon.G2ChiConfigurationSummary.model_validate(payload)


def _completed_manifest(
    configuration: post_horizon.G2NumericalConfiguration,
    role: post_horizon.G2PostHorizonRole,
) -> post_horizon.G2RunManifest:
    run_id = f"g2-post-{configuration.configuration_id}-{role}"
    envelope = post_horizon.G2CompletedRun(
        kind="completed",
        run_id=run_id,
        configuration_id=configuration.configuration_id,
        role=role,
        sample_count=configuration.step_count + 1,
        state_count=241,
        balance_prefix_count=configuration.step_count // 2,
        terminal_index=configuration.step_count,
        terminal_time=0.12,
        resources=_resources(),
        resolution_passed=True,
    )
    layout = post_horizon.artifact_layout(configuration.configuration_id)
    payload = post_horizon.G2RunManifestPayload(
        schema_version="g2-post-horizon-run-manifest-v1",
        plan_sha256=post_horizon.PLAN_SHA256,
        source_trajectory_diagnostic_sha256=(post_horizon.SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256),
        attempt_marker_sha256="3" * 64,
        authorized_head_commit="a" * 40,
        initial_state_sha256="0" * 64,
        run_id=run_id,
        configuration=configuration,
        role=role,
        layout=layout,
        envelope=envelope,
        resource_preflight=post_horizon.resource_preflight_from_measurements(
            64 * 2**30, 64 * 2**30, 1, 1, 1
        ),
        files=(
            post_horizon.G2ArtifactFileDigest(
                path="balance-prefixes.jsonl", byte_count=0, sha256="4" * 64
            ),
            post_horizon.G2ArtifactFileDigest(
                path="native-ledger.jsonl", byte_count=1, sha256="1" * 64
            ),
            post_horizon.G2ArtifactFileDigest(
                path="states.bin",
                byte_count=layout.completed_state_bytes,
                sha256="2" * 64,
            ),
        ),
    )
    return post_horizon.G2RunManifest(
        payload=payload,
        run_digest=post_horizon.run_digest_from_payload(payload),
    )


def test_campaign_status_reconstructs_from_a_scientific_event_failure() -> None:
    protocol = post_horizon.frozen_g2_post_horizon_protocol()
    manifests = tuple(
        _completed_manifest(configuration, role)
        for configuration in protocol.configurations
        for role in protocol.roles
    )
    events = tuple(
        post_horizon.G2EventEvaluation(
            configuration_id=configuration.configuration_id,
            event=None,
            failure="no qualified event",
            passed=False,
        )
        for configuration in protocol.configurations
    )
    decision = post_horizon.G2CheckpointDecision(
        all_runs_completed=True,
        resolution_passed=True,
        event_passed=False,
        scientific_signs_passed=False,
        public_reintegration_passed=False,
        status="candidate_scientific_failed",
    )
    report = post_horizon.G2CampaignReport(
        kind="campaign",
        schema_version="g2-post-horizon-campaign-v1",
        mode="run",
        plan_sha256=post_horizon.PLAN_SHA256,
        frozen_config_sha256=post_horizon.FROZEN_CONFIG_SHA256,
        run_manifests=manifests,
        event_evaluations=events,
        aggregate=None,
        all_runs_completed=True,
        all_run_resolution_gates_passed=True,
        decision=decision,
        public_reintegration_passed=False,
        independent_implementation=False,
        input_checkpoint_tree_sha256=None,
        attempt_marker_sha256="3" * 64,
        source_authorization_after=_source_authorization(),
        resources=_campaign_resources(),
    )
    assert report.decision is not None
    assert report.decision.status == "candidate_scientific_failed"

    payload = report.model_dump()
    payload["decision"]["status"] = "scientific_passed"
    with pytest.raises(ValidationError):
        post_horizon.G2CampaignReport.model_validate(payload)
    payload = report.model_dump()
    payload["event_evaluations"] = payload["event_evaluations"][:-1]
    with pytest.raises(ValidationError, match="campaign report does not reconstruct"):
        post_horizon.G2CampaignReport.model_validate(payload)
    payload = report.model_dump()
    payload["resources"]["process_ids"] = (999,)
    with pytest.raises(ValidationError, match="resource telemetry"):
        post_horizon.G2CampaignReport.model_validate(payload)
    payload = report.model_dump()
    payload["resources"]["address_space_guard_supported"] = False
    with pytest.raises(ValidationError):
        post_horizon.G2CampaignReport.model_validate(payload)


def test_full_success_aggregate_has_exact_47_row_registry_and_241_times_per_role() -> None:
    aggregate = _successful_aggregate()

    assert len(aggregate.refinement_rows) == 47
    assert len(aggregate.shared_states) == 482
    assert aggregate.amplification_passed
    assert aggregate.decay_passed
    assert aggregate.scientific_signs_passed
    assert len(MECHANISM_SIGN_ROWS) == 23
    assert tuple(row.observable for row in aggregate.refinement_rows[6:16]) == (
        "initial-kinetic-energy-fixed",
        "initial-enstrophy-fixed",
        "initial-helicity-fixed",
        "initial-palinstrophy-fixed",
        "initial-stretching-fixed",
        "initial-kinetic-energy-terminal",
        "initial-enstrophy-terminal",
        "initial-helicity-terminal",
        "initial-palinstrophy-terminal",
        "initial-stretching-terminal",
    )

    payload = aggregate.model_dump()
    payload["refinement_rows"][0]["observable"] = "unregistered-observable"
    with pytest.raises(ValidationError, match="scientific aggregate shape"):
        post_horizon.G2ScientificAggregate.model_validate(payload)
    payload = aggregate.model_dump()
    payload["refinement_rows"] = (
        _constant_refinement_row("peak-time", "smooth", 0.04).model_dump(),
        *payload["refinement_rows"][1:],
    )
    with pytest.raises(ValidationError, match="scientific aggregate shape"):
        post_horizon.G2ScientificAggregate.model_validate(payload)


@pytest.mark.parametrize("observable", MECHANISM_SIGN_ROWS)
def test_each_frozen_mechanism_sign_row_is_load_bearing(observable: str) -> None:
    aggregate = _successful_aggregate()
    replacement = _constant_refinement_row(
        observable,
        post_horizon._expected_observable_kinds(True)[observable],
        0.0,
    )
    payload = aggregate.model_dump()
    payload["refinement_rows"] = tuple(
        replacement.model_dump() if row["observable"] == observable else row
        for row in payload["refinement_rows"]
    )
    payload["scientific_signs_passed"] = False
    if observable.startswith(("decomposition-", "chi-")):
        with pytest.raises(ValidationError, match="scientific aggregate shape"):
            post_horizon.G2ScientificAggregate.model_validate(payload)
        return
    failed = post_horizon.G2ScientificAggregate.model_validate(payload)
    assert not failed.scientific_signs_passed

    payload["scientific_signs_passed"] = True
    with pytest.raises(ValidationError, match="scientific aggregate shape"):
        post_horizon.G2ScientificAggregate.model_validate(payload)


@pytest.mark.parametrize(
    "observable",
    tuple(name for name in MECHANISM_SIGN_ROWS if name.startswith(("decomposition-", "chi-"))),
)
def test_each_derived_mechanism_sign_is_load_bearing_after_consistent_mutation(
    observable: str,
) -> None:
    payload = _successful_aggregate().model_dump()

    def replace_row(name: str, value: float) -> None:
        replacement = _constant_refinement_row(
            name,
            post_horizon._expected_observable_kinds(True)[name],
            value,
        ).model_dump()
        payload["refinement_rows"] = tuple(
            replacement if row["observable"] == name else row for row in payload["refinement_rows"]
        )

    replace_row(observable, 0.0)
    if observable.startswith("decomposition-"):
        _prefix, term, label = observable.split("-")
        label_index = ("fixed", "anchor", "decay", "terminal").index(label)
        field = {
            "stretching": "integrated_stretching_difference",
            "viscous": "integrated_viscous_difference",
            "enstrophy": "enstrophy_difference",
        }[term]
        initial_difference = {
            "stretching": 1.0,
            "viscous": -0.25,
            "enstrophy": -0.75,
        }[term]
        for configuration_index in range(6):
            decomposition = payload["decompositions"][4 * configuration_index + label_index]
            decomposition[field] = 0.0
            decomposition["initial_enstrophy_difference"] = initial_difference
    else:
        summary_field = {
            "chi-cancel-fixed": "cancellation_contrast_at_fixed",
            "chi-cancel-anchor": "cancellation_contrast_at_anchor",
            "chi-cancel-decay": "cancellation_contrast_at_decay",
            "chi-magnitude-fixed": "magnitude_contrast_at_fixed",
            "chi-magnitude-anchor": "magnitude_contrast_at_anchor",
            "chi-magnitude-decay": "magnitude_contrast_at_decay",
            "chi-cancel-mean": "mean_cancellation_contrast",
            "chi-magnitude-mean": "mean_magnitude_contrast",
            "chi-mean-difference": "mean_difference",
        }[observable]
        for summary in payload["chi_summaries"]:
            summary[summary_field] = 0.0
            if observable == "chi-cancel-mean":
                summary["mean_difference"] = -0.1
            elif observable == "chi-magnitude-mean":
                summary["mean_difference"] = 0.3
            elif observable == "chi-mean-difference":
                summary["mean_cancellation_contrast"] = 0.1
        if observable == "chi-cancel-mean":
            replace_row("chi-mean-difference", -0.1)
        elif observable == "chi-magnitude-mean":
            replace_row("chi-mean-difference", 0.3)
        elif observable == "chi-mean-difference":
            replace_row("chi-cancel-mean", 0.1)
    payload["scientific_signs_passed"] = False

    reconstructed = post_horizon.G2ScientificAggregate.model_validate(payload)

    assert not reconstructed.scientific_signs_passed


def test_amplification_and_decay_are_separate_from_the_23_mechanism_signs() -> None:
    aggregate = _successful_aggregate()
    payload = aggregate.model_dump()
    amplification = _constant_refinement_row("peak-amplification", "smooth", 1.0)
    payload["refinement_rows"] = tuple(
        amplification.model_dump() if row["observable"] == "peak-amplification" else row
        for row in payload["refinement_rows"]
    )
    payload["amplification_passed"] = False
    changed = post_horizon.G2ScientificAggregate.model_validate(payload)
    assert not changed.amplification_passed
    assert changed.scientific_signs_passed

    payload = aggregate.model_dump()
    decay = _constant_refinement_row("postpeak-decay", "smooth", 0.0)
    payload["refinement_rows"] = tuple(
        decay.model_dump() if row["observable"] == "postpeak-decay" else row
        for row in payload["refinement_rows"]
    )
    payload["decay_passed"] = False
    changed = post_horizon.G2ScientificAggregate.model_validate(payload)
    assert not changed.decay_passed
    assert changed.scientific_signs_passed


def test_only_future_three_artifact_evidence_can_construct_a_final_pass() -> None:
    candidate = post_horizon.G2CheckpointDecision(
        all_runs_completed=True,
        resolution_passed=True,
        event_passed=True,
        scientific_signs_passed=True,
        public_reintegration_passed=False,
        status="candidate_scientific_passed",
    )
    assert candidate.status == "candidate_scientific_passed"

    with pytest.raises(ValidationError):
        post_horizon.G2CheckpointDecision.model_validate(
            {**candidate.model_dump(), "status": "scientific_passed"}
        )
    assert "scientific_passed" not in str(
        post_horizon.G2CheckpointDecision.model_json_schema()["properties"]["status"]
    )


def test_source_authorization_binds_frozen_amendment_and_exact_path_set() -> None:
    amendment = post_horizon.PROJECT_ROOT / (
        "research/g2-post-horizon-independent-seal-amendment.md"
    )
    assert post_horizon._sha256_file(amendment) == post_horizon.AMENDMENT_SHA256

    payload = _source_authorization().model_dump()
    payload["files"] = payload["files"][:-1]
    with pytest.raises(ValidationError, match="clean committed snapshot"):
        post_horizon.G2SourceAuthorization.model_validate(payload)


def test_frozen_configuration_artifact_is_canonical_and_fail_closed(tmp_path: Path) -> None:
    loaded = post_horizon.load_frozen_g2_post_horizon_protocol()
    assert loaded == post_horizon.frozen_g2_post_horizon_protocol()

    tampered = tmp_path / "config.json"
    tampered.write_bytes(loaded.model_dump_json().replace("0.00025", "0.0002").encode() + b"\n")
    with pytest.raises(RuntimeError, match="configuration artifact changed"):
        post_horizon.load_frozen_g2_post_horizon_protocol(tampered)


def test_manifest_authority_binding_rejects_state_and_preflight_substitution() -> None:
    marker = _attempt_marker_for_tests()
    manifest = _completed_manifest(
        post_horizon.configuration_by_id("n48-h0"),
        "initial_optimizer_field",
    )
    payload = manifest.payload.model_copy(
        update={
            "attempt_marker_sha256": post_horizon.attempt_marker_digest(marker),
            "authorized_head_commit": marker.source_authorization.head_commit,
            "initial_state_sha256": marker.initial_n48_sha256,
            "resource_preflight": marker.resource_preflight,
        }
    )
    bound = post_horizon.G2RunManifest(
        payload=payload,
        run_digest=post_horizon.run_digest_from_payload(payload),
    )
    assert post_horizon._require_manifest_authority_bindings(marker, (bound,))

    substituted_state_payload = payload.model_copy(update={"initial_state_sha256": "f" * 64})
    substituted_state = post_horizon.G2RunManifest(
        payload=substituted_state_payload,
        run_digest=post_horizon.run_digest_from_payload(substituted_state_payload),
    )
    with pytest.raises(RuntimeError, match="manifest authority binding"):
        post_horizon._require_manifest_authority_bindings(marker, (substituted_state,))

    substituted_preflight_payload = payload.model_copy(
        update={
            "resource_preflight": post_horizon.resource_preflight_from_measurements(
                65 * 2**30,
                64 * 2**30,
                1,
                1,
                1,
            )
        }
    )
    substituted_preflight = post_horizon.G2RunManifest(
        payload=substituted_preflight_payload,
        run_digest=post_horizon.run_digest_from_payload(substituted_preflight_payload),
    )
    with pytest.raises(RuntimeError, match="manifest authority binding"):
        post_horizon._require_manifest_authority_bindings(marker, (substituted_preflight,))

    marker_payload = marker.model_dump()
    marker_payload["initial_n48_sha256"] = "f" * 64
    with pytest.raises(ValidationError, match="frozen authorities"):
        post_horizon.G2AttemptMarker.model_validate(marker_payload)


def test_n96_initial_state_is_exact_projected_transfer_of_n48(
    tmp_path: Path,
) -> None:
    n48_configuration = post_horizon.configuration_by_id("n48-h0")
    n96_configuration = post_horizon.configuration_by_id("n96-h0")
    n48_operators = SpectralOperators(n48_configuration.integration_config())
    n96_operators = SpectralOperators(n96_configuration.integration_config())
    n48_state = freeze_optimizer_fourier_field(_smooth_single_mode_field(48))
    transferred = post_horizon.transfer_projected_n48_to_n96(n48_state)
    n96_state = freeze_optimizer_fourier_field(n96_operators.project(transferred.as_array()))
    marker_payload = _attempt_marker_for_tests().model_dump()
    marker_payload["initial_n96_sha256"] = post_horizon.authoritative_field_hash(n96_state)
    marker_payload["fifth_n96_sha256"] = post_horizon.authoritative_field_hash(n96_state)
    marker = post_horizon.G2AttemptMarker.model_validate(marker_payload)
    manifests = tuple(
        _completed_manifest(configuration, role)
        for configuration in (n48_configuration, n96_configuration)
        for role in post_horizon.frozen_g2_post_horizon_protocol().roles
    )
    for manifest in manifests:
        run_directory = tmp_path / manifest.payload.run_id
        run_directory.mkdir()
        state = n48_state if manifest.payload.configuration.grid_size == 48 else n96_state
        operators = (
            n48_operators if manifest.payload.configuration.grid_size == 48 else n96_operators
        )
        compact = post_horizon.compact_strict_state(operators, state.as_array())
        (run_directory / post_horizon.STATE_FILE_NAME).write_bytes(compact.compact_state)

    assert post_horizon._require_transferred_initial_state_bindings(
        tmp_path,
        marker,
        manifests,
    )

    n96_run = tmp_path / "g2-post-n96-h0-initial_optimizer_field"
    wrong_state = freeze_optimizer_fourier_field(np.zeros((3, 96, 96, 96), dtype=np.dtype("<c16")))
    wrong_compact = post_horizon.compact_strict_state(
        n96_operators,
        wrong_state.as_array(),
    )
    (n96_run / post_horizon.STATE_FILE_NAME).write_bytes(wrong_compact.compact_state)
    with pytest.raises(RuntimeError, match="does not reconstruct"):
        post_horizon._require_transferred_initial_state_bindings(
            tmp_path,
            marker,
            manifests,
        )


def test_atomic_no_replace_never_overwrites_a_destination_race(tmp_path: Path) -> None:
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    sentinel = destination / "sentinel"
    sentinel.write_bytes(b"original")

    with pytest.raises(FileExistsError, match="File exists"):
        post_horizon._rename_noreplace(source, destination)

    assert source.is_dir()
    assert sentinel.read_bytes() == b"original"


def test_infrastructure_failure_is_durable_and_discriminated(tmp_path: Path) -> None:
    invocation = post_horizon.G2CliArguments(
        mode="run",
        output_directory=(tmp_path / "campaign").absolute(),
        checkpoint_directory=None,
        requested_workers=3,
    )
    outcome = post_horizon.publish_infrastructure_invalid_outcome(
        invocation,
        ("post-horizon", "run"),
        RuntimeError("authorized source hash changed"),
        1.0,
        0,
        None,
    )
    destination = tmp_path / "campaign.infrastructure-invalid"

    assert outcome.phase == "hash"
    assert outcome.status == "infrastructure_invalid"
    assert destination.is_dir()
    loaded = post_horizon.G2_ATTEMPT_OUTCOME_ADAPTER.validate_json(
        (destination / post_horizon.INFRASTRUCTURE_OUTCOME_NAME).read_bytes(),
        strict=True,
    )
    assert loaded == outcome

    payload = outcome.model_dump()
    payload["kind"] = "campaign"
    with pytest.raises(ValidationError):
        post_horizon.G2_ATTEMPT_OUTCOME_ADAPTER.validate_python(payload)


@pytest.mark.parametrize(
    ("mode", "error", "phase"),
    (
        ("run", RuntimeError("preflight gate failed"), "preflight"),
        ("run", ValueError("schema mismatch"), "preflight"),
        ("run", RuntimeError("source hash mismatch"), "hash"),
        ("run", FileExistsError("destination exists"), "filesystem"),
        ("run", TimeoutError("worker wall clock"), "wall"),
        ("run", MemoryError("worker RSS"), "rss"),
        ("replay", RuntimeError("reintegrated trajectory differs"), "replay"),
        ("independent", RuntimeError("independent verifier failed"), "independent"),
    ),
)
def test_infrastructure_phase_is_total_and_deterministic(
    mode: post_horizon.G2CommandMode,
    error: Exception,
    phase: post_horizon.G2InfrastructurePhase,
) -> None:
    assert post_horizon._infrastructure_phase(error, mode) == phase


def test_pydantic_boundary_failure_is_classified_as_schema() -> None:
    with pytest.raises(ValidationError) as captured:
        post_horizon.G2CliArguments.model_validate(
            {
                "mode": "run",
                "output_directory": "relative",
                "checkpoint_directory": None,
                "requested_workers": 1,
            }
        )
    assert post_horizon._infrastructure_phase(captured.value, "run") == "schema"


def test_campaign_artifact_index_detects_coherent_child_tampering(tmp_path: Path) -> None:
    checkpoint = tmp_path / "checkpoint"
    checkpoint.mkdir()
    (checkpoint / "attempt.json").write_bytes(b"attempt\n")
    report_path = checkpoint / post_horizon.CAMPAIGN_REPORT_NAME
    report_path.write_bytes(b"report\n")
    index = post_horizon._write_campaign_artifact_index(
        checkpoint, sha256(b"attempt\n").hexdigest()
    )

    assert post_horizon.load_campaign_artifact_index(checkpoint) == index
    report_path.write_bytes(b"tampered report\n")
    with pytest.raises(RuntimeError, match="artifact tree"):
        post_horizon.load_campaign_artifact_index(checkpoint)


def test_source_recheck_detects_a_bound_file_mutation(monkeypatch: pytest.MonkeyPatch) -> None:
    authorization = _source_authorization()

    def fake_git_output(
        _repository_root: Path,
        arguments: tuple[str, ...],
    ) -> bytes:
        if arguments == ("rev-parse", "HEAD"):
            return b"a" * 40 + b"\n"
        return b""

    class SuccessfulDiff:
        returncode = 0

    monkeypatch.setattr(post_horizon, "_git_output", fake_git_output)
    monkeypatch.setattr(post_horizon, "require_frozen_post_horizon_environment", lambda: True)
    monkeypatch.setattr(subprocess, "run", lambda *_args, **_kwargs: SuccessfulDiff())
    monkeypatch.setattr(
        post_horizon,
        "_sha256_file",
        lambda path: "c" * 64 if path.name == "g2_post_horizon_peak_refinement.py" else "b" * 64,
    )
    with pytest.raises(RuntimeError, match="authorized source file changed"):
        post_horizon.require_source_authorization_unchanged(authorization)


def test_source_recheck_fails_before_git_when_environment_changes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    git_called = False

    def forbidden_git_output(
        _repository_root: Path,
        _arguments: tuple[str, ...],
    ) -> bytes:
        nonlocal git_called
        git_called = True
        return b""

    monkeypatch.setattr(post_horizon, "_git_output", forbidden_git_output)
    monkeypatch.setattr(
        post_horizon,
        "require_frozen_post_horizon_environment",
        lambda: (_ for _ in ()).throw(RuntimeError("numerical thread variables changed")),
    )

    with pytest.raises(RuntimeError, match="numerical thread variables changed"):
        post_horizon.require_source_authorization_unchanged(_source_authorization())

    assert not git_called
